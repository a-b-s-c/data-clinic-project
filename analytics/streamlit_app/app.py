"""Embedded analytics UI using Cube API with drill-down controls."""

import os
import requests
import streamlit as st

CUBE_API_URL = os.getenv("CUBE_API_URL", "http://localhost:4000/cubejs-api/v1/load")
CUBE_API_TOKEN = os.getenv("CUBE_API_TOKEN", "").strip()

st.set_page_config(page_title="Digital Clinic Embedded Analytics", layout="wide")
st.title("Digital Clinic Embedded Analytics")

department = st.selectbox("Department", ["cardiology", "neurology", "radiology", "oncology"])
care_cohort = st.selectbox("Care Cohort", ["cohort-a", "cohort-b", "cohort-c", "cohort-d"])

query = {
    "query": {
        "measures": ["DiagnosticAssessment.patientCount", "DiagnosticAssessment.avgScore"],
        "dimensions": ["DiagnosticAssessment.serviceId"],
        "filters": [{"member": "DiagnosticAssessment.departmentId", "operator": "equals", "values": [department]}]
    }
}

headers = {"Authorization": CUBE_API_TOKEN} if CUBE_API_TOKEN else {}

if st.button("Load KPI"):
    response = requests.post(CUBE_API_URL, json=query, headers=headers, timeout=20)
    if response.ok:
        data = response.json().get("data", [])
        st.dataframe(data)
    else:
        st.error(f"Cube API error: {response.text}")

st.subheader("Drill-down")
st.write(f"Department: {department} -> Care Cohort: {care_cohort}")
