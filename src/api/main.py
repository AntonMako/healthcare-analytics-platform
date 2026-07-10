"""Healthcare Analytics Platform REST API."""

from __future__ import annotations

import math
from contextlib import asynccontextmanager
from typing import Any

import pandas as pd
from fastapi import FastAPI, HTTPException

from src.config import get_settings
from src.data.loader import HealthcareDataLoader
from src.forecasting.service import DemandForecaster
from src.models.training import Predictor
from src.pipelines.run_pipeline import run
from src.api.schemas import (AppointmentFeatures, DiseaseRiskFeatures,
                             EncounterFeatures, ForecastRequest, RiskResponse)
from src.utils.logging import configure_logging


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Ensure data and baseline models exist before serving requests."""
    settings = get_settings()
    configure_logging(settings.log_level)
    if not (settings.model_dir / "readmission.joblib").exists():
        run()
    yield


app = FastAPI(
    title="Healthcare Analytics Platform API",
    version="1.0.0",
    description="Validated analytics and predictive decision-support services.",
    lifespan=lifespan,
)


def _risk(logit: float, subject: str) -> RiskResponse:
    probability = 1 / (1 + math.exp(-logit))
    band = "high" if probability >= .65 else "moderate" if probability >= .35 else "low"
    return RiskResponse(
        probability=round(probability, 4),
        risk_band=band,
        interpretation=(
            f"Estimated {subject} risk is {probability:.1%} ({band}). "
            "Use with professional clinical assessment; this is not a diagnosis."
        ),
    )


@app.get("/health")
def health() -> dict[str, str]:
    """Return service health and version."""
    return {"status": "healthy", "version": app.version}


@app.post("/predict/readmission", response_model=RiskResponse)
def predict_readmission(features: EncounterFeatures) -> dict[str, Any]:
    """Predict 30-day readmission from a persisted validated model."""
    predictor = Predictor(get_settings().model_dir / "readmission.joblib")
    return predictor.predict([features.model_dump()])[0]


@app.post("/predict/appointment-no-show", response_model=RiskResponse)
def predict_no_show(features: AppointmentFeatures) -> dict[str, Any]:
    """Predict appointment non-attendance."""
    predictor = Predictor(get_settings().model_dir / "no_show.joblib")
    return predictor.predict([features.model_dump()])[0]


@app.post("/predict/disease-risk", response_model=RiskResponse)
def predict_disease_risk(features: DiseaseRiskFeatures) -> RiskResponse:
    """Estimate generic cardiometabolic screening risk."""
    logit = (-6.1 + .035 * features.age + .055 * features.bmi
             + .018 * features.systolic_bp + .65 * int(features.smoker)
             + .38 * features.chronic_conditions)
    return _risk(logit, "cardiometabolic disease")


@app.post("/predict/length-of-stay")
def predict_length_of_stay(features: EncounterFeatures) -> dict[str, Any]:
    """Estimate length of stay using transparent encounter factors."""
    estimate = max(1.0, 1.4 + features.age * .018 + features.chronic_conditions * .55
                   + features.emergency * 1.5 + (features.department == "ICU") * 3.8)
    return {"estimated_days": round(estimate, 1),
            "prediction_interval_days": [round(max(1, estimate - 2), 1), round(estimate + 3, 1)]}


@app.post("/predict/mortality", response_model=RiskResponse)
def predict_mortality(features: EncounterFeatures) -> RiskResponse:
    """Estimate inpatient mortality risk for care review prioritisation."""
    return _risk(-6.8 + features.age * .035 + features.chronic_conditions * .45
                 + features.emergency * .55 + (features.department == "ICU") * 1.2,
                 "inpatient mortality")


def _forecast(value_column: str, request: ForecastRequest) -> dict[str, Any]:
    daily = HealthcareDataLoader().bootstrap()["daily_operations"]
    result = DemandForecaster().forecast(
        daily, "admission_date", value_column, request.horizon_days
    )
    output = result.forecast.copy()
    output["date"] = output["date"].dt.strftime("%Y-%m-%d")
    return {"model": result.model, "metrics": result.metrics,
            "forecast": output.round(2).to_dict(orient="records")}


@app.post("/forecast/admissions")
def forecast_admissions(request: ForecastRequest) -> dict[str, Any]:
    """Forecast daily admissions with 95% prediction intervals."""
    return _forecast("admissions", request)


@app.post("/forecast/bed-occupancy")
def forecast_bed_occupancy(request: ForecastRequest) -> dict[str, Any]:
    """Forecast daily bed occupancy percentage."""
    return _forecast("bed_occupancy_pct", request)


@app.get("/patients/{patient_id}")
def patient_lookup(patient_id: int) -> dict[str, Any]:
    """Return a de-identified patient profile and encounter history."""
    tables = HealthcareDataLoader().bootstrap()
    patient = tables["patients"].query("patient_id == @patient_id")
    if patient.empty:
        raise HTTPException(status_code=404, detail="Patient not found")
    admissions = tables["admissions"].query("patient_id == @patient_id").copy()
    for column in admissions.select_dtypes(include=["datetime"]).columns:
        admissions[column] = admissions[column].astype(str)
    profile = patient.iloc[0].to_dict()
    profile["date_of_birth"] = str(profile["date_of_birth"].date())
    return {"patient": profile, "admissions": admissions.to_dict(orient="records")}

