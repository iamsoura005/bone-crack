"""
History endpoints.
"""

from fastapi import APIRouter

from ...services.history_service import HistoryService

router = APIRouter(prefix="/history", tags=["History"])
history_service = HistoryService()


@router.get("")
def list_history(limit: int = 25) -> dict:
    """Return stored analyses."""

    entries = history_service.list_entries(limit=limit)
    return {"items": [entry.dict() for entry in entries]}
