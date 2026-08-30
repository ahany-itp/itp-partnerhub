from django import forms
from .models import PricingRequest, PricingRequestLine, PricingApproval

class PricingRequestForm(forms.ModelForm):
    class Meta:
        model = PricingRequest
        fields = ["opportunity", "requested_discount", "justification"]

class PricingRequestLineForm(forms.ModelForm):
    class Meta:
        model = PricingRequestLine
        fields = ["product", "quantity", "license_term", "service_scope", "estimated_price"]

class PricingApprovalForm(forms.ModelForm):
    class Meta:
        model = PricingApproval
        fields = ["decision", "approved_discount", "note"]
