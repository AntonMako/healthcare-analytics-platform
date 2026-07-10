"""Appointment access and attendance analytics."""

from __future__ import annotations

import pandas as pd


def appointment_kpis(frame: pd.DataFrame) -> dict[str, float]:
    """Return scheduling volume, no-show, cancellation, and lead-time KPIs."""
    return {
        "appointments": float(len(frame)),
        "no_show_rate": float(frame["no_show"].mean()),
        "cancellation_rate": float(frame["cancelled"].mean()),
        "average_lead_time": float(frame["lead_time_days"].mean()),
    }

