# Smart Food Safety, Shop Trading & Hygiene Monitoring System

Davanagere City Corporation pilotಗಾಗಿ Django ಆಧಾರಿತ VS Code project. Python backend + HTML/CSS frontend. SQLite local default; PostgreSQL environment variables ಮೂಲಕ ಸಿದ್ಧವಾಗಿದೆ.

## Run ಮಾಡುವ ವಿಧಾನ
1. Python 3.10+ ಮತ್ತು VS Code install ಮಾಡಿ.
2. ಈ folder ಅನ್ನು VS Code ನಲ್ಲಿ open ಮಾಡಿ.
3. Terminal ನಲ್ಲಿ virtual environment ಮಾಡಿ:
   - Windows: `py -m venv .venv` ನಂತರ `.venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv .venv` ನಂತರ `source .venv/bin/activate`
4. `pip install -r requirements.txt`
5. `python manage.py makemigrations core`
6. `python manage.py migrate`
7. `python manage.py createsuperuser`
8. `python manage.py runserver`
9. Browser ನಲ್ಲಿ `http://127.0.0.1:8000/` ತೆರೆಯಿರಿ. Admin: `/admin/`.

## Included modules
- Login / registration (Django local accounts)
- Business directory: shops, hotels, food businesses, ward assignment, search
- Ward records and inspector-to-ward assignment through Admin (45 wards seed script included)
- Trade and FSSAI licence records, dates, status, original file upload/download
- Monthly cleaning submission with mandatory photo field and review status/remarks in Admin
- Inspection schedule/outcome and report attachment model
- Payment record and downloadable PDF receipt
- English / Kannada / Hindi language selector framework
- Dashboard counts and 90-day licence expiry count

## Seed 45 wards
Run: `python manage.py seed_wards` (creates ward numbers 1 to 45; names can be edited in Admin).

## Important production integrations / limits
- Google sign-in must use Google OAuth. Never ask for or store a user's Gmail password. Phone OTP requires an SMS/OTP provider and credentials.
- Email/SMS reminders, automated monthly scheduling and payment gateway collection are not activated without provider credentials and deployment configuration. Payment records entered in this starter are administrative records, not proof of gateway settlement.
- Receipt PDF needs ReportLab (included in requirements).
- Business/inspector records are not populated with invented names. Load verified official corporation/FSSAI records; directory is not claimed to contain every active Davanagere business.
- Role/ward access is a starter policy: add users to the `Inspector` group and assign wards in Admin. Configure production permissions, audit logging, backups, HTTPS, secret keys and file access controls before public deployment.
- For operational deployment, add workflow-specific review screens, reminder scheduler (Celery/cron), provider callbacks, data retention policy and security testing.

## PostgreSQL config
Set `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`. Without these, SQLite `db.sqlite3` is used.

## Food Officer / Inspector (ಹೊಸ features)
1. `python manage.py makemigrations core`
2. `python manage.py migrate`
3. `python manage.py seed_wards`
4. `python manage.py add_user officer1 --role officer`
5. `python manage.py add_user inspector1 --role inspector`
6. Officer login: `http://127.0.0.1:8000/officer/login/`
7. Officer ward assign ಮಾಡಿ, ನಂತರ inspection schedule ಮಾಡಿ. Inspector login ಮಾಡಿ "My inspections" ನಲ್ಲಿ report submit ಮಾಡಿ.

Licence expiry notification: `python manage.py notify_expiring` ಅನ್ನು ದಿನಕ್ಕೊಮ್ಮೆ run ಮಾಡಿ (Windows Task Scheduler / cron).
Notifications app ಒಳಗೆ ಮಾತ್ರ; SMS/email ಇಲ್ಲ.
