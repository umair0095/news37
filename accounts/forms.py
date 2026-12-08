from datetime import date

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User

MIN_AGE = 13


def age_on(born: date, today: date) -> int:
    had_birthday = (today.month, today.day) >= (born.month, born.day)
    return today.year - born.year - (0 if had_birthday else 1)


def validate_date_of_birth(value: date) -> None:
    today = date.today()
    if value > today:
        raise forms.ValidationError("Date of birth cannot be in the future.")
    if age_on(value, today) < MIN_AGE:
        raise forms.ValidationError(f"You must be at least {MIN_AGE} years old.")


class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    date_of_birth = forms.DateField(required=True, validators=[validate_date_of_birth])

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "date_of_birth")


class ProfileForm(forms.ModelForm):
    date_of_birth = forms.DateField(required=True, validators=[validate_date_of_birth])

    class Meta:
        model = User
        fields = ("username", "email", "date_of_birth")