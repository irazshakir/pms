#!/usr/bin/env python3
"""
Scaffold folders and files for Student Project Management Portal.

Usage (from project root):
    python scripts/scaffold_structure.py

Options:
    --force   Overwrite files that already exist (default: skip existing files)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Project root = parent of scripts/
ROOT = Path(__file__).resolve().parent.parent

# (relative_path, content) — None content means empty file
FILES: dict[str, str | None] = {}

def _register_files() -> None:
    global FILES
    FILES = {
        # Root
        ".gitignore": """# Environment
.env
venv/
.venv/
env/

# Python
__pycache__/
*.py[cod]
*.egg-info/
.eggs/
dist/
build/

# Django
*.log
db.sqlite3
media/

# IDE
.idea/
.vscode/
*.swp
""",
        ".env.example": """# Copy to .env and fill in your Supabase PostgreSQL credentials
SECRET_KEY=change-me-to-a-random-secret-key
DEBUG=True

DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=your-supabase-db-password
DB_HOST=db.xxxxx.supabase.co
DB_PORT=5432
""",
        "requirements.txt": """Django>=5.0,<6.0
psycopg2-binary>=2.9
python-decouple>=3.8
""",
        "README.md": """# Student Project Management Portal

Django + Bootstrap portal for student proposals, tasks, and admin feedback.

## Setup

1. Copy `.env.example` to `.env` and add your Supabase PostgreSQL credentials.
2. Create a virtual environment and install dependencies:

   ```bash
   python -m venv venv
   venv\\Scripts\\activate
   pip install -r requirements.txt
   ```

3. Scaffold structure (if not done):

   ```bash
   python scripts/scaffold_structure.py
   ```

4. Run migrations and start the server:

   ```bash
   python manage.py migrate
   python scripts/create_admin.py
   python manage.py runserver
   ```

See `project_plan.md` for phased implementation details.
""",
        "manage.py": """#!/usr/bin/env python
\"\"\"Django's command-line utility for administrative tasks.\"\"\"
import os
import sys


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Is it installed and available on your PYTHONPATH?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
""",
        # config/
        "config/__init__.py": None,
        "config/settings.py": '''"""
Django settings for Student Project Management Portal.
"""
from pathlib import Path

from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config("SECRET_KEY", default="django-insecure-change-me")
DEBUG = config("DEBUG", default=True, cast=bool)

ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="127.0.0.1,localhost").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "portal",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": config("DB_NAME"),
        "USER": config("DB_USER"),
        "PASSWORD": config("DB_PASSWORD"),
        "HOST": config("DB_HOST"),
        "PORT": config("DB_PORT", default="5432"),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "portal" / "static"]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/login/"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
''',
        "config/urls.py": '''"""Root URL configuration."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("portal.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
''',
        "config/wsgi.py": '''"""WSGI config."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_wsgi_application()
''',
        "config/asgi.py": '''"""ASGI config."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_asgi_application()
''',
        # portal app
        "portal/__init__.py": None,
        "portal/apps.py": '''from django.apps import AppConfig


class PortalConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "portal"
''',
        "portal/admin.py": '''from django.contrib import admin

# Register models here after Phase 2+ (see project_plan.md)
''',
        "portal/models.py": '''"""
Domain models: StudentProfile, Proposal, Project, Task, Notification, Feedback.
Implement per project_plan.md phases 2–8.
"""
from django.conf import settings
from django.db import models

# TODO: Phase 2 — StudentProfile
# TODO: Phase 3 — Proposal, Project
# TODO: Phase 4 — Notification
# TODO: Phase 5 — Task
# TODO: Phase 8 — Feedback
''',
        "portal/forms.py": '''"""
Forms: StudentCreateForm, ProposalForm, TaskForm, FeedbackForm.
"""
from django import forms

# TODO: implement forms per project_plan.md
''',
        "portal/urls.py": '''"""Portal URL routes."""
from django.urls import path

from portal.views import admin_views, auth_views, student_views

app_name = "portal"

urlpatterns = [
    path("", auth_views.home, name="home"),
    path("login/", auth_views.login_view, name="login"),
    path("logout/", auth_views.logout_view, name="logout"),
    path("admin/", auth_views.admin_dashboard, name="admin_dashboard"),
    path("student/", auth_views.student_dashboard, name="student_dashboard"),
    # TODO: Phase 2+ — wire admin_views and student_views routes
]
''',
        "portal/decorators.py": '''"""Role-based access decorators."""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def _user_in_group(user, group_name: str) -> bool:
    return user.is_authenticated and user.groups.filter(name=group_name).exists()


def admin_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not _user_in_group(request.user, "Admin"):
            return redirect("portal:login")
        return view_func(request, *args, **kwargs)

    return wrapper


def student_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not _user_in_group(request.user, "Student"):
            return redirect("portal:login")
        return view_func(request, *args, **kwargs)

    return wrapper
''',
        "portal/views/__init__.py": """# Views package""",
        "portal/views/auth_views.py": '''"""Authentication views."""
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render


def _redirect_for_user(user):
    if user.groups.filter(name="Admin").exists():
        return redirect("portal:admin_dashboard")
    if user.groups.filter(name="Student").exists():
        return redirect("portal:student_dashboard")
    return redirect("portal:login")


def home(request):
    if request.user.is_authenticated:
        return _redirect_for_user(request.user)
    return redirect("portal:login")


def login_view(request):
    if request.user.is_authenticated:
        return _redirect_for_user(request.user)

    error = None
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return _redirect_for_user(user)
        error = "Invalid username or password."

    return render(request, "auth/login.html", {"error": error})


@login_required
def logout_view(request):
    logout(request)
    return redirect("portal:login")


# Placeholder names for url includes (implement in Phase 1)
def admin_dashboard(request):
    return render(request, "admin/dashboard.html")


def student_dashboard(request):
    return render(request, "student/dashboard.html")
''',
        "portal/views/student_views.py": '''"""Student-facing views (proposal, tasks, notifications)."""
# TODO: Phase 3 — proposal
# TODO: Phase 5 — project / tasks
# TODO: Phase 4 — notifications
''',
        "portal/views/admin_views.py": '''"""Admin-facing views (students, proposals, projects, feedback)."""
# TODO: Phase 2 — student create / list
# TODO: Phase 3 — proposal review
# TODO: Phase 6–8 — projects, progress, feedback
''',
        "portal/services/__init__.py": None,
        "portal/services/notifications.py": '''"""In-app notification helpers."""


def notify(user, message, link=None):
    """Create a Notification for user. Implement in Phase 4."""
    raise NotImplementedError("Implement in Phase 4 after Notification model exists")
''',
        "portal/services/progress.py": '''"""Project progress calculation."""


def update_project_progress(project):
    """Recompute progress_percent and completed status. Implement in Phase 6."""
    raise NotImplementedError("Implement in Phase 6 after Task model exists")
''',
        "portal/migrations/__init__.py": None,
        # Templates
        "portal/templates/base.html": '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Student Project Portal{% endblock %}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    {% load static %}
    <link rel="stylesheet" href="{% static 'css/custom.css' %}">
</head>
<body>
    {% include "partials/_navbar.html" %}
    <main class="container py-4">
        {% include "partials/_messages.html" %}
        {% block content %}{% endblock %}
    </main>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
    {% block extra_js %}{% endblock %}
</body>
</html>
''',
        "portal/templates/partials/_navbar.html": '''<nav class="navbar navbar-expand-lg navbar-dark bg-primary mb-3">
    <div class="container">
        <a class="navbar-brand" href="/">Student Project Portal</a>
        {% if user.is_authenticated %}
        <div class="navbar-nav ms-auto">
            <span class="nav-link text-white">{{ user.username }}</span>
            <a class="nav-link" href="{% url 'portal:logout' %}">Logout</a>
        </div>
        {% endif %}
    </div>
</nav>
''',
        "portal/templates/partials/_messages.html": '''{% if messages %}
<div class="mb-3">
    {% for message in messages %}
    <div class="alert alert-{{ message.tags }} alert-dismissible fade show" role="alert">
        {{ message }}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    </div>
    {% endfor %}
</div>
{% endif %}
''',
        "portal/templates/partials/_notifications.html": '''{# Phase 4: notification bell and unread count #}
''',
        "portal/templates/partials/_progress_bar.html": '''{# Phase 6: pass project with progress_percent #}
<div class="progress" role="progressbar" aria-valuenow="{{ project.progress_percent|default:0 }}" aria-valuemin="0" aria-valuemax="100">
    <div class="progress-bar" style="width: {{ project.progress_percent|default:0 }}%">
        {{ project.progress_percent|default:0 }}%
    </div>
</div>
''',
        "portal/templates/auth/login.html": '''{% extends "base.html" %}

{% block title %}Login{% endblock %}

{% block content %}
<div class="row justify-content-center">
    <div class="col-md-5">
        <div class="card shadow-sm">
            <div class="card-body">
                <h1 class="h4 mb-3">Login</h1>
                {% if error %}
                <div class="alert alert-danger">{{ error }}</div>
                {% endif %}
                <form method="post">
                    {% csrf_token %}
                    <div class="mb-3">
                        <label for="username" class="form-label">Username</label>
                        <input type="text" class="form-control" id="username" name="username" required>
                    </div>
                    <div class="mb-3">
                        <label for="password" class="form-label">Password</label>
                        <input type="password" class="form-control" id="password" name="password" required>
                    </div>
                    <button type="submit" class="btn btn-primary w-100">Sign in</button>
                </form>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''',
        "portal/templates/student/dashboard.html": '''{% extends "base.html" %}

{% block title %}Student Dashboard{% endblock %}

{% block content %}
<h1>Student Dashboard</h1>
<p class="text-muted">Implement proposal and project views in Phases 3–5.</p>
{% endblock %}
''',
        "portal/templates/student/proposal_form.html": '''{% extends "base.html" %}
{% block title %}Submit Proposal{% endblock %}
{% block content %}
<h1>Submit Proposal</h1>
{# Phase 3 #}
{% endblock %}
''',
        "portal/templates/student/proposal_status.html": '''{% extends "base.html" %}
{% block title %}Proposal Status{% endblock %}
{% block content %}
<h1>Proposal Status</h1>
{# Phase 3 #}
{% endblock %}
''',
        "portal/templates/student/project.html": '''{% extends "base.html" %}
{% block title %}My Project{% endblock %}
{% block content %}
<h1>My Project & Tasks</h1>
{# Phase 5–6 #}
{% endblock %}
''',
        "portal/templates/student/notifications.html": '''{% extends "base.html" %}
{% block title %}Notifications{% endblock %}
{% block content %}
<h1>Notifications</h1>
{# Phase 4 #}
{% endblock %}
''',
        "portal/templates/admin/dashboard.html": '''{% extends "base.html" %}

{% block title %}Admin Dashboard{% endblock %}

{% block content %}
<h1>Admin Dashboard</h1>
<p class="text-muted">Implement KPIs and links in Phases 2–7.</p>
{% endblock %}
''',
        "portal/templates/admin/student_create.html": '''{% extends "base.html" %}
{% block title %}Create Student{% endblock %}
{% block content %}
<h1>Create Student Account</h1>
{# Phase 2 #}
{% endblock %}
''',
        "portal/templates/admin/students_list.html": '''{% extends "base.html" %}
{% block title %}Students{% endblock %}
{% block content %}
<h1>Students</h1>
{# Phase 2 #}
{% endblock %}
''',
        "portal/templates/admin/proposals_list.html": '''{% extends "base.html" %}
{% block title %}Proposals{% endblock %}
{% block content %}
<h1>Proposals</h1>
{# Phase 3 #}
{% endblock %}
''',
        "portal/templates/admin/proposal_review.html": '''{% extends "base.html" %}
{% block title %}Review Proposal{% endblock %}
{% block content %}
<h1>Review Proposal</h1>
{# Phase 3 #}
{% endblock %}
''',
        "portal/templates/admin/projects_overview.html": '''{% extends "base.html" %}
{% block title %}All Projects{% endblock %}
{% block content %}
<h1>All Student Projects</h1>
{# Phase 7 #}
{% endblock %}
''',
        "portal/templates/admin/project_detail.html": '''{% extends "base.html" %}
{% block title %}Project Detail{% endblock %}
{% block content %}
<h1>Project Detail</h1>
{# Phase 6 #}
{% endblock %}
''',
        "portal/templates/admin/feedback_form.html": '''{% extends "base.html" %}
{% block title %}Submit Feedback{% endblock %}
{% block content %}
<h1>Submit Feedback</h1>
{# Phase 8 #}
{% endblock %}
''',
        # Static
        "portal/static/css/custom.css": """/* Custom styles for Student Project Management Portal */

body {
    min-height: 100vh;
}
""",
        "portal/static/js/progress.js": """/**
 * Phase 6: optional client-side progress bar updates after task toggle.
 */
""",
        "portal/static/js/notifications.js": """/**
 * Phase 4: optional mark-as-read without full page reload.
 */
""",
        # Scripts
        "scripts/create_admin.py": '''#!/usr/bin/env python3
"""
Bootstrap Admin group and create the first admin user.

Usage (from project root):
    python scripts/create_admin.py
"""
import os
import sys

import django

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group


def main():
    User = get_user_model()
    admin_group, _ = Group.objects.get_or_create(name="Admin")
    Group.objects.get_or_create(name="Student")

    username = input("Admin username: ").strip()
    email = input("Admin email: ").strip()
    password = input("Admin password: ").strip()

    if User.objects.filter(username=username).exists():
        user = User.objects.get(username=username)
        print(f"User '{username}' already exists. Adding to Admin group.")
    else:
        user = User.objects.create_user(username=username, email=email, password=password)
        print(f"Created admin user '{username}'.")

    user.groups.add(admin_group)
    user.is_staff = True
    user.save()
    print("Done.")


if __name__ == "__main__":
    main()
''',
        # media placeholder
        "media/.gitkeep": None,
    }


# Directories that must exist (files above may imply some; extras without files)
EXTRA_DIRS = [
    "portal/migrations",
    "portal/static/css",
    "portal/static/js",
    "media",
]

SKIP_FILES = {"project_plan.md"}


def scaffold(force: bool = False) -> tuple[int, int, int]:
    """Create structure. Returns (created, skipped, dirs_created)."""
    _register_files()

    created = 0
    skipped = 0
    dirs_created = 0

    all_dirs = set(EXTRA_DIRS)
    for rel in FILES:
        all_dirs.add(str(Path(rel).parent))

    for rel_dir in sorted(all_dirs):
        if rel_dir == ".":
            continue
        path = ROOT / rel_dir
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True)
            dirs_created += 1
            print(f"[DIR]  {rel_dir}/")

    for rel_path, content in sorted(FILES.items()):
        if rel_path in SKIP_FILES:
            print(f"[SKIP] {rel_path} (protected)")
            skipped += 1
            continue

        path = ROOT / rel_path
        if path.exists() and not force:
            print(f"[SKIP] {rel_path} (already exists)")
            skipped += 1
            continue

        path.parent.mkdir(parents=True, exist_ok=True)
        text = content if content is not None else ""
        path.write_text(text, encoding="utf-8", newline="\n")
        print(f"[FILE] {rel_path}")
        created += 1

    return created, skipped, dirs_created


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing files (never overwrites project_plan.md)",
    )
    args = parser.parse_args()

    print(f"Project root: {ROOT}\n")
    created, skipped, dirs_created = scaffold(force=args.force)
    print(f"\nDone: {created} file(s) created, {skipped} skipped, {dirs_created} new director(ies).")
    print("\nNext steps:")
    print("  1. Copy .env.example to .env and set Supabase credentials")
    print("  2. pip install -r requirements.txt")
    print("  3. python manage.py migrate")
    print("  4. python scripts/create_admin.py")
    print("  5. python manage.py runserver")
    return 0


if __name__ == "__main__":
    sys.exit(main())
