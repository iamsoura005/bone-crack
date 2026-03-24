"""
Helper utilities for identifiers and filenames.
"""

from __future__ import annotations

import uuid
from pathlib import Path


def new_analysis_id() -> str:
    """Return a short unique identifier for an analysis job."""

    return uuid.uuid4().hex


def safe_join(base: Path, *parts: str) -> Path:
    """Join paths within a base directory ensuring no path traversal."""

    resolved = base.joinpath(*parts).resolve()
    if not str(resolved).startswith(str(base.resolve())):
        raise ValueError("Unsafe path traversal attempt detected.")
    return resolved
