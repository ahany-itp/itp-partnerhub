from django.db import models
from apps.common.choices import SolutionFamily
from apps.common.models import OwnedModel, TimeStampedModel


class ProductFamily(TimeStampedModel):
    name = models.CharField(max_length=120, unique=True)
    family_type = models.CharField(max_length=40, choices=SolutionFamily.choices)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class ProductService(OwnedModel):
    class ProductType(models.TextChoices):
        LICENSE = "license", "License"
        SERVICE = "service", "Service"
        SUPPORT = "support", "Support"
        TRAINING = "training", "Training"
        RENEWAL = "renewal", "Renewal"

    name = models.CharField(max_length=255)
    family = models.ForeignKey(ProductFamily, on_delete=models.PROTECT, related_name="products")
    product_type = models.CharField(max_length=30, choices=ProductType.choices)
    sku = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    margin_eligible = models.BooleanField(default=True)
    requires_technical_review = models.BooleanField(default=False)
    requires_pricing_approval = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["family__name", "name"]

    def __str__(self):
        return self.name


class SupportPackage(OwnedModel):
    name = models.CharField(max_length=80, unique=True)
    description = models.TextField(blank=True)
    sla_response_time = models.CharField(max_length=120, blank=True)
    availability = models.CharField(max_length=120, blank=True)
    channels = models.CharField(max_length=255, blank=True)
    root_cause_analysis = models.BooleanField(default=False)
    proactive_monitoring = models.BooleanField(default=False)
    health_checks = models.BooleanField(default=False)
    dedicated_account_manager = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name
