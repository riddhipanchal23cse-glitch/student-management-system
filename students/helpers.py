# Small helper functions used by views and APIs.
# Keeping them here avoids writing the same logic again and again.

from .models import Student, Profile, Blog


def get_role(user):
    """Return 'teacher' or 'student' for the given user."""
    # If the user has a Profile, use the role saved there.
    profile = Profile.objects.filter(user=user).first()
    if profile:
        return profile.role

    # Old users (created before the Profile model) :
    # if a Student row is linked to them they are a student, else teacher.
    if Student.objects.filter(user=user).exists():
        return "student"

    return "teacher"


def is_teacher(user):
    return get_role(user) == "teacher"


def get_teacher_of(user):
    """
    Return the teacher User for any logged in user.
    - Teacher  -> himself / herself
    - Student  -> the teacher who added him / her
    """
    if is_teacher(user):
        return user

    student = Student.objects.filter(user=user).first()
    if student:
        return student.teacher

    return None


def get_allowed_blogs(user):
    """Blogs that this user is allowed to see (only his classroom)."""
    teacher = get_teacher_of(user)
    if teacher is None:
        return Blog.objects.none()

    return Blog.objects.filter(user=teacher)
