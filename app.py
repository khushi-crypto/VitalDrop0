from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
import pickle
import os
import urllib.parse
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

from db import init_db, DB_NAME
from email_utils import (
    send_appreciation_email,
    send_emergency_to_donor,
    send_emergency_to_camp,
    send_admin_summary
)

from dotenv import load_dotenv
load_dotenv()

ADMIN_EMAIL = "khushichaudharyofficial0@gmail.com"

app = Flask(__name__)
app.secret_key = "vitaldrop-secret"
init_db()

# ---------- Load ML model ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
model = None

if os.path.exists(MODEL_PATH):
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    print("ML model loaded")
else:
    print("model.pkl not found, using rules fallback")


# ---------- Users table (auto-create) ----------
def ensure_users_table():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'staff',
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    conn.close()


ensure_users_table()


def create_default_admin():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("SELECT id FROM users WHERE username = ?", ("admin",))
    existing = cur.fetchone()

    if not existing:
        password_hash = generate_password_hash("admin123")
        cur.execute("""
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
        """, ("admin", password_hash, "admin"))
        conn.commit()
        print("Default admin created -> username: admin | password: admin123")

    conn.close()


create_default_admin()


def get_user_by_username(username):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        SELECT id, username, password_hash, role
        FROM users
        WHERE username = ?
    """, (username,))
    row = cur.fetchone()
    conn.close()
    return row


# ---------- Camps table (auto-create, safe) ----------
def ensure_camps_table():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS camps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            camp_name TEXT NOT NULL,
            city TEXT NOT NULL,
            area TEXT,
            address TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            google_maps_link TEXT,
            active_status INTEGER DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT
        )
    """)
    conn.commit()
    conn.close()


ensure_camps_table()


# ---------- Auth helper ----------
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first to perform this action.")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


# ---------- Donors DB helpers ----------
def save_donor(data):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO donors
        (name, email, phone, blood_group, recency, frequency, monetary, time_months, prediction)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["name"], data["email"], data["phone"], data["blood_group"],
        data["recency"], data["frequency"], data["monetary"], data["time_months"],
        data["prediction"]
    ))
    conn.commit()
    conn.close()


def fetch_donors():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        SELECT
            id, name, email, phone, blood_group,
            recency, frequency,
            prediction,
            donated, donated_at,
            created_at
        FROM donors
        ORDER BY id DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_donor_by_id(donor_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM donors WHERE id = ?", (donor_id,))
    conn.commit()
    conn.close()


# ---------- Emergency Request helpers ----------
def save_emergency_request(data):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO emergency_requests
        (patient_name, blood_group, city, hospital, contact_number, urgency_note, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        data["patient_name"],
        data["blood_group"],
        data["city"],
        data["hospital"],
        data["contact_number"],
        data["urgency_note"],
        data["status"]
    ))
    conn.commit()
    conn.close()


def fetch_emergency_requests():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        SELECT
            id,
            patient_name,
            blood_group,
            city,
            hospital,
            contact_number,
            urgency_note,
            status,
            created_at
        FROM emergency_requests
        ORDER BY id DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_emergency_by_id(request_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM emergency_requests WHERE id = ?", (request_id,))
    conn.commit()
    conn.close()


def fetch_matching_donors(blood_group):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        SELECT
            id, name, email, phone, blood_group, prediction, donated, created_at
        FROM donors
        WHERE blood_group = ?
        ORDER BY
            CASE
                WHEN prediction = 'High Donation Likelihood' THEN 1
                WHEN prediction = 'Medium Donation Likelihood' THEN 2
                ELSE 3
            END,
            id DESC
    """, (blood_group,))
    rows = cur.fetchall()
    conn.close()
    return rows


def fetch_matching_camps(city):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        SELECT id, camp_name, city, area, address, phone, email, google_maps_link, active_status
        FROM camps
        WHERE lower(city) = lower(?) OR lower(area) LIKE lower(?)
        ORDER BY active_status DESC, id DESC
    """, (city, f"%{city}%"))
    rows = cur.fetchall()
    conn.close()
    return rows


# ---------- Camps helpers ----------
def fetch_camps(city="", area=""):
    city = (city or "").strip()
    area = (area or "").strip()

    if not city:
        return []

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    if area:
        cur.execute("""
            SELECT id, camp_name, city, area, address, phone, email, google_maps_link, active_status
            FROM camps
            WHERE (lower(city) = lower(?) OR lower(area) LIKE lower(?))
              AND lower(area) LIKE lower(?)
            ORDER BY active_status DESC, id DESC
        """, (city, f"%{city}%", f"%{area}%"))
    else:
        cur.execute("""
            SELECT id, camp_name, city, area, address, phone, email, google_maps_link, active_status
            FROM camps
            WHERE lower(city) = lower(?)
               OR lower(area) LIKE lower(?)
            ORDER BY active_status DESC, id DESC
        """, (city, f"%{city}%"))

    rows = cur.fetchall()
    conn.close()
    return rows


def build_map_embed(camp_name, city, area, address, google_maps_link=None):
    query_text = " ".join([camp_name or "", address or "", area or "", city or ""]).strip()
    query = urllib.parse.quote_plus(query_text) if query_text else ""
    embed_url = f"https://www.google.com/maps?q={query}&output=embed"
    return embed_url


def build_contact_links(phone, email, camp_name):
    phone_digits = "".join([ch for ch in (phone or "") if ch.isdigit()])

    whatsapp_number = phone_digits
    if len(phone_digits) == 10:
        whatsapp_number = "91" + phone_digits

    wa_msg = f"Hello, I need urgent blood support. I want to contact {camp_name}. Please guide me."
    wa_msg_enc = urllib.parse.quote(wa_msg)

    tel_link = f"tel:{phone_digits}" if phone_digits else None
    wa_link = f"https://api.whatsapp.com/send?phone={whatsapp_number}&text={wa_msg_enc}" if whatsapp_number else None

    mail_link = None
    if email and email.strip():
        subject = urllib.parse.quote("Emergency Blood Requirement - VitalDrop")
        body = urllib.parse.quote(
            f"Hello {camp_name},\n\nI need urgent blood support. Please share availability and process.\n\nThanks"
        )
        mail_link = f"mailto:{email}?subject={subject}&body={body}"

    return tel_link, wa_link, mail_link


# ---------- Routes ----------
@app.route("/")
def home():
    return render_template("home.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Please enter username and password")
            return render_template("login.html")

        user = get_user_by_username(username)

        if not user:
            flash("Invalid username or password")
            return render_template("login.html")

        user_id, db_username, password_hash, role = user

        if not check_password_hash(password_hash, password):
            flash("Invalid username or password")
            return render_template("login.html")

        session.clear()
        session["user_id"] = user_id
        session["username"] = db_username
        session["role"] = role

        flash("Login successful")
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully")
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        blood_group = request.form.get("blood_group", "").strip()

        recency = int(request.form.get("recency") or 0)
        frequency = int(request.form.get("frequency") or 0)
        monetary = int(request.form.get("monetary") or 0)
        time_months = int(request.form.get("time") or 0)

        prob_display = None

        if model:
            X_input = [[recency, frequency, monetary, time_months]]
            prob = model.predict_proba(X_input)[0][1]
            prob_display = round(prob * 100, 1)

            if prob >= 0.70:
                prediction = "High Donation Likelihood"
            elif prob >= 0.40:
                prediction = "Medium Donation Likelihood"
            else:
                prediction = "Low Donation Likelihood"
        else:
            if recency <= 3 and frequency >= 2:
                prediction = "High Donation Likelihood"
            elif recency <= 6 and frequency >= 1:
                prediction = "Medium Donation Likelihood"
            else:
                prediction = "Low Donation Likelihood"

        save_donor({
            "name": name,
            "email": email,
            "phone": phone,
            "blood_group": blood_group,
            "recency": recency,
            "frequency": frequency,
            "monetary": monetary,
            "time_months": time_months,
            "prediction": prediction
        })

        return render_template(
            "result.html",
            prediction=prediction,
            name=name,
            blood_group=blood_group,
            recency=recency,
            frequency=frequency,
            monetary=monetary,
            time=time_months,
            prob=prob_display
        )

    return render_template("register.html")


@app.route("/emergency-request", methods=["GET", "POST"])
def emergency_request():
    if request.method == "POST":
        patient_name = request.form.get("patient_name", "").strip()
        blood_group = request.form.get("blood_group", "").strip()
        city = request.form.get("city", "").strip()
        hospital = request.form.get("hospital", "").strip()
        contact_number = request.form.get("contact_number", "").strip()
        urgency_note = request.form.get("urgency_note", "").strip()

        if not patient_name or not blood_group or not city or not hospital or not contact_number:
            flash("Please fill all required fields")
            return render_template(
                "emergency_request.html",
                matches=[],
                camps=[],
                patient_name=patient_name,
                blood_group=blood_group,
                city=city,
                hospital=hospital,
                contact_number=contact_number,
                urgency_note=urgency_note
            )

        save_emergency_request({
            "patient_name": patient_name,
            "blood_group": blood_group,
            "city": city,
            "hospital": hospital,
            "contact_number": contact_number,
            "urgency_note": urgency_note,
            "status": "Pending"
        })

        donor_rows = fetch_matching_donors(blood_group)
        camp_rows = fetch_matching_camps(city)

        donor_email_count = 0
        camp_email_count = 0

        for d in donor_rows:
            donor_name = d[1]
            donor_email = d[2]

            if donor_email and donor_email.strip():
                try:
                    send_emergency_to_donor(
                        donor_email,
                        donor_name,
                        patient_name,
                        blood_group,
                        city,
                        hospital,
                        contact_number,
                        urgency_note
                    )
                    donor_email_count += 1
                except Exception as e:
                    print(f"Donor email failed for {donor_email}: {e}")

        for c in camp_rows:
            camp_name = c[1]
            camp_email = c[6]

            if camp_email and camp_email.strip():
                try:
                    send_emergency_to_camp(
                        camp_email,
                        camp_name,
                        patient_name,
                        blood_group,
                        city,
                        hospital,
                        contact_number,
                        urgency_note
                    )
                    camp_email_count += 1
                except Exception as e:
                    print(f"Camp email failed for {camp_email}: {e}")

        try:
            send_admin_summary(
                ADMIN_EMAIL,
                patient_name,
                blood_group,
                city,
                hospital,
                contact_number,
                donor_email_count,
                camp_email_count
            )
        except Exception as e:
            print(f"Admin summary email failed: {e}")

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        if donor_email_count > 0 or camp_email_count > 0:
            cur.execute("""
                UPDATE emergency_requests
                SET status = 'Notified'
                WHERE id = (SELECT MAX(id) FROM emergency_requests)
            """)
        else:
            cur.execute("""
                UPDATE emergency_requests
                SET status = 'Pending'
                WHERE id = (SELECT MAX(id) FROM emergency_requests)
            """)

        conn.commit()
        conn.close()

        flash(
            f"Emergency request submitted successfully. "
            f"Emails sent to {donor_email_count} donors and {camp_email_count} camps."
        )

        return redirect(url_for("emergency_request"))

    return render_template(
        "emergency_request.html",
        matches=[],
        camps=[],
        patient_name="",
        blood_group="",
        city="",
        hospital="",
        contact_number="",
        urgency_note=""
    )


@app.route("/dashboard")
def dashboard():
    donors = fetch_donors()
    emergency_requests = fetch_emergency_requests()
    return render_template(
        "dashboard.html",
        donors=donors,
        emergency_requests=emergency_requests,
        logged_in=("user_id" in session),
        username=session.get("username"),
        role=session.get("role")
    )


@app.route("/mark-donated/<int:donor_id>", methods=["POST"])
@login_required
def mark_donated(donor_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("SELECT name, email, donated FROM donors WHERE id = ?", (donor_id,))
    row = cur.fetchone()

    if not row:
        conn.close()
        flash("Donor not found")
        return redirect(url_for("dashboard"))

    name, email, donated = row
    donated = int(donated)

    if donated == 1:
        conn.close()
        flash("Already marked as donated")
        return redirect(url_for("dashboard"))

    cur.execute(
        "UPDATE donors SET donated = 1, donated_at = datetime('now') WHERE id = ?",
        (donor_id,)
    )
    conn.commit()
    conn.close()

    try:
        send_appreciation_email(email, name)
        flash(f"Marked donated. Email sent to {email}")
    except Exception as e:
        flash(f"Marked donated but email failed: {e}")

    return redirect(url_for("dashboard"))


@app.route("/resolve-emergency/<int:request_id>", methods=["POST"])
@login_required
def resolve_emergency(request_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("SELECT id, status FROM emergency_requests WHERE id = ?", (request_id,))
    row = cur.fetchone()

    if not row:
        conn.close()
        flash("Emergency request not found")
        return redirect(url_for("dashboard"))

    if row[1] == "Resolved":
        conn.close()
        flash("Emergency request already resolved")
        return redirect(url_for("dashboard"))

    cur.execute("""
        UPDATE emergency_requests
        SET status = 'Resolved'
        WHERE id = ?
    """, (request_id,))

    conn.commit()
    conn.close()

    flash("Emergency request marked as resolved")
    return redirect(url_for("dashboard"))


@app.route("/delete-donor/<int:donor_id>", methods=["POST"])
@login_required
def delete_donor(donor_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("SELECT id FROM donors WHERE id = ?", (donor_id,))
    row = cur.fetchone()

    if not row:
        conn.close()
        flash("Donor entry not found")
        return redirect(url_for("dashboard"))

    cur.execute("DELETE FROM donors WHERE id = ?", (donor_id,))
    conn.commit()
    conn.close()

    flash("Donor entry deleted successfully")
    return redirect(url_for("dashboard"))


@app.route("/delete-emergency/<int:request_id>", methods=["POST"])
@login_required
def delete_emergency(request_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("SELECT id FROM emergency_requests WHERE id = ?", (request_id,))
    row = cur.fetchone()

    if not row:
        conn.close()
        flash("Emergency request not found")
        return redirect(url_for("dashboard"))

    cur.execute("DELETE FROM emergency_requests WHERE id = ?", (request_id,))
    conn.commit()
    conn.close()

    flash("Emergency request deleted successfully")
    return redirect(url_for("dashboard"))


# ---------- Nearby Camps page ----------
@app.route("/nearby-camps", methods=["GET", "POST"])
def nearby_camps():
    camps = []
    city = ""
    area = ""
    selected_map_embed = None
    selected_camp_name = None

    if request.method == "POST":
        city = request.form.get("city", "").strip()
        area = request.form.get("area", "").strip()

        if not city:
            flash("Please enter City")
            return render_template("nearby_camps.html", camps=[], city=city, area=area)

        camps_raw = fetch_camps(city=city, area=area)

        for r in camps_raw:
            (cid, camp_name, c_city, c_area, address, phone, email, maps_link, active_status) = r

            map_embed = build_map_embed(
                camp_name=camp_name,
                city=c_city,
                area=c_area,
                address=address,
                google_maps_link=maps_link
            )

            tel_link, wa_link, mail_link = build_contact_links(
                phone=phone,
                email=email,
                camp_name=camp_name
            )

            camps.append({
                "id": cid,
                "camp_name": camp_name,
                "city": c_city,
                "area": c_area,
                "address": address,
                "phone": phone,
                "email": email,
                "active_status": active_status,
                "map_embed": map_embed,
                "tel_link": tel_link,
                "wa_link": wa_link,
                "mail_link": mail_link,
            })

        selected_id = request.form.get("selected_camp_id")
        if selected_id:
            for c in camps:
                if str(c["id"]) == str(selected_id):
                    selected_map_embed = c["map_embed"]
                    selected_camp_name = c["camp_name"]
                    break

        if not camps:
            flash("No camps found for this city/area")

    return render_template(
        "nearby_camps.html",
        camps=camps,
        city=city,
        area=area,
        selected_map_embed=selected_map_embed,
        selected_camp_name=selected_camp_name
    )


if __name__ == "__main__":
    app.run(debug=True)