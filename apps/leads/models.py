from django.conf import settings
from django.db import models
from apps.common.choices import SolutionFamily
from apps.common.models import OwnedModel, TimeStampedModel


class CustomerAccount(OwnedModel):
    name = models.CharField(max_length=255)
    domain = models.CharField(max_length=255, blank=True, db_index=True)
    website = models.URLField(blank=True)
    country = models.CharField(max_length=120, blank=True)
    city = models.CharField(max_length=120, blank=True)
    industry = models.CharField(max_length=120, blank=True)
    company_size = models.CharField(max_length=120, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class CustomerContact(OwnedModel):
    customer = models.ForeignKey(CustomerAccount, on_delete=models.CASCADE, related_name="contacts")
    name = models.CharField(max_length=160)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=60, blank=True)
    job_title = models.CharField(max_length=120, blank=True)
    department = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return f"{self.name} - {self.customer}"


class Lead(OwnedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUBMITTED = "submitted", "Submitted"
        DUPLICATE_CHECK = "duplicate_check", "Duplicate Check"
        POTENTIAL_DUPLICATE = "potential_duplicate", "Potential Duplicate"
        UNDER_REVIEW = "under_review", "Under Review"
        MORE_INFO = "more_info", "More Information Required"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        PROTECTED = "protected", "Protected"
        CONVERTED = "converted", "Converted to Opportunity"
        EXPIRED = "expired", "Expired"

    partner = models.ForeignKey("partners.Partner", on_delete=models.CASCADE, related_name="leads")
    customer = models.ForeignKey(CustomerAccount, on_delete=models.PROTECT, related_name="leads")
    contact = models.ForeignKey(CustomerContact, on_delete=models.SET_NULL, null=True, blank=True, related_name="leads")
    lead_id = models.CharField(max_length=40, unique=True, blank=True)
    status = models.CharField(max_length=40, choices=Status.choices, default=Status.DRAFT)
    solution_family = models.CharField(max_length=40, choices=SolutionFamily.choices)
    product = models.ForeignKey("catalog.ProductService", on_delete=models.SET_NULL, null=True, blank=True, related_name="leads")
    estimated_value = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    expected_close_date = models.DateField(null=True, blank=True)
    business_need = models.TextField(blank=True)
    pain_points = models.TextField(blank=True)
    budget_available = models.BooleanField(default=False)
    decision_maker_identified = models.BooleanField(default=False)
    timeline = models.CharField(max_length=120, blank=True)
    competitors = models.CharField(max_length=255, blank=True)
    existing_relationship = models.TextField(blank=True)
    requested_support = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)
    review_notes = models.TextField(blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "solution_family"]), models.Index(fields=["expected_close_date"])]

    def save(self, *args, **kwargs):
        if not self.lead_id:
            count = Lead.objects.count() + 1
            self.lead_id = f"LEAD-{count:06d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.lead_id} - {self.customer}"


class LeadAttachment(OwnedModel):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="attachments")
    file = models.FileField(upload_to="leads/attachments/")
    title = models.CharField(max_length=255, blank=True)


class LeadStatusHistory(TimeStampedModel):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="history")
    old_status = models.CharField(max_length=40, blank=True)
    new_status = models.CharField(max_length=40)
    note = models.TextField(blank=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]


class LeadInformationRequest(OwnedModel):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="information_requests")
    message = models.TextField()
    response = models.TextField(blank=True)
    due_date = models.DateField(null=True, blank=True)
    is_resolved = models.BooleanField(default=False)


class DuplicateLeadMatch(TimeStampedModel):
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="duplicate_matches")
    matched_lead = models.ForeignKey(Lead, on_delete=models.CASCADE, null=True, blank=True, related_name="matched_duplicates")
    matched_customer = models.ForeignKey(CustomerAccount, on_delete=models.CASCADE, null=True, blank=True, related_name="duplicate_matches")
    reason = models.CharField(max_length=255)
    confidence = models.PositiveIntegerField(default=50)
    reviewed = models.BooleanField(default=False)
