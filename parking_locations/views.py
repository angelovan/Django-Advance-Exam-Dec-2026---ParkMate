from django.utils import timezone
from django.db.models import Q
from django.views.generic import DetailView, ListView

from parking_locations.models import ParkingLocation


# Create your views here.

class ParkingLocationListView(ListView):
    model = ParkingLocation
    template_name = 'parking_locations/location_list.html'
    context_object_name = 'locations'
    paginate_by = 6

    def get_queryset(self):
        queryset = ParkingLocation.objects.filter(is_active=True)
        query = self.request.GET.get('q', '').strip()
        if query:
            queryset = queryset.filter(
                Q(name__icontains=query) | Q(address__icontains=query)
            )
        return queryset


class ParkingLocationDetailView(DetailView):
    model = ParkingLocation
    template_name = 'parking_locations/location_detail.html'
    context_object_name = 'location'

    def get_queryset(self):
        return ParkingLocation.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.now()
        context['spots'] = (
            self.object.spots.filter(is_available=True)
            .exclude(
                bookings__end_time__gte=now,
                bookings__status__in=['CONFIRMED', 'PENDING'],
            )
            .distinct()
        )
        return context