from django.db import models
from apps.common.models import OwnedModel


class PricingRequest(OwnedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUBMITTED = "submitted", "Submitted"
        CHANNEL_REVIEW = "channel_review", "Channel Review"
        FINANCE_REVIEW = "finance_review", "Finance Review"
        MANAGEMENT_REVIEW = "management_review", "Management Review"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        EXPIRED = "expired", "Expired"

    request_id = models.CharField(max_length=40, unique=True, blank=True)
    opportunity = models.ForeignKey("opportunities.Opportunity", on_delete=models.CASCADE, related_name="pricing_requests")
    partner = models.ForeignKey("partners.Partner", on_delete=models.CASCADE, related_name="pricing_requests")
    status = models.CharField(max_length=40, choices=Status.choices, default=Status.SUBMITTED)
    requested_discount = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    approved_discount = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    justification = models.TextField(blank=True)
    approval_notes = models.TextField(blank=True)
    valid_until = models.DateField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.request_id:
            self.request_id = f"PRC-{PricingRequest.objects.count()+1:06d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.request_id


class PricingRequestLine(OwnedModel):
    pricing_request = models.ForeignKey(PricingRequest, on_delete=models.CASCADE, related_name="lines")
    product = models.ForeignKey("catalog.ProductService", on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    license_term = models.CharField(max_length=120, blank=True)
    service_scope = models.TextField(blank=True)
    estimated_price = models.DecimalField(max_digits=14, decimal_places=2, default=0)


class PricingApproval(OwnedModel):
    pricing_request = models.ForeignKey(PricingRequest, on_delete=models.CASCADE, related_name="approvals")
    decision = models.CharField(max_length=30)
    note = models.TextField(blank=True)
    approved_discount = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)


class PricingAttachment(OwnedModel):
    pricing_request = models.ForeignKey(PricingRequest, on_delete=models.CASCADE, related_name="attachments")
    file = models.FileField(upload_to="pricing/attachments/")
    title = models.CharField(max_length=255, blank=True)
