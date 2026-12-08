from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from bookings.models import Booking
from hub.models import Notification
from parking_locations.models import ParkingLocation, ParkingSpot
from user_accounts.models import Vehicle


# Create your tests here.

User = get_user_model()


class BookingModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testdriver',
            email='driver@parkmate.bg',
            password='StrongPassword123!',
        )
        self.location = ParkingLocation.objects.create(
            name='Central Sofia Parking',
            address='15 Vitosha Blvd.',
            hourly_rate=Decimal('2.00'),
            is_active=True,
        )
        self.standard_spot = ParkingSpot.objects.create(
            location=self.location,
            spot_number='S1',
            spot_type=ParkingSpot.SpotType.STANDARD,
            is_available=True,
        )
        self.ev_spot = ParkingSpot.objects.create(
            location=self.location,
            spot_number='E1',
            spot_type=ParkingSpot.SpotType.EV,
            is_available=True,
        )
        self.petrol_car = Vehicle.objects.create(
            vehicle_owner=self.user,
            license_plate='CB1234AB',
            car_make='VW',
            car_model='Golf',
            fuel_type=Vehicle.FuelType.PETROL,
        )
        self.ev_car = Vehicle.objects.create(
            vehicle_owner=self.user,
            license_plate='CB9999EV',
            car_make='Tesla',
            car_model='Model 3',
            fuel_type=Vehicle.FuelType.ELECTRIC,
        )
        self.start_time = timezone.now() + timedelta(hours=2)
        self.end_time = self.start_time + timedelta(hours=2)

    def test_ev_car_can_book_ev_and_standard_spot(self):
        booking = Booking(
            user=self.user,
            spot=self.ev_spot,
            vehicle=self.ev_car,
            start_time=self.start_time,
            end_time=self.end_time,
        )
        booking.full_clean()
        booking.save()
        self.assertEqual(Booking.objects.count(), 1)

    def test_non_ev_car_cannot_book_ev_spot(self):
        booking = Booking(
            user=self.user,
            spot=self.ev_spot,
            vehicle=self.petrol_car,
            start_time=self.start_time,
            end_time=self.end_time,
        )
        with self.assertRaises(ValidationError):
            booking.full_clean()

    def test_overlapping_booking_for_same_spot_raises_error(self):
        Booking.objects.create(
            user=self.user,
            spot=self.standard_spot,
            vehicle=self.petrol_car,
            start_time=self.start_time,
            end_time=self.end_time,
            status=Booking.Status.CONFIRMED,
        )

        overlapping_booking = Booking(
            user=self.user,
            spot=self.standard_spot,
            vehicle=self.ev_car,
            start_time=self.start_time + timedelta(minutes=30),
            end_time=self.end_time + timedelta(minutes=30),
        )
        with self.assertRaises(ValidationError):
            overlapping_booking.full_clean()

    def test_overlapping_booking_for_same_vehicle_raises_error(self):
        Booking.objects.create(
            user=self.user,
            spot=self.standard_spot,
            vehicle=self.ev_car,
            start_time=self.start_time,
            end_time=self.end_time,
            status=Booking.Status.CONFIRMED,
        )

        second_booking_same_car = Booking(
            user=self.user,
            spot=self.ev_spot,
            vehicle=self.ev_car,
            start_time=self.start_time + timedelta(minutes=30),
            end_time=self.end_time + timedelta(minutes=30),
        )
        with self.assertRaises(ValidationError):
            second_booking_same_car.full_clean()

    def test_cancel_booking_view_updates_status_and_creates_notification(self):
        booking = Booking.objects.create(
            user=self.user,
            spot=self.standard_spot,
            vehicle=self.petrol_car,
            start_time=self.start_time,
            end_time=self.end_time,
            status=Booking.Status.CONFIRMED,
        )
        self.client.force_login(self.user)
        response = self.client.post(reverse('bookings:booking_cancel', kwargs={'pk': booking.pk}))

        self.assertRedirects(response, reverse('bookings:booking_list'))
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.CANCELLED)
        self.assertTrue(
            Notification.objects.filter(recipient=self.user, booking=booking).exists()
        )