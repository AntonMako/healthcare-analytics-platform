"""Disease burden and trend analytics."""

import streamlit as st

from shared import load_data, page_header, sidebar_notice
from src.visualization.charts import bar, line

sidebar_notice()
page_header("Diseases", "Prevalence, outcomes, regional burden, and time trends")
tables = load_data()
admissions = tables["admissions"].merge(
    tables["patients"][["patient_id", "region"]], on="patient_id", how="left")
summary = admissions.groupby("diagnosis", as_index=False).agg(
    encounters=("admission_id", "count"), mortality_rate=("mortality", "mean"),
    readmission_rate=("readmitted_30d", "mean"))
left, right = st.columns(2)
left.plotly_chart(bar(summary, "diagnosis", "encounters", "Disease prevalence"),
                  use_container_width=True)
right.plotly_chart(bar(summary, "diagnosis", "readmission_rate", "Readmission by disease"),
                   use_container_width=True)
monthly = admissions.assign(month=admissions.admission_date.dt.to_period("M").dt.to_timestamp()).groupby(
    ["month", "diagnosis"], as_index=False).size().rename(columns={"size": "encounters"})
st.plotly_chart(line(monthly, "month", "encounters", "Disease trends"), use_container_width=True)
st.dataframe(admissions.groupby(["region", "diagnosis"]).size().unstack(fill_value=0),
             use_container_width=True)

