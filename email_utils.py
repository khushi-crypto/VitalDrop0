import os
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()


def _send_email(receiver_email: str, subject: str, body: str) -> None:
    sender_email = os.getenv("VB_SENDER_EMAIL")
    sender_password = os.getenv("VB_APP_PASSWORD")

    if not sender_email or not sender_password:
        raise RuntimeError("Email credentials missing in .env file")

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = receiver_email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, receiver_email, msg.as_string())


# ---------- Appreciation Email ----------
def send_appreciation_email(receiver_email: str, donor_name: str) -> None:

    subject = "Thank You from VitalDrop"

    body = f"""
Hello {donor_name},

Thank you for donating blood.

Your contribution can save lives and help patients in urgent need.

We truly appreciate your support.

Regards
VitalDrop Team
"""

    _send_email(receiver_email, subject, body)


# ---------- Emergency Email to Donor ----------
def send_emergency_to_donor(
    receiver_email,
    donor_name,
    patient_name,
    blood_group,
    city,
    hospital,
    contact_number,
    urgency_note
):

    subject = "URGENT Blood Required - VitalDrop"

    body = f"""
Hello {donor_name},

An urgent blood request has been submitted.

Patient Name: {patient_name}
Blood Group Needed: {blood_group}
City: {city}
Hospital: {hospital}
Contact Number: {contact_number}

Urgency Note:
{urgency_note}

If you are available to donate, please contact immediately.

Thank you
VitalDrop Team
"""

    _send_email(receiver_email, subject, body)


# ---------- Emergency Email to Camp ----------
def send_emergency_to_camp(
    receiver_email,
    camp_name,
    patient_name,
    blood_group,
    city,
    hospital,
    contact_number,
    urgency_note
):

    subject = "Emergency Blood Request - VitalDrop"

    body = f"""
Hello {camp_name},

A new emergency blood request has been submitted.

Patient Name: {patient_name}
Blood Group Needed: {blood_group}
City: {city}
Hospital: {hospital}
Contact Number: {contact_number}

Urgency Note:
{urgency_note}

Please check availability and assist if possible.

Regards
VitalDrop Team
"""

    _send_email(receiver_email, subject, body)


# ---------- Admin Summary Email ----------
def send_admin_summary(
    admin_email,
    patient_name,
    blood_group,
    city,
    hospital,
    contact_number,
    donor_count,
    camp_count
):

    subject = "Emergency Alert Summary - VitalDrop"

    body = f"""
Emergency Request Submitted

Patient Name: {patient_name}
Blood Group: {blood_group}
City: {city}
Hospital: {hospital}
Contact: {contact_number}

Matching Donors Notified: {donor_count}
Matching Camps Notified: {camp_count}

VitalDrop System Alert
"""

    _send_email(admin_email, subject, body)