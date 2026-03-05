import json
import pandas as pd
import re
from datetime import datetime
import smtplib
from email.mime.text import MIMEText

print("\n========== AI INCIDENT RESOLVER STARTED ==========\n")

# -----------------------------
# EMAIL FUNCTION
# -----------------------------
def send_email(to_email, subject, body):
    sender_email = "tastymangotree@gmail.com"      # <-- CHANGE THIS
    app_password = "yspkkuvnxnishvki"  # <-- CHANGE THIS

    msg = MIMEText(body)
    msg["From"] = sender_email
    msg["To"] = to_email
    msg["Subject"] = subject

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender_email, app_password)
            server.send_message(msg)
        print("📧 Real Email Sent Successfully!\n")
    except Exception as e:
        print("❌ Email sending failed:", e)

# -----------------------------
# STEP 1: LOAD INCIDENT
# -----------------------------
with open("incident.json", "r") as file:
    incident = json.load(file)

print("📩 Incident Received")
print("Incident ID:", incident["incident_id"])
print("Description:", incident["description"])
print()

# -----------------------------
# STEP 2: EXTRACT GRID
# -----------------------------
description = incident["description"]
grid_match = re.search(r'\b\d{9}\b', description)

if grid_match:
    grid_number = grid_match.group()
    print("🤖 AI Extracted GRID:", grid_number)
else:
    print("❌ No GRID Found in Incident.")
    exit()

print()

# -----------------------------
# STEP 3: LOAD LOGS (Simulating DB2)
# -----------------------------
logs = pd.read_csv("deletion_logs.csv")

# -----------------------------
# STEP 4: SEARCH FOR GRID
# -----------------------------
result = logs[logs["GRID"].astype(str) == grid_number]

if not result.empty:
    record = result.iloc[0]
    print("🔍 Match Found in Deletion Logs!\n")

    # -----------------------------
    # STEP 5: GENERATE EMAIL
    # -----------------------------
    email_body = f"""
Dear User,

The requested Business Partner has been located in deletion archives.

Details:
GRID: {record['GRID']}
LOCAL ID: {record['LOCAL_ID']}
RITM Number: {record['RITM_NUMBER']}
Deleted By: {record['DELETED_BY']}
Delete Date: {record['DELETE_DATE']}

Incident ID: {incident['incident_id']}

Regards,
AI Automation System
"""

    print("📧 Sending Email...\n")

    send_email(
        incident["created_by"],
        f"Incident Resolution - {incident['incident_id']}",
        email_body
    )

    # -----------------------------
    # STEP 6: CLOSE INCIDENT
    # -----------------------------
    incident["status"] = "Closed"
    incident["closed_on"] = str(datetime.now())

    with open("incident.json", "w") as file:
        json.dump(incident, file, indent=4)

    print("✅ Incident Automatically Closed.\n")

else:
    print("❌ No Deletion Record Found.")
    print("⚠ Escalation Required.")
