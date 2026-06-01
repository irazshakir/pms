"""Role-based access decorators."""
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
