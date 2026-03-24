"""
/api/analyze endpoint wiring.
"""

from fastapi import APIRouter, Depends, File, UploadFile

from ...schemas.analysis import AnalysisResponse
from ...services.analyzer import AnalyzerService

router = APIRouter(tags=["Analyze"])


def get_analyzer() -> AnalyzerService:
    return AnalyzerService()


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_file(
    file: UploadFile = File(..., description="Medical image or signal file"),
    analyzer: AnalyzerService = Depends(get_analyzer),
) -> AnalysisResponse:
    """Run unified analysis for uploaded files."""

    return await analyzer.analyze(file)
