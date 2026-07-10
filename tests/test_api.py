"""FastAPI contract and inference endpoint tests."""

from pathlib import Path

from fastapi.testclient import TestClient

from src.api.main import app
from src.config import get_settings
from src.data.synthetic import SyntheticHealthcareGenerator
from src.features.builders import FeatureBuilder
from src.models.training import ClassificationTrainer


def _ensure_models() -> None:
    settings = get_settings()
    if (settings.model_dir / "readmission.joblib").exists():
        return
    tables = SyntheticHealthcareGenerator(n_patients=300, n_admissions=900).generate()
    trainer = ClassificationTrainer()
    trainer.save(trainer.train(
        FeatureBuilder.readmission(tables["admissions"], tables["patients"]),
        "readmitted_30d"), settings.model_dir / "readmission.joblib")
    trainer.save(trainer.train(
        FeatureBuilder.no_show(tables["appointments"], tables["patients"]),
        "no_show"), settings.model_dir / "no_show.joblib")


def test_health_endpoint() -> None:
    """Health endpoint should expose versioned status."""
    _ensure_models()
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_disease_risk_contract() -> None:
    """Disease risk endpoint should return bounded probability."""
    _ensure_models()
    with TestClient(app) as client:
        response = client.post("/predict/disease-risk", json={
            "age": 65, "bmi": 31, "systolic_bp": 145,
            "smoker": False, "chronic_conditions": 2,
        })
    assert response.status_code == 200
    assert 0 <= response.json()["probability"] <= 1

