from django.contrib import admin
from bookings.models import Booking

# Register your models here.

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'vehicle', 'spot', 'start_time', 'end_time', 'status', 'total_price', 'overstay_fee')
    list_filter = ('status', 'spot__location', 'start_time')
    search_fields = ['user__username', 'vehicle__license_plate', 'spot__spot_number']
    readonly_fields = ('total_price', 'created_at')