from django.contrib import admin
from parking_locations.models import ParkingLocation, ParkingSpot

# Register your models here.

class ParkingSpotInline(admin.TabularInline):
    model = ParkingSpot
    extra = 10


@admin.register(ParkingLocation)
class ParkingLocationAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'hourly_rate', 'is_active', 'available_spots_count')
    list_filter = ('city', 'is_active')
    search_fields = ('name', 'city', 'address')
    inlines = [ParkingSpotInline]


@admin.register(ParkingSpot)
class ParkingSpotAdmin(admin.ModelAdmin):
    list_display = ('spot_number', 'location', 'spot_type', 'is_available')
    list_filter = ('location', 'spot_type', 'is_available')
    search_fields = ('spot_number', 'location__name')