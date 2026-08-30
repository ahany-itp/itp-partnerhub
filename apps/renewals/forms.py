from django import forms
from .models import Renewal, RenewalActivity


class RenewalForm(forms.ModelForm):
    class Meta:
        model = Renewal
        exclude = ["renewal_id", "created_by", "updated_by"]
        widgets = {"expiry_date": forms.DateInput(attrs={"type": "date"})}


class RenewalActivityForm(forms.ModelForm):
    class Meta:
        model = RenewalActivity
        exclude = ["created_by", "updated_by"]
        widgets = {"due_date": forms.DateInput(attrs={"type": "date"})}
