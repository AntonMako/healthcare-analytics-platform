"""Enterprise Streamlit entry point for the Healthcare Analytics Platform."""

from __future__ import annotations

import streamlit as st

from shared import load_data, sidebar_notice

st.set_page_config(
    page_title="Healthcare Analytics Platform",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] {background: #f7f9fc;}
    [data-testid="stSidebar"] {background: #082f49;}
    [data-testid="stSidebar"] * {color: #f8fafc;}
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e2e8f0; border-radius: 10px;
        padding: 14px; box-shadow: 0 2px 5px rgba(15, 23, 42, .04);
    }
    h1, h2, h3 {color: #0f3d56;}
</style>
""", unsafe_allow_html=True)

sidebar_notice()
tables = load_data()
st.title("🏥 Healthcare Analytics Platform")
st.caption("Network command centre · Clinical, operational, and predictive intelligence")

admissions = tables["admissions"]
patients = tables["patients"]
daily = tables["daily_operations"]
columns = st.columns(5)
columns[0].metric("Patients", f"{patients.patient_id.nunique():,}")
columns[1].metric("Admissions", f"{len(admissions):,}")
columns[2].metric("30-day readmission", f"{admissions.readmitted_30d.mean():.1%}")
columns[3].metric("Average LOS", f"{admissions.length_of_stay.mean():.1f} days")
columns[4].metric("Latest bed occupancy", f"{daily.bed_occupancy_pct.iloc[-1]:.1f}%")

st.subheader("How to use this command centre")
st.write(
    "Use the pages in the sidebar to move from executive KPIs into patient cohorts, "
    "disease burden, operational pressure, forecasts, model evaluation, explanations, "
    "database exploration, and governed report exports."
)
st.warning("Demo data are synthetic. Do not use this application for direct patient care.")

