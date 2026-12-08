from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, ListView

from bookings.forms import BookingCreateForm
from bookings.models import Booking
from hub.models import Notification
from parking_locations.models import ParkingSpot


# Create your views here.

class BookingListView(LoginRequiredMixin, ListView):
    model = Booking
    template_name = 'bookings/booking_list.html'
    context_object_name = 'bookings'

    def get_queryset(self):
        return (
            Booking.objects.filter(user=self.request.user)
            .select_related('spot', 'spot__location', 'vehicle')
        )


class BookingCreateView(LoginRequiredMixin, CreateView):
    model = Booking
    form_class = BookingCreateForm
    template_name = 'bookings/booking_form.html'
    success_url = reverse_lazy('bookings:booking_list')

    def dispatch(self, request, *args, **kwargs):
        self.spot = get_object_or_404(ParkingSpot, pk=kwargs['spot_pk'], is_available=True)
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        kwargs['spot'] = self.spot
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['spot'] = self.spot
        return context

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.spot = self.spot
        response = super().form_valid(form)

        Notification.objects.create(
            recipient=self.request.user,
            booking=self.object,
            notification_type=Notification.NotificationType.BOOKING_CONFIRMED,
            title='Booking Confirmed',
            message=f'Booking confirmed for {self.spot} from {self.object.start_time:%d %b %H:%M} to {self.object.end_time:%d %b %H:%M}.',
        )
        messages.success(self.request, f'Booking confirmed for {self.spot}!')
        return response


class BookingCancelView(LoginRequiredMixin, View):
    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk, user=request.user)
        if booking.status in [Booking.Status.PENDING, Booking.Status.CONFIRMED]:
            booking.status = Booking.Status.CANCELLED
            booking.save()
            Notification.objects.create(
                recipient=request.user,
                booking=booking,
                notification_type=Notification.NotificationType.GENERAL,
                title='Booking Cancelled',
                message=f'Your booking for {booking.spot} has been cancelled.',
            )
            messages.info(request, 'Booking has been cancelled.')
        return redirect('bookings:booking_list')