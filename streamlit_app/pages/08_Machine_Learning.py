"""Machine learning model registry and ad-hoc inference."""

import json

import streamlit as st

from shared import ROOT, page_header, sidebar_notice
from src.models.training import Predictor

sidebar_notice()
page_header("Machine Learning", "Model evaluation, registry metadata, and governed inference")
model_name = st.selectbox("Model", ["readmission", "no_show"])
metadata_path = ROOT / "models" / f"{model_name}.json"
model_path = ROOT / "models" / f"{model_name}.joblib"
if not metadata_path.exists():
    st.warning("Run `python -m src.pipelines.run_pipeline` to train models.")
    st.stop()
metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
st.json(metadata["metrics"])
if model_name == "readmission":
    record = {"age": st.slider("Age", 0, 100, 62), "gender": "Female",
              "insurance": "Public", "chronic_conditions": st.slider("Chronic conditions", 0, 10, 2),
              "department": st.selectbox("Department", ["General Medicine", "Emergency", "ICU", "Cardiology"]),
              "diagnosis": st.selectbox("Diagnosis", ["Diabetes", "Heart disease", "Hypertension", "Stroke"]),
              "emergency": int(st.checkbox("Emergency admission")), "length_of_stay": st.slider("LOS", 1, 60, 5)}
else:
    record = {"age": st.slider("Age", 0, 100, 35), "gender": "Female",
              "insurance": "Public", "chronic_conditions": st.slider("Chronic conditions", 0, 10, 1),
              "department": st.selectbox("Department", ["General Medicine", "Cardiology", "Oncology"]),
              "lead_time_days": st.slider("Lead time", 0, 180, 21), "weekday": st.slider("Weekday", 0, 6, 2)}
if st.button("Estimate risk", type="primary"):
    st.success(Predictor(model_path).predict([record])[0]["interpretation"])

