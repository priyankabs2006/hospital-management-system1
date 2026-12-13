BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

NAV_ORDER = [
    "patients",
    "doctors",
    "appointments",
    "medical_records",
    "pharmacy",
    "billing",
    "laboratory",
    "beds",
]

REPORT_ROLES = ("admin", "doctor")

MODULES = {
    "patients": {
        "title": "Patients",
        "singular": "Patient",
        "icon": "🧑",
        "table": "patients",
        "order": "t.id DESC",
        "access": {"admin": "rw", "doctor": "rw", "receptionist": "rw"},
        "list": ["id", "name", "age", "gender", "phone", "blood_group", "disease", "admitted_on"],
        "fields": [
            {"name": "name", "label": "Full Name", "type": "text", "required": True},
            {"name": "age", "label": "Age", "type": "number", "required": True, "min": 0, "max": 120},
            {"name": "gender", "label": "Gender", "type": "select", "options": ["Male", "Female", "Other"], "required": True},
            {"name": "phone", "label": "Phone", "type": "text", "required": True},
            {"name": "blood_group", "label": "Blood Group", "type": "select", "options": BLOOD_GROUPS},
            {"name": "disease", "label": "Disease / Condition", "type": "text"},
            {"name": "admitted_on", "label": "Registered On", "type": "date", "required": True, "default": "today"},
            {"name": "address", "label": "Address", "type": "textarea"},
        ],
    },
    "doctors": {
        "title": "Doctors",
        "singular": "Doctor",
        "icon": "🩺",
        "table": "doctors",
        "order": "t.id DESC",
        "access": {"admin": "rw", "doctor": "r", "receptionist": "r"},
        "list": ["id", "name", "specialization", "phone", "email", "experience", "status"],
        "fields": [
            {"name": "name", "label": "Doctor Name", "type": "text", "required": True},
            {"name": "specialization", "label": "Specialization", "type": "select", "required": True,
             "options": ["Cardiology", "Neurology", "Pediatrics", "Orthopedics", "General Medicine", "Dermatology", "Gynecology", "ENT", "Radiology"]},
            {"name": "phone", "label": "Phone", "type": "text"},
            {"name": "email", "label": "Email", "type": "text"},
            {"name": "experience", "label": "Experience (years)", "type": "number", "min": 0, "max": 60},
            {"name": "status", "label": "Status", "type": "select", "options": ["Available", "On Leave"], "required": True},
        ],
    },
    "appointments": {
        "title": "Appointments",
        "singular": "Appointment",
        "icon": "📅",
        "table": "appointments",
        "order": "t.date DESC, t.time DESC",
        "access": {"admin": "rw", "doctor": "rw", "receptionist": "rw"},
        "list": ["id", "patient_id", "doctor_id", "date", "time", "reason", "status"],
        "fields": [
            {"name": "patient_id", "label": "Patient", "type": "fk", "ref": "patients", "ref_label": "name", "required": True},
            {"name": "doctor_id", "label": "Doctor", "type": "fk", "ref": "doctors", "ref_label": "name", "required": True},
            {"name": "date", "label": "Date", "type": "date", "required": True, "default": "today"},
            {"name": "time", "label": "Time", "type": "time", "required": True},
            {"name": "reason", "label": "Reason", "type": "text"},
            {"name": "status", "label": "Status", "type": "select", "options": ["Scheduled", "Completed", "Cancelled"], "required": True},
        ],
    },
    "medical_records": {
        "title": "Medical Records",
        "singular": "Medical Record",
        "icon": "📋",
        "table": "medical_records",
        "order": "t.record_date DESC, t.id DESC",
        "access": {"admin": "rw", "doctor": "rw"},
        "list": ["id", "patient_id", "doctor_id", "record_date", "diagnosis", "prescription"],
        "fields": [
            {"name": "patient_id", "label": "Patient", "type": "fk", "ref": "patients", "ref_label": "name", "required": True},
            {"name": "doctor_id", "label": "Doctor", "type": "fk", "ref": "doctors", "ref_label": "name"},
            {"name": "record_date", "label": "Date", "type": "date", "required": True, "default": "today"},
            {"name": "diagnosis", "label": "Diagnosis", "type": "text", "required": True},
            {"name": "prescription", "label": "Prescription", "type": "textarea"},
            {"name": "notes", "label": "Notes", "type": "textarea"},
        ],
    },
    "pharmacy": {
        "title": "Pharmacy",
        "singular": "Medicine",
        "icon": "💊",
        "table": "pharmacy",
        "order": "t.medicine ASC",
        "access": {"admin": "rw", "doctor": "r"},
        "list": ["id", "medicine", "category", "stock", "price", "expiry"],
        "fields": [
            {"name": "medicine", "label": "Medicine Name", "type": "text", "required": True},
            {"name": "category", "label": "Category", "type": "text"},
            {"name": "stock", "label": "Stock (units)", "type": "number", "required": True, "min": 0},
            {"name": "price", "label": "Price per unit", "type": "number", "step": "0.01", "money": True, "required": True, "min": 0},
            {"name": "expiry", "label": "Expiry Date", "type": "date"},
        ],
    },
    "billing": {
        "title": "Billing",
        "singular": "Bill",
        "icon": "💳",
        "table": "billing",
        "order": "t.bill_date DESC, t.id DESC",
        "access": {"admin": "rw", "receptionist": "rw"},
        "list": ["id", "patient_id", "description", "amount", "bill_date", "status"],
        "fields": [
            {"name": "patient_id", "label": "Patient", "type": "fk", "ref": "patients", "ref_label": "name", "required": True},
            {"name": "description", "label": "Description", "type": "text", "required": True},
            {"name": "amount", "label": "Amount", "type": "number", "step": "0.01", "money": True, "required": True, "min": 0},
            {"name": "bill_date", "label": "Bill Date", "type": "date", "required": True, "default": "today"},
            {"name": "status", "label": "Status", "type": "select", "options": ["Pending", "Paid"], "required": True},
        ],
    },
    "laboratory": {
        "title": "Laboratory",
        "singular": "Lab Test",
        "icon": "🧪",
        "table": "laboratory",
        "order": "t.test_date DESC, t.id DESC",
        "access": {"admin": "rw", "doctor": "rw"},
        "list": ["id", "patient_id", "test_name", "test_date", "result", "price", "status"],
        "fields": [
            {"name": "patient_id", "label": "Patient", "type": "fk", "ref": "patients", "ref_label": "name", "required": True},
            {"name": "test_name", "label": "Test Name", "type": "text", "required": True},
            {"name": "test_date", "label": "Test Date", "type": "date", "required": True, "default": "today"},
            {"name": "result", "label": "Result", "type": "text"},
            {"name": "price", "label": "Price", "type": "number", "step": "0.01", "money": True, "min": 0},
            {"name": "status", "label": "Status", "type": "select", "options": ["Pending", "In Progress", "Completed"], "required": True},
        ],
    },
    "beds": {
        "title": "Bed Management",
        "singular": "Bed",
        "icon": "🛏️",
        "table": "beds",
        "order": "t.bed_no ASC",
        "access": {"admin": "rw", "doctor": "r", "receptionist": "rw"},
        "list": ["id", "bed_no", "ward", "patient_id", "status"],
        "fields": [
            {"name": "bed_no", "label": "Bed Number", "type": "text", "required": True},
            {"name": "ward", "label": "Ward", "type": "select", "options": ["General Ward", "ICU", "Private Ward", "Emergency"], "required": True},
            {"name": "patient_id", "label": "Assigned Patient", "type": "fk", "ref": "patients", "ref_label": "name"},
            {"name": "status", "label": "Status", "type": "select", "options": ["Available", "Occupied", "Maintenance"], "required": True},
        ],
    },
}


def can_view(role, key):
    return bool(MODULES[key]["access"].get(role))


def can_edit(role, key):
    return MODULES[key]["access"].get(role) == "rw"
