import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Channel, Comment, Video

TEST_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class YouTubeCloneTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="creator", password="Password123!")
        self.other_user = User.objects.create_user(username="viewer", password="Password123!")

    def _sample_video_file(self, name="demo.mp4"):
        return SimpleUploadedFile(name, b"fake-mp4-video-content", content_type="video/mp4")

    def _sample_image_file(self, name="avatar.png"):
        return SimpleUploadedFile(name, b"fake-png-content", content_type="image/png")

    def test_upload_requires_authentication(self):
        response = self.client.get(reverse("videos:upload_video"))
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('videos:upload_video')}",
        )

    def test_upload_without_channel_redirects_to_create_channel(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("videos:upload_video"))
        self.assertRedirects(
            response,
            f"{reverse('videos:create_channel')}?next={reverse('videos:upload_video')}",
        )

    def test_create_channel_and_upload_video_flow(self):
        self.client.force_login(self.user)

        ch_resp = self.client.post(
            reverse("videos:create_channel"),
            {
                "name": "DevChannel",
                "description": "Python & Django lessons",
                "avatar": self._sample_image_file("ch.png"),
            },
        )
        channel = Channel.objects.get(owner=self.user)
        self.assertRedirects(ch_resp, reverse("videos:channel_detail", kwargs={"pk": channel.pk}))
        self.assertEqual(channel.name, "DevChannel")

        up_resp = self.client.post(
            reverse("videos:upload_video"),
            {
                "title": "Django MVT Tutorial",
                "description": "Full guide to Django MVT",
                "video_file": self._sample_video_file(),
            },
        )
        video = Video.objects.get(title="Django MVT Tutorial")
        self.assertRedirects(up_resp, reverse("videos:watch_video", kwargs={"pk": video.pk}))
        self.assertEqual(video.channel, channel)

    def test_upload_missing_required_fields_fails(self):
        Channel.objects.create(owner=self.user, name="DevChannel")
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("videos:upload_video"),
            {"title": "", "description": ""},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Video.objects.count(), 0)

    def test_views_count_likes_comments_and_channel_page(self):
        channel = Channel.objects.create(owner=self.user, name="MyChannel", description="Desc")
        video = Video.objects.create(
            channel=channel,
            title="First Video",
            description="Hello world",
            video_file=self._sample_video_file(),
        )

        # Home page shows latest videos and search works
        home_resp = self.client.get(reverse("videos:home"))
        self.assertContains(home_resp, "First Video")
        search_resp = self.client.get(reverse("videos:home"), {"q": "First"})
        self.assertContains(search_resp, "First Video")
        empty_search = self.client.get(reverse("videos:home"), {"q": "NonExistent"})
        self.assertNotContains(empty_search, "First Video")

        # Watch increments views automatically
        self.client.get(reverse("videos:watch_video", kwargs={"pk": video.pk}))
        self.client.get(reverse("videos:watch_video", kwargs={"pk": video.pk}))
        video.refresh_from_db()
        self.assertEqual(video.views_count, 2)

        # Like and comment require login, work when logged in
        self.client.force_login(self.other_user)
        like_resp = self.client.post(
            reverse("videos:toggle_like", kwargs={"pk": video.pk}),
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(like_resp.status_code, 200)
        self.assertEqual(like_resp.json(), {"liked": True, "likes_count": 1})

        comment_resp = self.client.post(
            reverse("videos:add_comment", kwargs={"pk": video.pk}),
            {"text": "Отличное видео!"},
        )
        self.assertEqual(comment_resp.status_code, 302)
        self.assertEqual(Comment.objects.filter(video=video).count(), 1)

        # Watch page renders comment from user without channel, and liked videos shows video
        watch_after = self.client.get(reverse("videos:watch_video", kwargs={"pk": video.pk}))
        self.assertContains(watch_after, "Отличное видео!")
        liked_resp = self.client.get(reverse("videos:liked_videos"))
        self.assertContains(liked_resp, "First Video")

        # Channel list and channel page
        list_resp = self.client.get(reverse("videos:channel_list"))
        self.assertContains(list_resp, "MyChannel")
        channel_resp = self.client.get(reverse("videos:channel_detail", kwargs={"pk": channel.pk}))
        self.assertContains(channel_resp, "MyChannel")
        self.assertContains(channel_resp, "First Video")

        # Only owner can delete video
        forbid_resp = self.client.post(reverse("videos:delete_video", kwargs={"pk": video.pk}))
        self.assertEqual(forbid_resp.status_code, 403)
        self.assertTrue(Video.objects.filter(pk=video.pk).exists())

        self.client.force_login(self.user)
        del_resp = self.client.post(reverse("videos:delete_video", kwargs={"pk": video.pk}))
        self.assertRedirects(del_resp, reverse("videos:channel_detail", kwargs={"pk": channel.pk}))
        self.assertFalse(Video.objects.filter(pk=video.pk).exists())
