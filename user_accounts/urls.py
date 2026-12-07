from django.urls import path
from user_accounts.views import (
    ProfileDetailView,
    ProfileEditView,
    RegisterView,
    UserLoginView,
    UserLogoutView,
    VehicleCreateView,
    VehicleDeleteView,
    VehicleUpdateView,
)

app_name = 'user_accounts'

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('logout/', UserLogoutView.as_view(), name='logout'),
    path('profile/', ProfileDetailView.as_view(), name='profile_detail'),
    path('profile/edit/', ProfileEditView.as_view(), name='profile_edit'),
    path('vehicles/add/', VehicleCreateView.as_view(), name='vehicle_add'),
    path('vehicles/<int:pk>/edit/', VehicleUpdateView.as_view(), name='vehicle_edit'),
    path('vehicles/<int:pk>/delete/', VehicleDeleteView.as_view(), name='vehicle_delete'),
]