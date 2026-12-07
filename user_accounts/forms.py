from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from user_accounts.models import UserProfile, Vehicle

UserModel = get_user_model()


class ParkMateUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = UserModel
        fields = ('username', 'email')


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ('phone_number', 'avatar')


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        exclude = ('vehicle_owner',)