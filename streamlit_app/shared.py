"""Shared Streamlit state, data, and presentation helpers."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.data.loader import HealthcareDataLoader  # noqa: E402


@st.cache_data(ttl=3600)
def load_data():
    """Load cached canonical data, bootstrapping demo data when needed."""
    return HealthcareDataLoader().bootstrap()


def page_header(title: str, subtitle: str) -> None:
    """Render a consistent page title and context line."""
    st.title(title)
    st.caption(subtitle)


def metric(label: str, value: float, kind: str = "number") -> None:
    """Render a formatted KPI metric."""
    formatted = f"{value:.1%}" if kind == "percent" else f"{value:,.1f}"
    st.metric(label, formatted)


def sidebar_notice() -> None:
    """Render governance notice used throughout clinical pages."""
    st.sidebar.info(
        "Demonstration platform using synthetic, de-identified data. "
        "Predictions support—not replace—professional judgement."
    )

