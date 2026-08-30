from django import forms
from .models import TechnicalRequest, TechnicalRequestUpdate

class TechnicalRequestForm(forms.ModelForm):
    class Meta:
        model = TechnicalRequest
        fields = ["opportunity", "request_type", "customer_requirement", "preferred_date"]
        widgets = {"preferred_date": forms.DateTimeInput(attrs={"type": "datetime-local"})}

class TechnicalRequestAssignmentForm(forms.ModelForm):
    class Meta:
        model = TechnicalRequest
        fields = ["assigned_engineer", "scheduled_date", "meeting_link", "status"]
        widgets = {"scheduled_date": forms.DateTimeInput(attrs={"type": "datetime-local"})}

class TechnicalRequestUpdateForm(forms.ModelForm):
    class Meta:
        model = TechnicalRequestUpdate
        fields = ["status", "note", "partner_visible"]
