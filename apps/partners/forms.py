from django import forms
from django.contrib.auth import get_user_model
from .models import PartnerApplication, Partner, PartnerBusinessPlan, PartnerDocument, PartnerTier

User = get_user_model()


class PartnerApplicationForm(forms.ModelForm):
    class Meta:
        model = PartnerApplication
        fields = [
            "company_name", "website", "country", "city", "industry", "company_size",
            "main_contact_name", "main_contact_email", "main_contact_phone", "main_contact_job_title",
            "sales_contact_name", "sales_contact_email", "pre_sales_contact_name", "pre_sales_contact_email",
            "solution_focus", "target_industries", "target_customer_size",
            "expected_quarterly_revenue", "expected_annual_revenue", "business_plan_summary",
        ]
        widgets = {
            "solution_focus": forms.Textarea(attrs={"rows": 2, "placeholder": "ManageEngine, Zoho, Implementation, Support"}),
            "target_industries": forms.Textarea(attrs={"rows": 3}),
            "business_plan_summary": forms.Textarea(attrs={"rows": 5}),
        }


class PartnerApplicationReviewForm(forms.Form):
    decision = forms.ChoiceField(choices=[("approve", "Approve"), ("reject", "Reject"), ("more_info", "Request More Information")])
    tier = forms.ModelChoiceField(queryset=PartnerTier.objects.none(), required=False)
    channel_manager = forms.ModelChoiceField(queryset=User.objects.none(), required=False)
    pre_sales = forms.ModelChoiceField(queryset=User.objects.none(), required=False)
    review_notes = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}), required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["tier"].queryset = PartnerTier.objects.filter(is_active=True)
        self.fields["channel_manager"].queryset = User.objects.filter(is_active=True)
        self.fields["pre_sales"].queryset = User.objects.filter(is_active=True)


class PartnerProfileForm(forms.ModelForm):
    class Meta:
        model = Partner
        fields = [
            "name", "website", "logo", "country", "city", "industry", "company_size",
            "main_contact_name", "main_contact_email", "main_contact_phone",
            "specializations", "target_industries", "target_customer_size", "notes",
        ]


class PartnerAdminForm(forms.ModelForm):
    class Meta:
        model = Partner
        fields = [
            "name", "status", "tier", "website", "country", "city", "industry", "company_size",
            "main_contact_name", "main_contact_email", "main_contact_phone", "assigned_channel_manager",
            "assigned_pre_sales", "specializations", "target_industries", "target_customer_size", "notes",
        ]


class PartnerTierForm(forms.ModelForm):
    class Meta:
        model = PartnerTier
        fields = [
            "name", "description", "max_new_license_discount", "max_renewal_margin",
            "max_professional_services_margin", "quarterly_target", "annual_target",
            "minimum_leads", "is_active",
        ]


class PartnerDocumentForm(forms.ModelForm):
    class Meta:
        model = PartnerDocument
        fields = ["document_type", "file", "expiry_date"]
        widgets = {"expiry_date": forms.DateInput(attrs={"type": "date"})}


class PartnerDocumentReviewForm(forms.ModelForm):
    class Meta:
        model = PartnerDocument
        fields = ["status", "expiry_date", "rejection_reason"]
        widgets = {"expiry_date": forms.DateInput(attrs={"type": "date"})}


class PartnerBusinessPlanForm(forms.ModelForm):
    class Meta:
        model = PartnerBusinessPlan
        exclude = ["partner", "version", "status", "reviewer_notes", "created_by", "updated_by"]
        widgets = {
            "target_industries": forms.Textarea(attrs={"rows": 3}),
            "target_regions": forms.Textarea(attrs={"rows": 3}),
            "marketing_strategy": forms.Textarea(attrs={"rows": 4}),
            "sales_strategy": forms.Textarea(attrs={"rows": 4}),
            "key_target_accounts": forms.Textarea(attrs={"rows": 4}),
            "required_itp_support": forms.Textarea(attrs={"rows": 4}),
        }


class PartnerBusinessPlanReviewForm(forms.ModelForm):
    class Meta:
        model = PartnerBusinessPlan
        fields = ["status", "reviewer_notes"]
        widgets = {"reviewer_notes": forms.Textarea(attrs={"rows": 4})}
