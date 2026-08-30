from django.db import models
from apps.common.models import OwnedModel


class Renewal(OwnedModel):
    class Status(models.TextChoices):
        UPCOMING = "upcoming", "Upcoming"
        ASSIGNED = "assigned", "Assigned to Partner"
        IN_PROGRESS = "in_progress", "In Progress"
        QUOTE_REQUESTED = "quote_requested", "Quote Requested"
        QUOTE_SENT = "quote_sent", "Quote Sent"
        PENDING_CUSTOMER = "pending_customer", "Pending Customer"
        RENEWED = "renewed", "Renewed"
        LOST = "lost", "Lost"
        CANCELLED = "cancelled", "Cancelled"

    renewal_id = models.CharField(max_length=40, unique=True, blank=True)
    customer = models.ForeignKey("leads.CustomerAccount", on_delete=models.PROTECT, related_name="renewals")
    partner = models.ForeignKey("partners.Partner", on_delete=models.SET_NULL, null=True, blank=True, related_name="renewals")
    product = models.ForeignKey("catalog.ProductService", on_delete=models.SET_NULL, null=True, blank=True, related_name="renewals")
    expiry_date = models.DateField()
    renewal_value = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    status = models.CharField(max_length=40, choices=Status.choices, default=Status.UPCOMING)
    notes = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        if not self.renewal_id:
            self.renewal_id = f"REN-{Renewal.objects.count()+1:06d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.renewal_id


class RenewalActivity(OwnedModel):
    renewal = models.ForeignKey(Renewal, on_delete=models.CASCADE, related_name="activities")
    note = models.TextField()
    next_action = models.CharField(max_length=255, blank=True)
    due_date = models.DateField(null=True, blank=True)
