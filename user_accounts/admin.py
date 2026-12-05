from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from user_accounts.models import ParkMateUser, UserProfile, Vehicle

# Register your models here.

@admin.register(ParkMateUser)
class ParkMateUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_staff', 'is_active')
    search_fields = ('username', 'email')


@admin.register(UserProfile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'company_name', 'subscription_plan', 'subscription_valid_until')
    list_filter = ('subscription_plan',)
    search_fields = ('user__username', 'phone_number', 'company_name')


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('license_plate', 'car_make', 'car_model', 'fuel_type', 'vehicle_owner')
    list_filter = ('fuel_type',)
    search_fields = ('license_plate', 'car_make', 'car_model', 'vehicle_owner__username')