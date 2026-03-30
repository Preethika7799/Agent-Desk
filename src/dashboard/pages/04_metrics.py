from __future__ import annotations

import os

import pandas as pd
import requests
import streamlit as st

base = os.environ.get("AGENTDESK_API_BASE", "http://localhost:8000")
st.title("Metrics")
rows = requests.get(f"{base}/api/v1/history", timeout=30).json()
if rows:
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True)
else:
    st.info("No workflows yet")
