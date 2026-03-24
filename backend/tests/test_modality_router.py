from pathlib import Path

from app.services.modality_router import ModalityRouter


def test_router_detects_ecg(tmp_path: Path):
    file_path = tmp_path / "sample_ecg.csv"
    file_path.write_text("1,2,3")
    router = ModalityRouter()
    modality, confidence = router.detect(file_path)
    assert modality == "ecg"
    assert confidence > 0.5
