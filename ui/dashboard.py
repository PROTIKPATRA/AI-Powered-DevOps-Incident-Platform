import streamlit as st
import json

st.set_page_config(page_title="DevOps AI Copilot", layout="wide")
st.title("🚨 DevOps AI Incident Dashboard")
st.markdown("Automated Root Cause Analysis powered by LangGraph & Kubernetes.")

try:
    with open("/shared/incident_history.json", "r") as f:
        lines = f.readlines()
        if not lines:
            st.info("No incidents recorded yet.")
        for line in reversed(lines):
            data = json.loads(line)
            with st.expander(f"🔥 Incident Alert - {data['timestamp']}", expanded=True):
                col1, col2 = st.columns([1, 2])
                with col1:
                    st.markdown("### Alert Payload")
                    st.json(data['alert'])
                with col2:
                    st.markdown("### AI Root Cause Analysis")
                    st.success(data['analysis'])
except FileNotFoundError:
    st.info("Waiting for the first incident. Fire a webhook to see the AI in action!")
