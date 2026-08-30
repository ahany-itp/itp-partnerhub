from django import forms
from .models import ProtectionExtensionRequest


class ProtectionExtensionRequestForm(forms.ModelForm):
    class Meta:
        model = ProtectionExtensionRequest
        fields = ["requested_days", "reason", "recent_activity"]
        widgets = {
            "reason": forms.Textarea(attrs={"rows": 4}),
            "recent_activity": forms.Textarea(attrs={"rows": 4}),
        }
