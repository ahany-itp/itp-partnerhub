from django import forms
from .models import Opportunity, OpportunityActivity

class OpportunityUpdateForm(forms.ModelForm):
    class Meta:
        model = Opportunity
        fields = ["stage", "estimated_value", "probability", "expected_close_date", "next_action"]
        widgets = {"expected_close_date": forms.DateInput(attrs={"type": "date"})}

class OpportunityActivityForm(forms.ModelForm):
    class Meta:
        model = OpportunityActivity
        fields = ["activity_type", "note", "next_action", "due_date"]
        widgets = {"due_date": forms.DateInput(attrs={"type": "date"})}
