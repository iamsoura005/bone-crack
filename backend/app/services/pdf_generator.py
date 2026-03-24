"""
PDF generation utilities.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

from ..core.config import get_settings


class PDFGenerator:
    """Produce concise PDF reports summarizing analyses."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def build_report(
        self,
        report_id: str,
        metadata: Dict[str, str],
        explainability_path: Optional[str] = None,
    ) -> Path:
        report_path = self.settings.reports_dir / f"{report_id}.pdf"
        report_path.parent.mkdir(parents=True, exist_ok=True)

        c = canvas.Canvas(str(report_path), pagesize=letter)
        width, height = letter
        margin = 0.75 * inch

        c.setFont("Helvetica-Bold", 18)
        c.drawString(margin, height - margin, "RadiAI Diagnostic Report")

        c.setFont("Helvetica", 12)
        y = height - margin - 0.5 * inch

        for key, value in metadata.items():
            c.drawString(margin, y, f"{key}: {value}")
            y -= 0.3 * inch

        c.drawString(margin, y, f"Generated: {datetime.utcnow().isoformat()} UTC")
        y -= 0.5 * inch

        if explainability_path:
            try:
                c.drawImage(explainability_path, margin, y - 3 * inch, width=width - 2 * margin, height=3 * inch, preserveAspectRatio=True)
            except Exception:
                c.drawString(margin, y, f"Explainability preview: {explainability_path}")

        c.showPage()
        c.save()
        return report_path
