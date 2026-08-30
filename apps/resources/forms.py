from django import forms
from .models import PartnerResource


class PartnerResourceForm(forms.ModelForm):
    class Meta:
        model = PartnerResource
        exclude = ["created_by", "updated_by"]
