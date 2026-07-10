"""File and database data access with a synthetic bootstrap fallback."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from src.config import get_settings
from src.data.synthetic import SyntheticHealthcareGenerator
from src.data.validation import DataValidator

LOGGER = logging.getLogger(__name__)


class HealthcareDataLoader:
    """Load the canonical analytics tables, creating demo data if needed."""

    tables = ("patients", "admissions", "appointments", "daily_operations")

    def __init__(self, data_dir: Path | None = None) -> None:
        self.data_dir = data_dir or get_settings().data_dir / "processed"
        self.validator = DataValidator()

    def bootstrap(self, force: bool = False) -> dict[str, pd.DataFrame]:
        """Create synthetic data when files do not yet exist, then load it."""
        if force or any(not (self.data_dir / f"{name}.csv").exists() for name in self.tables):
            SyntheticHealthcareGenerator().write(self.data_dir)
        return self.load_all()

    def load(self, name: str) -> pd.DataFrame:
        """Load one table and parse known date fields."""
        if name not in self.tables:
            raise KeyError(f"Unknown table: {name}")
        path = self.data_dir / f"{name}.csv"
        if not path.exists():
            raise FileNotFoundError(f"Run the data pipeline first: {path}")
        frame = pd.read_csv(path)
        for column in frame.columns:
            if column.endswith("_date") or column in {"date_of_birth", "discharge_date"}:
                frame[column] = pd.to_datetime(frame[column], errors="coerce")
        if name in {"patients", "admissions", "appointments"}:
            self.validator.validate(name, frame)
        return frame

    def load_all(self) -> dict[str, pd.DataFrame]:
        """Load all canonical analytics tables."""
        return {name: self.load(name) for name in self.tables}

