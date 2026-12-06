
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "reports" / "codeguard.db"


@contextmanager
def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=30)
    connection.row_factory = sqlite3.Row

    try:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS scans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    target TEXT NOT NULL,
                    status TEXT NOT NULL,
                    files INTEGER NOT NULL,
                    total_findings INTEGER NOT NULL,
                    report_json TEXT NOT NULL
                )
            """)
            yield connection
    finally:
        connection.close()


def save_report(report):
    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO scans (
                timestamp,
                target,
                status,
                files,
                total_findings,
                report_json
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            report["timestamp"],
            report["target"],
            report["status"],
            report["files"],
            report["total_findings"],
            json.dumps(report, ensure_ascii=False),
        ))

        return cursor.lastrowid


def get_reports():
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT id, timestamp, target, status,
                   files, total_findings
            FROM scans
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_report(report_id=None):
    with get_connection() as connection:
        if report_id is None:
            row = connection.execute("""
                SELECT id, report_json
                FROM scans
                ORDER BY id DESC
                LIMIT 1
            """).fetchone()
        else:
            row = connection.execute("""
                SELECT id, report_json
                FROM scans
                WHERE id = ?
            """, (report_id,)).fetchone()

        if row is None:
            return None

        report = json.loads(row["report_json"])
        report["id"] = row["id"]

        return report


def get_statistics():
    with get_connection() as connection:
        row = connection.execute("""
            SELECT
                COUNT(*) AS total_scans,
                SUM(CASE WHEN status = 'PASSED'
                    THEN 1 ELSE 0 END) AS passed,
                SUM(CASE WHEN status = 'FAILED'
                    THEN 1 ELSE 0 END) AS failed,
                SUM(CASE WHEN status = 'ERROR'
                    THEN 1 ELSE 0 END) AS errors,
                SUM(total_findings) AS total_findings
            FROM scans
        """).fetchone()

    stats = {key: value or 0 for key, value in dict(row).items()}

    stats["success_rate"] = round(
        stats["passed"] / stats["total_scans"] * 100, 2
    ) if stats["total_scans"] else 0

    return stats
