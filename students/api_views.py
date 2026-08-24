# Basic DRF API views.
# They use the same permission rules as the normal Django views:
# a user can only see data of his own teacher / his own students.

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Student, Comment, BlogLike
from .serializers import (
    StudentSerializer,
    BlogSerializer,
    CommentSerializer,
    BlogLikeSerializer,
)
from .helpers import is_teacher, get_teacher_of, get_allowed_blogs


class StudentListAPI(APIView):
    """GET /api/students/  -> students of the logged in teacher only."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        if is_teacher(request.user):
            students = Student.objects.filter(teacher=request.user)
        else:
            # a student can only see his own record
            students = Student.objects.filter(user=request.user)

        serializer = StudentSerializer(students.order_by("-id"), many=True)
        return Response(serializer.data)


class BlogListAPI(APIView):
    """GET /api/blogs/  -> only blogs of the user's own classroom."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        blogs = get_allowed_blogs(request.user).order_by("-id")
        serializer = BlogSerializer(blogs, many=True)
        return Response(serializer.data)


class CommentListAPI(APIView):
    """GET /api/comments/  -> comments on allowed blogs only."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        allowed_blogs = get_allowed_blogs(request.user)
        comments = Comment.objects.filter(blog__in=allowed_blogs).order_by("-id")
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)


class LikeListAPI(APIView):
    """GET /api/likes/  -> likes on allowed blogs only."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        allowed_blogs = get_allowed_blogs(request.user)
        likes = BlogLike.objects.filter(blog__in=allowed_blogs).order_by("-id")
        serializer = BlogLikeSerializer(likes, many=True)
        return Response(serializer.data)
