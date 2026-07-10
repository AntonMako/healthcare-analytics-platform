"""Automated report generation and download."""

import streamlit as st

from shared import ROOT, load_data, page_header, sidebar_notice
from src.reports.generator import ReportGenerator

sidebar_notice()
page_header("Reports", "Reproducible executive PDF, Excel, and CSV packs")
if st.button("Generate executive report pack", type="primary"):
    paths = ReportGenerator(ROOT / "reports" / "generated").executive(load_data())
    st.session_state["reports"] = {name: str(path) for name, path in paths.items()}
for name, raw_path in st.session_state.get("reports", {}).items():
    path = ROOT / raw_path if not raw_path.startswith(str(ROOT)) else __import__("pathlib").Path(raw_path)
    st.download_button(f"Download {name.upper()}", path.read_bytes(),
                       file_name=path.name, mime="application/octet-stream")

