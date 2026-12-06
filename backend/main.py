
from threading import Lock
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.database import (
    get_report,
    get_reports,
    get_statistics,
    save_report,
)
from backend.scanner import scan

app = FastAPI(
    title="CodeGuard CI API",
    description="Automated Static Code Analysis System",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

scan_lock = Lock()


class ScanRequest(BaseModel):
    target: Literal[
        "demo",
        "demo/safe_code.py",
        "demo/vulnerable_code.py",
    ] = "demo"


@app.get("/")
def home():
    return {
        "name": "CodeGuard CI",
        "version": "1.1.0",
        "status": "running",
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "service": "CodeGuard CI Backend",
    }


@app.get("/api/tools")
def tools():
    return [
        {"name": "Ruff", "category": "Code Quality"},
        {"name": "Bandit", "category": "Security"},
        {"name": "Semgrep", "category": "Static Analysis"},
    ]


@app.post("/api/scan")
def run_scan(request: ScanRequest):
    if not scan_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=409,
            detail="Another scan is running",
        )

    try:
        report = scan(request.target)
        report["id"] = save_report(report)
        return report

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error

    finally:
        scan_lock.release()


@app.get("/api/reports")
def reports():
    return get_reports()


@app.get("/api/reports/latest")
def latest_report():
    report = get_report()

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="No reports found",
        )

    return report


@app.get("/api/reports/{report_id}")
def report_details(report_id: int):
    report = get_report(report_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Report not found",
        )

    return report


@app.get("/api/stats")
def statistics():
    return get_statistics()

