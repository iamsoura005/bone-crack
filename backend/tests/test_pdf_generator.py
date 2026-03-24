from app.services.pdf_generator import PDFGenerator


def test_pdf_generation(tmp_path, monkeypatch):
    generator = PDFGenerator()
    monkeypatch.setattr(generator.settings, "reports_dir", tmp_path)
    path = generator.build_report("abc123", {"Prediction": "normal"}, None)
    assert path.exists()
