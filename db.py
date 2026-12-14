import os
import sqlite3
from datetime import date, timedelta
from werkzeug.security import check_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "hospital.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT
);
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER NOT NULL,
    gender TEXT NOT NULL,
    phone TEXT NOT NULL,
    blood_group TEXT,
    disease TEXT,
    admitted_on TEXT NOT NULL,
    address TEXT
);
CREATE TABLE IF NOT EXISTS doctors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    specialization TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    experience INTEGER,
    status TEXT NOT NULL DEFAULT 'Available'
);
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    doctor_id INTEGER NOT NULL REFERENCES doctors(id) ON DELETE CASCADE,
    date TEXT NOT NULL,
    time TEXT NOT NULL,
    reason TEXT,
    status TEXT NOT NULL DEFAULT 'Scheduled'
);
CREATE TABLE IF NOT EXISTS medical_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL REFERENCES patients(id) ON DELETE CASCADE,
    doctor_id INTEGER REFERENCES doctors(id) ON DELETE SET NULL,
    record_date TEXT NOT NULL,
    diagnosis TEXT NOT NULL,
    prescription TEXT,
    notes TEXT
);
CREATE TABLE IF NOT EXISTS pharmacy (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicine TEXT NOT NULL,
    category TEXT,
    stock INTEGER NOT NULL DEFAULT 0,
    price REAL NOT NULL DEFAULT 0,
    expiry TEXT
);
CREATE TABLE IF NOT EXISTS activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
"""


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def d(offset):
    return (date.today() + timedelta(days=offset)).isoformat()


def seed(conn):
    patients = [
        ("Rahul Sharma", 34, "Male", "9876543210", "O+", "Fever", -3, "12 MG Road, Bengaluru"),
        ("Priya Nair", 28, "Female", "9876501234", "B+", "Migraine", -10, "45 Indiranagar, Bengaluru"),
        ("Amit Verma", 52, "Male", "9845012345", "A+", "Diabetes", -22, "8 Jayanagar, Bengaluru"),
        ("Sneha Reddy", 41, "Female", "9900112233", "AB+", "Hypertension", -35, "21 Koramangala, Bengaluru"),
        ("Karthik Iyer", 19, "Male", "9811122233", "O-", "Fracture", -48, "5 Malleshwaram, Bengaluru"),
        ("Anita Desai", 63, "Female", "9822233344", "A-", "Arthritis", -60, "17 Rajajinagar, Bengaluru"),
        ("Mohammed Faiz", 37, "Male", "9833344455", "B+", "Asthma", -75, "9 Shivajinagar, Bengaluru"),
        ("Divya Menon", 25, "Female", "9844455566", "O+", "Dengue", -90, "33 HSR Layout, Bengaluru"),
        ("Suresh Kumar", 58, "Male", "9855566677", "AB-", "Heart Disease", -110, "2 Basavanagudi, Bengaluru"),
        ("Lakshmi Rao", 46, "Female", "9866677788", "A+", "Thyroid", -130, "61 Whitefield, Bengaluru"),
        ("Vikram Singh", 31, "Male", "9877788899", "B-", "Typhoid", -150, "14 BTM Layout, Bengaluru"),
        ("Pooja Patel", 22, "Female", "9888899900", "O+", "Viral Infection", -7, "27 Yelahanka, Bengaluru"),
    ]
    for p in patients:
        conn.execute(
            "INSERT INTO patients (name, age, gender, phone, blood_group, disease, admitted_on, address) VALUES (?,?,?,?,?,?,?,?)",
            p[:6] + (d(p[6]), p[7]),
        )

    doctors = [
        ("Dr. Ananya Rao", "Cardiology", "9900000001", "ananya.rao@medicare.com", 12, "Available"),
        ("Dr. Rajesh Kumar", "Neurology", "9900000002", "rajesh.kumar@medicare.com", 15, "Available"),
        ("Dr. Meera Joshi", "Pediatrics", "9900000003", "meera.joshi@medicare.com", 9, "Available"),
        ("Dr. Sanjay Gupta", "Orthopedics", "9900000004", "sanjay.gupta@medicare.com", 18, "On Leave"),
        ("Dr. Kavita Shah", "General Medicine", "9900000005", "kavita.shah@medicare.com", 7, "Available"),
        ("Dr. Arjun Menon", "Dermatology", "9900000006", "arjun.menon@medicare.com", 10, "Available"),
    ]
    conn.executemany(
        "INSERT INTO doctors (name, specialization, phone, email, experience, status) VALUES (?,?,?,?,?,?)",
        doctors,
    )

    appointments = [
        (1, 5, 0, "09:30", "Fever follow-up", "Scheduled"),
        (2, 2, 0, "10:15", "Migraine consultation", "Scheduled"),
        (3, 1, 1, "11:00", "Diabetes check-up", "Scheduled"),
        (4, 1, 1, "12:30", "Blood pressure review", "Scheduled"),
        (12, 5, 2, "10:00", "Viral infection review", "Scheduled"),
        (7, 3, 2, "15:00", "Asthma consultation", "Scheduled"),
        (9, 1, 3, "09:00", "Cardiac check-up", "Scheduled"),
        (10, 5, 4, "14:30", "Thyroid test review", "Scheduled"),
        (5, 4, -2, "11:30", "Fracture dressing", "Completed"),
        (6, 4, -4, "10:45", "Joint pain", "Completed"),
        (8, 5, -6, "16:00", "Dengue follow-up", "Completed"),
        (11, 3, -1, "13:15", "Fever check", "Cancelled"),
    ]
    for a in appointments:
        conn.execute(
            "INSERT INTO appointments (patient_id, doctor_id, date, time, reason, status) VALUES (?,?,?,?,?,?)",
            (a[0], a[1], d(a[2]), a[3], a[4], a[5]),
        )

    records = [
        (1, 5, -3, "Viral Fever", "Paracetamol 500mg twice daily", "Rest and plenty of fluids"),
        (3, 1, -22, "Type 2 Diabetes", "Metformin 500mg", "Monitor sugar levels weekly"),
        (4, 1, -35, "Hypertension", "Amlodipine 5mg", "Reduce salt intake"),
        (5, 4, -48, "Wrist Fracture", "Ibuprofen 400mg", "Cast for 4 weeks"),
        (8, 5, -90, "Dengue Fever", "Fluids and Paracetamol", "Platelet count monitored daily"),
        (9, 1, -110, "Coronary Artery Disease", "Aspirin 75mg, Atorvastatin 20mg", "Advised lifestyle changes"),
    ]
    for r in records:
        conn.execute(
            "INSERT INTO medical_records (patient_id, doctor_id, record_date, diagnosis, prescription, notes) VALUES (?,?,?,?,?,?)",
            (r[0], r[1], d(r[2]), r[3], r[4], r[5]),
        )

    medicines = [
        ("Paracetamol 500mg", "Analgesic", 480, 2.5, 420),
        ("Amoxicillin 250mg", "Antibiotic", 210, 8.0, 300),
        ("Metformin 500mg", "Antidiabetic", 350, 3.2, 500),
        ("Amlodipine 5mg", "Antihypertensive", 260, 4.1, 450),
        ("Ibuprofen 400mg", "Analgesic", 15, 3.0, 200),
        ("Cetirizine 10mg", "Antihistamine", 320, 1.8, 600),
        ("Omeprazole 20mg", "Antacid", 8, 5.5, 180),
        ("Atorvastatin 20mg", "Statin", 190, 9.0, 540),
        ("Salbutamol Inhaler", "Bronchodilator", 60, 120.0, 365),
        ("ORS Sachet", "Rehydration", 400, 12.0, 700),
    ]
    for m in medicines:
        conn.execute(
            "INSERT INTO pharmacy (medicine, category, stock, price, expiry) VALUES (?,?,?,?,?)",
            (m[0], m[1], m[2], m[3], d(m[4])),
        )

    activities = [
        ("New patient Pooja Patel registered", "-1 hours"),
        ("Appointment booked for Rahul Sharma", "-3 hours"),
        ("Medical record added for Sneha Reddy", "-5 hours"),
        ("Appointment completed for Anita Desai", "-8 hours"),
        ("Doctor Dr. Kavita Shah updated records", "-20 hours"),
        ("Pharmacy stock updated for Paracetamol", "-30 hours"),
    ]
    for text, ago in activities:
        conn.execute(
            "INSERT INTO activities (text, created_at) VALUES (?, datetime('now', 'localtime', ?))",
            (text, ago),
        )


LEGACY_ACCOUNTS = [
    ("admin", "admin123"),
    ("doctor", "doctor123"),
    ("reception", "reception123"),
]


def remove_legacy_users(conn):
    conn.execute("DELETE FROM users WHERE role NOT IN ('admin', 'doctor')")
    for username, password in LEGACY_ACCOUNTS:
        row = conn.execute("SELECT id, password_hash FROM users WHERE username = ?", (username,)).fetchone()
        if row and check_password_hash(row["password_hash"], password):
            conn.execute("DELETE FROM users WHERE id = ?", (row["id"],))


def init_db():
    conn = get_conn()
    conn.executescript(SCHEMA)
    for old in ("billing", "laboratory", "beds"):
        conn.execute("DROP TABLE IF EXISTS " + old)
    remove_legacy_users(conn)
    seeded = conn.execute("SELECT value FROM meta WHERE key = 'seeded'").fetchone()
    if not seeded:
        if conn.execute("SELECT COUNT(*) FROM patients").fetchone()[0] == 0:
            seed(conn)
        conn.execute("INSERT INTO meta (key, value) VALUES ('seeded', '1')")
    conn.commit()
    conn.close()
