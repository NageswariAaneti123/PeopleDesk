# PeopleDesk – Employee Management System

PeopleDesk is a Django employee management application using SQLite3, Bootstrap, Django REST Framework, Chart.js and optional Razorpay test-mode checkout.

## Features
- Registration, login and logout
- Employee create, read, update and delete
- Employee search and department filter
- Dashboard summary and Chart.js visualizations
- CSV export
- Authenticated REST API
- Optional Razorpay test-mode order creation and signature verification

## Requirements
- Python 3.10+
- pip

## Windows setup
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/

Register a normal account at `/register/`, or sign in with the superuser you created.

## API
The API requires authentication. Sign in through the browser or use DRF browsable API credentials.

- `GET /api/employees/`
- `POST /api/employees/`
- `GET /api/employees/<id>/`
- `PUT/PATCH /api/employees/<id>/`
- `DELETE /api/employees/<id>/`
- Optional query parameters: `?search=anita` and `?department=HR`

## Razorpay test setup
Set environment variables before starting Django. Use Razorpay **test keys**, never commit keys to Git.

PowerShell:
```powershell
$env:RAZORPAY_KEY_ID="rzp_test_your_key_id"
$env:RAZORPAY_KEY_SECRET="your_test_secret"
python manage.py runserver
```
The payment demo verifies the Razorpay signature. For a production payment system, also persist payment/order records, verify webhook signatures, handle idempotency and reconcile payment status server-side.

## Database
SQLite is configured in `peoplesdesk/settings.py`. Django creates `db.sqlite3` after migrations.

## Important production checklist
- Set a strong `DJANGO_SECRET_KEY` using environment variables.
- Set `DJANGO_DEBUG=False`, configure `ALLOWED_HOSTS`, HTTPS and secure cookies.
- Add role-based permissions before allowing non-admin staff to modify employee records.
- Add automated tests, backups, logging and payment audit records.


## Demo payment module

PeopleDesk includes a simulated payment workflow stored in SQLite3. Signed-in users can create successful or failed demo transactions, view their own payment history, and see payment summary reports. This module does **not** process real money and does not connect to a payment gateway.
