"""
X-ray wrappers leveraging torchvision with fallback heuristics.
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import numpy as np
from PIL import Image

from .base import BaseModelWrapper, PredictionResult

try:  # pragma: no cover
    import torch
    from torchvision import models, transforms
except Exception:  # pragma: no cover
    torch = None
    models = None
    transforms = None


class XRayModelWrapper(BaseModelWrapper):
    """Generic ResNet-based classifier for X-ray modalities."""

    def __init__(self, modality: str, labels: List[str], weight_path: Optional[Path] = None) -> None:
        super().__init__(name=f"{modality}_xray", modality=modality, weight_path=weight_path, class_names=labels)
        self.model = None
        if transforms:
            self.preprocess = transforms.Compose(
                [
                    transforms.Resize((224, 224)),
                    transforms.ToTensor(),
                    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
                ]
            )
        else:
            self.preprocess = None

    def _load_impl(self) -> None:
        if torch is None or models is None:
            raise ImportError("PyTorch/torchvision unavailable")
        self.model = models.resnet34(weights=models.ResNet34_Weights.DEFAULT)
        self.model.fc = torch.nn.Linear(self.model.fc.in_features, len(self.class_names))
        if self.weight_path and self.weight_path.exists():
            state = torch.load(self.weight_path, map_location="cpu")
            missing, unexpected = self.model.load_state_dict(state, strict=False)
            if missing or unexpected:
                raise RuntimeError(f"Incompatible weights: missing={missing}, unexpected={unexpected}")
        self.model.eval()

    def _predict_impl(self, input_path: Path, **kwargs) -> PredictionResult:
        if torch is None or self.model is None or self.preprocess is None:
            raise RuntimeError("Torch not initialized.")

        image = Image.open(input_path).convert("RGB")
        tensor = self.preprocess(image).unsqueeze(0)
        with torch.no_grad():
            logits = self.model(tensor)
            probs = torch.softmax(logits, dim=1).squeeze().numpy()
        idx = int(np.argmax(probs))
        label = self.class_names[idx]
        confidence = float(probs[idx])
        severity = float(np.clip(confidence * 0.9, 0, 1))
        return PredictionResult(
            prediction=label,
            confidence=confidence,
            severity_score=severity,
            class_probabilities={label: float(val) for label, val in zip(self.class_names, probs)},
            explainability_path=None,
        )
