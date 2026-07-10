"""Tests for generation, validation, and feature engineering."""

from pathlib import Path

from src.data.loader import HealthcareDataLoader
from src.data.synthetic import SyntheticHealthcareGenerator
from src.data.validation import DataValidator
from src.features.builders import FeatureBuilder


def test_synthetic_relational_integrity() -> None:
    """Every admission patient must exist in the patient table."""
    tables = SyntheticHealthcareGenerator(seed=1, n_patients=120, n_admissions=300).generate()
    assert set(tables["admissions"].patient_id) <= set(tables["patients"].patient_id)
    assert (tables["admissions"].length_of_stay >= 1).all()


def test_loader_bootstraps_and_validates(tmp_path: Path) -> None:
    """Loader should create and validate all canonical tables."""
    loader = HealthcareDataLoader(tmp_path)
    tables = loader.bootstrap()
    assert set(tables) == set(loader.tables)
    assert DataValidator().validate("patients", tables["patients"])["rows"] == 2500


def test_readmission_features_exclude_identifiers() -> None:
    """Model features must exclude direct patient identifiers."""
    tables = SyntheticHealthcareGenerator(n_patients=100, n_admissions=240).generate()
    features = FeatureBuilder.readmission(tables["admissions"], tables["patients"])
    assert "patient_id" not in features
    assert "readmitted_30d" in features

