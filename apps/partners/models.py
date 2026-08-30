from django.conf import settings
from django.db import models
from apps.common.choices import PartnerStatus, SolutionFamily
from apps.common.models import OwnedModel, TimeStampedModel


class PartnerTier(TimeStampedModel):
    name = models.CharField(max_length=80, unique=True)
    description = models.TextField(blank=True)
    max_new_license_discount = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    max_renewal_margin = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    max_professional_services_margin = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    quarterly_target = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    annual_target = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    minimum_leads = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-max_new_license_discount"]

    def __str__(self):
        return self.name


class Partner(OwnedModel):
    name = models.CharField(max_length=255)
    partner_id = models.CharField(max_length=40, unique=True, blank=True)
    tier = models.ForeignKey(PartnerTier, on_delete=models.SET_NULL, null=True, blank=True, related_name="partners")
    status = models.CharField(max_length=30, choices=PartnerStatus.choices, default=PartnerStatus.PENDING)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to="partners/logos/", null=True, blank=True)
    country = models.CharField(max_length=120, blank=True)
    city = models.CharField(max_length=120, blank=True)
    industry = models.CharField(max_length=120, blank=True)
    company_size = models.CharField(max_length=120, blank=True)
    main_contact_name = models.CharField(max_length=160, blank=True)
    main_contact_email = models.EmailField(blank=True)
    main_contact_phone = models.CharField(max_length=50, blank=True)
    assigned_channel_manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_partners",
    )
    assigned_pre_sales = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="technical_partners",
    )
    specializations = models.JSONField(default=list, blank=True)
    target_industries = models.TextField(blank=True)
    target_customer_size = models.CharField(max_length=120, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.partner_id:
            prefix = "ITP-P"
            count = Partner.objects.count() + 1
            self.partner_id = f"{prefix}{count:05d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class PartnerApplication(OwnedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUBMITTED = "submitted", "Submitted"
        UNDER_REVIEW = "under_review", "Under Review"
        MORE_INFO = "more_info", "More Information Required"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    company_name = models.CharField(max_length=255)
    website = models.URLField(blank=True)
    country = models.CharField(max_length=120)
    city = models.CharField(max_length=120, blank=True)
    industry = models.CharField(max_length=120, blank=True)
    company_size = models.CharField(max_length=120, blank=True)
    main_contact_name = models.CharField(max_length=160)
    main_contact_email = models.EmailField()
    main_contact_phone = models.CharField(max_length=50, blank=True)
    main_contact_job_title = models.CharField(max_length=120, blank=True)
    sales_contact_name = models.CharField(max_length=160, blank=True)
    sales_contact_email = models.EmailField(blank=True)
    pre_sales_contact_name = models.CharField(max_length=160, blank=True)
    pre_sales_contact_email = models.EmailField(blank=True)
    solution_focus = models.JSONField(default=list, blank=True)
    target_industries = models.TextField(blank=True)
    target_customer_size = models.CharField(max_length=120, blank=True)
    expected_quarterly_revenue = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    expected_annual_revenue = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    business_plan_summary = models.TextField(blank=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.SUBMITTED)
    review_notes = models.TextField(blank=True)
    approved_partner = models.OneToOneField(Partner, on_delete=models.SET_NULL, null=True, blank=True, related_name="application")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.company_name


class PartnerDocument(OwnedModel):
    class DocumentType(models.TextChoices):
        COMPANY_PROFILE = "company_profile", "Company Profile"
        COMMERCIAL_REGISTRATION = "commercial_registration", "Commercial Registration"
        CERTIFICATE = "certificate", "Certificate"
        AUTHORIZATION = "authorization", "Authorization Letter"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending Review"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        EXPIRED = "expired", "Expired"

    partner = models.ForeignKey(Partner, on_delete=models.CASCADE, related_name="documents", null=True, blank=True)
    application = models.ForeignKey(PartnerApplication, on_delete=models.CASCADE, related_name="documents", null=True, blank=True)
    document_type = models.CharField(max_length=40, choices=DocumentType.choices)
    file = models.FileField(upload_to="partners/documents/")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    expiry_date = models.DateField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)

    def __str__(self):
        return f"{self.get_document_type_display()}"


class PartnerBusinessPlan(OwnedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUBMITTED = "submitted", "Submitted"
        UNDER_REVIEW = "under_review", "Under Review"
        APPROVED = "approved", "Approved"
        CHANGES_REQUIRED = "changes_required", "Changes Required"
        REJECTED = "rejected", "Rejected"

    partner = models.ForeignKey(Partner, on_delete=models.CASCADE, related_name="business_plans")
    version = models.PositiveIntegerField(default=1)
    target_industries = models.TextField(blank=True)
    target_regions = models.TextField(blank=True)
    target_client_size = models.CharField(max_length=120, blank=True)
    solution_focus = models.JSONField(default=list, blank=True)
    marketing_strategy = models.TextField(blank=True)
    sales_strategy = models.TextField(blank=True)
    expected_monthly_leads = models.PositiveIntegerField(default=0)
    expected_quarterly_pipeline = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    expected_annual_revenue = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    key_target_accounts = models.TextField(blank=True)
    required_itp_support = models.TextField(blank=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.DRAFT)
    reviewer_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-version", "-created_at"]
        unique_together = ("partner", "version")

    def __str__(self):
        return f"{self.partner} Business Plan v{self.version}"
