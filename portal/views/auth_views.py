"""Authentication views."""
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
