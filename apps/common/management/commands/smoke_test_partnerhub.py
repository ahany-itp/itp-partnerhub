from datetime import timedelta
from django.contrib.auth import get_user_model
from django.core.management import BaseCommand, call_command
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import UserRole
from apps.catalog.models import ProductFamily, ProductService
from apps.common.choices import SolutionFamily
from apps.leads.models import CustomerAccount, CustomerContact, Lead
from apps.leads.services import approve_lead
from apps.notifications.models import Notification
from apps.partners.models import PartnerApplication, PartnerBusinessPlan, PartnerTier
from apps.partners.services import approve_partner_application
from apps.pricing.models import PricingRequest, PricingRequestLine
from apps.renewals.models import Renewal
from apps.reviews.models import MonthlyReview, ReviewActionItem
from apps.technical_requests.models import TechnicalRequest

User = get_user_model()


class Command(BaseCommand):
    help = "Run an end-to-end PartnerHub smoke test using real Django models and workflows."

    def add_arguments(self, parser):
        parser.add_argument("--reset-smoke", action="store_true", help="Delete previous smoke-test records before running.")

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset_smoke"]:
            self._cleanup()

        call_command("seed_initial_data", verbosity=0)

        internal_user, _ = User.objects.update_or_create(
            email="channel.manager@it-pillars.test",
            defaults={
                "username": "channel.manager@it-pillars.test",
                "first_name": "Channel",
                "last_name": "Manager",
                "role": UserRole.CHANNEL_MANAGER,
                "is_staff": True,
                "is_active": True,
            },
        )
        internal_user.set_password("TestPass12345!")
        internal_user.save()

        tier = PartnerTier.objects.get(name="Growth")
        application, _ = PartnerApplication.objects.update_or_create(
            main_contact_email="partner.admin@smoke.test",
            defaults={
                "company_name": "Smoke Test Partner",
                "website": "https://smokepartner.example.com",
                "country": "Saudi Arabia",
                "city": "Riyadh",
                "industry": "IT Services",
                "company_size": "11-50",
                "main_contact_name": "Partner Admin",
                "main_contact_phone": "+966500000000",
                "main_contact_job_title": "General Manager",
                "solution_focus": [SolutionFamily.MANAGE_ENGINE, SolutionFamily.ZOHO],
                "target_industries": "Government, Enterprise, Mid-market",
                "target_customer_size": "Mid-market",
                "expected_quarterly_revenue": 250000,
                "expected_annual_revenue": 1000000,
                "business_plan_summary": "Smoke test partner application.",
            },
        )
        partner, partner_user = approve_partner_application(
            application=application,
            tier=tier,
            channel_manager=internal_user,
            reviewer=internal_user,
        )
        partner_user.set_password("PartnerPass12345!")
        partner_user.save()

        business_plan, _ = PartnerBusinessPlan.objects.update_or_create(
            partner=partner,
            version=1,
            defaults={
                "target_industries": "Government and enterprise",
                "target_regions": "KSA",
                "target_client_size": "Mid-market",
                "solution_focus": [SolutionFamily.MANAGE_ENGINE],
                "marketing_strategy": "Joint webinars and account-based campaigns.",
                "sales_strategy": "Qualified lead registration and pipeline reviews.",
                "expected_monthly_leads": 5,
                "expected_quarterly_pipeline": 500000,
                "expected_annual_revenue": 1500000,
                "status": PartnerBusinessPlan.Status.SUBMITTED,
                "created_by": partner_user,
                "updated_by": partner_user,
            },
        )

        family, _ = ProductFamily.objects.get_or_create(
            name="ManageEngine",
            defaults={"family_type": SolutionFamily.MANAGE_ENGINE, "description": "ManageEngine solutions"},
        )
        product, _ = ProductService.objects.update_or_create(
            name="Smoke Test ManageEngine License",
            defaults={
                "family": family,
                "product_type": ProductService.ProductType.LICENSE,
                "sku": "SMOKE-ME-001",
                "description": "Smoke test product.",
                "created_by": internal_user,
                "updated_by": internal_user,
            },
        )

        customer, _ = CustomerAccount.objects.update_or_create(
            domain="smokecustomer.example.com",
            defaults={
                "name": "Smoke Test Customer",
                "website": "https://smokecustomer.example.com",
                "country": "Saudi Arabia",
                "city": "Riyadh",
                "industry": "Enterprise",
                "company_size": "501-1000",
                "created_by": partner_user,
                "updated_by": partner_user,
            },
        )
        contact, _ = CustomerContact.objects.update_or_create(
            customer=customer,
            email="buyer@smokecustomer.example.com",
            defaults={
                "name": "Customer Buyer",
                "phone": "+966511111111",
                "job_title": "IT Manager",
                "created_by": partner_user,
                "updated_by": partner_user,
            },
        )
        lead, _ = Lead.objects.update_or_create(
            partner=partner,
            customer=customer,
            defaults={
                "contact": contact,
                "status": Lead.Status.SUBMITTED,
                "solution_family": SolutionFamily.MANAGE_ENGINE,
                "product": product,
                "estimated_value": 300000,
                "expected_close_date": timezone.localdate() + timedelta(days=60),
                "business_need": "Improve IT operations visibility.",
                "budget_available": True,
                "decision_maker_identified": True,
                "created_by": partner_user,
                "updated_by": partner_user,
            },
        )

        opportunity = getattr(lead, "opportunity", None)
        if not opportunity:
            opportunity = approve_lead(lead, reviewer=internal_user, protection_days=90, note="Smoke test approval")

        protection = opportunity.deal_protection

        pricing, _ = PricingRequest.objects.update_or_create(
            opportunity=opportunity,
            partner=partner,
            defaults={
                "requested_discount": 10,
                "justification": "Smoke test pricing request.",
                "created_by": partner_user,
                "updated_by": partner_user,
            },
        )
        PricingRequestLine.objects.get_or_create(
            pricing_request=pricing,
            product=product,
            defaults={"quantity": 1, "license_term": "1 year", "estimated_price": 300000, "created_by": partner_user, "updated_by": partner_user},
        )

        technical_request, _ = TechnicalRequest.objects.update_or_create(
            opportunity=opportunity,
            partner=partner,
            request_type=TechnicalRequest.RequestType.DEMO,
            defaults={
                "customer_requirement": "Product demo for IT operations use case.",
                "preferred_date": timezone.now() + timedelta(days=7),
                "created_by": partner_user,
                "updated_by": partner_user,
            },
        )

        renewal, _ = Renewal.objects.update_or_create(
            customer=customer,
            product=product,
            partner=partner,
            defaults={
                "expiry_date": timezone.localdate() + timedelta(days=120),
                "renewal_value": 250000,
                "created_by": internal_user,
                "updated_by": internal_user,
            },
        )

        review, _ = MonthlyReview.objects.update_or_create(
            partner=partner,
            review_month=timezone.localdate().replace(day=1),
            defaults={
                "scheduled_at": timezone.now() + timedelta(days=14),
                "forecast_value": 300000,
                "pipeline_summary": "Smoke test pipeline review.",
                "created_by": internal_user,
                "updated_by": internal_user,
            },
        )
        ReviewActionItem.objects.get_or_create(
            review=review,
            title="Follow up on smoke test opportunity",
            defaults={"owner": internal_user, "due_date": timezone.localdate() + timedelta(days=7), "created_by": internal_user, "updated_by": internal_user},
        )

        Notification.objects.get_or_create(
            recipient=partner_user,
            title="Smoke test notification",
            defaults={"message": "PartnerHub smoke test completed.", "level": Notification.Level.SUCCESS},
        )

        checks = {
            "partner_created": bool(partner.pk),
            "partner_user_created": bool(partner_user.pk),
            "business_plan_created": bool(business_plan.pk),
            "lead_protected": lead.status == Lead.Status.PROTECTED,
            "opportunity_created": bool(opportunity.pk),
            "deal_protection_created": bool(protection.pk),
            "pricing_created": bool(pricing.pk),
            "technical_request_created": bool(technical_request.pk),
            "renewal_created": bool(renewal.pk),
            "review_created": bool(review.pk),
        }

        failed = [name for name, ok in checks.items() if not ok]
        if failed:
            raise RuntimeError(f"Smoke test failed: {failed}")

        self.stdout.write(self.style.SUCCESS("PartnerHub smoke test passed."))
        self.stdout.write(f"Internal test login: channel.manager@it-pillars.test / TestPass12345!")
        self.stdout.write(f"Partner test login: partner.admin@smoke.test / PartnerPass12345!")
        self.stdout.write(f"Partner: {partner.name} | Lead: {lead.lead_id} | Opportunity: {opportunity.opportunity_id} | Pricing: {pricing.request_id}")

    def _cleanup(self):
        # Delete by recognizable smoke-test data. Cascades remove related records.
        PartnerApplication.objects.filter(main_contact_email="partner.admin@smoke.test").delete()
        CustomerAccount.objects.filter(domain="smokecustomer.example.com").delete()
        User.objects.filter(email__in=["channel.manager@it-pillars.test", "partner.admin@smoke.test"]).delete()
