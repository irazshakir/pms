from django.contrib import admin

from portal.models import Feedback, Notification, Project, Proposal, StudentProfile, Task


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "student_id", "created_by", "created_at")
    search_fields = ("user__username", "user__email", "student_id")
    readonly_fields = ("created_at",)


@admin.register(Proposal)
class ProposalAdmin(admin.ModelAdmin):
    list_display = ("title", "student", "status", "submitted_at", "reviewed_by")
    list_filter = ("status",)
    search_fields = ("title", "student__user__username")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("proposal", "status", "progress_percent")
    list_filter = ("status",)


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("project", "admin", "rating", "created_at")
    search_fields = ("project__proposal__title", "comment")


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "project", "deadline", "is_completed", "completed_at")
    list_filter = ("is_completed",)
    search_fields = ("title", "project__proposal__title")


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("user", "message", "is_read", "created_at")
    list_filter = ("is_read",)
    search_fields = ("message", "user__username")
