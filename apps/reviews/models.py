from django.db import models
from apps.common.models import OwnedModel


class MonthlyReview(OwnedModel):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        COMPLETED = "completed", "Completed"
        OVERDUE = "overdue", "Overdue"
        CANCELLED = "cancelled", "Cancelled"

    partner = models.ForeignKey("partners.Partner", on_delete=models.CASCADE, related_name="monthly_reviews")
    review_month = models.DateField()
    scheduled_at = models.DateTimeField(null=True, blank=True)
    meeting_link = models.URLField(blank=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.SCHEDULED)
    pipeline_summary = models.TextField(blank=True)
    forecast_value = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.partner} - {self.review_month}"


class ReviewActionItem(OwnedModel):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        IN_PROGRESS = "in_progress", "In Progress"
        DONE = "done", "Done"
        OVERDUE = "overdue", "Overdue"

    review = models.ForeignKey(MonthlyReview, on_delete=models.CASCADE, related_name="action_items")
    title = models.CharField(max_length=255)
    owner = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="review_action_items")
    due_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.OPEN)
    notes = models.TextField(blank=True)
