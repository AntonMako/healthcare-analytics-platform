"""Tests for patient, operations, and appointment business logic."""

from src.appointments.analytics import appointment_kpis
from src.data.synthetic import SyntheticHealthcareGenerator
from src.operations.analytics import OperationsAnalytics
from src.patients.analytics import PatientAnalytics
from src.treatments.analytics import treatment_outcomes


def _tables():
    return SyntheticHealthcareGenerator(seed=9, n_patients=120, n_admissions=320).generate()


def test_kpis_are_bounded() -> None:
    """Clinical rates should remain valid proportions."""
    tables = _tables()
    kpis = PatientAnalytics(tables["patients"], tables["admissions"]).kpis()
    assert 0 <= kpis["readmission_rate"] <= 1
    assert 0 <= kpis["mortality_rate"] <= 1
    assert 0 <= appointment_kpis(tables["appointments"])["no_show_rate"] <= 1


def test_department_pressure_is_normalized() -> None:
    """Composite operational pressure must fit the documented scale."""
    tables = _tables()
    result = OperationsAnalytics(tables["admissions"], tables["daily_operations"]).department_pressure()
    assert result.pressure_score.between(0, 1).all()
    assert result.pressure_score.is_monotonic_decreasing


def test_treatment_outcomes_have_valid_success_rate() -> None:
    """Aggregated treatment success must be a valid proportion."""
    result = treatment_outcomes(_tables()["admissions"])
    assert result.success_rate.between(0, 1).all()

