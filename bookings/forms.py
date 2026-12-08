from django import forms
from django.utils import timezone

from bookings.models import Booking
from user_accounts.models import Vehicle


class BookingCreateForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ('vehicle', 'start_time', 'end_time')
        widgets = {
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'vehicle': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, user=None, spot=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.instance.user = user
            self.fields['vehicle'].queryset = Vehicle.objects.filter(vehicle_owner=user)
        if spot is not None:
            self.instance.spot = spot

    def clean_start_time(self):
        start_time = self.cleaned_data.get('start_time')
        if start_time and start_time < timezone.now():
            raise forms.ValidationError('Start time cannot be in the past.')
        return start_time