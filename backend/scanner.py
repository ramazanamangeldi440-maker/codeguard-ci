import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"


def run_tool(name, command):
    try:
        result = subprocess.run(
            command,
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=300,
        )

        if result.returncode not in (0, 1):
            raise RuntimeError(result.stderr)

        data = json.loads(result.stdout)

        if name == "ruff":
            findings = data
        else:
            findings = data["results"]

            if data.get("errors"):
                raise RuntimeError(str(data["errors"]))

        if result.returncode == 1 and not findings:
            raise RuntimeError("Scan failed without findings")

        return {
            "tool": name,
            "status": "failed" if findings else "passed",
            "count": len(findings),
            "findings": findings,
        }

    except Exception as error:
        return {
            "tool": name,
            "status": "error",
            "count": 0,
            "error": str(error),
            "findings": [],
        }


def scan(target="demo"):
    path = ROOT / target

    if not path.exists():
        raise FileNotFoundError(target)

    files = (
        sorted(path.rglob("*.py"))
        if path.is_dir()
        else [path]
    )

    if not files:
        raise RuntimeError("No Python files found")

    local_files = [
        str(file.relative_to(ROOT)) for file in files
    ]

    docker_files = [
        "/src/" + file.relative_to(ROOT / "demo").as_posix()
        for file in files
    ]

    commands = {
        "ruff": [
            sys.executable, "-m", "ruff", "check",
            "--isolated", "--select", "E4,E7,E9,F,I",
            "--output-format", "json",
            *local_files,
        ],
        "bandit": [
            sys.executable, "-m", "bandit",
            "-f", "json",
            *local_files,
        ],
        "semgrep": [
            "docker", "run", "--rm",
            "-v", f"{ROOT / 'demo'}:/src:ro",
            "semgrep/semgrep",
            "semgrep", "scan",
            "--config", "p/python",
            "--no-git-ignore",
            "--metrics=off",
            "--json", "--error", "--strict",
            *docker_files,
        ],
    }
    if os.getenv("CODEGUARD_SEMGREP"):
        commands["semgrep"] = [
            os.environ["CODEGUARD_SEMGREP"],
            "scan",
            "--config", "p/python",
            "--no-git-ignore",
            "--metrics=off",
            "--json", "--error", "--strict",
            *local_files,
        ]
    results = []

    for name, command in commands.items():
        print(f"Running {name}...")
        result = run_tool(name, command)
        results.append(result)

        print(
            f"{name}: {result['status']} "
            f"({result['count']} findings)"
        )

    total = sum(item["count"] for item in results)

    if any(item["status"] == "error" for item in results):
        status = "ERROR"
    elif total:
        status = "FAILED"
    else:
        status = "PASSED"

    report = {
        "project": "CodeGuard CI",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "target": target,
        "files": len(files),
        "status": status,
        "total_findings": total,
        "tools": results,
    }

    REPORTS.mkdir(exist_ok=True)

    report_path = REPORTS / "scan_report.json"

    report_path.write_text(
        json.dumps(report, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"\nTotal findings: {total}")
    print(f"Quality Gate: {status}")
    print(f"Report saved: {report_path}")

    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--target",
        default="demo",
        choices=[
            "demo",
            "demo/safe_code.py",
            "demo/vulnerable_code.py",
        ],
    )

    args = parser.parse_args()
    report = scan(args.target)

    exit_codes = {
        "PASSED": 0,
        "FAILED": 1,
        "ERROR": 2,
    }

    sys.exit(exit_codes[report["status"]])
