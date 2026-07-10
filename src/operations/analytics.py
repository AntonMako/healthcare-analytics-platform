"""Hospital capacity and operational bottleneck analytics."""

from __future__ import annotations

import pandas as pd


class OperationsAnalytics:
    """Compute operational KPIs and department pressure indicators."""

    def __init__(self, admissions: pd.DataFrame, daily: pd.DataFrame) -> None:
        self.admissions = admissions
        self.daily = daily

    def department_pressure(self) -> pd.DataFrame:
        """Aggregate volume, LOS, emergencies, and a normalized pressure score."""
        result = self.admissions.groupby("department", as_index=False).agg(
            admissions=("admission_id", "count"),
            average_los=("length_of_stay", "mean"),
            emergencies=("emergency", "sum"),
            mortality_rate=("mortality", "mean"),
        )
        for column in ("admissions", "average_los", "emergencies"):
            maximum = max(float(result[column].max()), 1.0)
            result[f"{column}_index"] = result[column] / maximum
        result["pressure_score"] = (
            result["admissions_index"] * .45
            + result["average_los_index"] * .30
            + result["emergencies_index"] * .25
        ).round(3)
        return result.sort_values("pressure_score", ascending=False)

