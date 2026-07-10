"""Tests for supervised modelling and forecast services."""

from src.data.synthetic import SyntheticHealthcareGenerator
from src.features.builders import FeatureBuilder
from src.forecasting.service import DemandForecaster
from src.models.training import ClassificationTrainer


def test_classifier_trains_and_scores() -> None:
    """Model comparison should produce valid held-out metrics."""
    tables = SyntheticHealthcareGenerator(seed=4, n_patients=300, n_admissions=900).generate()
    frame = FeatureBuilder.readmission(tables["admissions"], tables["patients"])
    result = ClassificationTrainer().train(frame, "readmitted_30d")
    assert 0 <= result.metrics["roc_auc"] <= 1
    assert result.metrics["model"] in {
        "logistic_regression", "decision_tree", "random_forest", "gradient_boosting"
    }


def test_forecast_has_interval_and_horizon() -> None:
    """Forecast output should match horizon and ordered uncertainty bounds."""
    daily = SyntheticHealthcareGenerator(n_patients=300, n_admissions=1200).generate()["daily_operations"]
    result = DemandForecaster().forecast(daily, "admission_date", "admissions", 14)
    assert len(result.forecast) == 14
    assert (result.forecast.lower_95 <= result.forecast.forecast).all()
    assert (result.forecast.forecast <= result.forecast.upper_95).all()

