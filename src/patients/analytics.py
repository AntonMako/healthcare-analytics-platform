"""Patient cohort metrics and risk stratification."""

from __future__ import annotations

import pandas as pd


class PatientAnalytics:
    """Compute patient and encounter KPIs used across interfaces."""

    def __init__(self, patients: pd.DataFrame, admissions: pd.DataFrame) -> None:
        self.patients = patients
        self.admissions = admissions

    def kpis(self) -> dict[str, float]:
        """Return core hospital patient KPIs."""
        return {
            "patients": float(self.patients["patient_id"].nunique()),
            "admissions": float(len(self.admissions)),
            "readmission_rate": float(self.admissions["readmitted_30d"].mean()),
            "mortality_rate": float(self.admissions["mortality"].mean()),
            "average_length_of_stay": float(self.admissions["length_of_stay"].mean()),
        }

    def risk_cohorts(self) -> pd.DataFrame:
        """Assign explainable low, medium, and high patient risk cohorts."""
        frame = self.patients.copy()
        frame["risk_score"] = (
            frame["age"].clip(0, 90) / 90 * .35
            + frame["chronic_conditions"].clip(0, 5) / 5 * .65
        ).clip(0, 1)
        frame["risk_band"] = pd.cut(
            frame["risk_score"], [-.01, .33, .66, 1],
            labels=["Low", "Medium", "High"],
        )
        return frame

