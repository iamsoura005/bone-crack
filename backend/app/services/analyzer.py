"""
Analyzer service orchestrating modality detection, inference, explainability, and reporting.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import HTTPException, UploadFile, status

from ..core.config import get_settings
from ..schemas.analysis import AnalysisResponse, ExplainabilityPayload, HistoryEntry
from ..utils.files import save_upload
from ..utils.identifiers import new_analysis_id
from ..utils.logging import get_logger
from .history_service import HistoryService
from .model_registry import ModelRegistry
from .modality_router import ModalityRouter
from .report_service import ReportService
from .uncertainty.entropy import is_uncertain
from .explainability.cam import generate_overlay


class AnalyzerService:
    """Coordinates the RadiAI inference workflow."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.logger = get_logger("analyzer")
        self.registry = ModelRegistry.get_instance()
        self.router = ModalityRouter()
        self.history = HistoryService()
        self.report_service = ReportService()

    async def analyze(self, upload: UploadFile) -> AnalysisResponse:
        analysis_id = new_analysis_id()
        saved_path = save_upload(upload, self.settings.uploads_dir, analysis_id)
        size_mb = saved_path.stat().st_size / (1024 * 1024)
        if size_mb > self.settings.max_upload_megabytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail={
                    "detail": f"File exceeds {self.settings.max_upload_megabytes} MB limit.",
                    "code": "FILE_TOO_LARGE",
                    "hint": "Compress or crop the study before uploading.",
                },
            )
        modality, router_conf = self.router.detect(saved_path)
        model = self.registry.get_model(modality)
        if model is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={
                    "detail": f"No model is configured for modality '{modality}'.",
                    "code": "MODEL_NOT_FOUND",
                    "hint": "Verify local weight files and registry configuration.",
                },
            )

        artifacts_dir = self.settings.uploads_dir / analysis_id / "artifacts"
        result = model.predict(saved_path, output_dir=artifacts_dir)

        explainability_path = result.get("explainability_path")
        if not explainability_path and saved_path.suffix.lower() in {".png", ".jpg", ".jpeg"}:
            explainability_path = generate_overlay(saved_path, artifacts_dir)

        explainability_public_path = self._to_public_path(explainability_path)

        class_probabilities = result.get("class_probabilities", {})
        confidence = float(result.get("confidence", 0.5))
        severity_score = float(result.get("severity_score", confidence))
        prediction = str(result.get("prediction"))
        uncertainty_flag = is_uncertain(class_probabilities) or confidence < 0.4

        report_payload = self.report_service.generate(
            analysis_id=analysis_id,
            metadata={
                "Analysis ID": analysis_id,
                "Modality": modality,
                "Prediction": prediction,
                "Confidence": f"{confidence:.2f}",
                "Severity Score": f"{severity_score:.2f}",
            },
            explainability_path=explainability_path,
        )

        created_at = datetime.utcnow()

        history_entry = HistoryEntry(
            id=analysis_id,
            modality=modality,
            prediction=prediction,
            severity_score=severity_score,
            confidence=confidence,
            created_at=created_at,
            preview_path=explainability_public_path,
        )
        self.history.append_entry(history_entry)

        explainability_payload = ExplainabilityPayload(
            type="image" if explainability_path else "text",
            payload_path=explainability_public_path,
            overlay_stats={"router_confidence": router_conf},
        )

        return AnalysisResponse(
            id=analysis_id,
            modality=modality,
            prediction=prediction,
            confidence=confidence,
            uncertainty_flag=bool(uncertainty_flag),
            severity_score=severity_score,
            explainability=explainability_payload,
            class_probabilities=class_probabilities,
            report=report_payload,
            created_at=created_at,
        )

    def _to_public_path(self, path: Optional[str]) -> Optional[str]:
        if not path:
            return None
        absolute = Path(path)
        try:
            relative = absolute.relative_to(self.settings.storage_root)
            return f"/storage/{relative.as_posix()}"
        except ValueError:
            return str(path)
