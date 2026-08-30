from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import get_user_model

User = get_user_model()


class LoginForm(AuthenticationForm):
    username = forms.EmailField(label="Email", widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "you@example.com"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Password"}))


class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            "email", "username", "first_name", "last_name", "phone", "job_title",
            "department", "role", "partner", "is_active", "must_accept_terms",
        ]
        widgets = {
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "username": forms.TextInput(attrs={"class": "form-control"}),
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "job_title": forms.TextInput(attrs={"class": "form-control"}),
            "department": forms.TextInput(attrs={"class": "form-control"}),
        }


class InternalUserCreateForm(UserCreationForm):
    class Meta:
        model = User
        fields = [
            "email", "username", "first_name", "last_name", "phone", "job_title",
            "department", "role", "partner", "is_active", "must_accept_terms",
        ]


class MyProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone", "job_title", "department"]


class TermsAcceptanceForm(forms.Form):
    accept_terms = forms.BooleanField(label="I agree to the ITP PartnerHub terms and conditions")


class NotificationPreferenceForm(forms.Form):
    email_notifications = forms.BooleanField(required=False, initial=True)
    lead_updates = forms.BooleanField(required=False, initial=True)
    pricing_updates = forms.BooleanField(required=False, initial=True)
    technical_updates = forms.BooleanField(required=False, initial=True)
    renewal_reminders = forms.BooleanField(required=False, initial=True)
    review_alerts = forms.BooleanField(required=False, initial=True)
