from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from .models import Student , Contact , LoginHistory ,Blog , Comment , Profile , BlogLike
from .forms import StudentForm, RegisterForm , ContactForm ,ForgotPasswordForm , ResetPasswordForm ,BlogForm , CommentForm 
from django.urls import reverse
from django.core.paginator import Paginator
from django.http import JsonResponse, Http404
from .helpers import get_role, is_teacher, get_teacher_of, get_allowed_blogs

def home(request):
    return render(request, "home.html")
def register_user(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            username = form.cleaned_data["username"]
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]
            role = form.cleaned_data["role"]          # teacher or student

            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
                return render(request, "accounts/register.html", {"form": form})

            # ------------------ TEACHER REGISTRATION ------------------
            if role == "teacher":

                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password
                )

                # save the role
                Profile.objects.create(user=user, role="teacher")

                messages.success(request, "Teacher Registration Successful. Please Login.")
                return redirect("login")

            # ------------------ STUDENT REGISTRATION ------------------
            # The student must already be added by a teacher with this email.
            student = Student.objects.filter(email=email).first()

            if student is None:
                messages.error(
                    request,
                    "This email is not registered by any teacher."
                )
                return render(request, "accounts/register.html", {"form": form})

            if student.user is not None:
                messages.error(request, "This student email is already registered.")
                return render(request, "accounts/register.html", {"form": form})

            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )

            Profile.objects.create(user=user, role="student")

            # link the User to the Student row added by the teacher.
            # student.teacher is NOT changed, so the student stays with
            # the same teacher and cannot choose another teacher.
            student.user = user
            student.username = username
            student.save()

            messages.success(
                request,
                "Registration Successful. Please Login."
            )

            return redirect("login")

    else:
        form = RegisterForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )
def login_user(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        print("Login button clicked")
        user = authenticate(
            request,
            username=username,
            password=password
        )
        if user is not None:
            print("User Found:", user.username)
            login(request, user)
            print("Logged In")
            history = LoginHistory.objects.create(user=user)
            print("Saved Login History ID:", history.id)
            # send the user to the correct dashboard
            if get_role(user) == "student":
                return redirect("student_dashboard")
            return redirect("dashboard")
        else:
            print("Invalid Login")
        messages.error(request, "Invalid Username or Password")
    return render(request, "accounts/login.html")

def forgot_password(request):
    if request.method == "POST":
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():         
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            try:
                user = User.objects.get(username = username , email = email)
                return redirect("reset_password", user_id = user.id)
            except User.DoesNotExist:
                messages.error(request, "Username or Email is incorrect.")
    else:
        form = ForgotPasswordForm()
    return render(request, "accounts/forgot_password.html", {"form": form})   

def reset_password(request, user_id):
    user = User.objects.get(id=user_id)
    if request.method == "POST":
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            password1 = form.cleaned_data["password1"]
            password2 = form.cleaned_data["password2"]
            if password1 == password2:
                user.set_password(password1)
                user.save()
                LoginHistory.objects.filter(user=user, is_logged_in=True).update(is_logged_in=False)
                logout(request)
                messages.success( request, "Password Changed Successfully. Please Login Again.")
                return redirect("login")
            else:
                messages.error(request,"Passwords do not match.")
    else:
        form = ResetPasswordForm()
    return render(request, "accounts/reset_password.html",{"form": form}
    )
def logout_user(request):
    if request.user.is_authenticated:
        LoginHistory.objects.filter(
            user=request.user,
            is_logged_in=True
        ).update(
            is_logged_in=False
        )
    logout(request)
    return redirect("home")

@login_required(login_url="login")
def dashboard(request):
    # a student should not open the teacher dashboard
    if not is_teacher(request.user):
        return redirect("student_dashboard")

    students = Student.objects.filter(teacher=request.user).order_by("-id")
    blogs = Blog.objects.filter(user=request.user).order_by("-id")

    context = {
        "total_students": students.count(),
        "recent_students": students[:5],
        "total_blogs": blogs.count(),
        "recent_blogs": blogs[:5],
    }
    return render(request,"dashboard.html",context)
    
@login_required(login_url="login")
def add_student(request):
    if not is_teacher(request.user):
        raise Http404("Not allowed")

    if request.method == "POST":
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save(commit=False)
            student.teacher = request.user
            student.save()
            messages.success(request,"Student Added Successfully.")
            return redirect("student_list")
        else:
            print(form.errors)
    else:
        form = StudentForm()
    return render(request,"students/add.html", {"form": form})

@login_required(login_url="login")
def student_list(request):
    if not is_teacher(request.user):
        raise Http404("Not allowed")

    # only this teacher's students
    students = Student.objects.filter(teacher=request.user).order_by("-id")

    # the search box in the template uses name="search"
    search = request.GET.get("search")
    course = request.GET.get("course")
    gender = request.GET.get("gender")

    if search:
        students = students.filter(Q(name__icontains=search))
    if course:
        students = students.filter(course=course)
    if gender:
        students = students.filter(gender=gender)

    total_students = students.count()

    # simple Django pagination : 10 students per page
    paginator = Paginator(students, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    courses = Student.objects.filter(teacher=request.user).values_list("course", flat=True).distinct()

    # keep the search / filter values in the pagination links
    querystring = ""
    if search:
        querystring = querystring + "search=" + search + "&"
    if course:
        querystring = querystring + "course=" + course + "&"
    if gender:
        querystring = querystring + "gender=" + gender + "&"
    querystring = querystring.rstrip("&")

    context = {
        "students": page_obj,          # page_obj can be looped like a list
        "page_obj": page_obj,
        "courses": courses,
        "search": search,
        "selected_course": course,
        "selected_gender": gender,
        "total_students": total_students,
        "querystring": querystring,
    }
    return render(request, "students/list.html", context)

@login_required(login_url="login")
def update_student(request, id):
    student = get_object_or_404(Student, id=id, teacher=request.user)

    if request.method == "POST":
        form = StudentForm(request.POST, instance=student)

        if form.is_valid():
            form.save()
            messages.success(request, "Student Updated Successfully.")
            return redirect("student_list")
        else:
            print(form.errors)   # <-- ADD THIS

    else:
        form = StudentForm(instance=student)

    return render(request, "students/update.html", {"form": form})

@login_required(login_url="login")
def delete_student(request, id):
    student = get_object_or_404(Student,id=id,teacher=request.user)
    if request.method == "POST":
        student.delete()
        messages.success(request,"Student Deleted Successfully.")
        return redirect("student_list")
    return render(request,"students/delete.html",{"student": student})

@login_required(login_url="login")
def contact_list(request, student_id):
    student = get_object_or_404(Student,id=student_id,teacher=request.user)
    contacts = Contact.objects.filter(student=student)
    return render( request,"contacts/list.html",{"student": student,"contacts": contacts})

@login_required(login_url="login")
def add_contact(request, student_id):
    student = get_object_or_404(Student,id=student_id,teacher=request.user)
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.student = student
            contact.save()
            return redirect("contact_list",student_id=student.id)
    else:
        form = ContactForm()
    return render(request,"contacts/add.html",{"form": form,"student": student})

@login_required(login_url="login")
def edit_contact(request, id):
    # only the teacher of that student can edit the contact
    contact = get_object_or_404(Contact, id=id, student__teacher=request.user)
    if request.method == "POST":
        form = ContactForm(request.POST,instance=contact)
        if form.is_valid():
            form.save()
            return redirect("contact_list",student_id=contact.student.id)
    else:
        form = ContactForm(instance=contact)
    return render(request,"contacts/update.html",{"form": form})

@login_required(login_url="login")
def delete_contact(request, id):
    contact = get_object_or_404(Contact, id=id, student__teacher=request.user)
    student_id = contact.student.id
    if request.method == "POST":
        contact.delete()
        return redirect("contact_list",student_id=student_id)
    return render(request,"contacts/delete.html",{"contact": contact})

@login_required(login_url="login")
def all_contacts(request):
    students = Student.objects.filter(teacher=request.user)
    return render(request,"contacts/all_contacts.html",{"students": students})

@login_required(login_url="login")
def teacher_list(request):
    # Only an admin (staff / superuser) may see the list of all teachers.
    if not (request.user.is_staff or request.user.is_superuser):
        return redirect("student_dashboard" if get_role(request.user) == "student" else "dashboard")
    teachers = User.objects.all()
    return render(request,"teachers/list.html",{"teachers": teachers})

@login_required(login_url="login")
def profile(request):
    role = get_role(request.user)
    student = Student.objects.filter(user=request.user).first()
    return render(request, "accounts/profile.html", {"role": role, "student": student})

@login_required(login_url="login")
def blog_list(request):
    # a teacher sees his own blogs, a student sees his teacher's blogs
    blogs = get_allowed_blogs(request.user).order_by("-id")

    # pagination : 5 notices per page
    paginator = Paginator(blogs, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    # ids of blogs already liked by this user (used to show Liked / Like)
    liked_ids = list(
        BlogLike.objects.filter(user=request.user).values_list("blog_id", flat=True)
    )

    context = {
        "blogs": page_obj,
        "page_obj": page_obj,
        "liked_ids": liked_ids,
        "is_teacher": is_teacher(request.user),
    }
    return render(request, "blog/list.html", context)


@login_required(login_url="login")
def create_blog(request):
    # only a teacher can create a notice
    if not is_teacher(request.user):
        raise Http404("Not allowed")

    if request.method == "POST":
        form = BlogForm(request.POST)
        if form.is_valid():
            blog = form.save(commit=False)
            blog.user = request.user      # author is always the logged in teacher
            blog.save()
            messages.success(request, "Notice Posted Successfully.")
            return redirect("blog")
    else:
        form = BlogForm()

    return render(request, "blog/create.html", {"form": form})


def get_blog_or_404(request, blog_id):
    """Return the blog only if the logged in user is allowed to see it."""
    blog = get_allowed_blogs(request.user).filter(id=blog_id).first()
    if blog is None:
        raise Http404("Blog not found")
    return blog


@login_required(login_url="login")
def add_comment(request, id):
    blog = get_blog_or_404(request, id)

    if request.method == "POST":
        form = CommentForm(request.POST)

        if form.is_valid():
            comment = form.save(commit=False)
            comment.blog = blog
            comment.user = request.user   # author is the logged in user
            comment.save()

            # if the request came from jQuery AJAX we answer with JSON
            if request.headers.get("x-requested-with") == "XMLHttpRequest":
                return JsonResponse({
                    "success": True,
                    "username": request.user.username,
                    "comment": comment.comment,
                    "created_at": comment.created_at.strftime("%d %b %Y %H:%M"),
                    "total_comments": blog.comments.count(),
                })

    return redirect("blog")


@login_required(login_url="login")
def toggle_like(request, id):
    """Like / Unlike a blog using jQuery AJAX."""
    blog = get_blog_or_404(request, id)

    if request.method != "POST":
        raise Http404("Only POST allowed")

    like = BlogLike.objects.filter(blog=blog, user=request.user).first()

    if like:
        like.delete()
        liked = False
    else:
        BlogLike.objects.create(blog=blog, user=request.user)
        liked = True

    return JsonResponse({
        "liked": liked,
        "total_likes": blog.likes.count(),
    })


@login_required(login_url="login")
def student_dashboard(request):
    # the Student row linked to this user
    student = get_object_or_404(Student, user=request.user)

    blogs = Blog.objects.filter(user=student.teacher).order_by("-id")

    paginator = Paginator(blogs, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    liked_ids = list(
        BlogLike.objects.filter(user=request.user).values_list("blog_id", flat=True)
    )

    return render(
        request,
        "students/students_dashboard.html",
        {
            "student": student,
            "blogs": page_obj,
            "page_obj": page_obj,
            "liked_ids": liked_ids,
        }
    )
