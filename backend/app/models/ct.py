"""
CT modality wrappers (chest/head).
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
from PIL import Image

from .base import BaseModelWrapper, PredictionResult

try:  # pragma: no cover
    import tensorflow as tf
except Exception:  # pragma: no cover
    tf = None


def load_thresholds(csv_path: Path) -> Dict[str, float]:
    """Utility to parse a CSV mapping model name to severity threshold."""

    if not csv_path.exists():
        return {}
    with csv_path.open() as handle:
        reader = csv.DictReader(handle)
        mapping = {}
        for row in reader:
            model = row.get("model") or row.get("Model")
            threshold = row.get("threshold") or row.get("Accuracy") or 0.5
            mapping[str(model)] = float(threshold)
    return mapping


class CTModelWrapper(BaseModelWrapper):
    """Generic CT wrapper using local Keras weights when available."""

    def __init__(
        self,
        modality: str,
        weight_path: Optional[Path],
        labels: List[str],
        severity_reference: Optional[Path] = None,
    ) -> None:
        super().__init__(name=f"{modality}_model", modality=modality, weight_path=weight_path, class_names=labels)
        self.model = None
        self.thresholds = load_thresholds(severity_reference) if severity_reference else {}

    def _load_impl(self) -> None:
        if tf is None:
            raise ImportError("TensorFlow missing for CT models.")
        self.model = tf.keras.models.load_model(self.weight_path, compile=False)

    def _predict_impl(self, input_path: Path, **kwargs) -> PredictionResult:
        if self.model is None:
            raise RuntimeError("CT model not initialized")

        image = Image.open(input_path).convert("RGB").resize((224, 224))
        arr = np.expand_dims(np.array(image) / 255.0, axis=0)
        preds = self.model.predict(arr, verbose=0)[0]
        idx = int(np.argmax(preds))
        label = self.class_names[idx]
        confidence = float(preds[idx])
        severity = float(preds.max())
        if self.thresholds:
            severity = float(np.clip(severity + (confidence - 0.5), 0, 1))
        return PredictionResult(
            prediction=label,
            confidence=confidence,
            severity_score=severity,
            class_probabilities={label: float(val) for label, val in zip(self.class_names, preds)},
            explainability_path=None,
        )
