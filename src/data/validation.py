"""Dataset contracts and healthcare data quality reporting."""

from __future__ import annotations

import logging
from dataclasses import dataclass

import pandas as pd

LOGGER = logging.getLogger(__name__)


class DataValidationError(ValueError):
    """Raised when a dataset violates a required contract."""


@dataclass(frozen=True, slots=True)
class DataContract:
    """Required columns and unique identifier for a data table."""

    required_columns: tuple[str, ...]
    primary_key: str


CONTRACTS = {
    "patients": DataContract(("patient_id", "age", "gender", "region"), "patient_id"),
    "admissions": DataContract(
        ("admission_id", "patient_id", "admission_date", "length_of_stay",
         "readmitted_30d", "mortality"), "admission_id"
    ),
    "appointments": DataContract(
        ("appointment_id", "patient_id", "appointment_date", "no_show"), "appointment_id"
    ),
}


class DataValidator:
    """Validate table structure and profile common quality issues."""

    def validate(self, name: str, frame: pd.DataFrame) -> dict[str, object]:
        """Validate a frame and return a serializable quality report."""
        if frame.empty:
            raise DataValidationError(f"{name} is empty")
        contract = CONTRACTS.get(name)
        if contract:
            missing = sorted(set(contract.required_columns) - set(frame.columns))
            if missing:
                raise DataValidationError(f"{name} missing columns: {missing}")
            duplicate_keys = int(frame[contract.primary_key].duplicated().sum())
            if duplicate_keys:
                raise DataValidationError(
                    f"{name} has {duplicate_keys} duplicate primary keys"
                )
        report = {
            "table": name,
            "rows": len(frame),
            "columns": len(frame.columns),
            "duplicate_rows": int(frame.duplicated().sum()),
            "missing_cells": int(frame.isna().sum().sum()),
            "missing_by_column": frame.isna().sum().astype(int).to_dict(),
        }
        LOGGER.info("Validated %s: %d rows", name, len(frame))
        return report

