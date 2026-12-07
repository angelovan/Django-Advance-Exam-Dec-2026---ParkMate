from django.views.generic import TemplateView
from parking_locations.models import ParkingLocation
from subscriptions.models import SubscriptionPlan

# Create your views here.

class HomeView(TemplateView):
    template_name = 'hub/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['locations_count'] = ParkingLocation.objects.filter(is_active=True).count()
        context['plans'] = SubscriptionPlan.objects.filter(is_active=True)[:3]
        return context