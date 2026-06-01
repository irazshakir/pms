"""In-app notification helpers."""
from django.contrib.auth import get_user_model
from django.urls import reverse

from portal.models import Notification

User = get_user_model()


def notify(user, message, link=""):
    """Create a notification for a single user."""
    return Notification.objects.create(
        user=user,
        message=message,
        link=link or "",
    )


def notify_admins(message, link=""):
    """Notify all users in the Admin group."""
    admins = User.objects.filter(groups__name="Admin").distinct()
    return [notify(admin, message, link) for admin in admins]


def get_unread_count(user):
    if not user.is_authenticated:
        return 0
    return Notification.objects.filter(user=user, is_read=False).count()


def get_recent_notifications(user, limit=5):
    if not user.is_authenticated:
        return Notification.objects.none()
    return Notification.objects.filter(user=user).order_by("-created_at")[:limit]


def mark_notification_read(notification_id, user):
    updated = Notification.objects.filter(pk=notification_id, user=user).update(
        is_read=True
    )
    return updated > 0


def mark_all_read(user):
    return Notification.objects.filter(user=user, is_read=False).update(is_read=True)


def notify_proposal_submitted(proposal):
    student_name = proposal.student.user.username
    link = reverse("portal:proposal_review", kwargs={"pk": proposal.pk})
    notify_admins(
        f'New proposal submitted by {student_name}: "{proposal.title}"',
        link=link,
    )


def notify_proposal_approved(proposal):
    link = reverse("portal:student_proposal")
    notify(
        proposal.student.user,
        f'Your proposal "{proposal.title}" was approved. You can start your project.',
        link=link,
    )


def notify_proposal_rejected(proposal):
    link = reverse("portal:student_proposal")
    notify(
        proposal.student.user,
        f'Your proposal "{proposal.title}" was rejected. Review feedback and resubmit.',
        link=link,
    )


def notify_feedback_submitted(project, admin_username, feedback=None):
    student = project.proposal.student.user
    link = reverse("portal:student_dashboard")
    rating_text = ""
    if feedback and feedback.rating:
        rating_text = f" (Rating: {feedback.rating}/5)"
    notify(
        student,
        f'Admin {admin_username} submitted feedback on your completed project "{project.proposal.title}"{rating_text}.',
        link=link,
    )
