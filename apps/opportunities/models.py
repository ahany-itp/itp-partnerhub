from django.db import models
from apps.common.choices import SolutionFamily
from apps.common.models import OwnedModel, TimeStampedModel


class Opportunity(OwnedModel):
    class Stage(models.TextChoices):
        LEAD_APPROVED = "lead_approved", "Lead Approved"
        DISCOVERY = "discovery", "Discovery"
        QUALIFIED = "qualified", "Qualified"
        DEMO_REQUESTED = "demo_requested", "Demo Requested"
        DEMO_COMPLETED = "demo_completed", "Demo Completed"
        POC_REQUESTED = "poc_requested", "POC Requested"
        POC_IN_PROGRESS = "poc_in_progress", "POC In Progress"
        PROPOSAL_REQUESTED = "proposal_requested", "Proposal Requested"
        PROPOSAL_SUBMITTED = "proposal_submitted", "Proposal Submitted"
        NEGOTIATION = "negotiation", "Negotiation"
        VERBAL_COMMITMENT = "verbal_commitment", "Verbal Commitment"
        CLOSED_WON = "closed_won", "Closed Won"
        CLOSED_LOST = "closed_lost", "Closed Lost"
        CANCELLED = "cancelled", "Cancelled"

    opportunity_id = models.CharField(max_length=40, unique=True, blank=True)
    lead = models.OneToOneField("leads.Lead", on_delete=models.SET_NULL, null=True, blank=True, related_name="opportunity")
    partner = models.ForeignKey("partners.Partner", on_delete=models.CASCADE, related_name="opportunities")
    customer = models.ForeignKey("leads.CustomerAccount", on_delete=models.PROTECT, related_name="opportunities")
    primary_product = models.ForeignKey("catalog.ProductService", on_delete=models.SET_NULL, null=True, blank=True, related_name="opportunities")
    solution_family = models.CharField(max_length=40, choices=SolutionFamily.choices)
    estimated_value = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    probability = models.PositiveIntegerField(default=10)
    expected_close_date = models.DateField(null=True, blank=True)
    stage = models.CharField(max_length=40, choices=Stage.choices, default=Stage.LEAD_APPROVED)
    next_action = models.CharField(max_length=255, blank=True)
    close_reason = models.TextField(blank=True)
    competitor = models.CharField(max_length=255, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.opportunity_id:
            count = Opportunity.objects.count() + 1
            self.opportunity_id = f"OPP-{count:06d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.opportunity_id} - {self.customer}"


class OpportunityActivity(OwnedModel):
    opportunity = models.ForeignKey(Opportunity, on_delete=models.CASCADE, related_name="activities")
    activity_type = models.CharField(max_length=80, default="note")
    note = models.TextField()
    next_action = models.CharField(max_length=255, blank=True)
    due_date = models.DateField(null=True, blank=True)


class OpportunityDocument(OwnedModel):
    opportunity = models.ForeignKey(Opportunity, on_delete=models.CASCADE, related_name="documents")
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to="opportunities/documents/")
