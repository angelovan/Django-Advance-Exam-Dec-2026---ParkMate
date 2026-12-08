from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from parking_locations.models import ParkingSpot
from user_accounts.models import Vehicle

# Create your models here.

class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        CANCELLED = 'CANCELLED', 'Cancelled'
        COMPLETED = 'COMPLETED', 'Completed'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    spot = models.ForeignKey(
        ParkingSpot,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.CONFIRMED,
    )
    total_price = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        default=Decimal('0.00'),
        editable=False,
    )
    overstay_fee = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        default=Decimal('0.00'),
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ['-start_time']
        verbose_name = 'Booking'
        verbose_name_plural = 'Bookings'

    def clean(self):
        super().clean()

        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError('End time must be after start time.')

        if self.user_id and self.vehicle_id and self.vehicle.vehicle_owner_id != self.user_id:
            raise ValidationError('The selected vehicle does not belong to this user.')

        if self.spot_id and self.vehicle_id:
            if self.spot.spot_type == ParkingSpot.SpotType.EV and self.vehicle.fuel_type != Vehicle.FuelType.ELECTRIC:
                raise ValidationError('Only electric vehicles can book EV parking spots.')

        if self.spot_id and self.start_time and self.end_time:
            overlapping = Booking.objects.filter(
                spot=self.spot,
                start_time__lt=self.end_time,
                end_time__gt=self.start_time,
            ).exclude(
                status=self.Status.CANCELLED,
            )
            if self.pk:
                overlapping = overlapping.exclude(pk=self.pk)

            if overlapping.exists():
                raise ValidationError('This parking spot is already booked for the selected time period.')

        if self.vehicle_id and self.start_time and self.end_time:
            vehicle_overlapping = Booking.objects.filter(
                vehicle=self.vehicle,
                start_time__lt=self.end_time,
                end_time__gt=self.start_time,
            ).exclude(
                status=self.Status.CANCELLED,
            )
            if self.pk:
                vehicle_overlapping = vehicle_overlapping.exclude(pk=self.pk)

            if vehicle_overlapping.exists():
                raise ValidationError(
                    'This vehicle already has an active booking for the selected time period.'
                )


    def calculate_total_price(self):
        profile = getattr(self.user, 'user_profile', None)
        if profile and profile.has_active_subscription:
            return Decimal('0.00')

        duration_seconds = (self.end_time - self.start_time).total_seconds()
        duration_hours = Decimal(str(duration_seconds / 3600))
        hourly_rate = self.spot.location.hourly_rate
        return (duration_hours * hourly_rate).quantize(Decimal('0.01'))

    def save(self, *args, **kwargs):
        if self.start_time and self.end_time and self.spot_id:
            self.total_price = self.calculate_total_price()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Booking #{self.pk} - {self.user.username} ({self.spot})"