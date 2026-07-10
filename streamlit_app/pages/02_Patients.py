"""Patient cohort analytics."""

import plotly.express as px
import streamlit as st

from shared import load_data, page_header, sidebar_notice
from src.patients.analytics import PatientAnalytics

sidebar_notice()
page_header("Patients", "Demographics, equity lenses, and explainable risk cohorts")
tables = load_data()
analytics = PatientAnalytics(tables["patients"], tables["admissions"])
cohorts = analytics.risk_cohorts()
left, middle, right = st.columns(3)
left.plotly_chart(px.histogram(cohorts, x="age", nbins=20, title="Age distribution"),
                  use_container_width=True)
middle.plotly_chart(px.pie(cohorts, names="gender", title="Gender"),
                    use_container_width=True)
right.plotly_chart(px.histogram(cohorts, x="risk_band", color="risk_band",
                                title="Risk cohorts"), use_container_width=True)
st.dataframe(cohorts.sort_values("risk_score", ascending=False).head(100),
             use_container_width=True, hide_index=True)

