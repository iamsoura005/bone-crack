"""
Report download endpoint.
"""

from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from ...core.config import get_settings

router = APIRouter(prefix="/report", tags=["Reports"])


@router.get("/{analysis_id}")
def download_report(analysis_id: str):
    """Stream generated report PDFs."""

    settings = get_settings()
    report_path = settings.reports_dir / f"{analysis_id}.pdf"
    if not report_path.exists():
        raise HTTPException(status_code=404, detail="Report not found.")
    return FileResponse(report_path, media_type="application/pdf", filename=report_path.name)
