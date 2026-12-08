from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


# Create your models here.

class ParkingLocation(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
    )
    city = models.CharField(
        max_length=50,
    )
    address = models.CharField(
        max_length=200,
    )
    description = models.TextField(
        blank=True,
    )
    hourly_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    image = models.ImageField(
        upload_to='locations/',
        blank=True,
        null=True,
    )
    is_active = models.BooleanField(
        default=True,
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    @property
    def total_spots_count(self):
        return self.spots.count()

    @property
    def available_spots_count(self):
        now = timezone.now()
        active_spots = self.spots.filter(is_available=True)
        occupied_spots = active_spots.filter(
            bookings__end_time__gte=now,
            bookings__status__in=['CONFIRMED', 'PENDING'],
        ).distinct().count()
        return active_spots.count() - occupied_spots


    class Meta:
        ordering = ['city', 'name']
        verbose_name = 'Parking Location'
        verbose_name_plural = 'Parking Locations'

    def __str__(self):
        return f"{self.name} ({self.city}) - {self.hourly_rate} EUR/h"


class ParkingSpot(models.Model):
    class SpotType(models.TextChoices):
        STANDARD = 'STANDARD', 'Standard'
        EV = 'EV', 'Electric Vehicle (EV)'

    location = models.ForeignKey(
        ParkingLocation,
        on_delete=models.CASCADE,
        related_name='spots',
    )
    spot_number = models.CharField(
        max_length=10,
    )
    spot_type = models.CharField(
        max_length=15,
        choices=SpotType.choices,
        default=SpotType.STANDARD,
    )
    is_available = models.BooleanField(
        default=True,
    )


    class Meta:
        ordering = ['location', 'spot_number']
        verbose_name = 'Parking Spot'
        verbose_name_plural = 'Parking Spots'
        constraints = [
            models.UniqueConstraint(
                fields=['location', 'spot_number'],
                name='unique_spot_per_location',
            )
        ]

    def __str__(self):
        return f"{self.location.name} - Spot {self.spot_number} ({self.get_spot_type_display()})"