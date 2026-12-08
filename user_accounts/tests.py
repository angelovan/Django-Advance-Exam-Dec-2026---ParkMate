from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from user_accounts.models import Vehicle


# Create your tests here.

User = get_user_model()


class UserAccountsTests(TestCase):
    def setUp(self):
        self.password = 'StrongPassword123!'
        self.user = User.objects.create_user(
            username='accountuser',
            email='account@parkmate.bg',
            password=self.password,
        )

    def test_vehicle_license_plate_is_normalized_to_uppercase(self):
        vehicle = Vehicle.objects.create(
            vehicle_owner=self.user,
            license_plate='  cb1234ab  ',
            car_make='Audi',
            car_model='A4',
            fuel_type=Vehicle.FuelType.PETROL,
        )
        self.assertEqual(vehicle.license_plate, 'CB1234AB')

    def test_vehicle_invalid_license_plate_raises_validation_error(self):
        vehicle = Vehicle(
            vehicle_owner=self.user,
            license_plate='CB-12!',
            car_make='BMW',
            car_model='i3',
            fuel_type=Vehicle.FuelType.ELECTRIC,
        )
        with self.assertRaises(ValidationError):
            vehicle.full_clean()

    def test_user_can_login_with_valid_credentials(self):
        response = self.client.post(
            reverse('user_accounts:login'),
            {'username': self.user.username, 'password': self.password},
        )
        self.assertRedirects(response, reverse('hub:home'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)