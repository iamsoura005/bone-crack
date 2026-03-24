"""
Lightweight explainability helpers producing pseudo Grad-CAM overlays.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance


def generate_overlay(image_path: Path, output_dir: Path, alpha: float = 0.35) -> Path:
    """Generate a pseudo heatmap overlay to mimic Grad-CAM behavior."""

    output_dir.mkdir(parents=True, exist_ok=True)
    image = Image.open(image_path).convert("RGB").resize((256, 256))
    grayscale = image.convert("L")
    arr = np.array(grayscale, dtype="float32")
    arr = (arr - arr.min()) / (arr.max() - arr.min() + 1e-6)
    heatmap = Image.fromarray(np.uint8(arr * 255)).convert("RGB")
    heatmap = ImageEnhance.Color(heatmap).enhance(2.5)
    blended = Image.blend(image, heatmap, alpha=alpha)
    output_path = output_dir / "explainability_overlay.png"
    blended.save(output_path)
    return output_path
