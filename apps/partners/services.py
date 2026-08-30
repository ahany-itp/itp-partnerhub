from django.contrib.auth import get_user_model
from django.db import transaction
from apps.accounts.models import UserRole
from apps.common.choices import PartnerStatus
from .models import Partner, PartnerApplication, PartnerTier

User = get_user_model()


@transaction.atomic
def approve_partner_application(application, tier, channel_manager=None, pre_sales=None, reviewer=None):
    partner = Partner.objects.create(
        name=application.company_name,
        website=application.website,
        country=application.country,
        city=application.city,
        industry=application.industry,
        company_size=application.company_size,
        main_contact_name=application.main_contact_name,
        main_contact_email=application.main_contact_email,
        main_contact_phone=application.main_contact_phone,
        tier=tier,
        status=PartnerStatus.ACTIVE,
        assigned_channel_manager=channel_manager,
        assigned_pre_sales=pre_sales,
        target_industries=application.target_industries,
        target_customer_size=application.target_customer_size,
        created_by=reviewer,
        updated_by=reviewer,
    )
    application.status = PartnerApplication.Status.APPROVED
    application.approved_partner = partner
    application.updated_by = reviewer
    application.save(update_fields=["status", "approved_partner", "updated_by", "updated_at"])

    user, created = User.objects.get_or_create(
        email=application.main_contact_email,
        defaults={
            "username": application.main_contact_email,
            "first_name": application.main_contact_name.split(" ")[0],
            "role": UserRole.PARTNER_ADMIN,
            "partner": partner,
            "must_accept_terms": True,
            "is_active": True,
        },
    )
    if not created:
        user.partner = partner
        user.role = UserRole.PARTNER_ADMIN
        user.must_accept_terms = True
        user.save(update_fields=["partner", "role", "must_accept_terms"])
    return partner, user
