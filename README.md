# MediCare Hospital Management System

Python Flask + SQLite mini project. No database server needed. The database file (hospital.db) is created automatically on first run with sample data.

## Run in PyCharm

1. Unzip the project folder.
2. PyCharm: File > Open, select the hospital_management_system folder, click Trust Project.
3. Interpreter: File > Settings > Project > Python Interpreter > Add Interpreter > Add Local Interpreter > Virtualenv Environment > OK (Python 3.9 or newer).
4. Install Flask: open the Terminal tab at the bottom of PyCharm and run:
   pip install -r requirements.txt
5. Right-click app.py in the Project panel and choose Run 'app'.
6. Open http://127.0.0.1:5000 in your browser.
7. Stop the server with the red Stop square in PyCharm.

## Demo accounts

| Role | Username | Password |
|---|---|---|
| Admin | admin | admin123 |
| Doctor | doctor | doctor123 |
| Receptionist | reception | reception123 |

## Modules

Dashboard, Patients, Doctors, Appointments, Medical Records, Pharmacy, Billing, Laboratory, Bed Management, Reports, Settings, Logout.

## Role access

- Admin: everything, including delete and user management.
- Doctor: patients, appointments, medical records, laboratory (edit); doctors, pharmacy, beds (view); reports.
- Receptionist: patients, appointments, billing, beds (edit); doctors (view).

## Reset the data

Stop the app, delete hospital.db, run again.

## Structure

- app.py: routes and logic
- db.py: tables and sample data
- modules.py: module and role configuration
- templates/: HTML pages
- static/: CSS, JavaScript, Chart.js (offline)
