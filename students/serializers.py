# Simple DRF serializers (they convert model objects into JSON)

from rest_framework import serializers
from .models import Student, Blog, Comment, BlogLike


class StudentSerializer(serializers.ModelSerializer):

    teacher_name = serializers.CharField(source="teacher.username", read_only=True)

    class Meta:
        model = Student
        fields = ["id", "name", "email", "phone", "course", "gender", "teacher_name"]


class CommentSerializer(serializers.ModelSerializer):

    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "blog", "username", "comment", "created_at"]


class BlogSerializer(serializers.ModelSerializer):

    author = serializers.CharField(source="user.username", read_only=True)
    total_likes = serializers.SerializerMethodField()
    total_comments = serializers.SerializerMethodField()

    class Meta:
        model = Blog
        fields = ["id", "title", "content", "author", "created_at",
                  "total_likes", "total_comments"]

    def get_total_likes(self, blog):
        return blog.likes.count()

    def get_total_comments(self, blog):
        return blog.comments.count()


class BlogLikeSerializer(serializers.ModelSerializer):

    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = BlogLike
        fields = ["id", "blog", "username", "created_at"]
