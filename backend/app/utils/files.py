"""
File helper utilities.
"""

from __future__ import annotations

import mimetypes
import shutil
from pathlib import Path
from typing import Tuple

from fastapi import UploadFile

from .identifiers import safe_join


def save_upload(upload: UploadFile, destination_root: Path, analysis_id: str) -> Path:
    """Persist an uploaded file to disk and return the saved path."""

    job_dir = safe_join(destination_root, analysis_id)
    job_dir.mkdir(parents=True, exist_ok=True)
    destination = job_dir / upload.filename

    upload.file.seek(0)
    with destination.open("wb") as destination_file:
        shutil.copyfileobj(upload.file, destination_file)
    upload.file.seek(0)

    return destination


def guess_mime(path: Path) -> Tuple[str, str]:
    """Return mimetype and extension heuristics for the given file."""

    mime, _ = mimetypes.guess_type(path)
    return mime or "application/octet-stream", path.suffix.lower()
