# AI-Based Personal Health & Wellness Assistant — Django Backend

This package moves the project into a Django structure and keeps the original HTML/Jinja templates and static UI assets.

## Run on Windows

```bat
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Open http://127.0.0.1:8000/ in Chrome.

## Notes
- Django is used for routing, authentication, database models and request handling.
- Original HTML templates, CSS, JavaScript, icons and PWA files are included.
- This is a migration starter: several original Flask workflows (full period tracker CRUD, AI/chat logic, reports analytics, profile settings and all validation/API behavior) still need porting and testing before production or final academic claims. The analysis in the original project is rules-based wellness guidance, not a medical diagnosis.
- Local development only. Set a strong SECRET_KEY and configure production security before deployment.
