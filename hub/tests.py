from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from hub.models import Notification


# Create your tests here.

User = get_user_model()


class HubTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='hubuser',
            email='hub@parkmate.bg',
            password='StrongPassword123!',
        )
        self.notification = Notification.objects.create(
            recipient=self.user,
            notification_type=Notification.NotificationType.GENERAL,
            title='Welcome',
            message='Welcome to ParkMate!',
            is_read=False,
        )

    def test_home_view_returns_200(self):
        response = self.client.get(reverse('hub:home'))
        self.assertEqual(response.status_code, 200)

    def test_notification_created_as_unread(self):
        self.assertFalse(self.notification.is_read)
        self.assertEqual(Notification.objects.filter(recipient=self.user).count(), 1)

    def test_notification_can_be_marked_as_read(self):
        self.notification.is_read = True
        self.notification.save()
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)