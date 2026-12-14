import calendar
import sqlite3
from datetime import date, datetime
from functools import wraps

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_conn, init_db
from modules import MODULES, NAV_ORDER, can_edit, can_view

app = Flask(__name__)
app.secret_key = "hms-mini-project-secret-key"

ROLES = ["admin", "doctor"]
ROLE_LABELS = {"admin": "Admin", "doctor": "Doctor"}
SPECIALIZATIONS = [
    "Cardiology", "Neurology", "Pediatrics", "Orthopedics", "General Medicine",
    "Dermatology", "Gynecology", "ENT", "Radiology",
]


def current_user():
    return session.get("user")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user():
            return redirect(url_for("index"))
        return view(*args, **kwargs)
    return wrapped


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = current_user()
            if not user:
                return redirect(url_for("index"))
            if user["role"] not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


def log_activity(text):
    conn = get_conn()
    conn.execute("INSERT INTO activities (text) VALUES (?)", (text,))
    conn.commit()
    conn.close()


def pretty_time(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d %H:%M:%S").strftime("%d %b, %I:%M %p")
    except (TypeError, ValueError):
        return value


def last_months(count):
    today = date.today()
    year, month = today.year, today.month
    result = []
    for _ in range(count):
        result.append((year, month))
        month -= 1
        if month == 0:
            month = 12
            year -= 1
    return list(reversed(result))


@app.context_processor
def inject_globals():
    user = current_user()
    nav = []
    if user:
        nav = [(k, MODULES[k]) for k in NAV_ORDER if can_view(user["role"], k)]
    return {
        "user": user,
        "nav_modules": nav,
        "can_edit": can_edit,
    }


@app.errorhandler(403)
def forbidden(error):
    return render_template("error.html", code=403, message="You do not have permission to open this page."), 403


@app.errorhandler(404)
def not_found(error):
    return render_template("error.html", code=404, message="The page you are looking for was not found."), 404


@app.route("/")
def index():
    if current_user():
        return redirect(url_for("dashboard"))
    return redirect(url_for("admin_login"))


@app.route("/login")
def login():
    return redirect(url_for("index"))


def render_auth(role, mode, form=None):
    return render_template(
        "auth.html", mode=mode, role=role, label=ROLE_LABELS[role],
        form=form or {}, specializations=SPECIALIZATIONS)


def portal_login(role):
    if current_user():
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        conn = get_conn()
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()
        if not row or not check_password_hash(row["password_hash"], password):
            flash("Invalid username or password.", "error")
        elif row["role"] != role:
            other = "Doctor" if role == "admin" else "Admin"
            flash("This is not %s account. Please use the %s portal." % (
                "an admin" if role == "admin" else "a doctor", other), "error")
        else:
            session.clear()
            session["user"] = {
                "id": row["id"],
                "username": row["username"],
                "full_name": row["full_name"],
                "role": row["role"],
            }
            return redirect(url_for("dashboard"))
    return render_auth(role, "login")


def portal_register(role):
    if current_user():
        return redirect(url_for("dashboard"))
    form = {}
    if request.method == "POST":
        form = request.form
        full_name = request.form.get("full_name", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        specialization = request.form.get("specialization", "").strip()
        error = None
        if not full_name:
            error = "Full name is required."
        elif len(username) < 3 or not username.replace("_", "").replace(".", "").isalnum():
            error = "Username must be at least 3 characters (letters, numbers, dot or underscore)."
        elif len(password) < 6:
            error = "Password must be at least 6 characters."
        elif password != confirm:
            error = "Password and confirm password do not match."
        elif role == "doctor" and specialization not in SPECIALIZATIONS:
            error = "Please select a specialization."
        if error:
            flash(error, "error")
        else:
            conn = get_conn()
            try:
                conn.execute(
                    "INSERT INTO users (username, password_hash, full_name, role) VALUES (?,?,?,?)",
                    (username, generate_password_hash(password), full_name, role),
                )
                if role == "doctor":
                    conn.execute(
                        "INSERT INTO doctors (name, specialization, status) VALUES (?,?,?)",
                        (full_name, specialization, "Available"),
                    )
                conn.commit()
            except sqlite3.IntegrityError:
                conn.close()
                flash("That username is already taken.", "error")
                return render_auth(role, "register", form)
            conn.close()
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("admin_login" if role == "admin" else "doctor_login"))
    return render_auth(role, "register", form)


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    return portal_login("admin")


@app.route("/admin/register", methods=["GET", "POST"])
def admin_register():
    return portal_register("admin")


@app.route("/doctor/login", methods=["GET", "POST"])
def doctor_login():
    return portal_login("doctor")


@app.route("/doctor/register", methods=["GET", "POST"])
def doctor_register():
    return portal_register("doctor")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    conn = get_conn()
    today = date.today().isoformat()

    stats = {
        "patients": conn.execute("SELECT COUNT(*) FROM patients").fetchone()[0],
        "doctors": conn.execute("SELECT COUNT(*) FROM doctors").fetchone()[0],
        "appointments": conn.execute("SELECT COUNT(*) FROM appointments WHERE date = ?", (today,)).fetchone()[0],
        "records": conn.execute("SELECT COUNT(*) FROM medical_records").fetchone()[0],
    }

    trend_labels = []
    trend_values = []
    for year, month in last_months(6):
        key = "%04d-%02d" % (year, month)
        count = conn.execute(
            "SELECT COUNT(*) FROM patients WHERE substr(admitted_on, 1, 7) = ?", (key,)
        ).fetchone()[0]
        trend_labels.append(calendar.month_abbr[month])
        trend_values.append(count)

    appt_counts = {r["status"]: r["c"] for r in conn.execute("SELECT status, COUNT(*) AS c FROM appointments GROUP BY status")}
    appt_labels = ["Scheduled", "Completed", "Cancelled"]
    appt_values = [appt_counts.get(k, 0) for k in appt_labels]

    upcoming = conn.execute(
        """SELECT a.date, a.time, a.reason, p.name AS patient, d.name AS doctor
           FROM appointments a
           LEFT JOIN patients p ON p.id = a.patient_id
           LEFT JOIN doctors d ON d.id = a.doctor_id
           WHERE a.date >= ? AND a.status = 'Scheduled'
           ORDER BY a.date, a.time LIMIT 6""",
        (today,),
    ).fetchall()

    activities = [
        {"text": r["text"], "time": pretty_time(r["created_at"])}
        for r in conn.execute("SELECT text, created_at FROM activities ORDER BY id DESC LIMIT 6")
    ]
    conn.close()

    quick = [
        ("Add Patient", "patients", "🧑"),
        ("Book Appointment", "appointments", "📅"),
        ("Add Record", "medical_records", "📋"),
    ]
    quick = [q for q in quick if can_edit(user["role"], q[1])]

    chart_data = {
        "trendLabels": trend_labels,
        "trendValues": trend_values,
        "apptLabels": appt_labels,
        "apptValues": appt_values,
    }
    return render_template(
        "dashboard.html",
        active="dashboard",
        stats=stats,
        upcoming=upcoming,
        activities=activities,
        quick=quick,
        chart_data=chart_data,
        today_label=date.today().strftime("%A, %d %B %Y"),
    )


def get_module(key):
    mod = MODULES.get(key)
    if not mod:
        abort(404)
    if not can_view(current_user()["role"], key):
        abort(403)
    return mod


def require_edit(key):
    if not can_edit(current_user()["role"], key):
        abort(403)


def fk_options(conn, mod):
    options = {}
    for f in mod["fields"]:
        if f["type"] == "fk":
            options[f["name"]] = conn.execute(
                "SELECT id, %s AS label FROM %s ORDER BY label" % (f["ref_label"], f["ref"])
            ).fetchall()
    return options


def read_form(mod):
    values = {}
    errors = []
    for f in mod["fields"]:
        raw = request.form.get(f["name"], "").strip()
        if raw == "":
            if f.get("required"):
                errors.append("%s is required." % f["label"])
            values[f["name"]] = None
            continue
        if f["type"] == "number":
            try:
                number = float(raw)
            except ValueError:
                errors.append("%s must be a number." % f["label"])
                values[f["name"]] = raw
                continue
            if "min" in f and number < f["min"]:
                errors.append("%s must be at least %s." % (f["label"], f["min"]))
            if "max" in f and number > f["max"]:
                errors.append("%s must be at most %s." % (f["label"], f["max"]))
            values[f["name"]] = number if f.get("step") else int(number)
        elif f["type"] == "fk":
            values[f["name"]] = int(raw) if raw.isdigit() else None
        else:
            values[f["name"]] = raw
    return values, errors


@app.route("/m/<key>")
@login_required
def module_list(key):
    mod = get_module(key)
    q = request.args.get("q", "").strip()
    selects = ["t.*"]
    for f in mod["fields"]:
        if f["type"] == "fk":
            selects.append(
                "(SELECT %s FROM %s WHERE id = t.%s) AS %s_label" % (f["ref_label"], f["ref"], f["name"], f["name"])
            )
    sql = "SELECT %s FROM %s t" % (", ".join(selects), mod["table"])
    params = []
    if q:
        conds = []
        for f in mod["fields"]:
            if f["type"] in ("text", "textarea", "select"):
                conds.append("t.%s LIKE ?" % f["name"])
                params.append("%" + q + "%")
            elif f["type"] == "fk":
                conds.append("(SELECT %s FROM %s WHERE id = t.%s) LIKE ?" % (f["ref_label"], f["ref"], f["name"]))
                params.append("%" + q + "%")
        sql += " WHERE " + " OR ".join(conds)
    sql += " ORDER BY " + mod["order"]
    conn = get_conn()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    field_map = {f["name"]: f for f in mod["fields"]}
    field_map["id"] = {"name": "id", "label": "ID", "type": "text"}
    columns = [field_map[name] for name in mod["list"]]
    return render_template(
        "list.html", active=key, key=key, mod=mod, rows=rows, columns=columns, q=q
    )


def render_form(key, mod, values, errors, row_id=None):
    conn = get_conn()
    options = fk_options(conn, mod)
    conn.close()
    return render_template(
        "form.html", active=key, key=key, mod=mod, values=values, errors=errors, options=options, row_id=row_id
    )


@app.route("/m/<key>/new", methods=["GET", "POST"])
@login_required
def module_new(key):
    mod = get_module(key)
    require_edit(key)
    if request.method == "POST":
        values, errors = read_form(mod)
        if not errors:
            names = [f["name"] for f in mod["fields"]]
            sql = "INSERT INTO %s (%s) VALUES (%s)" % (mod["table"], ", ".join(names), ", ".join("?" * len(names)))
            conn = get_conn()
            try:
                conn.execute(sql, [values[n] for n in names])
                conn.commit()
            except sqlite3.IntegrityError:
                conn.close()
                errors.append("This record conflicts with an existing one (duplicate value).")
                return render_form(key, mod, request.form, errors)
            conn.close()
            log_activity("%s added by %s" % (mod["singular"], current_user()["full_name"]))
            flash("%s added successfully." % mod["singular"], "success")
            return redirect(url_for("module_list", key=key))
        return render_form(key, mod, request.form, errors)
    values = {}
    for f in mod["fields"]:
        if f.get("default") == "today":
            values[f["name"]] = date.today().isoformat()
    return render_form(key, mod, values, [])


@app.route("/m/<key>/<int:row_id>/edit", methods=["GET", "POST"])
@login_required
def module_edit(key, row_id):
    mod = get_module(key)
    require_edit(key)
    conn = get_conn()
    row = conn.execute("SELECT * FROM %s WHERE id = ?" % mod["table"], (row_id,)).fetchone()
    conn.close()
    if row is None:
        abort(404)
    if request.method == "POST":
        values, errors = read_form(mod)
        if not errors:
            names = [f["name"] for f in mod["fields"]]
            sql = "UPDATE %s SET %s WHERE id = ?" % (mod["table"], ", ".join("%s = ?" % n for n in names))
            conn = get_conn()
            try:
                conn.execute(sql, [values[n] for n in names] + [row_id])
                conn.commit()
            except sqlite3.IntegrityError:
                conn.close()
                errors.append("This record conflicts with an existing one (duplicate value).")
                return render_form(key, mod, request.form, errors, row_id)
            conn.close()
            log_activity("%s updated by %s" % (mod["singular"], current_user()["full_name"]))
            flash("%s updated successfully." % mod["singular"], "success")
            return redirect(url_for("module_list", key=key))
        return render_form(key, mod, request.form, errors, row_id)
    return render_form(key, mod, dict(row), [], row_id)


@app.route("/m/<key>/<int:row_id>/delete", methods=["POST"])
@role_required("admin")
def module_delete(key, row_id):
    mod = get_module(key)
    conn = get_conn()
    conn.execute("DELETE FROM %s WHERE id = ?" % mod["table"], (row_id,))
    conn.commit()
    conn.close()
    log_activity("%s deleted by %s" % (mod["singular"], current_user()["full_name"]))
    flash("%s deleted." % mod["singular"], "success")
    return redirect(url_for("module_list", key=key))


@app.route("/settings")
@login_required
def settings():
    users = []
    if current_user()["role"] == "admin":
        conn = get_conn()
        users = conn.execute("SELECT id, username, full_name, role FROM users ORDER BY id").fetchall()
        conn.close()
    return render_template("settings.html", active="settings", users=users, roles=ROLES)


@app.route("/settings/password", methods=["POST"])
@login_required
def change_password():
    current = request.form.get("current_password", "")
    new = request.form.get("new_password", "")
    confirm = request.form.get("confirm_password", "")
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (current_user()["id"],)).fetchone()
    if not check_password_hash(row["password_hash"], current):
        flash("Current password is incorrect.", "error")
    elif len(new) < 6:
        flash("New password must be at least 6 characters.", "error")
    elif new != confirm:
        flash("New password and confirmation do not match.", "error")
    else:
        conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(new), row["id"]))
        conn.commit()
        flash("Password changed successfully.", "success")
    conn.close()
    return redirect(url_for("settings"))


@app.route("/settings/users/add", methods=["POST"])
@role_required("admin")
def add_user():
    username = request.form.get("username", "").strip()
    full_name = request.form.get("full_name", "").strip()
    password = request.form.get("password", "")
    role = request.form.get("role", "")
    if not username or not full_name or len(password) < 6 or role not in ROLES:
        flash("Fill all fields correctly (password minimum 6 characters).", "error")
        return redirect(url_for("settings"))
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO users (username, password_hash, full_name, role) VALUES (?,?,?,?)",
            (username, generate_password_hash(password), full_name, role),
        )
        conn.commit()
        flash("User created.", "success")
    except sqlite3.IntegrityError:
        flash("Username already exists.", "error")
    conn.close()
    return redirect(url_for("settings"))


@app.route("/settings/users/<int:user_id>/delete", methods=["POST"])
@role_required("admin")
def delete_user(user_id):
    if user_id == current_user()["id"]:
        flash("You cannot delete your own account.", "error")
        return redirect(url_for("settings"))
    conn = get_conn()
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    flash("User deleted.", "success")
    return redirect(url_for("settings"))


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)
