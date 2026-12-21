# SmartServe Django Project

## Setup
1. Extract the ZIP.
2. Open a terminal in the folder containing `manage.py`.
3. Create and activate a virtual environment:
   - Windows: `py -m venv venv` then `venv\Scripts\activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Create database tables: `python manage.py makemigrations smart_serve_app` then `python manage.py migrate`
6. Create an admin account: `python manage.py createsuperuser`
   - Use this account at `/admin-login/`. It receives the ADMIN role.
7. Start server: `python manage.py runserver`

## URLs
- User login: `/`
- User registration: `/signup/`
- User dashboard: `/dashboard/`
- Raise complaint: `/complaints/raise/`
- User complaints: `/complaints/`
- Notices: `/notices/`
- Custom administrator login: `/admin-login/`
- Custom administrator dashboard: `/portal-admin/`

The Django built-in admin is not used by normal portal users. It remains available at `/django-admin/` for developer maintenance only.

## Roles and permissions
Public registration always creates a USER account. An ADMIN account must be created by `createsuperuser` (or assigned by a trusted developer using Django shell). Only staff/superuser ADMIN accounts can access the custom portal admin pages. Never add a public admin-registration option.

## Notes
- Complaint image uploads are limited to five files in the view. Pillow is required for image handling.
- Change `SECRET_KEY`, set `DEBUG = False`, configure `ALLOWED_HOSTS`, HTTPS and secure cookie settings before deployment.
# smart_serve_prj
