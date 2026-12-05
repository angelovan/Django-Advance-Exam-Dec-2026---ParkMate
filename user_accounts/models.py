from django.utils import timezone

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models

# Create your models here.

class ParkMateUser(AbstractUser):
    email = models.EmailField(
        max_length=150,
        unique=True
    )

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.username


class UserProfile(models.Model):
    phone_validator = RegexValidator(
        regex=r'^\+?\d{9,15}$',
        message='Enter your mobile phone number (between 9 and 15 digits, can start with +).'
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='user_profile',
    )
    phone_number = models.CharField(
        max_length=15,
        blank=True,
        validators=[phone_validator],
    )
    company_name = models.CharField(
        max_length=100,
        blank=True,
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
    )
    subscription_plan = models.ForeignKey(
        'subscriptions.SubscriptionPlan',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='subscribers',
    )
    subscription_valid_until = models.DateField(
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'

    @property
    def has_active_subscription(self):
        if not self.subscription_plan or not self.subscription_valid_until:
            return False
        return self.subscription_valid_until >= timezone.localdate()

    def __str__(self):
        return f"Profile of {self.user.username}"


class Vehicle(models.Model):
    class FuelType(models.TextChoices):
        PETROL = 'PETROL', 'Petrol'
        DIESEL = 'DIESEL', 'Diesel'
        HYBRID = 'HYBRID', 'Hybrid'
        ELECTRIC = 'ELECTRIC', 'Electric (EV)'

    plate_validator = RegexValidator(
        regex=r'^[A-Z0-9]{4,10}$',
        message='Use only latin letters or digits in upper case (e.g. CB1234AB).'
    )

    vehicle_owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='vehicles',
    )
    license_plate = models.CharField(
        max_length=10,
        unique=True,
        blank=False,
        validators=[plate_validator],
    )
    car_make = models.CharField(
        max_length=50,
    )
    car_model = models.CharField(
        max_length=50,
    )
    fuel_type = models.CharField(
        max_length=10,
        choices=FuelType.choices,
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Vehicle'
        verbose_name_plural = 'Vehicles'

    def clean(self):
        super().clean()
        if self.license_plate:
            self.license_plate = self.license_plate.strip().upper()

    def save(self, *args, **kwargs):
        if self.license_plate:
            self.license_plate = self.license_plate.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.car_make} {self.car_model} ({self.license_plate})"