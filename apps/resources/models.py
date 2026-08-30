from django.db import models
from apps.common.models import OwnedModel


class PartnerResource(OwnedModel):
    class Category(models.TextChoices):
        SALES = "sales", "Sales Material"
        TECHNICAL = "technical", "Technical Material"
        COMMERCIAL = "commercial", "Commercial Material"
        PROGRAM = "program", "Partner Program Material"
        MARKETING = "marketing", "Marketing Material"
        TRAINING = "training", "Training Material"
        TEMPLATE = "template", "Proposal Template"

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=40, choices=Category.choices)
    product_family = models.ForeignKey("catalog.ProductFamily", on_delete=models.SET_NULL, null=True, blank=True)
    file = models.FileField(upload_to="resources/")
    version = models.CharField(max_length=40, blank=True)
    language = models.CharField(max_length=40, default="English")
    access_tiers = models.ManyToManyField("partners.PartnerTier", blank=True)
    is_published = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class ResourceDownload(OwnedModel):
    resource = models.ForeignKey(PartnerResource, on_delete=models.CASCADE, related_name="downloads")
    partner = models.ForeignKey("partners.Partner", on_delete=models.CASCADE, related_name="resource_downloads")
