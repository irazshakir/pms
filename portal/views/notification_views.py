"""Notification list and mark-as-read views."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from portal.models import Notification
from portal.services.notifications import get_unread_count, mark_all_read


def _notifications_redirect(request):
    if request.user.groups.filter(name="Admin").exists():
        return redirect("portal:admin_notifications")
    if request.user.groups.filter(name="Student").exists():
        return redirect("portal:student_notifications")
    return redirect("portal:login")


@login_required
def notifications_list(request):
    """Shared handler; template path set by wrapper views."""
    if request.method == "POST" and request.POST.get("action") == "mark_all_read":
        count = mark_all_read(request.user)
        messages.success(request, f"Marked {count} notification(s) as read.")
        return _notifications_redirect(request)

    notifications = Notification.objects.filter(user=request.user).order_by(
        "-created_at"
    )[:100]
    unread_count = get_unread_count(request.user)

    return render(
        request,
        "notifications/list.html",
        {
            "notifications": notifications,
            "unread_count": unread_count,
        },
    )


@login_required
@require_POST
def mark_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save(update_fields=["is_read"])

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse(
            {"ok": True, "unread_count": get_unread_count(request.user)}
        )

    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER")
    if next_url:
        return redirect(next_url)
    return _notifications_redirect(request)
