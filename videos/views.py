from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F, Q
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import ChannelForm, CommentForm, VideoUploadForm
from .models import Channel, Video


def home(request):
    query = request.GET.get("q", "").strip()
    sort = request.GET.get("sort", "latest")

    videos = Video.objects.select_related("channel", "channel__owner")
    if query:
        videos = videos.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(channel__name__icontains=query)
        )

    if sort == "popular":
        videos = videos.order_by("-views_count", "-created_at")
    else:
        sort = "latest"
        videos = videos.order_by("-created_at")

    return render(
        request,
        "videos/home.html",
        {
            "videos": videos,
            "query": query,
            "sort": sort,
        },
    )


def watch_video(request, pk):
    video = get_object_or_404(
        Video.objects.select_related("channel", "channel__owner"),
        pk=pk,
    )
    Video.objects.filter(pk=video.pk).update(views_count=F("views_count") + 1)
    video.refresh_from_db()

    is_liked = (
        request.user.is_authenticated
        and video.likes.filter(pk=request.user.pk).exists()
    )
    comments = video.comments.select_related("author", "author__channel")
    related_videos = (
        Video.objects.select_related("channel").exclude(pk=video.pk)[:8]
    )

    return render(
        request,
        "videos/watch.html",
        {
            "video": video,
            "is_liked": is_liked,
            "comments": comments,
            "comment_form": CommentForm(),
            "related_videos": related_videos,
        },
    )


@login_required
def upload_video(request):
    channel = Channel.objects.filter(owner=request.user).first()
    if channel is None:
        messages.warning(
            request,
            "Сначала создайте свой канал, чтобы загружать видео.",
        )
        return redirect(f"{reverse('videos:create_channel')}?next={reverse('videos:upload_video')}")

    if request.method == "POST":
        form = VideoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            video = form.save(commit=False)
            video.channel = channel
            video.save()
            messages.success(request, "Видео успешно загружено!")
            return redirect("videos:watch_video", pk=video.pk)
    else:
        form = VideoUploadForm()

    return render(
        request,
        "videos/upload.html",
        {"form": form, "channel": channel},
    )


@login_required
@require_POST
def delete_video(request, pk):
    video = get_object_or_404(Video.objects.select_related("channel"), pk=pk)
    if video.channel.owner != request.user:
        return HttpResponseForbidden("У вас нет прав на удаление этого видео.")
    channel_pk = video.channel.pk
    video.delete()
    messages.info(request, "Видео удалено.")
    return redirect("videos:channel_detail", pk=channel_pk)


@login_required
@require_POST
def toggle_like(request, pk):
    video = get_object_or_404(Video, pk=pk)
    if video.likes.filter(pk=request.user.pk).exists():
        video.likes.remove(request.user)
        liked = False
    else:
        video.likes.add(request.user)
        liked = True

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse(
            {
                "liked": liked,
                "likes_count": video.likes.count(),
            }
        )
    return redirect("videos:watch_video", pk=video.pk)


@login_required
@require_POST
def add_comment(request, pk):
    video = get_object_or_404(Video, pk=pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.video = video
        comment.author = request.user
        comment.save()
        messages.success(request, "Комментарий добавлен.")
    else:
        messages.error(request, "Комментарий не может быть пустым.")
    return redirect(f"{reverse('videos:watch_video', kwargs={'pk': video.pk})}#comments")


@login_required
def create_channel(request):
    existing = Channel.objects.filter(owner=request.user).first()
    if existing:
        messages.info(request, "У вас уже есть канал.")
        return redirect("videos:channel_detail", pk=existing.pk)

    next_url = request.POST.get("next") or request.GET.get("next", "")

    if request.method == "POST":
        form = ChannelForm(request.POST, request.FILES)
        if form.is_valid():
            channel = form.save(commit=False)
            channel.owner = request.user
            channel.save()
            messages.success(request, f"Канал «{channel.name}» создан!")
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}
            ):
                return redirect(next_url)
            return redirect("videos:channel_detail", pk=channel.pk)
    else:
        form = ChannelForm()

    return render(
        request,
        "videos/channel_form.html",
        {"form": form, "is_edit": False, "next_url": next_url},
    )


@login_required
def edit_channel(request):
    channel = Channel.objects.filter(owner=request.user).first()
    if channel is None:
        return redirect("videos:create_channel")

    if request.method == "POST":
        form = ChannelForm(request.POST, request.FILES, instance=channel)
        if form.is_valid():
            form.save()
            messages.success(request, "Настройки канала обновлены.")
            return redirect("videos:channel_detail", pk=channel.pk)
    else:
        form = ChannelForm(instance=channel)

    return render(
        request,
        "videos/channel_form.html",
        {"form": form, "is_edit": True, "channel": channel},
    )


def channel_list(request):
    channels = Channel.objects.select_related("owner").all()
    return render(
        request,
        "videos/channel_list.html",
        {"channels": channels},
    )


def channel_detail(request, pk):
    channel = get_object_or_404(Channel.objects.select_related("owner"), pk=pk)
    videos = channel.videos.select_related("channel").all()
    return render(
        request,
        "videos/channel_detail.html",
        {"channel": channel, "videos": videos},
    )


@login_required
def my_channel(request):
    channel = Channel.objects.filter(owner=request.user).first()
    if channel is None:
        return redirect("videos:create_channel")
    return redirect("videos:channel_detail", pk=channel.pk)


@login_required
def liked_videos(request):
    videos = request.user.liked_videos.select_related("channel").all()
    return render(
        request,
        "videos/liked_videos.html",
        {"videos": videos},
    )
