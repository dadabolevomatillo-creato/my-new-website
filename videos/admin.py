from django.contrib import admin

from .models import Channel, Comment, Video

admin.site.site_header = "MyTube — Панель администратора"
admin.site.site_title = "MyTube Admin"
admin.site.index_title = "Управление видеоплатформой"


@admin.register(Channel)
class ChannelAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "videos_count_display", "total_views_display", "created_at")
    search_fields = ("name", "owner__username")
    list_select_related = ("owner",)

    @admin.display(description="Видео")
    def videos_count_display(self, obj):
        return obj.videos_count

    @admin.display(description="Всего просмотров")
    def total_views_display(self, obj):
        return obj.total_views


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ("title", "channel", "views_count", "likes_count_display", "created_at")
    list_filter = ("created_at", "channel")
    search_fields = ("title", "description", "channel__name")
    list_select_related = ("channel",)
    readonly_fields = ("created_at",)

    @admin.display(description="Лайки")
    def likes_count_display(self, obj):
        return obj.likes_count


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("author", "video", "short_text", "created_at")
    list_filter = ("created_at",)
    search_fields = ("text", "author__username", "video__title")
    list_select_related = ("author", "video")

    @admin.display(description="Текст")
    def short_text(self, obj):
        return obj.text[:60] + ("..." if len(obj.text) > 60 else "")
