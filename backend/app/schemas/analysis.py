"""
Pydantic schemas for analysis workflow.
"""

from __future__ import annotations

from datetime import datetime
from typing import Dict, Optional

from pydantic import BaseModel, Field


class ExplainabilityPayload(BaseModel):
    """Metadata describing explainability outputs."""

    type: str = Field(..., description="heatmap | segmentation | waveform | text")
    payload_path: Optional[str] = None
    overlay_stats: Optional[Dict[str, float]] = None


class ReportPayload(BaseModel):
    """Metadata for generated PDF report references."""

    report_path: str
    download_url: Optional[str] = None


class ModelStatus(BaseModel):
    """Model loading metadata for /api/models/status."""

    name: str
    source_file: Optional[str]
    loaded: bool = False
    last_error: Optional[str] = None


class AnalysisResponse(BaseModel):
    """Unified analyze response schema."""

    id: str
    modality: str
    prediction: str
    confidence: float
    uncertainty_flag: bool
    severity_score: float
    explainability: ExplainabilityPayload
    class_probabilities: Dict[str, float] = Field(default_factory=dict)
    report: ReportPayload
    created_at: datetime


class HistoryEntry(BaseModel):
    """Stored history entry representation."""

    id: str
    modality: str
    prediction: str
    severity_score: float
    confidence: float
    created_at: datetime
    preview_path: Optional[str] = None


class ErrorResponse(BaseModel):
    """Standardized error response body."""

    detail: str
    code: str
    hint: Optional[str] = None
