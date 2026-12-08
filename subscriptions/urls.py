from django.urls import path
from subscriptions.views import (
    CancelSubscriptionView,
    SubscribePlanView,
    SubscriptionPlanListView,
)

app_name = 'subscriptions'

urlpatterns = [
    path('', SubscriptionPlanListView.as_view(), name='plan_list'),
    path('<int:pk>/subscribe/', SubscribePlanView.as_view(), name='subscribe'),
    path('cancel/', CancelSubscriptionView.as_view(), name='cancel'),
]