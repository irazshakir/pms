# Student Project Management Portal — Project Plan

## Project overview

A web portal where **Admins** manage students and review project work, and **Students** submit proposals, manage tasks after approval, and track progress. Built with **plain Django** (backend) and **HTML, CSS, Bootstrap 5, and vanilla JavaScript** (frontend). Database: **Supabase PostgreSQL**. Notifications: **in-app only**.

---

## Functional requirements

| # | Feature |
|---|---------|
| 1 | Authentication (Admin and Students) |
| 2 | Admin creates new student accounts |
| 3 | Students log in and submit a proposal to Admin |
| 4 | Admin accepts or rejects the proposal |
| 5 | User gets notified (in-app) |
| 6 | Once approved, student can create multiple tasks with deadlines |
| 7 | Student completes tasks and marks them completed |
| 8 | Admin can view progress of work |
| 9 | Auto progress bar upon task completions |
| 10 | When progress is 100%, Admin views completed projects and submits feedback |
| 11 | Admin can view projects of multiple students and their progress |

---

## Stack and constraints

| Layer | Choice |
|-------|--------|
| Backend | Plain Django 5.x (no DRF), function or class-based views, Django auth |
| Frontend | Django templates + Bootstrap 5 + vanilla JS |
| Database | Supabase PostgreSQL via `django.db.backends.postgresql` |
| Notifications | In-app only (`Notification` model + navbar bell / list) |
| Auth roles | Django `Group`: `Admin`, `Student` |

**Supabase setup (before Phase 1):**

1. Create a Supabase project.
2. Copy the database connection URI from **Dashboard → Settings → Database** (Session pooler or Direct for local dev).
3. Store credentials in `.env` (never commit `.env`).
4. Load values in `config/settings.py` using `python-decouple` or `django-environ`.

**Example `.env` variables:**

```env
SECRET_KEY=your-django-secret-key
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=db.xxxxx.supabase.co
DB_PORT=5432
```

---

## Domain model (app: `portal`)

### Entity relationship

```mermaid
erDiagram
    User ||--o| StudentProfile : has
    User ||--o{ Notification : receives
    StudentProfile ||--o{ Proposal : submits
    Proposal ||--o| Project : becomes
    Project ||--o{ Task : contains
    Project ||--o{ Feedback : receives
    User ||--o{ Proposal : reviews
    Proposal {
        string title
        text description
        string status
        datetime submitted_at
    }
    Task {
        string title
        date deadline
        bool is_completed
    }
    Project {
        int progress_percent
        string status
    }
```

### Models summary

| Model | Key fields | Notes |
|-------|------------|-------|
| `User` | Django built-in | Extended via groups and `StudentProfile` |
| `StudentProfile` | `user`, `student_id`, `created_by`, `created_at` | Created by Admin only |
| `Proposal` | `student`, `title`, `description`, `status`, `submitted_at`, `reviewed_by`, `reviewed_at`, `admin_note` | One `pending` per student at a time |
| `Project` | `proposal` (1:1), `status`, `progress_percent` | Created when proposal approved |
| `Task` | `project`, `title`, `description`, `deadline`, `is_completed`, `completed_at` | Only after approval |
| `Notification` | `user`, `message`, `link`, `is_read`, `created_at` | In-app alerts |
| `Feedback` | `project`, `admin`, `comment`, `rating`, `created_at` | One per completed project |

### Status enums (`portal/models.py`)

- **Proposal:** `pending` → `approved` | `rejected`
- **Project:** `active` → `completed` (auto when all tasks done)
- **Task:** `is_completed` (boolean)

### Business rules

1. Only **Admin** can create Student users.
2. Student may have at most **one pending proposal** at a time; after reject, may submit again.
3. **Tasks** exist only after proposal is **approved** (creates linked `Project`).
4. **Feedback** only when `progress_percent == 100` and `Project.status == completed`.

### Progress calculation (features 9–10)

```
progress_percent = round(completed_tasks / total_tasks * 100)
```

If `total_tasks == 0`, show `0%`. Recompute after every task complete/incomplete toggle (in view or via `portal/services/progress.py`).

---

## Complete folder and file structure

```
StudentProjectManagement/
├── .env                              # DATABASE_*, SECRET_KEY (gitignored)
├── .gitignore
├── project_plan.md                   # This document
├── requirements.txt                  # django, psycopg2-binary, python-decouple
├── manage.py
├── README.md
│
├── config/                           # Django project package
│   ├── __init__.py
│   ├── settings.py                   # DB, STATIC, TEMPLATES, AUTH, LOGIN_*
│   ├── urls.py                       # Root URLconf; includes portal.urls
│   ├── wsgi.py
│   └── asgi.py
│
├── portal/                           # Main Django application
│   ├── __init__.py
│   ├── admin.py                      # Register models (dev/debug)
│   ├── apps.py
│   ├── models.py                     # StudentProfile, Proposal, Project, Task, Notification, Feedback
│   ├── forms.py                      # StudentCreateForm, ProposalForm, TaskForm, FeedbackForm
│   ├── urls.py                       # All app routes
│   ├── decorators.py                 # @admin_required, @student_required
│   │
│   ├── views/
│   │   ├── __init__.py
│   │   ├── auth_views.py             # login_view, logout_view, role redirect
│   │   ├── student_views.py          # dashboard, proposal, project/tasks, notifications
│   │   └── admin_views.py            # dashboard, students, proposals, projects, feedback
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── notifications.py          # notify(user, message, link=None)
│   │   └── progress.py               # update_project_progress(project)
│   │
│   ├── migrations/
│   │   └── 0001_initial.py           # (generated)
│   │
│   ├── templates/
│   │   ├── base.html                 # Bootstrap 5, blocks, includes partials
│   │   ├── partials/
│   │   │   ├── _navbar.html
│   │   │   ├── _messages.html
│   │   │   ├── _notifications.html
│   │   │   └── _progress_bar.html
│   │   ├── auth/
│   │   │   └── login.html
│   │   ├── student/
│   │   │   ├── dashboard.html
│   │   │   ├── proposal_form.html
│   │   │   ├── proposal_status.html
│   │   │   ├── project.html
│   │   │   └── notifications.html
│   │   └── admin/
│   │       ├── dashboard.html
│   │       ├── student_create.html
│   │       ├── students_list.html
│   │       ├── proposals_list.html
│   │       ├── proposal_review.html
│   │       ├── projects_overview.html
│   │       ├── project_detail.html
│   │       └── feedback_form.html
│   │
│   └── static/
│       ├── css/
│       │   └── custom.css
│       └── js/
│           ├── progress.js
│           └── notifications.js
│
├── scripts/
│   └── create_admin.py               # Bootstrap Admin group + first admin user
│
└── media/                            # Optional: future file uploads
```

---

## URL map

| Path | Role | Purpose |
|------|------|---------|
| `/` | All | Redirect to login |
| `/login/` | All | Login page |
| `/logout/` | All | Logout |
| `/student/` | Student | Dashboard |
| `/student/proposal/` | Student | Submit or view proposal |
| `/student/project/` | Student | Task list, add task, mark complete |
| `/student/notifications/` | Student | Notification list; mark read |
| `/admin/` | Admin | Dashboard with KPIs |
| `/admin/students/` | Admin | List students |
| `/admin/students/create/` | Admin | Create student account |
| `/admin/proposals/` | Admin | List proposals (filter pending) |
| `/admin/proposals/<id>/` | Admin | Review; approve / reject |
| `/admin/projects/` | Admin | All students’ projects and progress |
| `/admin/projects/<id>/` | Admin | Project detail, tasks, progress bar |
| `/admin/projects/<id>/feedback/` | Admin | Submit feedback (completed only) |

---

## Core user flows

```mermaid
sequenceDiagram
    participant Student
    participant Portal
    participant Admin
    Student->>Portal: Submit proposal
    Portal->>Admin: In-app notification
    Admin->>Portal: Approve proposal
    Portal->>Student: Notification approved
    Portal->>Portal: Create Project
    Student->>Portal: Add tasks and mark complete
    Portal->>Portal: Update progress_percent
    Admin->>Portal: View all projects progress
    Student->>Portal: All tasks done
    Portal->>Portal: status equals completed
    Admin->>Portal: Submit feedback
    Portal->>Student: Notification with feedback
```

### Phase dependency order

```mermaid
flowchart LR
    P0[Phase0_Scaffold] --> P1[Phase1_Auth]
    P1 --> P2[Phase2_Students]
    P2 --> P3[Phase3_Proposals]
    P3 --> P4[Phase4_Notifications]
    P3 --> P5[Phase5_Tasks]
    P5 --> P6[Phase6_Progress]
    P6 --> P7[Phase7_AdminDashboard]
    P6 --> P8[Phase8_Feedback]
    P4 --> P8
```

---

## Phase 0 — Environment and scaffold

**Goal:** Runnable Django project connected to Supabase PostgreSQL.

### Implementation steps

1. Create and activate a Python virtual environment in the project root.
2. Create `requirements.txt` with:
   - `Django>=5.0`
   - `psycopg2-binary`
   - `python-decouple`
3. Run `pip install -r requirements.txt`.
4. Run `django-admin startproject config .` in the project root.
5. Run `python manage.py startapp portal`.
6. Edit `config/settings.py`:
   - Add `portal` to `INSTALLED_APPS`
   - Configure `TEMPLATES` with `DIRS` or app templates
   - Set `STATIC_URL` and `STATICFILES_DIRS` pointing to `portal/static`
   - Set `LOGIN_URL = '/login/'`
   - Load DB credentials from `.env` via `decouple.config`
7. Create `.env` with Supabase PostgreSQL credentials.
8. Create `.gitignore` (`.env`, `venv/`, `__pycache__/`, `*.pyc`, `db.sqlite3`, `media/`).
9. Create `portal/templates/base.html` with Bootstrap 5 CDN, `{% block content %}`, and placeholder navbar.
10. Wire `config/urls.py` to include `portal.urls` (minimal health route or login stub).
11. Run `python manage.py migrate`.
12. Run `python manage.py runserver` and confirm the app loads.

### Files to create in this phase

- `requirements.txt`
- `manage.py`
- `config/` (settings, urls, wsgi, asgi)
- `portal/` (app skeleton)
- `.gitignore`
- `.env` (local only)
- `portal/templates/base.html`

### Exit criteria

- Migrations apply to Supabase without error.
- Base template renders in the browser.

---

## Phase 1 — Authentication and roles

**Goal:** Feature #1 — Admin and Student login with role-protected routes.

### Implementation steps

1. Create Django groups `Admin` and `Student` (data migration or `scripts/create_admin.py`).
2. Implement `scripts/create_admin.py` to create a superuser, assign to `Admin` group.
3. Create `portal/decorators.py`:
   - `admin_required` — user in `Admin` group else redirect
   - `student_required` — user in `Student` group else redirect
4. Create `portal/views/auth_views.py`:
   - `login_view` — POST: `authenticate()`; redirect Admin → `/admin/`, Student → `/student/`
   - `logout_view` — `logout()` then redirect to login
5. Create `portal/templates/auth/login.html` — username, password, Bootstrap form.
6. Define routes in `portal/urls.py` for login and logout.
7. Set `/` to redirect to `/login/`.
8. Add placeholder `student/dashboard.html` and `admin/dashboard.html` protected by decorators.

### Files to create or edit

- `portal/decorators.py`
- `portal/views/auth_views.py`
- `portal/views/__init__.py`
- `portal/urls.py`
- `portal/templates/auth/login.html`
- `scripts/create_admin.py`

### Exit criteria

- Admin cannot access `/student/*`; Student cannot access `/admin/*`.
- Unauthenticated users are redirected to `/login/`.

---

## Phase 2 — Admin creates student accounts

**Goal:** Feature #2.

### Implementation steps

1. Add `StudentProfile` model in `portal/models.py`:
   - `user = OneToOneField(User)`
   - `student_id = CharField` (optional)
   - `created_by = ForeignKey(User)`
   - `created_at = DateTimeField(auto_now_add=True)`
2. Run `makemigrations` and `migrate`.
3. Create `StudentCreateForm` in `portal/forms.py` (username, email, first_name, password).
4. Create `admin_views.py` views:
   - `students_list` — all users in Student group
   - `student_create` — on POST: create User, set password, add to Student group, create `StudentProfile`, flash message
5. Create templates `admin/student_create.html`, `admin/students_list.html`.
6. Update `partials/_navbar.html` with Admin links: Students, Proposals (later), Projects (later).

### Exit criteria

- Admin creates a student account; that user logs in and lands on the student dashboard only.

---

## Phase 3 — Proposal submit and approve/reject

**Goal:** Features #3 and #4.

### Implementation steps

1. Add `Proposal` model:
   - FK to `StudentProfile`
   - `title`, `description`, `status` (default `pending`)
   - `submitted_at`, `reviewed_by`, `reviewed_at`, `admin_note`
2. Add `Project` model:
   - `OneToOneField(Proposal)`
   - `status` (`active` / `completed`)
   - `progress_percent` (default 0)
3. Migrate database.
4. Create `ProposalForm` in `forms.py`.
5. Student views:
   - `proposal_view` — if no pending proposal, show form; else show `proposal_status.html`
   - Block new submission while `status=pending`
6. Admin views:
   - `proposals_list` — table of proposals; filter pending
   - `proposal_review` — detail + POST actions `approve` / `reject`
7. On **approve**: set proposal `approved`, create `Project` with `active` and `progress_percent=0`.
8. On **reject**: set `rejected`, save `admin_note`; student may submit a new proposal.

### Exit criteria

- Full proposal lifecycle works end-to-end without tasks yet.

---

## Phase 4 — In-app notifications

**Goal:** Feature #5.

### Implementation steps

1. Add `Notification` model: `user`, `message`, `link`, `is_read`, `created_at`.
2. Migrate database.
3. Create `portal/services/notifications.py`:
   ```python
   def notify(user, message, link=None):
       Notification.objects.create(...)
   ```
4. Hook notifications:
   - Student submits proposal → notify Admin user(s)
   - Admin approves → notify student
   - Admin rejects → notify student
   - (Phase 8) Admin submits feedback → notify student
5. Create `partials/_notifications.html` — unread badge count in navbar.
6. Create `student/notifications.html` — list notifications; mark as read on view or click.
7. Optional: `static/js/notifications.js` — AJAX mark-as-read.

### Exit criteria

- Student sees approval/rejection in notifications.
- Admin sees alert when a new proposal is submitted.

---

## Phase 5 — Tasks and deadlines

**Goal:** Features #6 and #7.

### Implementation steps

1. Add `Task` model: `project`, `title`, `description`, `deadline`, `is_completed`, `completed_at`.
2. Migrate database.
3. Create `TaskForm` with validation: `deadline >= today`.
4. Student view `project.html`:
   - Accessible only if student has an approved proposal / active project
   - List tasks with deadline and completion status
   - Form to add new task
   - Button or checkbox to toggle `is_completed` (set `completed_at` when true)
   - Optional: edit/delete task
5. Enforce ownership: queryset filtered to `request.user` student profile’s project.

### Exit criteria

- Approved student can add multiple tasks with deadlines and mark them completed.

---

## Phase 6 — Progress bar and admin progress view

**Goal:** Features #8 and #9.

### Implementation steps

1. Create `portal/services/progress.py`:
   - `update_project_progress(project)` — count completed vs total tasks; save `progress_percent`
   - If `progress_percent == 100`, set `project.status = 'completed'`
2. Call `update_project_progress` after every task completion toggle in student view.
3. Create `partials/_progress_bar.html`:
   - Bootstrap `progress` component with `width: {{ project.progress_percent }}%`
4. Include progress bar on `student/project.html` and `admin/project_detail.html`.
5. Optional: `static/js/progress.js` — update bar width without full page reload if using fetch.
6. Admin `project_detail.html` — student info, proposal title, task table, progress bar.

### Exit criteria

- Progress bar updates when tasks are marked complete.
- Admin sees per-project progress and task breakdown.

---

## Phase 7 — Multi-student admin dashboard

**Goal:** Feature #11.

### Implementation steps

1. Create `admin/projects_overview.html`:
   - Table or cards: student name, proposal title, `progress_percent`, status, last task activity
   - Link each row to `project_detail`
2. Update `admin/dashboard.html` with KPI cards:
   - Pending proposals count
   - Active projects count
   - Completed projects count
3. Optional stretch: filter by `active` / `completed`; search by student name.

### Exit criteria

- Admin sees all students’ projects and progress on one screen.

---

## Phase 8 — Completion, feedback, and polish

**Goal:** Feature #10 and project hardening.

### Implementation steps

1. Add `Feedback` model: `project`, `admin`, `comment`, `rating` (optional 1–5), `created_at`; `UniqueConstraint` on `project`.
2. Migrate database.
3. Admin `feedback_form.html` — only when `project.status == completed` and no feedback yet.
4. On save: `notify(student_user, ...)` with link to dashboard.
5. Student `dashboard.html` — show feedback section when feedback exists (read-only).
6. Use Django `messages` framework across all forms.
7. Register all models in `portal/admin.py` for debugging.
8. Write `README.md`:
   - Prerequisites (Python, Supabase)
   - `.env` setup
   - `pip install`, `migrate`, `create_admin`, `runserver`
9. Run manual test checklist (below).

### Exit criteria

- End-to-end: create student → proposal → approve → tasks → 100% → feedback → student notified.

---

## Reference: database settings (Phase 0)

```python
# config/settings.py
from decouple import config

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
```

---

## Manual test checklist

| Step | Action | Expected result |
|------|--------|-----------------|
| 1 | Run `create_admin.py`; log in as Admin | Admin dashboard loads |
| 2 | Create student account; log in as Student (separate browser) | Student dashboard loads |
| 3 | Submit proposal | Admin sees pending proposal + notification |
| 4 | Reject proposal with note | Student notified; can submit again |
| 5 | Approve proposal | Student sees project area; `Project` created |
| 6 | Add 3 tasks; complete 1 | Progress bar shows ~33% |
| 7 | Complete all tasks | Project status `completed`; progress 100% |
| 8 | Admin submits feedback | Student sees feedback + notification |

---

## Phase checklist (tracking)

- [ ] Phase 0 — Environment and scaffold
- [ ] Phase 1 — Authentication and roles
- [x] Phase 2 — Admin creates student accounts
- [x] Phase 3 — Proposal submit and approve/reject
- [x] Phase 4 — In-app notifications
- [x] Phase 5 — Tasks and deadlines
- [x] Phase 6 — Progress bar and admin progress view
- [x] Phase 7 — Multi-student admin dashboard
- [x] Phase 8 — Completion, feedback, and polish

---

## Optional later enhancements

- Email notifications (Django `send_mail`)
- File uploads on proposals (`media/`)
- Password reset flow
- Deployment (Render / Railway + Supabase production DB)
- API layer (Django REST Framework) — only if mobile or SPA is needed later
