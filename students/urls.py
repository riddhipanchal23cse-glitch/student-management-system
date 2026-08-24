from django.urls import path, include
from . import views
from . import admin_views
urlpatterns = [
    path("", views.home, name="home"),
    path("login/", views.login_user, name="login"),
    path("register/", views.register_user, name="register"),
    path("forgot-password/",views.forgot_password,name="forgot_password"),
    path("reset-password/<int:user_id>/",views.reset_password,name="reset_password",),
    path("logout/", views.logout_user, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("students/", views.student_list, name="student_list"),
    path("students/add/", views.add_student, name="add_student"),
    path("student-dashboard/", views.student_dashboard, name="student_dashboard"),
    path("update/<int:id>/", views.update_student, name="update_student"),
    path("delete/<int:id>/", views.delete_student, name="delete_student"),
    path("students/<int:student_id>/contacts/", views.contact_list, name="contact_list"),
    path("students/<int:student_id>/contacts/add/", views.add_contact, name="add_contact"),
    path("contacts/edit/<int:id>/", views.edit_contact, name="edit_contact"),
    path("contacts/delete/<int:id>/", views.delete_contact, name="delete_contact"),
    path("contacts/", views.all_contacts, name="all_contacts"),
    path("teachers/", views.teacher_list, name="teacher_list"),
    path("blog/",views.blog_list, name="blog"),
    path("blog/add/",views.create_blog, name="create_blog"),
    path ("blog/comment/<int:id>/",views.add_comment, name="add_comment"),
    # AJAX : like / unlike a blog
    path("blog/like/<int:id>/", views.toggle_like, name="toggle_like"),
    path("profile/", views.profile, name="profile"),

    # ---------- SEPARATE ADMIN PANEL (staff / superuser only) ----------
    path("admin-login/", admin_views.admin_login, name="admin_login"),
    path("admin-logout/", admin_views.admin_logout, name="admin_logout"),
    path("admin-dashboard/", admin_views.admin_dashboard, name="admin_dashboard"),
    path("admin-teachers/", admin_views.admin_teachers, name="admin_teachers"),
    path("admin-teacher/<int:teacher_id>/students/", admin_views.admin_teacher_students, name="admin_teacher_students"),
    # basic DRF APIs
    path("api/", include("students.api_urls")),
]