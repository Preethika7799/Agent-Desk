from __future__ import annotations

import os

import requests
import streamlit as st

base = os.environ.get("AGENTDESK_API_BASE", "http://localhost:8000")
st.title("Approvals")
rows = requests.get(f"{base}/api/v1/approvals", timeout=30).json()
for item in rows:
    st.write(item)
    c1, c2 = st.columns(2)
    with c1:
        if st.button(f"Approve {item['approval_id']}"):
            st.json(requests.post(f"{base}/api/v1/approvals/{item['approval_id']}", json={"decision": "approve"}, timeout=60).json())
    with c2:
        if st.button(f"Reject {item['approval_id']}"):
            st.json(requests.post(f"{base}/api/v1/approvals/{item['approval_id']}", json={"decision": "reject", "reason": "manual reject"}, timeout=60).json())
