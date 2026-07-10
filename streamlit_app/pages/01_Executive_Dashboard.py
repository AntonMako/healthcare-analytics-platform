"""Executive network overview."""

import streamlit as st

from shared import load_data, page_header, sidebar_notice
from src.operations.analytics import OperationsAnalytics
from src.patients.analytics import PatientAnalytics
from src.visualization.charts import bar, line

sidebar_notice()
page_header("Executive Dashboard", "Network performance, safety, demand, and capacity")
tables = load_data()
kpis = PatientAnalytics(tables["patients"], tables["admissions"]).kpis()
cols = st.columns(5)
cols[0].metric("Unique patients", f"{kpis['patients']:,.0f}")
cols[1].metric("Admissions", f"{kpis['admissions']:,.0f}")
cols[2].metric("Readmission", f"{kpis['readmission_rate']:.1%}")
cols[3].metric("Mortality", f"{kpis['mortality_rate']:.1%}")
cols[4].metric("Average LOS", f"{kpis['average_length_of_stay']:.1f} d")
left, right = st.columns(2)
with left:
    st.plotly_chart(line(tables["daily_operations"], "admission_date", "admissions",
                         "Daily admission demand"), use_container_width=True)
with right:
    pressure = OperationsAnalytics(tables["admissions"], tables["daily_operations"]).department_pressure()
    st.plotly_chart(bar(pressure, "department", "pressure_score",
                        "Department pressure index"), use_container_width=True)
top = pressure.iloc[0]
st.info(f"Executive action: review staffing and flow in {top.department}; "
        f"its composite pressure index is {top.pressure_score:.2f}.")

