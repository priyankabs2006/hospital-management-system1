# MediCare Hospital Management System

Python Flask + SQLite mini project. No database server needed. hospital.db is created automatically on first run.

## Run in PyCharm

1. Unzip the project folder.
2. PyCharm: File > Open, select the project folder, click Trust Project.
3. File > Settings > Project > Python Interpreter > Add Interpreter > Add Local Interpreter > Virtualenv Environment > OK (Python 3.9 or newer).
4. In the Terminal tab run: pip install -r requirements.txt
5. Right-click app.py and choose Run 'app'.
6. Open http://127.0.0.1:5000

## Login and registration

There are no preset accounts. Register first, then log in.

| Portal | Register | Login |
|---|---|---|
| Admin | /admin/register | /admin/login |
| Doctor | /doctor/register | /doctor/login |

An admin account can log in only on the admin portal and a doctor account only on the doctor portal.

## Role access

- Admin: everything, including delete and user management.
- Doctor: patients, appointments, medical records, laboratory (edit); doctors, pharmacy, beds (view); reports.

## Reset the data

Stop the app, delete hospital.db, run again.
