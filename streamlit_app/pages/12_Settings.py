"""Runtime and governance settings."""

import streamlit as st

from shared import page_header, sidebar_notice
from src.config import get_settings

sidebar_notice()
page_header("Settings", "Runtime configuration and analytics governance")
settings = get_settings()
st.text_input("API URL", settings.api_url, disabled=True)
st.text_input("Environment", settings.app_env, disabled=True)
st.toggle("Enable database integration", settings.enable_database, disabled=True)
st.selectbox("Display timezone", ["Africa/Johannesburg", "UTC"], disabled=True)
st.subheader("Governance controls")
st.checkbox("Display synthetic-data banner", True, disabled=True)
st.checkbox("Require human review for predictions", True, disabled=True)
st.caption("Change deployment settings through environment variables; see `.env.example`.")

