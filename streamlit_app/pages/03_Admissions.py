"""Admission flow and outcome analytics."""

import streamlit as st

from shared import load_data, page_header, sidebar_notice
from src.visualization.charts import bar, line

sidebar_notice()
page_header("Admissions", "Volume, emergency demand, length of stay, and outcomes")
data = load_data()
admissions = data["admissions"]
department = admissions.groupby("department", as_index=False).agg(
    admissions=("admission_id", "count"), average_los=("length_of_stay", "mean"),
    readmission_rate=("readmitted_30d", "mean"))
left, right = st.columns(2)
left.plotly_chart(bar(department, "department", "admissions", "Admissions by department"),
                  use_container_width=True)
right.plotly_chart(bar(department, "department", "average_los", "Average length of stay"),
                   use_container_width=True)
st.plotly_chart(line(data["daily_operations"], "admission_date", "emergency_visits",
                     "Emergency visits over time"), use_container_width=True)

