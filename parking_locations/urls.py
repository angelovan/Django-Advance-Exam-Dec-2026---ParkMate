from django.urls import path
from parking_locations.views import ParkingLocationDetailView, ParkingLocationListView

app_name = 'parking_locations'

urlpatterns = [
    path('', ParkingLocationListView.as_view(), name='location_list'),
    path('<int:pk>/', ParkingLocationDetailView.as_view(), name='location_detail'),
]