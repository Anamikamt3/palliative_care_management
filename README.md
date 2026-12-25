# Palliative Care Management System (Saanthwanam Care)

A web application for managing palliative care patients, their symptoms, medicines and home visits.

## Features

- Secure login with four roles: admin, doctor, staff and patient
- Patient records with diagnosis, allergies, caregiver details and care wishes
- Pain score and symptom logging
- Medicine list and home visit scheduling
- Dashboard showing high pain scores (7 or higher), overdue visits and upcoming visits
- Patient search

## Technology

| Part | Used |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Django 5.2 |
| Database | PostgreSQL |

## User roles

| Action | Admin | Doctor | Staff | Patient |
|---|---|---|---|---|
| See patients | All | Assigned only | All | Own record only |
| Add a patient | Yes | No | Yes | No |
| Edit patient details | Yes | Assigned only | Yes | No |
| Log symptoms | Yes | Assigned only | Yes | Own only |
| Schedule visits | Yes | Assigned only | Yes | No |
| Add medicines | Yes | Assigned only | No | No |
| Create user accounts | Yes | No | No | No |

## Project structure

```
palliative/
├── manage.py            Runs Django commands
├── requirements.txt     Python packages
├── .env                 Database settings (you create this)
├── config/              Settings and URLs
└── care/
    ├── models.py        Database tables
    ├── views.py         Page logic and permissions
    ├── forms.py         Input forms
    ├── roles.py         Finds each user's role
    ├── templates/       HTML pages
    └── static/care/     CSS and JavaScript
```

## Setup (Windows PowerShell)

### 1. Install the requirements

- Python 3.10 or newer (tick "Add Python to PATH")
- PostgreSQL (remember the password for the `postgres` user)

### 2. Create the database

In pgAdmin, right-click **Databases**, choose **Create > Database** and name it `palliative_roles_db`.

### 3. Create a virtual environment

Open PowerShell in the folder that contains `manage.py`:

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install python-dotenv
```

If `python-dotenv` is not listed in `requirements.txt`, add it on a new line.

### 4. Create the `.env` file

Create a file named `.env` next to `manage.py`:

```
DB_NAME=palliative_roles_db
DB_USER=postgres
DB_PASSWORD='your_password'
DB_HOST=localhost
DB_PORT=5432
```

Check that `config/settings.py` loads it. Near the top it needs:

```python
import os
from pathlib import Path
from dotenv import load_dotenv
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=True)
```

### 5. Create the tables and the admin account

```powershell
python manage.py makemigrations care
python manage.py migrate
python manage.py createsuperuser
```

### 6. Run the website

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000 and log in.

## First use

1. Log in as the admin.
2. Use **Add user** to create a doctor and a staff account.
3. Go to **Patients > Add patient** and choose the doctor.
4. Use **Add user** to create a patient account and select the patient's record.

Use the **Admin** link to edit or delete records and to mark visits as completed.

## Common errors

| Error | Fix |
|---|---|
| `no password supplied` | Check that `.env` exists (not `.env.txt`) and that `settings.py` loads it |
| `password authentication failed` | Correct the password in `.env` |
| `database ... does not exist` | Create the database in pgAdmin, matching `DB_NAME` |
| `No module named 'dotenv'` | Activate the virtual environment, then run `pip install python-dotenv` |

## Before using real patient data

This project is for learning and development. A live system also needs HTTPS, `DEBUG=0`, a strong `SECRET_KEY` (add both to `.env`), your domain in `ALLOWED_HOSTS`, access logs and regular backups. Never upload `.env` to GitHub.