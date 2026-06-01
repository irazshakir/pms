"""Template context processors."""
from portal.services.notifications import get_recent_notifications, get_unread_count


def portal_roles(request):
    if not request.user.is_authenticated:
        return {
            "is_portal_admin": False,
            "is_portal_student": False,
            "unread_notification_count": 0,
            "recent_notifications": [],
        }
    group_names = set(request.user.groups.values_list("name", flat=True))
    return {
        "is_portal_admin": "Admin" in group_names,
        "is_portal_student": "Student" in group_names,
        "unread_notification_count": get_unread_count(request.user),
        "recent_notifications": get_recent_notifications(request.user),
    }
