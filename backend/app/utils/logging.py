"""
Centralized structlog logging helpers.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import structlog


def configure_logging(log_dir: Path, level: int = logging.INFO) -> None:
    """Configure structlog with sane defaults and file logging."""

    log_dir.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(log_dir / "radi_ai.log")
    file_handler.setLevel(level)
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")
    file_handler.setFormatter(formatter)

    logging.basicConfig(level=level, handlers=[logging.StreamHandler(), file_handler])

    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        cache_logger_on_first_use=True,
    )


def get_logger(name: Optional[str] = None) -> structlog.stdlib.BoundLogger:
    """Return a configured logger instance."""

    return structlog.get_logger(name or "radi_ai")
