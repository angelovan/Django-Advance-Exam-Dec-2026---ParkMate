from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views import View
from django.views.generic import ListView

from subscriptions.models import SubscriptionPlan


# Create your views here.

class SubscriptionPlanListView(ListView):
    model = SubscriptionPlan
    template_name = 'subscriptions/plan_list.html'
    context_object_name = 'plans'

    def get_queryset(self):
        return SubscriptionPlan.objects.filter(is_active=True)


class SubscribePlanView(LoginRequiredMixin, View):
    def post(self, request, pk):
        plan = get_object_or_404(SubscriptionPlan, pk=pk, is_active=True)
        profile = request.user.user_profile

        profile.subscription_plan = plan
        profile.subscription_valid_until = timezone.localdate() + timedelta(days=30)
        profile.save()

        messages.success(request, f'Successfully subscribed to {plan.name}!')
        return redirect('user_accounts:profile_detail')


class CancelSubscriptionView(LoginRequiredMixin, View):
    def post(self, request):
        profile = request.user.user_profile

        profile.subscription_plan = None
        profile.subscription_valid_until = None
        profile.save()

        messages.info(request, 'Your subscription has been cancelled.')
        return redirect('user_accounts:profile_detail')