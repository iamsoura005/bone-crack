"""
Brain MRI model wrapper leveraging local Keras weights and optional segmentation stubs.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
from PIL import Image

from .base import BaseModelWrapper, PredictionResult
from ..utils.logging import get_logger

try:  # pragma: no cover - optional dependency
    import tensorflow as tf
except Exception:  # pragma: no cover
    tf = None


class BrainMRIModelWrapper(BaseModelWrapper):
    """Classification + segmentation wrapper referencing the HF Space behavior."""

    def __init__(
        self,
        weight_path: Optional[Path],
        segmentation_cls_path: Optional[Path] = None,
        segmentation_unet_path: Optional[Path] = None,
    ) -> None:
        super().__init__(
            name="BrainMRIClassifier",
            modality="brain_mri",
            weight_path=weight_path,
            class_names=["glioma", "meningioma", "pituitary", "no_tumor"],
        )
        self.segmentation_cls_path = segmentation_cls_path
        self.segmentation_unet_path = segmentation_unet_path
        self.model = None
        self.segmentation_available = False
        self.logger = get_logger("brain_mri.wrapper")

    def _load_impl(self) -> None:
        if tf is None:
            raise ImportError("TensorFlow is not installed.")
        self.model = tf.keras.models.load_model(self.weight_path, compile=False)
        if self.segmentation_unet_path and self.segmentation_unet_path.exists():
            self.segmentation_available = True

    def _predict_impl(self, input_path: Path, **kwargs) -> PredictionResult:
        if self.model is None:
            raise RuntimeError("Brain MRI classifier not initialized.")

        image = Image.open(input_path).convert("RGB")
        arr = np.array(image.resize((224, 224))) / 255.0
        arr = np.expand_dims(arr, axis=0)
        predictions = self.model.predict(arr, verbose=0)[0]
        prediction_idx = int(np.argmax(predictions))
        prediction_label = self.class_names[prediction_idx]
        confidence = float(predictions[prediction_idx])

        explainability_path = None
        output_dir: Optional[Path] = kwargs.get("output_dir")
        if output_dir:
            explainability_path = self._generate_segmentation_stub(image, output_dir)

        return PredictionResult(
            prediction=prediction_label,
            confidence=confidence,
            severity_score=float(predictions.max()),
            class_probabilities={label: float(pred) for label, pred in zip(self.class_names, predictions)},
            explainability_path=str(explainability_path) if explainability_path else None,
        )

    def _generate_segmentation_stub(self, image: Image.Image, output_dir: Path) -> Path:
        """
        Create a lightweight segmentation overlay by thresholding intensity.
        This mimics the HF Space overlay until real Swin-UNet weights are supplied.
        """

        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt  # type: ignore

        output_dir.mkdir(parents=True, exist_ok=True)
        grayscale = image.convert("L").resize((256, 256))
        arr = np.array(grayscale)
        mask = arr > arr.mean()
        fig, ax = plt.subplots(figsize=(4, 4))
        ax.imshow(image.resize((256, 256)))
        ax.imshow(mask, alpha=0.35, cmap="autumn")
        ax.axis("off")
        overlay_path = output_dir / "brain_mri_overlay.png"
        fig.savefig(overlay_path, bbox_inches="tight", pad_inches=0)
        plt.close(fig)
        return overlay_path
