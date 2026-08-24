from django.urls import path
from . import api_views

urlpatterns = [
    path("students/", api_views.StudentListAPI.as_view(), name="api_students"),
    path("blogs/", api_views.BlogListAPI.as_view(), name="api_blogs"),
    path("comments/", api_views.CommentListAPI.as_view(), name="api_comments"),
    path("likes/", api_views.LikeListAPI.as_view(), name="api_likes"),
]
