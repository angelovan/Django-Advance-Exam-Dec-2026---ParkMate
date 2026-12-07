from django.conf import settings
from django.db import models

from bookings.models import Booking

# Create your models here.

class Notification(models.Model):
    class NotificationType(models.TextChoices):
        BOOKING_CONFIRMED = 'BOOKING_CONFIRMED', 'Booking Confirmed'
        BOOKING_EXPIRING = 'BOOKING_EXPIRING', 'Booking Expiring Soon'
        OVERSTAY_ALERT = 'OVERSTAY_ALERT', 'Overstay Alert'
        SUBSCRIPTION_INFO = 'SUBSCRIPTION_INFO', 'Subscription Info'
        GENERAL = 'GENERAL', 'General'

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    booking = models.ForeignKey(
        Booking,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
    )
    notification_type = models.CharField(
        max_length=25,
        choices=NotificationType.choices,
        default=NotificationType.GENERAL,
    )
    title = models.CharField(
        max_length=120,
    )
    message = models.TextField()
    is_read = models.BooleanField(
        default=False,
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'

    def __str__(self):
        return f"[{self.get_notification_type_display()}] {self.title} -> {self.recipient.username}"