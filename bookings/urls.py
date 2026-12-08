from django.urls import path
from bookings.views import (
    BookingCancelView,
    BookingCreateView,
    BookingListView,
)

app_name = 'bookings'

urlpatterns = [
    path('', BookingListView.as_view(), name='booking_list'),
    path('create/<int:spot_pk>/', BookingCreateView.as_view(), name='booking_create'),
    path('<int:pk>/cancel/', BookingCancelView.as_view(), name='booking_cancel'),
]