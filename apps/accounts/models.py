from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class UserRole(models.TextChoices):
    SUPER_ADMIN = "super_admin", "Super Admin"
    CHANNEL_MANAGER = "channel_manager", "Channel Manager"
    SALES_MANAGER = "sales_manager", "Sales Manager"
    PRE_SALES_ENGINEER = "pre_sales_engineer", "Pre-Sales Engineer"
    FINANCE_MANAGER = "finance_manager", "Finance / Commercial Manager"
    MARKETING_MANAGER = "marketing_manager", "Marketing Manager"
    EXECUTIVE_VIEWER = "executive_viewer", "Executive Viewer"
    PARTNER_ADMIN = "partner_admin", "Partner Admin"
    PARTNER_SALES = "partner_sales", "Partner Sales User"
    PARTNER_PRE_SALES = "partner_pre_sales", "Partner Pre-Sales User"


class User(AbstractUser):
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=40, choices=UserRole.choices, default=UserRole.PARTNER_SALES)
    partner = models.ForeignKey(
        "partners.Partner",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
    )
    phone = models.CharField(max_length=50, blank=True)
    job_title = models.CharField(max_length=120, blank=True)
    department = models.CharField(max_length=120, blank=True)
    is_email_verified = models.BooleanField(default=False)
    must_accept_terms = models.BooleanField(default=False)
    terms_accepted_at = models.DateTimeField(null=True, blank=True)
    activated_at = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    @property
    def is_internal(self):
        return self.role in {
            UserRole.SUPER_ADMIN,
            UserRole.CHANNEL_MANAGER,
            UserRole.SALES_MANAGER,
            UserRole.PRE_SALES_ENGINEER,
            UserRole.FINANCE_MANAGER,
            UserRole.MARKETING_MANAGER,
            UserRole.EXECUTIVE_VIEWER,
        } or self.is_superuser

    @property
    def is_partner(self):
        return self.role in {
            UserRole.PARTNER_ADMIN,
            UserRole.PARTNER_SALES,
            UserRole.PARTNER_PRE_SALES,
        }

    def accept_terms(self):
        self.must_accept_terms = False
        self.terms_accepted_at = timezone.now()
        self.save(update_fields=["must_accept_terms", "terms_accepted_at"])
