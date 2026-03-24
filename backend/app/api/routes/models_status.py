"""
Model status endpoint.
"""

from fastapi import APIRouter, Depends

from ...services.model_registry import ModelRegistry

router = APIRouter(prefix="/models", tags=["Models"])


def get_registry() -> ModelRegistry:
    """Provide ModelRegistry instance (lazy singleton)."""

    return ModelRegistry.get_instance()


@router.get("/status")
def models_status(registry: ModelRegistry = Depends(get_registry)) -> dict:
    """Return the status for all models."""

    return {"models": registry.serialize_status()}
