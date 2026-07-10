"""Treatment outcome and cost-effectiveness summaries."""

from __future__ import annotations

import pandas as pd


def treatment_outcomes(admissions: pd.DataFrame) -> pd.DataFrame:
    """Aggregate outcomes and costs by diagnosis and department."""
    return admissions.groupby(["diagnosis", "department"], as_index=False).agg(
        encounters=("admission_id", "count"),
        success_rate=("treatment_success", "mean"),
        average_cost=("treatment_cost", "mean"),
        average_los=("length_of_stay", "mean"),
    )

