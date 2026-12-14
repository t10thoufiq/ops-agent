import os

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000") + "/investigate"
API_KEY = os.getenv("APP_API_KEY", "")

st.set_page_config(page_title="Ops Agent")
st.title("Business Operations Agent")
st.caption("Demo with fictional data. Drafts need human review before sending.")

complaint = st.text_area(
    "Customer complaint", height=120,
    placeholder="e.g. My laptop order 1042 hasn't arrived. What is going on?")

if st.button("Investigate"):
    if len(complaint.strip()) < 5:
        st.warning("Please type at least 5 characters.")
    else:
        with st.spinner("Investigating..."):
            try:
                r = requests.post(API_URL, headers={"x-api-key": API_KEY},
                                  json={"text": complaint}, timeout=120)
            except requests.RequestException:
                st.error("Could not reach the backend. Is the server running?")
                st.stop()
        if r.status_code == 200:
            data = r.json()
            st.success("Root cause: " + data["root_cause"])
            st.markdown(data["answer"])
        elif r.status_code == 401:
            st.error("The app password was rejected. Check APP_API_KEY in .env.")
        elif r.status_code == 503:
            st.error("The agent is busy. Wait a minute and try again.")
        else:
            st.error(f"Unexpected error (code {r.status_code}).")