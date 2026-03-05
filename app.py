import streamlit as st
import pandas as pd
import json
import re
from datetime import datetime
import smtplib
from email.mime.text import MIMEText

st.set_page_config(page_title="AI Incident Resolver", layout="wide")

st.title("AI Incident Resolution System")
st.markdown("Automated Business Partner Deletion Investigation")
st.divider()

# -----------------------------
# SESSION STATE
# -----------------------------
if "incident_data" not in st.session_state:
    st.session_state.incident_data = None

if "email_body" not in st.session_state:
    st.session_state.email_body = None

if "resolved" not in st.session_state:
    st.session_state.resolved = False

# -----------------------------
# EMAIL FUNCTION
# -----------------------------
def send_email(to_email, subject, body, sender_email, app_password):
    try:
        msg = MIMEText(body)
        msg["From"] = sender_email
        msg["To"] = to_email
        msg["Subject"] = subject

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender_email, app_password)
            server.send_message(msg)

        return True, "Email Sent Successfully!"
    except Exception as e:
        return False, str(e)

# -----------------------------
# SIDEBAR EMAIL CONFIG
# -----------------------------
st.sidebar.header("Email Configuration")
sender_email = st.sidebar.text_input("Sender Gmail")
app_password = st.sidebar.text_input("Gmail App Password", type="password")

st.divider()

# -----------------------------
# FILE UPLOAD
# -----------------------------
col1, col2 = st.columns(2)

with col1:
    incident_file = st.file_uploader(" Upload Incident JSON", type=["json"])

with col2:
    log_file = st.file_uploader("Upload Deletion Logs CSV", type=["csv"])

st.divider()

if incident_file and log_file:

    if st.session_state.incident_data is None:
        st.session_state.incident_data = json.load(incident_file)

    logs = pd.read_csv(log_file)

    st.subheader("Incident Details")
    st.json(st.session_state.incident_data)

    # -----------------------------
    # RESOLVE INCIDENT
    # -----------------------------
    if st.button("Resolve Incident"):

        description = st.session_state.incident_data.get("description", "")
        grid_match = re.search(r'\b\d{9}\b', description)

        if not grid_match:
            st.error("No valid GRID found.")
            st.stop()

        grid_number = grid_match.group()
        st.success(f"Extracted GRID: {grid_number}")

        result = logs[logs["GRID"].astype(str) == grid_number]

        if result.empty:
            st.error("No matching deletion record found.")
            st.stop()

        record = result.iloc[0]

        email_body = f"""
Dear User,

The requested Business Partner has been located in deletion archives.

Details:
GRID: {record['GRID']}
LOCAL ID: {record['LOCAL_ID']}
RITM Number: {record['RITM_NUMBER']}
Deleted By: {record['DELETED_BY']}
Delete Date: {record['DELETE_DATE']}

Incident ID: {st.session_state.incident_data['incident_id']}

Regards,
AI Automation System
"""

        st.session_state.email_body = email_body
        st.session_state.resolved = True

    # -----------------------------
    # AFTER RESOLUTION
    # -----------------------------
    if st.session_state.resolved:

        st.subheader("Auto-Generated Email")
        st.code(st.session_state.email_body)

        if st.button("Send Email"):

            if not sender_email or not app_password:
                st.error("Enter sender email and app password.")
            else:
                success, message = send_email(
                    st.session_state.incident_data["created_by"],
                    f"Incident Resolution - {st.session_state.incident_data['incident_id']}",
                    st.session_state.email_body,
                    sender_email,
                    app_password
                )

                if success:
                    st.success("Email Sent Successfully!")

                    # ONLY CHANGE STATUS
                    st.session_state.incident_data["status"] = "Closed"
                    st.session_state.incident_data["closed_on"] = str(datetime.now())

                    st.success("Incident Status Updated to Closed")

                    st.subheader("Updated Incident")
                    st.json(st.session_state.incident_data)

                    # DOWNLOAD UPDATED FILE
                    updated_json = json.dumps(st.session_state.incident_data, indent=4)

                    st.download_button(
                        label="Download Updated Incident JSON",
                        data=updated_json,
                        file_name="incident_updated.json",
                        mime="application/json"
                    )

                else:
                    st.error(f"Email Failed: {message}")