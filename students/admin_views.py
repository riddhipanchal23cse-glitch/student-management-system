# ---------------------------------------------------------------
# COMPLETELY SEPARATE ADMIN PANEL
#
# - Has its own login page   :  /admin-login/
# - Has its own dashboard    :  /admin-dashboard/
# - Only Django staff / superuser accounts can enter.
# - Teachers and Students can NEVER reach these pages, even by
#   typing the URL manually (they get a 403 / redirect).
# ---------------------------------------------------------------

from functools import wraps

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.exceptions import PermissionDenied

from .models import Student, LoginHistory
from .helpers import get_role

# session key used to mark a session that was created from /admin-login/
ADMIN_SESSION_KEY = "is_admin_session"


def is_admin_user(user):
    """Only an active Django staff / superuser account is an admin."""
    return (
        user.is_authenticated
        and user.is_active
        and (user.is_staff or user.is_superuser)
        and get_role(user) != "student"
    )


def admin_required(view_func):
    """
    Backend level protection for EVERY admin url.

    - not logged in                  -> admin login page
    - logged in but not staff/admin  -> 403 PermissionDenied
    - staff but not logged in via the admin login page -> admin login page
    """

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        user = request.user

        if not user.is_authenticated:
            return redirect("admin_login")

        if not is_admin_user(user):
            # A teacher or student manually typed an admin URL.
            raise PermissionDenied("You do not have permission to access the Admin Panel.")

        if not request.session.get(ADMIN_SESSION_KEY):
            messages.error(request, "Please sign in through the Admin Login page.")
            return redirect("admin_login")

        return view_func(request, *args, **kwargs)

    return wrapper


# ----------------------------- AUTH -----------------------------

def admin_login(request):
    """Separate admin login page (independent of teacher / student login)."""
    if is_admin_user(request.user) and request.session.get(ADMIN_SESSION_KEY):
        return redirect("admin_dashboard")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is None:
            messages.error(request, "Invalid Admin Username or Password")
        elif not is_admin_user(user):
            # Teacher / student credentials are rejected here.
            messages.error(request, "This account is not an Admin account.")
        else:
            login(request, user)
            request.session[ADMIN_SESSION_KEY] = True
            LoginHistory.objects.create(user=user)
            return redirect("admin_dashboard")

    return render(request, "adminpanel/login.html")


def admin_logout(request):
    request.session.pop(ADMIN_SESSION_KEY, None)
    logout(request)
    return redirect("admin_login")


# --------------------------- DASHBOARD --------------------------

@admin_required
def admin_dashboard(request):
    """Admin home : list of ALL teachers (name + email + view students)."""
    teachers = [
        u for u in User.objects.all().order_by("username") if get_role(u) == "teacher"
    ]

    return render(
        request,
        "adminpanel/dashboard.html",
        {"teachers": teachers, "total_teachers": len(teachers)},
    )


@admin_required
def admin_teachers(request):
    """Same list, kept on its own url : /admin-teachers/"""
    return admin_dashboard(request)


@admin_required
def admin_teacher_students(request, teacher_id):
    """Show ONLY the students enrolled under the selected teacher."""
    teacher = get_object_or_404(User, id=teacher_id)

    if get_role(teacher) != "teacher":
        raise PermissionDenied("Selected user is not a teacher.")

    students = Student.objects.filter(teacher=teacher).order_by("name")

    return render(
        request,
        "adminpanel/teacher_detail.html",
        {"teacher": teacher, "students": students},
    )
