"""Appointment access and attendance analytics."""

import plotly.express as px
import streamlit as st

from shared import load_data, page_header, sidebar_notice
from src.appointments.analytics import appointment_kpis

sidebar_notice()
page_header("Appointments", "Access, scheduling efficiency, cancellations, and non-attendance")
frame = load_data()["appointments"]
kpis = appointment_kpis(frame)
cols = st.columns(4)
cols[0].metric("Appointments", f"{kpis['appointments']:,.0f}")
cols[1].metric("No-show rate", f"{kpis['no_show_rate']:.1%}")
cols[2].metric("Cancellation", f"{kpis['cancellation_rate']:.1%}")
cols[3].metric("Average lead time", f"{kpis['average_lead_time']:.1f} d")
summary = frame.groupby("department", as_index=False).agg(
    appointments=("appointment_id", "count"), no_show_rate=("no_show", "mean"))
st.plotly_chart(px.scatter(summary, x="appointments", y="no_show_rate",
                           size="appointments", color="department",
                           title="Volume and non-attendance"),
                 use_container_width=True)

