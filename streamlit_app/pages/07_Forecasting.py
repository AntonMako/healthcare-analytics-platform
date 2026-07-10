"""Demand and capacity forecasting."""

import plotly.graph_objects as go
import streamlit as st

from shared import load_data, page_header, sidebar_notice
from src.forecasting.service import DemandForecaster

sidebar_notice()
page_header("Forecasting", "Validated demand and resource forecasts with uncertainty")
daily = load_data()["daily_operations"]
target = st.selectbox("Forecast target", ["admissions", "bed_occupancy_pct", "emergency_visits"])
horizon = st.slider("Horizon (days)", 7, 90, 30)
with st.spinner("Validating candidate models..."):
    result = DemandForecaster().forecast(daily, "admission_date", target, horizon)
cols = st.columns(4)
cols[0].metric("Selected model", result.model)
cols[1].metric("MAE", f"{result.metrics['mae']:.2f}")
cols[2].metric("RMSE", f"{result.metrics['rmse']:.2f}")
cols[3].metric("MAPE", f"{result.metrics['mape']:.1f}%")
figure = go.Figure()
figure.add_scatter(x=daily.admission_date.tail(120), y=daily[target].tail(120), name="Actual")
figure.add_scatter(x=result.forecast.date, y=result.forecast.forecast, name="Forecast")
figure.add_scatter(x=result.forecast.date, y=result.forecast.upper_95, line=dict(width=0),
                   showlegend=False)
figure.add_scatter(x=result.forecast.date, y=result.forecast.lower_95, fill="tonexty",
                   line=dict(width=0), name="95% interval")
figure.update_layout(template="plotly_white", hovermode="x unified")
st.plotly_chart(figure, use_container_width=True)

