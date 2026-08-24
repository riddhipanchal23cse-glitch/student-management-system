from django.contrib import admin
from django.contrib.auth.models import User
from .models import Student, Contact , LoginHistory

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "teacher",
        "course",
        "phone",
    )

@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "student",
        "name",
        "relationship",
        "phone",
    )
@admin.register(LoginHistory)
class LoginHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "login_time",
        "logout_time",
        "is_logged_in",
    )