from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from subscriptions.models import SubscriptionPlan


# Create your tests here.

class SubscriptionPlanTests(TestCase):
    def test_subscription_plan_str_and_price_ordering(self):
        pro_plan = SubscriptionPlan.objects.create(
            name='EV Pro',
            description='Unlimited EV parking access.',
            monthly_price=Decimal('29.99'),
            monthly_booking_limit=30,
            includes_ev_cars=True,
            is_active=True,
        )
        basic_plan = SubscriptionPlan.objects.create(
            name='City Starter',
            description='Basic monthly parking plan.',
            monthly_price=Decimal('9.99'),
            monthly_booking_limit=10,
            includes_ev_cars=False,
            is_active=True,
        )

        self.assertEqual(str(basic_plan), 'City Starter (9.99 EUR/month)')
        self.assertEqual(list(SubscriptionPlan.objects.all()), [basic_plan, pro_plan])

    def test_subscription_plan_invalid_price_or_limit_raises_validation_error(self):
        invalid_price_plan = SubscriptionPlan(
            name='Invalid Price',
            description='Negative price test.',
            monthly_price=Decimal('-5.00'),
            monthly_booking_limit=5,
        )
        with self.assertRaises(ValidationError):
            invalid_price_plan.full_clean()

        invalid_limit_plan = SubscriptionPlan(
            name='Invalid Limit',
            description='Zero booking limit test.',
            monthly_price=Decimal('10.00'),
            monthly_booking_limit=0,
        )
        with self.assertRaises(ValidationError):
            invalid_limit_plan.full_clean()

    def test_plan_list_view_returns_200_and_shows_active_plans(self):
        active_plan = SubscriptionPlan.objects.create(
            name='Daily Commuter',
            description='For daily city parking.',
            monthly_price=Decimal('19.99'),
            monthly_booking_limit=20,
            is_active=True,
        )
        inactive_plan = SubscriptionPlan.objects.create(
            name='Archived Plan',
            description='No longer available.',
            monthly_price=Decimal('5.00'),
            monthly_booking_limit=5,
            is_active=False,
        )

        response = self.client.get(reverse('subscriptions:plan_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, active_plan.name)
        self.assertNotContains(response, inactive_plan.name)