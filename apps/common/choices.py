from django.db import models


class PartnerStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    APPROVED = "approved", "Approved"
    ACTIVE = "active", "Active"
    SUSPENDED = "suspended", "Suspended"
    INACTIVE = "inactive", "Inactive"
    TERMINATED = "terminated", "Terminated"


class SolutionFamily(models.TextChoices):
    MANAGE_ENGINE = "manageengine", "ManageEngine"
    ZOHO = "zoho", "Zoho"
    IMPLEMENTATION = "implementation", "Implementation Services"
    SUPPORT = "support", "Support Services"
    CONSULTATION = "consultation", "Consultation Services"
    TRAINING = "training", "Training"
    RENEWALS = "renewals", "Renewals"


class ReviewDecision(models.TextChoices):
    APPROVE = "approve", "Approve"
    REJECT = "reject", "Reject"
    MORE_INFO = "more_info", "Request More Information"
