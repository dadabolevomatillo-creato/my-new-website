from django.urls import path

from . import views

app_name = "videos"

urlpatterns = [
    path("", views.home, name="home"),
    path("watch/<int:pk>/", views.watch_video, name="watch_video"),
    path("upload/", views.upload_video, name="upload_video"),
    path("video/<int:pk>/delete/", views.delete_video, name="delete_video"),
    path("video/<int:pk>/like/", views.toggle_like, name="toggle_like"),
    path("video/<int:pk>/comment/", views.add_comment, name="add_comment"),
    path("channel/create/", views.create_channel, name="create_channel"),
    path("channel/edit/", views.edit_channel, name="edit_channel"),
    path("channel/me/", views.my_channel, name="my_channel"),
    path("channels/", views.channel_list, name="channel_list"),
    path("channel/<int:pk>/", views.channel_detail, name="channel_detail"),
    path("liked/", views.liked_videos, name="liked_videos"),
]
