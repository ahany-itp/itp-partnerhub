from django import forms
from .models import CustomerAccount, CustomerContact, Lead, LeadInformationRequest


class CustomerAccountForm(forms.ModelForm):
    class Meta:
        model = CustomerAccount
        exclude = ["created_by", "updated_by"]


class CustomerContactForm(forms.ModelForm):
    class Meta:
        model = CustomerContact
        exclude = ["created_by", "updated_by"]


class LeadForm(forms.ModelForm):
    customer_name = forms.CharField(max_length=255)
    customer_domain = forms.CharField(max_length=255, required=False)
    customer_website = forms.URLField(required=False)
    customer_country = forms.CharField(max_length=120, required=False)
    customer_city = forms.CharField(max_length=120, required=False)
    customer_industry = forms.CharField(max_length=120, required=False)
    customer_size = forms.CharField(max_length=120, required=False)
    contact_name = forms.CharField(max_length=160, required=False)
    contact_email = forms.EmailField(required=False)
    contact_phone = forms.CharField(max_length=60, required=False)
    contact_job_title = forms.CharField(max_length=120, required=False)

    class Meta:
        model = Lead
        fields = [
            "solution_family", "product", "estimated_value", "expected_close_date",
            "business_need", "pain_points", "budget_available", "decision_maker_identified",
            "timeline", "competitors", "existing_relationship", "requested_support",
        ]
        widgets = {"expected_close_date": forms.DateInput(attrs={"type": "date"})}


class LeadReviewForm(forms.Form):
    decision = forms.ChoiceField(choices=[("approve", "Approve"), ("reject", "Reject"), ("more_info", "Request More Information")])
    note = forms.CharField(widget=forms.Textarea, required=False)
    protection_days = forms.IntegerField(min_value=1, initial=90, required=False)


class LeadInformationResponseForm(forms.ModelForm):
    class Meta:
        model = LeadInformationRequest
        fields = ["response"]
        widgets = {"response": forms.Textarea(attrs={"rows": 4})}
