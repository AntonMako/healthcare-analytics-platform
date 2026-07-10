"""Platform purpose, limitations, and governance."""

import streamlit as st

from shared import page_header, sidebar_notice

sidebar_notice()
page_header("About", "Architecture, intended use, limitations, and responsible AI")
st.markdown("""
This reference platform unifies healthcare data engineering, descriptive analytics,
forecasting, supervised machine learning, explainability, reporting, and APIs.

**Intended use:** education, portfolio demonstration, analytics prototyping, and
architecture evaluation on synthetic or appropriately governed de-identified data.

**Not intended for:** diagnosis, autonomous clinical decisions, or production care
without local validation, security review, regulatory assessment, bias analysis,
monitoring, clinical safety governance, and approval by accountable professionals.

All risk outputs include uncertainty-aware language and are designed as human-reviewed
decision support.
""")

