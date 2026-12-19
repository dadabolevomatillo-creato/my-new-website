from .models import Channel


def sidebar_channels(request):
    channels = Channel.objects.select_related("owner").all()[:8]
    user_channel = None
    if request.user.is_authenticated:
        user_channel = Channel.objects.filter(owner=request.user).first()
    return {
        "sidebar_channels": channels,
        "user_channel": user_channel,
    }
