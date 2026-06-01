# Student Project Management Portal

A Django web portal for managing student project proposals, tasks, progress tracking, and admin feedback. Uses Bootstrap 5 for the frontend and Supabase PostgreSQL for the database.

## Features

- **Admin**: Create students, review proposals, monitor all projects, submit feedback on completed work
- **Student**: Submit proposals, manage tasks with deadlines, track progress, receive notifications
- **In-app notifications** for proposals, approvals, rejections, and feedback

## Prerequisites

- Python 3.10+
- Supabase project with PostgreSQL enabled

## Setup

### 1. Clone and enter the project

```bash
cd StudentProjectManagement
```

### 2. Virtual environment

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Environment variables

Copy `.env.example` to `.env` and fill in:

```env
SECRET_KEY=your-django-secret-key
DEBUG=True
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=your-supabase-password
DB_HOST=db.xxxxx.supabase.co
DB_PORT=5432
```

Generate a secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 4. Database and admin user

```bash
python manage.py migrate
python scripts/create_admin.py
```

When prompted, create an admin user (e.g. username `admin`). The script adds the user to the **Admin** group.

### 5. Run the server

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/login/

## Default workflow

1. **Admin** logs in → creates student accounts
2. **Student** logs in → submits a project proposal
3. **Admin** approves proposal → project workspace is created
4. **Student** adds tasks and marks them complete → progress bar updates
5. At **100%** progress → **Admin** submits feedback → **Student** is notified

## Main URLs

| URL | Role |
|-----|------|
| `/login/` | Login |
| `/admin/` | Admin dashboard |
| `/admin/students/` | Manage students |
| `/admin/proposals/` | Review proposals |
| `/admin/projects/` | All student projects |
| `/student/` | Student dashboard |
| `/student/proposal/` | Submit / view proposal |
| `/student/project/` | Tasks and progress |

## Project structure

```
config/          # Django settings
portal/          # Main app (models, views, templates, static)
scripts/         # create_admin.py, scaffold_structure.py
```

See `project_plan.md` for the full phased implementation plan.
