from django.db import models
from apps.common.models import OwnedModel


class TechnicalRequest(OwnedModel):
    class RequestType(models.TextChoices):
        DEMO = "demo", "Demo"
        POC = "poc", "POC"
        BOQ_REVIEW = "boq_review", "BOQ Review"
        ASSESSMENT = "assessment", "Technical Assessment"
        SOLUTION_DESIGN = "solution_design", "Solution Design"
        IMPLEMENTATION_ESTIMATE = "implementation_estimate", "Implementation Estimate"
        PROPOSAL_SUPPORT = "proposal_support", "Proposal Support"
        SUPPORT_PACKAGE = "support_package", "Support Package Recommendation"

    class Status(models.TextChoices):
        REQUESTED = "requested", "Requested"
        UNDER_REVIEW = "under_review", "Under Review"
        ASSIGNED = "assigned", "Assigned"
        SCHEDULED = "scheduled", "Scheduled"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    request_id = models.CharField(max_length=40, unique=True, blank=True)
    opportunity = models.ForeignKey("opportunities.Opportunity", on_delete=models.CASCADE, related_name="technical_requests")
    partner = models.ForeignKey("partners.Partner", on_delete=models.CASCADE, related_name="technical_requests")
    request_type = models.CharField(max_length=40, choices=RequestType.choices)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.REQUESTED)
    customer_requirement = models.TextField()
    preferred_date = models.DateTimeField(null=True, blank=True)
    scheduled_date = models.DateTimeField(null=True, blank=True)
    meeting_link = models.URLField(blank=True)
    assigned_engineer = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_technical_requests")
    outcome_notes = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        if not self.request_id:
            self.request_id = f"TECH-{TechnicalRequest.objects.count()+1:06d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.request_id


class TechnicalRequestAttachment(OwnedModel):
    technical_request = models.ForeignKey(TechnicalRequest, on_delete=models.CASCADE, related_name="attachments")
    file = models.FileField(upload_to="technical_requests/attachments/")
    title = models.CharField(max_length=255, blank=True)


class TechnicalRequestUpdate(OwnedModel):
    technical_request = models.ForeignKey(TechnicalRequest, on_delete=models.CASCADE, related_name="updates")
    status = models.CharField(max_length=30, blank=True)
    note = models.TextField()
    partner_visible = models.BooleanField(default=True)
