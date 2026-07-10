"""Reusable feature builders for supervised healthcare models."""

from __future__ import annotations

import pandas as pd


class FeatureBuilder:
    """Create leakage-safe patient and encounter model features."""

    @staticmethod
    def readmission(admissions: pd.DataFrame, patients: pd.DataFrame) -> pd.DataFrame:
        """Build the readmission modelling dataset."""
        columns = ["patient_id", "age", "gender", "insurance", "chronic_conditions"]
        merged = admissions.merge(patients[columns], on="patient_id", how="left")
        return merged[[
            "age", "gender", "insurance", "chronic_conditions", "department",
            "diagnosis", "emergency", "length_of_stay", "readmitted_30d",
        ]].dropna()

    @staticmethod
    def no_show(appointments: pd.DataFrame, patients: pd.DataFrame) -> pd.DataFrame:
        """Build the appointment attendance modelling dataset."""
        merged = appointments.merge(
            patients[["patient_id", "age", "gender", "insurance", "chronic_conditions"]],
            on="patient_id", how="left",
        )
        return merged[[
            "age", "gender", "insurance", "chronic_conditions", "department",
            "lead_time_days", "weekday", "no_show",
        ]].dropna()

