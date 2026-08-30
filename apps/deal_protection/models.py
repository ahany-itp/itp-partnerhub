from datetime import timedelta
from django.db import models
from django.utils import timezone
from apps.common.choices import SolutionFamily
from apps.common.models import OwnedModel


class DealProtection(OwnedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending Approval"
        PROTECTED = "protected", "Protected"
        EXPIRING_SOON = "expiring_soon", "Expiring Soon"
        EXTENDED = "extended", "Extended"
        EXPIRED = "expired", "Expired"
        RELEASED = "released", "Released"
        DISPUTED = "disputed", "Disputed"
        CLOSED_WON = "closed_won", "Closed Won"
        CLOSED_LOST = "closed_lost", "Closed Lost"

    lead = models.OneToOneField("leads.Lead", on_delete=models.CASCADE, related_name="deal_protection")
    opportunity = models.OneToOneField("opportunities.Opportunity", on_delete=models.CASCADE, related_name="deal_protection")
    partner = models.ForeignKey("partners.Partner", on_delete=models.CASCADE, related_name="deal_protections")
    customer = models.ForeignKey("leads.CustomerAccount", on_delete=models.PROTECT, related_name="deal_protections")
    solution_family = models.CharField(max_length=40, choices=SolutionFamily.choices)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.PROTECTED)
    protection_days = models.PositiveIntegerField(default=90)
    start_date = models.DateField(default=timezone.localdate)
    expiry_date = models.DateField(null=True, blank=True)
    scope = models.TextField(blank=True)
    notes = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        if not self.expiry_date:
            self.expiry_date = self.start_date + timedelta(days=self.protection_days)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.partner} - {self.customer}"


class ProtectionExtensionRequest(OwnedModel):
    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Submitted"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    protection = models.ForeignKey(DealProtection, on_delete=models.CASCADE, related_name="extension_requests")
    requested_days = models.PositiveIntegerField(default=30)
    reason = models.TextField()
    recent_activity = models.TextField(blank=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.SUBMITTED)
    reviewer_notes = models.TextField(blank=True)
