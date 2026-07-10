"""Typed application configuration loaded from environment variables."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings shared by pipelines, API, and dashboards."""

    app_env: str = "development"
    log_level: str = "INFO"
    database_url: str = (
        "postgresql+psycopg://healthcare:healthcare@localhost:5432/healthcare"
    )
    data_dir: Path = Path("data")
    model_dir: Path = Path("models")
    report_dir: Path = Path("reports/generated")
    api_url: str = "http://localhost:8000"
    enable_database: bool = False

    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", protected_namespaces=("settings_",)
    )

    def ensure_directories(self) -> None:
        """Create mutable application directories when absent."""
        for path in (self.data_dir / "raw", self.data_dir / "processed",
                     self.model_dir, self.report_dir):
            path.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    """Return the cached process-level application settings."""
    settings = Settings()
    settings.ensure_directories()
    return settings
