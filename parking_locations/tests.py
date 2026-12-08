from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from bookings.models import Booking
from parking_locations.models import ParkingLocation, ParkingSpot
from user_accounts.models import Vehicle


# Create your tests here.

User = get_user_model()


class ParkingLocationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='locuser',
            email='loc@parkmate.bg',
            password='StrongPassword123!',
        )
        self.location = ParkingLocation.objects.create(
            name='Megapark',
            address='115 Tsarigradsko Shousse Blvd.',
            hourly_rate=Decimal('1.50'),
            is_active=True,
        )
        self.spot_1 = ParkingSpot.objects.create(
            location=self.location,
            spot_number='12',
            spot_type=ParkingSpot.SpotType.STANDARD,
            is_available=True,
        )
        self.spot_2 = ParkingSpot.objects.create(
            location=self.location,
            spot_number='13',
            spot_type=ParkingSpot.SpotType.STANDARD,
            is_available=True,
        )
        self.vehicle = Vehicle.objects.create(
            vehicle_owner=self.user,
            license_plate='CB5555AA',
            car_make='Toyota',
            car_model='Corolla',
            fuel_type=Vehicle.FuelType.PETROL,
        )

    def test_available_spots_count_updates_on_booking_and_cancellation(self):
        self.assertEqual(self.location.available_spots_count, 2)

        booking = Booking.objects.create(
            user=self.user,
            spot=self.spot_1,
            vehicle=self.vehicle,
            start_time=timezone.now() + timedelta(hours=1),
            end_time=timezone.now() + timedelta(hours=3),
            status=Booking.Status.CONFIRMED,
        )
        self.assertEqual(self.location.available_spots_count, 1)

        booking.status = Booking.Status.CANCELLED
        booking.save()
        self.assertEqual(self.location.available_spots_count, 2)

    def test_location_detail_excludes_booked_spots(self):
        Booking.objects.create(
            user=self.user,
            spot=self.spot_1,
            vehicle=self.vehicle,
            start_time=timezone.now() + timedelta(hours=1),
            end_time=timezone.now() + timedelta(hours=3),
            status=Booking.Status.CONFIRMED,
        )

        response = self.client.get(
            reverse('parking_locations:location_detail', kwargs={'pk': self.location.pk})
        )
        self.assertEqual(response.status_code, 200)
        spots_in_context = list(response.context['spots'])
        self.assertNotIn(self.spot_1, spots_in_context)
        self.assertIn(self.spot_2, spots_in_context)