from __future__ import annotations

import os

import requests
import streamlit as st

base = os.environ.get("AGENTDESK_API_BASE", "http://localhost:8000")
st.title("Conversation")
message = st.text_area("Message", "I need to reschedule my appointment and also pay my outstanding balance")
user_id = st.text_input("User ID", "u123")

if st.button("Run workflow"):
    r = requests.post(f"{base}/api/v1/workflow", json={"message": message, "user_id": user_id}, timeout=120)
    st.json(r.json())
