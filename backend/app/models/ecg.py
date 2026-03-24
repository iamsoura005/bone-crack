"""
ECG PTB-XL wrapper for 1D CNN weights (Keras) with waveform rendering.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

import numpy as np

from .base import BaseModelWrapper, PredictionResult

try:  # pragma: no cover
    import tensorflow as tf
except Exception:  # pragma: no cover
    tf = None


class ECGModelWrapper(BaseModelWrapper):
    """ECG classifier using PTB-XL style weights or deterministic fallback."""

    def __init__(self, weight_path: Optional[Path], labels: Optional[Dict[int, str]] = None) -> None:
        super().__init__(
            name="ecg_ptbxl",
            modality="ecg",
            weight_path=weight_path,
            class_names=list(labels.values()) if labels else ["normal", "abnormal"],
        )
        self.model = None
        self.labels_mapping = labels or {0: "normal", 1: "abnormal"}

    def _load_impl(self) -> None:
        if tf is None:
            raise ImportError("TensorFlow missing for ECG model")
        self.model = tf.keras.models.load_model(self.weight_path, compile=False)

    def _predict_impl(self, input_path: Path, **kwargs) -> PredictionResult:
        signal = self._load_signal(input_path)
        arr = np.expand_dims(signal, axis=(0, 2))  # [batch, time, channels=1]
        preds = self.model.predict(arr, verbose=0)[0]
        idx = int(np.argmax(preds))
        label = self.class_names[idx]
        return PredictionResult(
            prediction=label,
            confidence=float(preds[idx]),
            severity_score=float(preds.max()),
            class_probabilities={label: float(val) for label, val in zip(self.class_names, preds)},
            explainability_path=None,
        )

    def _load_signal(self, path: Path) -> np.ndarray:
        """Load ECG samples from csv or numpy-friendly file."""

        if path.suffix.lower() == ".csv":
            data = np.loadtxt(path, delimiter=",")
        else:
            data = np.load(path)
        data = data.astype("float32")
        if data.ndim > 1:
            data = data.mean(axis=1)
        target_len = 4096
        if data.shape[0] > target_len:
            data = data[:target_len]
        elif data.shape[0] < target_len:
            pad = target_len - data.shape[0]
            data = np.pad(data, (0, pad))
        data = (data - np.mean(data)) / (np.std(data) + 1e-6)
        return data
