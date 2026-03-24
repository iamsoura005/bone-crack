"""
Application configuration module using Pydantic settings.
"""

from functools import lru_cache
from pathlib import Path
from typing import List, Optional

from pydantic import BaseSettings, Field, validator


class Settings(BaseSettings):
    """Centralized application settings."""

    app_name: str = Field(default="RadiAI Backend")
    app_env: str = Field(default="development")
    api_prefix: str = Field(default="/api")
    api_port: int = Field(default=8000)
    frontend_origin: str = Field(default="http://localhost:5173")
    storage_root: Path = Field(default=Path("backend") / "storage")
    uploads_dir: Path = Field(default_factory=lambda: Path("backend") / "storage" / "uploads")
    reports_dir: Path = Field(default_factory=lambda: Path("backend") / "storage" / "reports")
    history_path: Path = Field(default_factory=lambda: Path("backend") / "storage" / "history" / "history.json")
    logs_dir: Path = Field(default_factory=lambda: Path("backend") / "storage" / "logs")
    models_dir: Path = Field(default=Path("models"))
    artifacts_dir: Path = Field(default=Path("artifacts"))
    mongo_uri: Optional[str] = None
    max_upload_megabytes: int = Field(default=50)
    allowed_extensions: List[str] = Field(
        default_factory=lambda: [".png", ".jpg", ".jpeg", ".tif", ".tiff", ".dicom", ".dcm", ".csv", ".npy", ".wav"]
    )
    pdf_signature_path: Optional[Path] = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        env_prefix = "RADIAI_"

    @validator("storage_root", "uploads_dir", "reports_dir", "history_path", "logs_dir", "models_dir", "artifacts_dir")
    def _resolve_path(cls, value: Path) -> Path:  # noqa: D401
        """Ensure all configured paths are absolute."""
        return value if value.is_absolute() else Path.cwd() / value


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""

    settings = Settings()
    settings.storage_root.mkdir(parents=True, exist_ok=True)
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    settings.history_path.parent.mkdir(parents=True, exist_ok=True)
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    return settings
