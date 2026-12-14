import os

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
HEADERS = {"x-manager-key": os.getenv("MANAGER_API_KEY", "")}

st.set_page_config(page_title="Manager approvals")
st.title("Manager approvals")
st.caption("Demo with fictional data. Every approval is recorded in the audit log.")

if "msg" in st.session_state:
    st.success(st.session_state.pop("msg"))


def load_pending():
    try:
        r = requests.get(f"{API}/pending", headers=HEADERS, timeout=30)
    except requests.RequestException:
        return None, "Could not reach the backend. Is the server running?"
    if r.status_code == 200:
        return r.json()["pending"], None
    if r.status_code == 401:
        return None, "The manager password was rejected. Check MANAGER_API_KEY in .env."
    return None, f"Unexpected error (code {r.status_code})."


pending, error = load_pending()
if error:
    st.error(error)
    st.stop()

if not pending:
    st.info("No requests are waiting for approval.")
else:
    st.write(f"{len(pending)} request(s) waiting:")
    for p in pending:
        with st.container(border=True):
            st.markdown(f"**Request {p['request_id']}: {p['product']}**")
            st.write(f"Quantity: {p['quantity']}  |  "
                     f"Estimated cost: {p['estimated_cost']} USD")
            st.write(f"Reason: {p['reason']}")
            st.caption(f"Created: {p['created_at']}")
            if st.button(f"Approve request {p['request_id']}",
                         key=f"approve_{p['request_id']}"):
                try:
                    r = requests.post(f"{API}/approve/{p['request_id']}",
                                      headers=HEADERS, timeout=30)
                except requests.RequestException:
                    st.error("Could not reach the backend.")
                    st.stop()
                if r.status_code == 200:
                    st.session_state["msg"] = (
                        f"Request {p['request_id']} approved and recorded.")
                    st.rerun()
                else:
                    st.error(f"Approval failed (code {r.status_code}).")