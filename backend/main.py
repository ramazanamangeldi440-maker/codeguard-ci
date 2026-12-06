import os
from threading import Lock
from typing import Literal

import httpx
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

@app.get("/api/github/runs")
def github_runs():
    url = (
        "https://api.github.com/repos/"
        "ramazanamangeldi440-maker/codeguard-ci/"
        "actions/workflows/analysis.yml/runs"
    )

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "CodeGuard-CI",
    }

    token = os.getenv("GITHUB_TOKEN")

    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = httpx.get(
            url,
            params={"per_page": 20},
            headers=headers,
            timeout=30,
        )
        response.raise_for_status()

    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=502,
            detail=f"GitHub API error: {error.response.status_code}",
        ) from error

    except httpx.RequestError as error:
        raise HTTPException(
            status_code=502,
            detail="GitHub API connection error",
        ) from error

    data = response.json()

    runs = [
        {
            "id": run["id"],
            "number": run["run_number"],
            "name": run["display_title"],
            "status": run["status"],
            "conclusion": run["conclusion"],
            "branch": run["head_branch"],
            "event": run["event"],
            "created_at": run["created_at"],
            "url": run["html_url"],
        }
        for run in data["workflow_runs"]
    ]

    return {
        "total_count": data["total_count"],
        "runs": runs,
    }

