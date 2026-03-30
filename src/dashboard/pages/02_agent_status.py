from __future__ import annotations

import os

import requests
import streamlit as st

base = os.environ.get("AGENTDESK_API_BASE", "http://localhost:8000")
st.title("Agent Status")
workflow_id = st.text_input("Workflow ID")
if workflow_id:
    r = requests.get(f"{base}/api/v1/workflow/{workflow_id}", timeout=30)
    st.json(r.json())
