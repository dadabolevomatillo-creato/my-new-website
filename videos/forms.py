from django import forms

from .models import Channel, Comment, Video


class ChannelForm(forms.ModelForm):
    class Meta:
        model = Channel
        fields = ("name", "description", "avatar")
        labels = {
            "name": "Название канала",
            "description": "Описание канала",
            "avatar": "Аватар канала",
        }
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Например: Tech & Code",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Расскажите зрителям о своём канале...",
                }
            ),
            "avatar": forms.ClearableFileInput(
                attrs={
                    "class": "form-control",
                    "accept": "image/*",
                }
            ),
        }


class VideoUploadForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ("video_file", "title", "description", "thumbnail")
        labels = {
            "video_file": "Video (видеофайл) *",
            "title": "Title (название видео) *",
            "description": "Description (описание) *",
            "thumbnail": "Миниатюра / обложка (необязательно)",
        }
        widgets = {
            "video_file": forms.ClearableFileInput(
                attrs={
                    "class": "form-control",
                    "accept": "video/*",
                    "required": True,
                }
            ),
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Введите название видео",
                    "required": True,
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Добавьте описание видео...",
                    "required": True,
                }
            ),
            "thumbnail": forms.ClearableFileInput(
                attrs={
                    "class": "form-control",
                    "accept": "image/*",
                }
            ),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("text",)
        labels = {"text": ""}
        widgets = {
            "text": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 2,
                    "placeholder": "Введите комментарий...",
                }
            )
        }
