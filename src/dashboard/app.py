from __future__ import annotations

import os

import requests
import streamlit as st

st.set_page_config(page_title="AgentDesk", layout="wide")
st.title("AgentDesk")
base = os.environ.get("AGENTDESK_API_BASE", "http://localhost:8000")
st.session_state["api_base"] = base
st.write("Multi-agent business orchestration dashboard")

try:
    health = requests.get(f"{base}/health", timeout=5).json()
    st.success(f"API health: {health}")
except Exception as exc:
    st.warning(f"API not reachable: {exc}")
