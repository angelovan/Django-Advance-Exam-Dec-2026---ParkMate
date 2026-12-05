from django.contrib import admin
from subscriptions.models import SubscriptionPlan

# Register your models here.

@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'monthly_price', 'monthly_booking_limit', 'includes_ev_cars', 'is_active')
    list_filter = ('includes_ev_cars', 'is_active')
    search_fields = ['name']