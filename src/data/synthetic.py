"""Deterministic synthetic healthcare network dataset generation."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class SyntheticHealthcareGenerator:
    """Generate relational patient, admission, and appointment datasets."""

    seed: int = 42
    n_patients: int = 2500
    n_admissions: int = 6000

    def generate(self) -> dict[str, pd.DataFrame]:
        """Return a coherent set of synthetic healthcare tables."""
        rng = np.random.default_rng(self.seed)
        today = pd.Timestamp.today().normalize()
        patient_ids = np.arange(1, self.n_patients + 1)
        ages = np.clip(rng.normal(51, 22, self.n_patients).astype(int), 0, 95)
        chronic = rng.poisson(np.maximum(ages - 25, 0) / 38)
        patients = pd.DataFrame({
            "patient_id": patient_ids,
            "date_of_birth": today - pd.to_timedelta(ages * 365 + rng.integers(0, 365, self.n_patients), unit="D"),
            "age": ages,
            "gender": rng.choice(["Female", "Male", "Other"], self.n_patients, p=[0.505, 0.485, 0.01]),
            "region": rng.choice(["North", "South", "East", "West", "Central"], self.n_patients),
            "insurance": rng.choice(["Public", "Private", "Self-pay"], self.n_patients, p=[0.58, 0.35, 0.07]),
            "chronic_conditions": chronic,
        })
        admission_patient = rng.choice(patient_ids, self.n_admissions)
        admission_dates = today - pd.to_timedelta(rng.integers(0, 730, self.n_admissions), unit="D")
        p_age = patients.set_index("patient_id").loc[admission_patient, "age"].to_numpy()
        p_chronic = patients.set_index("patient_id").loc[admission_patient, "chronic_conditions"].to_numpy()
        emergency = rng.binomial(1, np.clip(0.25 + p_chronic * 0.07, 0, .75))
        los = np.maximum(1, rng.gamma(2.1, 1.7, self.n_admissions) + emergency * 1.4).round().astype(int)
        risk_logit = -3.0 + p_age * .018 + p_chronic * .32 + los * .06 + emergency * .4
        readmission = rng.binomial(1, 1 / (1 + np.exp(-risk_logit)))
        mortality = rng.binomial(1, np.clip(.005 + p_age * .00035 + p_chronic * .008 + emergency * .008, 0, .2))
        departments = rng.choice(
            ["Emergency", "Cardiology", "General Medicine", "Orthopaedics",
             "Oncology", "Paediatrics", "Neurology", "ICU"],
            self.n_admissions, p=[.24, .13, .23, .10, .08, .08, .07, .07],
        )
        diagnoses = rng.choice(
            ["Hypertension", "Diabetes", "Heart disease", "Respiratory infection",
             "Cancer", "Stroke", "Injury", "Kidney disease"],
            self.n_admissions, p=[.19, .18, .13, .17, .08, .07, .12, .06],
        )
        admissions = pd.DataFrame({
            "admission_id": np.arange(1, self.n_admissions + 1),
            "patient_id": admission_patient,
            "admission_date": admission_dates,
            "discharge_date": admission_dates + pd.to_timedelta(los, unit="D"),
            "department": departments,
            "diagnosis": diagnoses,
            "emergency": emergency,
            "length_of_stay": los,
            "readmitted_30d": readmission,
            "mortality": mortality,
            "treatment_cost": np.round(los * rng.lognormal(7.0, .35, self.n_admissions), 2),
            "treatment_success": rng.binomial(1, np.clip(.93 - mortality - p_chronic * .025, .35, .98)),
        }).sort_values("admission_date").reset_index(drop=True)
        n_appointments = int(self.n_patients * 3.2)
        appointment_patient = rng.choice(patient_ids, n_appointments)
        appt_age = patients.set_index("patient_id").loc[appointment_patient, "age"].to_numpy()
        lead_time = rng.integers(1, 61, n_appointments)
        weekday = rng.integers(0, 7, n_appointments)
        no_show_probability = np.clip(.08 + lead_time * .0025 + (appt_age < 25) * .05 + (weekday >= 5) * .03, 0, .55)
        appointments = pd.DataFrame({
            "appointment_id": np.arange(1, n_appointments + 1),
            "patient_id": appointment_patient,
            "appointment_date": today - pd.to_timedelta(rng.integers(0, 365, n_appointments), unit="D"),
            "department": rng.choice(np.unique(departments), n_appointments),
            "lead_time_days": lead_time,
            "weekday": weekday,
            "no_show": rng.binomial(1, no_show_probability),
            "cancelled": rng.binomial(1, .06, n_appointments),
        })
        daily = admissions.groupby("admission_date", as_index=False).agg(
            admissions=("admission_id", "count"),
            emergency_visits=("emergency", "sum"),
            occupied_bed_days=("length_of_stay", "sum"),
        )
        daily["bed_occupancy_pct"] = np.clip(
            62 + daily["occupied_bed_days"] * .5 + rng.normal(0, 4, len(daily)), 20, 100
        ).round(2)
        LOGGER.info("Generated %d patients and %d admissions", len(patients), len(admissions))
        return {"patients": patients, "admissions": admissions,
                "appointments": appointments, "daily_operations": daily}

    def write(self, output_dir: Path) -> dict[str, Path]:
        """Generate tables and persist them as CSV files."""
        output_dir.mkdir(parents=True, exist_ok=True)
        paths: dict[str, Path] = {}
        for name, frame in self.generate().items():
            path = output_dir / f"{name}.csv"
            frame.to_csv(path, index=False)
            paths[name] = path
        return paths

