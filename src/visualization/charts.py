"""Consistent enterprise Plotly chart factory."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
from plotly.graph_objects import Figure


COLORS = ["#0B7285", "#1971C2", "#2F9E44", "#F08C00", "#C92A2A", "#7048E8"]


def line(frame: pd.DataFrame, x: str, y: str, title: str) -> Figure:
    """Create a consistently styled time-series chart."""
    figure = px.line(frame, x=x, y=y, title=title, color_discrete_sequence=COLORS)
    figure.update_layout(template="plotly_white", hovermode="x unified",
                         legend_title_text="", margin=dict(l=20, r=20, t=55, b=20))
    return figure


def bar(frame: pd.DataFrame, x: str, y: str, title: str,
        color: str | None = None) -> Figure:
    """Create a consistently styled categorical chart."""
    figure = px.bar(frame, x=x, y=y, color=color, title=title,
                    color_discrete_sequence=COLORS)
    figure.update_layout(template="plotly_white", legend_title_text="",
                         margin=dict(l=20, r=20, t=55, b=20))
    return figure

