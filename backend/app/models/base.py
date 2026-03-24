"""
Base classes for modality model wrappers.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict, List, Optional

from ..utils.logging import get_logger


class PredictionResult(Dict[str, object]):
    """Typed alias for returning structured prediction dictionaries."""


class BaseModelWrapper:
    """Common interface for modality-specific wrappers."""

    def __init__(self, name: str, modality: str, weight_path: Optional[Path], class_names: Optional[List[str]] = None):
        self.name = name
        self.modality = modality
        self.weight_path = weight_path
        self.class_names = class_names or []
        self.loaded = False
        self.last_error: Optional[str] = None
        self.logger = get_logger(f"{modality}.{name}")

    def load(self) -> None:
        """Load the underlying model weights if available."""

        if self.weight_path and not self.weight_path.exists():
            self.last_error = f"weights not found at {self.weight_path}"
            self.logger.warning("Weights missing; continuing in stub mode.", weight_path=str(self.weight_path))
            return

        try:
            self._load_impl()
            self.loaded = True
            self.logger.info("Model loaded", weight_path=str(self.weight_path))
        except Exception as exc:  # pragma: no cover - defensive path
            self.loaded = False
            self.last_error = str(exc)
            self.logger.warning("Falling back to stub predictions", error=str(exc))

    def predict(self, input_path: Path, **kwargs) -> PredictionResult:
        """Run inference against an input file and return structured results."""

        if self.loaded:
            try:
                return self._predict_impl(input_path, **kwargs)
            except Exception as exc:  # pragma: no cover - defensive
                self.logger.error("Prediction failed, returning stub", error=str(exc))
                self.last_error = str(exc)
        return self._predict_stub(input_path)

    # -- Implementation hooks -------------------------------------------------
    def _load_impl(self) -> None:
        """Model-specific loading logic."""

        raise NotImplementedError

    def _predict_impl(self, input_path: Path, **kwargs) -> PredictionResult:
        """Model-specific inference logic when weights are loaded."""

        raise NotImplementedError

    # -- Default stub fallback -------------------------------------------------
    def _predict_stub(self, input_path: Path) -> PredictionResult:
        """Generate deterministic pseudo predictions when real weights are unavailable."""

        digest = hashlib.sha256(input_path.read_bytes()[:4096]).hexdigest()
        idx = int(digest[:4], 16)
        if self.class_names:
            prediction = self.class_names[idx % len(self.class_names)]
            probs = self._hash_probs(digest)
        else:
            prediction = "undetermined"
            probs = {}

        confidence = max(probs.values()) if probs else 0.5
        severity = (idx % 100) / 100

        return PredictionResult(
            prediction=prediction,
            confidence=confidence,
            severity_score=severity,
            class_probabilities=probs,
            explainability_path=None,
            notes="Stub prediction generated because model weights are missing or failed to load.",
        )

    def _hash_probs(self, digest: str) -> Dict[str, float]:
        """Create pseudo probability distribution from digest."""

        values = [int(digest[i : i + 4], 16) for i in range(0, min(len(digest), len(self.class_names) * 4), 4)]
        total = sum(values) or 1
        probs = {label: round(val / total, 4) for label, val in zip(self.class_names, values)}
        return probs
