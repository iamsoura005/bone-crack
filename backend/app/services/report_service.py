"""
High-level report orchestration service.
"""

from __future__ import annotations

from typing import Dict, Optional

from ..schemas.analysis import ReportPayload
from .pdf_generator import PDFGenerator


class ReportService:
    """Create PDF reports and expose metadata for API responses."""

    def __init__(self) -> None:
        self.generator = PDFGenerator()

    def generate(self, analysis_id: str, metadata: Dict[str, str], explainability_path: Optional[str]) -> ReportPayload:
        path = self.generator.build_report(analysis_id, metadata, explainability_path)
        public_url = f"/api/report/{analysis_id}"
        return ReportPayload(report_path=public_url, download_url=public_url)
