"""
File modality auto-detection heuristics.
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

from PIL import Image

from ..utils.logging import get_logger


class ModalityRouter:
    """Simple heuristic-based modality router."""

    def __init__(self) -> None:
        self.logger = get_logger("modality_router")

    def detect(self, path: Path) -> Tuple[str, float]:
        """Return (modality, confidence score between 0-1)."""

        suffix = path.suffix.lower()
        name = path.name.lower()

        if suffix in {".csv", ".npy"} or "ecg" in name:
            return "ecg", 0.9
        if suffix in {".dcm", ".dicom"} or "ct" in name:
            if "head" in name:
                return "head_ct", 0.85
            return "chest_ct", 0.75
        if "mri" in name or "brain" in name:
            return "brain_mri", 0.8
        if "bone" in name:
            return "bone_xray", 0.7
        if "xray" in name or suffix in {".png", ".jpg", ".jpeg"}:
            try:
                with Image.open(path) as img:
                    width, height = img.size
                    ratio = width / height
                    if ratio < 0.8 or ratio > 1.2:
                        return "chest_xray", 0.6
            except Exception:
                pass
            return "bone_xray", 0.55
        return "brain_mri", 0.4
