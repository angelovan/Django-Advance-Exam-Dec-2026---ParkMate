from django.core.validators import MinValueValidator
from django.db import models

# Create your models here.

class SubscriptionPlan(models.Model):
    name = models.CharField(
        max_length=50,
        unique=True
    )
    description = models.TextField()
    monthly_price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    monthly_booking_limit = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    includes_ev_cars = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['monthly_price']
        verbose_name = 'Subscription Plan'
        verbose_name_plural = 'Subscription Plans'

    def __str__(self):
        return f"{self.name} ({self.monthly_price} EUR/month)"
