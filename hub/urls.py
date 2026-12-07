from django.urls import path
from hub.views import HomeView

app_name = 'hub'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
]