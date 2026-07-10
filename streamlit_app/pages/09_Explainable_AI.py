"""Explainable AI model transparency."""

import joblib
import pandas as pd
import streamlit as st

from shared import ROOT, load_data, page_header, sidebar_notice
from src.features.builders import FeatureBuilder
from src.models.explainability import shap_importance

sidebar_notice()
page_header("Explainable AI", "Global drivers and clinician-friendly interpretation")
path = ROOT / "models" / "readmission.joblib"
if not path.exists():
    st.warning("Train models with `python -m src.pipelines.run_pipeline` first.")
    st.stop()
tables = load_data()
frame = FeatureBuilder.readmission(tables["admissions"], tables["patients"]).sample(300, random_state=42)
x_data = frame.drop(columns="readmitted_30d")
with st.spinner("Calculating SHAP values..."):
    importance, _ = shap_importance(joblib.load(path), x_data)
st.bar_chart(importance.head(20).set_index("feature")["mean_absolute_shap"])
st.dataframe(importance, use_container_width=True, hide_index=True)
st.info("Mean absolute SHAP magnitude shows which transformed inputs most affect predictions overall. "
        "It does not prove causation or recommend an intervention.")
