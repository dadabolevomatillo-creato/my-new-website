from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator
from django.db import models
from django.db.models import Sum

IMAGE_EXTENSIONS = ["jpg", "jpeg", "png", "webp", "gif"]
VIDEO_EXTENSIONS = ["mp4", "webm", "ogg", "mov", "m4v"]


class Channel(models.Model):
    owner = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="channel",
        verbose_name="Владелец",
    )
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Название канала",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание",
    )
    avatar = models.FileField(
        upload_to="avatars/",
        blank=True,
        null=True,
        validators=[FileExtensionValidator(IMAGE_EXTENSIONS)],
        verbose_name="Аватар",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Канал"
        verbose_name_plural = "Каналы"

    def __str__(self):
        return self.name

    @property
    def total_views(self):
        return self.videos.aggregate(total=Sum("views_count"))["total"] or 0

    @property
    def videos_count(self):
        return self.videos.count()


class Video(models.Model):
    channel = models.ForeignKey(
        Channel,
        on_delete=models.CASCADE,
        related_name="videos",
        verbose_name="Канал",
    )
    title = models.CharField(
        max_length=200,
        verbose_name="Название видео",
    )
    description = models.TextField(
        verbose_name="Описание",
    )
    video_file = models.FileField(
        upload_to="videos/",
        validators=[FileExtensionValidator(VIDEO_EXTENSIONS)],
        verbose_name="Видеофайл",
    )
    thumbnail = models.FileField(
        upload_to="thumbnails/",
        blank=True,
        null=True,
        validators=[FileExtensionValidator(IMAGE_EXTENSIONS)],
        verbose_name="Миниатюра",
    )
    views_count = models.PositiveIntegerField(
        default=0,
        verbose_name="Просмотры",
    )
    likes = models.ManyToManyField(
        User,
        related_name="liked_videos",
        blank=True,
        verbose_name="Лайки",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата загрузки")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Видео"
        verbose_name_plural = "Видео"

    def __str__(self):
        return self.title

    @property
    def likes_count(self):
        return self.likes.count()


class Comment(models.Model):
    video = models.ForeignKey(
        Video,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Видео",
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Автор",
    )
    text = models.TextField(
        max_length=1000,
        verbose_name="Комментарий",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"

    def __str__(self):
        return f"{self.author.username}: {self.text[:40]}"
