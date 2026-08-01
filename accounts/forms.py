"""Forms for registering users of the News Application."""

from django import forms
from django.contrib.auth.forms import UserCreationForm

from accounts.models import CustomUser


class RegistrationForm(UserCreationForm):
    """Creates a CustomUser and lets the user choose one application role."""

    email = forms.EmailField(required=True)

    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'role', 'password1', 'password2']

    def clean_email(self):
        """Prevent two accounts from being registered with the same email."""
        email = self.cleaned_data['email'].lower()
        if CustomUser.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account already uses this email address.')
        return email
