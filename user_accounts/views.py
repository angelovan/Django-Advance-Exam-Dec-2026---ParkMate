from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, UpdateView

from user_accounts.forms import ParkMateUserCreationForm, UserProfileForm, VehicleForm
from user_accounts.models import UserProfile, Vehicle


# Create your views here.

class RegisterView(CreateView):
    form_class = ParkMateUserCreationForm
    template_name = 'user_accounts/register.html'
    success_url = reverse_lazy('hub:home')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, 'Registration successful! Welcome to ParkMate.')
        return response


class UserLoginView(LoginView):
    template_name = 'user_accounts/login.html'
    redirect_authenticated_user = True


class UserLogoutView(LogoutView):
    pass


class ProfileDetailView(LoginRequiredMixin, DetailView):
    model = UserProfile
    template_name = 'user_accounts/profile_detail.html'
    context_object_name = 'profile'

    def get_object(self, queryset=None):
        return self.request.user.user_profile

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['vehicles'] = Vehicle.objects.filter(vehicle_owner=self.request.user)
        return context


class ProfileEditView(LoginRequiredMixin, UpdateView):
    model = UserProfile
    form_class = UserProfileForm
    template_name = 'user_accounts/profile_edit.html'
    success_url = reverse_lazy('user_accounts:profile_detail')

    def get_object(self, queryset=None):
        return self.request.user.user_profile

    def form_valid(self, form):
        messages.success(self.request, 'Profile updated successfully.')
        return super().form_valid(form)


class VehicleCreateView(LoginRequiredMixin, CreateView):
    model = Vehicle
    form_class = VehicleForm
    template_name = 'user_accounts/vehicle_form.html'
    success_url = reverse_lazy('user_accounts:profile_detail')

    def form_valid(self, form):
        form.instance.vehicle_owner = self.request.user
        messages.success(self.request, 'Vehicle added successfully.')
        return super().form_valid(form)


class VehicleUpdateView(LoginRequiredMixin, UpdateView):
    model = Vehicle
    form_class = VehicleForm
    template_name = 'user_accounts/vehicle_form.html'
    success_url = reverse_lazy('user_accounts:profile_detail')

    def get_queryset(self):
        return Vehicle.objects.filter(vehicle_owner=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, 'Vehicle updated successfully.')
        return super().form_valid(form)


class VehicleDeleteView(LoginRequiredMixin, DeleteView):
    model = Vehicle
    template_name = 'user_accounts/vehicle_confirm_delete.html'
    success_url = reverse_lazy('user_accounts:profile_detail')

    def get_queryset(self):
        return Vehicle.objects.filter(vehicle_owner=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, 'Vehicle deleted successfully.')
        return super().form_valid(form)