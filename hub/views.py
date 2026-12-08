from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView, TemplateView

from hub.models import Notification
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


class NotificationListView(LoginRequiredMixin, ListView):
    model = Notification
    template_name = 'hub/notification_list.html'
    context_object_name = 'notifications'

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)


class NotificationMarkReadView(LoginRequiredMixin, View):
    def post(self, request, pk):
        notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
        notification.is_read = True
        notification.save()
        return redirect('hub:notification_list')


class NotificationMarkAllReadView(LoginRequiredMixin, View):
    def post(self, request):
        Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
        return redirect('hub:notification_list')