import streamlit as st
import requests
import json
import pandas as pd

API_URL = "http://localhost:8000/api"

st.set_page_config(page_title="Synapse AI - Enterprise Engine", layout="wide")

st.title("🧠 Synapse AI – Autonomous Enterprise Decision Engine")
st.markdown("A multi-agent AI system that autonomously monitors enterprise data, detects inefficiencies, makes decisions, and executes corrective actions.")

# Sidebar for controls
with st.sidebar:
    st.header("Control Panel")
    api_key = st.text_input("OpenAI API Key (Required for GPT-4)", type="password")
    if st.button("Reset Database (Restore Anomalies)"):
        requests.post(f"{API_URL}/reset-db")
        st.success("Database restored to initial state with anomalies.")
    
    if st.button("Simulate Failure (Self-Healing Test)"):
        requests.post(f"{API_URL}/simulate-failure", headers={"X-API-KEY": api_key})
        st.warning("Failure simulated. Run Engine again to trigger self-healing.")

st.divider()

# Main workflow
col1, col2 = st.columns(2)

def fetch_data():
    try:
        res = requests.get(f"{API_URL}/data")
        return res.json()
    except:
        return None

raw_data = fetch_data()

with col1:
    st.subheader("📊 Live Enterprise Data (Mock)")
    if raw_data:
        st.write("### Vendors")
        st.dataframe(pd.DataFrame(raw_data['vendors'], columns=["ID", "Name", "Price", "Reliability", "Delivery Time", "Active"]))
        
        st.write("### Expenses")
        st.dataframe(pd.DataFrame(raw_data['expenses'], columns=["ID", "Month", "Category", "Amount"]))
        
        st.write("### Sales Pipeline")
        st.dataframe(pd.DataFrame(raw_data['sales'], columns=["ID", "Stage", "Expected Revenue", "Conversion Rate"]))
    else:
        st.error("Backend not reachable. Start FastAPI server.")

with col2:
    st.subheader("⚙️ Autonomous Engine Execution")
    if st.button("🚀 Run Synapse AI Engine", use_container_width=True, type="primary"):
        if not api_key:
            st.error("Please enter your OpenAI API key in the sidebar.")
        else:
            with st.spinner("AI Agents monitoring, deciding, and acting..."):
                headers = {"X-API-KEY": api_key}
                try:
                    response = requests.post(f"{API_URL}/orchestrate", headers=headers)
                    if response.status_code == 200:
                        data = response.json()
                        st.session_state['workflow_result'] = data
                        st.toast("Autonomous workflow completed!", icon="✅")
                    else:
                        st.error(f"Error: {response.text}")
                except Exception as e:
                    st.error(f"Failed to connect to backend: {e}")

# Results Dashboard
if 'workflow_result' in st.session_state:
    res = st.session_state['workflow_result']
    st.divider()
    st.header("📈 Financial Impact Dashboard")
    
    m1, m2, m3 = st.columns(3)
    m1.metric("₹ Savings (Cost Recovery)", f"₹ {res.get('financial_impact', 0):,.2f}")
    m2.metric("Expected Revenue Recovered", f"₹ {res.get('revenue_recovered', 0):,.2f}")
    m3.metric("System Efficiency", res.get("efficiency_improvement") or "Optimized")

    st.subheader("💡 Explainability Panel")
    
    t1, t2, t3 = st.tabs(["Anomalies Detected", "AI Decisions", "Audit Trail"])
    
    with t1:
        if res.get('issues_detected'):
            for idx, issue in enumerate(res['issues_detected']):
                st.info(f"**Anomaly {idx+1}: {issue.get('type')}** ({issue.get('severity')})\n\n{issue.get('description')}")
        else:
            st.write("No anomalies detected.")

    with t2:
        if res.get('decisions_made'):
            for idx, action in enumerate(res['decisions_made']):
                st.success(f"**Action Executed**: {action.get('action_type')} -> {action.get('target')}")
                st.write(f"**Reasoning (Plain English)**: {action.get('reasoning')}")
                if action.get('financial_impact'):
                    st.write(f"**Estimated Impact**: ₹{action.get('financial_impact')}")
                st.divider()

    with t3:
        if res.get('audit_trail'):
            log_df = pd.DataFrame([{ "Timestamp": l.get('timestamp'), "Step": l.get('step'), "Details": l.get('details'), "Impact": l.get('impact'), "Reason": l.get('reason') } for l in res['audit_trail']])
            st.dataframe(log_df, use_container_width=True)

