"""Governed database and local table explorer."""

import streamlit as st

from shared import load_data, page_header, sidebar_notice

sidebar_notice()
page_header("Database Explorer", "Read-only exploration of canonical analytics tables")
tables = load_data()
name = st.selectbox("Table", list(tables))
frame = tables[name]
st.caption(f"{len(frame):,} rows · {len(frame.columns)} columns")
st.dataframe(frame.head(500), use_container_width=True, hide_index=True)
st.download_button("Download filtered CSV", frame.to_csv(index=False),
                   file_name=f"{name}.csv", mime="text/csv")

