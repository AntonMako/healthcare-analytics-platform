"""Validated API request and response contracts."""

from pydantic import BaseModel, Field


class EncounterFeatures(BaseModel):
    """Features available at or before encounter discharge."""

    age: int = Field(ge=0, le=120)
    gender: str
    insurance: str = "Public"
    chronic_conditions: int = Field(ge=0, le=20)
    department: str
    diagnosis: str
    emergency: int = Field(ge=0, le=1)
    length_of_stay: int = Field(ge=0, le=365)


class AppointmentFeatures(BaseModel):
    """Features available when an appointment is scheduled."""

    age: int = Field(ge=0, le=120)
    gender: str
    insurance: str = "Public"
    chronic_conditions: int = Field(ge=0, le=20)
    department: str
    lead_time_days: int = Field(ge=0, le=730)
    weekday: int = Field(ge=0, le=6)


class DiseaseRiskFeatures(BaseModel):
    """Generic chronic disease risk screening inputs."""

    age: int = Field(ge=0, le=120)
    bmi: float = Field(ge=10, le=80)
    systolic_bp: float = Field(ge=60, le=260)
    smoker: bool = False
    chronic_conditions: int = Field(ge=0, le=20)


class ForecastRequest(BaseModel):
    """Forecast horizon request."""

    horizon_days: int = Field(default=30, ge=1, le=365)


class RiskResponse(BaseModel):
    """Standard risk response for clinical decision support."""

    probability: float
    risk_band: str
    interpretation: str

