from django.db import models
from django.contrib.auth.models import User
class Student(models.Model):
    user = models.OneToOneField(
    User,
    on_delete=models.CASCADE,
    null=True,
    blank=True
)
    teacher = models.ForeignKey( User, on_delete=models.CASCADE, related_name="students",null=True, blank=True)
    email = models.EmailField(
        unique=True , null = True, blank = True
    )
    username = models.CharField( max_length=50, unique=True , null = True, blank = True)

    GENDER_CHOICES = [
        ("Male", "Male"),
        ("Female", "Female"),
        ("Other", "Other"),
    ]
    COURSE_CHOICES = [
    ("Computer Engineering", "Computer Engineering"),
    ("Information Technology", "Information Technology"),
    ("Computer Science", "Computer Science"),
    ("Artificial Intelligence", "Artificial Intelligence"),
    ("Artificial Intelligence & Data Science", "Artificial Intelligence & Data Science"),
    ("Data Science", "Data Science"),
    ("Cyber Security", "Cyber Security"),
    ("Mechanical Engineering", "Mechanical Engineering"),
    ("Civil Engineering", "Civil Engineering"),
    ("Electrical Engineering", "Electrical Engineering"),
    ("Electronics & Communication", "Electronics & Communication"),
    ("Chemical Engineering", "Chemical Engineering"),
    ("Automobile Engineering", "Automobile Engineering"),
    ("Mechatronics Engineering", "Mechatronics Engineering"),
]
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)

    course = models.CharField( max_length=100, choices=COURSE_CHOICES)
    gender = models.CharField( max_length=10, choices=GENDER_CHOICES, default="Male")
    address = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return self.name

class Contact(models.Model):
    student = models.ForeignKey(Student,on_delete=models.CASCADE, related_name="contacts")
    name = models.CharField(max_length=100)
    relationship = models.CharField(max_length=50)
    phone = models.CharField(max_length=15)
    def __str__(self):
        return self.name

class LoginHistory(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    login_time = models.DateTimeField(
        auto_now_add=True
    )

    logout_time = models.DateTimeField(
        null=True,
        blank=True
    )

    is_logged_in = models.BooleanField(
        default=True
    )

    def __str__(self):
        return self.user.username
class Blog(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    title = models.CharField(
        max_length=200
    )

    content = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )


    def __str__(self):
        return self.title
    
class Comment(models.Model):

    blog = models.ForeignKey(
        Blog,
        on_delete=models.CASCADE,
        related_name="comments"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    comment = models.TextField()
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    def __str__(self):
        return self.user.username

# ---------------------------------------------------------------
# NEW: Simple role system (Teacher / Student)
# Every User gets one Profile row that stores the role.
# ---------------------------------------------------------------
class Profile(models.Model):

    ROLE_CHOICES = [
        ("teacher", "Teacher"),
        ("student", "Student"),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default="teacher"
    )

    def __str__(self):
        return self.user.username + " - " + self.role


# ---------------------------------------------------------------
# NEW: Like on a blog / notice.
# unique_together makes sure one user can like one blog only once.
# ---------------------------------------------------------------
class BlogLike(models.Model):

    blog = models.ForeignKey(
        Blog,
        on_delete=models.CASCADE,
        related_name="likes"
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("blog", "user")

    def __str__(self):
        return self.user.username + " liked " + self.blog.title
