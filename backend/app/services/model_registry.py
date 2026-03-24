"""
Model registry responsible for orchestrating modality wrappers.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

from ..core.config import get_settings
from ..models.base import BaseModelWrapper
from ..models.brain_mri import BrainMRIModelWrapper
from ..models.ct import CTModelWrapper
from ..models.ecg import ECGModelWrapper
from ..models.xray import XRayModelWrapper
from ..utils.logging import get_logger


class ModelRegistry:
    """Singleton registry keeping track of modality wrappers."""

    _instance: Optional["ModelRegistry"] = None

    def __init__(self) -> None:
        settings = get_settings()
        self.logger = get_logger("model_registry")
        self.models: Dict[str, BaseModelWrapper] = {}
        project_root = Path(__file__).resolve().parents[3]

        brain_weights = project_root / "BrainMRI.h5"
        chest_ct_weights = project_root / "BEST_MODEL_EfficientNetB3_ChestCT.h5"
        head_ct_weights = project_root / "BEST_CustomCNN_HeadCT_Hemorrhage.h5"
        ecg_weights = project_root / "ECG PTBXL.h5"

        self._register(
            BrainMRIModelWrapper(
                weight_path=brain_weights if brain_weights.exists() else None,
                segmentation_cls_path=settings.models_dir / "brain_tumor" / "efficientnet_b3_cls.pth",
                segmentation_unet_path=settings.models_dir / "brain_tumor" / "swin_unet_best.pth",
            )
        )
        self._register(
            CTModelWrapper(
                modality="chest_ct",
                weight_path=chest_ct_weights if chest_ct_weights.exists() else None,
                labels=["normal", "infected", "opacity"],
                severity_reference=project_root / "evaluation_summaryCHESTCT.csv",
            )
        )
        self._register(
            CTModelWrapper(
                modality="head_ct",
                weight_path=head_ct_weights if head_ct_weights.exists() else None,
                labels=["no_bleed", "hemorrhage"],
                severity_reference=project_root / "headCT.csv",
            )
        )
        self._register(
            ECGModelWrapper(weight_path=ecg_weights if ecg_weights.exists() else None, labels=None)
        )
        self._register(
            XRayModelWrapper(modality="bone_xray", labels=["normal", "fracture"], weight_path=None)
        )
        self._register(
            XRayModelWrapper(modality="chest_xray", labels=["normal", "pneumonia"], weight_path=None)
        )

        self._load_all()

    # -- internal helpers -----------------------------------------------------
    def _register(self, wrapper: BaseModelWrapper) -> None:
        self.models[wrapper.modality] = wrapper

    def _load_all(self) -> None:
        for modality, wrapper in self.models.items():
            self.logger.info("Loading model", modality=modality)
            wrapper.load()

    # -- public API -----------------------------------------------------------
    @classmethod
    def get_instance(cls) -> "ModelRegistry":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def get_model(self, modality: str) -> Optional[BaseModelWrapper]:
        return self.models.get(modality)

    def serialize_status(self) -> Dict[str, Dict[str, Optional[str]]]:
        return {
            name: {
                "name": wrapper.name,
                "source_file": str(wrapper.weight_path) if wrapper.weight_path else None,
                "loaded": wrapper.loaded,
                "last_error": wrapper.last_error,
            }
            for name, wrapper in self.models.items()
        }
