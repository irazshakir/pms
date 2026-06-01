"""Portal URL routes."""
from django.urls import path

from portal.views import admin_views, auth_views, notification_views, student_views

app_name = "portal"

urlpatterns = [
    path("", auth_views.home, name="home"),
    path("login/", auth_views.login_view, name="login"),
    path("logout/", auth_views.logout_view, name="logout"),
    # Admin
    path("admin/", admin_views.dashboard, name="admin_dashboard"),
    path("admin/students/", admin_views.students_list, name="students_list"),
    path("admin/students/create/", admin_views.student_create, name="student_create"),
    path("admin/proposals/", admin_views.proposals_list, name="proposals_list"),
    path("admin/proposals/<int:pk>/", admin_views.proposal_review, name="proposal_review"),
    path("admin/projects/", admin_views.projects_overview, name="projects_overview"),
    path("admin/projects/<int:pk>/", admin_views.project_detail, name="project_detail"),
    path("admin/projects/<int:pk>/feedback/", admin_views.feedback_form, name="feedback_form"),
    path("admin/notifications/", notification_views.notifications_list, name="admin_notifications"),
    # Student
    path("student/", student_views.dashboard, name="student_dashboard"),
    path("student/proposal/", student_views.proposal, name="student_proposal"),
    path("student/project/", student_views.project, name="student_project"),
    path("student/tasks/<int:pk>/toggle/", student_views.task_toggle, name="task_toggle"),
    path("student/tasks/<int:pk>/delete/", student_views.task_delete, name="task_delete"),
    path("student/notifications/", notification_views.notifications_list, name="student_notifications"),
    # Shared
    path("notifications/<int:pk>/read/", notification_views.mark_read, name="notification_mark_read"),
]
