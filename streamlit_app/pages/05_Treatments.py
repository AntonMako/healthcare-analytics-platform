"""Treatment effectiveness and value analytics."""

import streamlit as st

from shared import load_data, page_header, sidebar_notice
from src.treatments.analytics import treatment_outcomes

sidebar_notice()
page_header("Treatments", "Outcome, resource utilisation, and cost-effectiveness")
outcomes = treatment_outcomes(load_data()["admissions"])
diagnosis = st.selectbox("Diagnosis", ["All", *sorted(outcomes.diagnosis.unique())])
view = outcomes if diagnosis == "All" else outcomes.query("diagnosis == @diagnosis")
st.dataframe(view.style.format({"success_rate": "{:.1%}", "average_cost": "${:,.0f}",
                                "average_los": "{:.1f}"}),
             use_container_width=True, hide_index=True)
st.caption("Observed associations are not causal treatment-effect estimates.")

