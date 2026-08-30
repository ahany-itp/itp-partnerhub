from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from apps.accounts.models import UserRole
from apps.catalog.models import ProductFamily, SupportPackage
from apps.common.choices import SolutionFamily
from apps.partners.models import PartnerTier
from apps.common.permissions import sync_role_permissions


class Command(BaseCommand):
    help = "Seed initial roles, partner tiers, product families, and support packages."

    def handle(self, *args, **options):
        for _, role_label in UserRole.choices:
            Group.objects.get_or_create(name=role_label)
        sync_role_permissions()

        tiers = [
            ("Elite", 15, 15, 15),
            ("Professional", 12.5, 12.5, 12.5),
            ("Growth", 10, 10, 10),
        ]
        for name, new_license, renewal, services in tiers:
            PartnerTier.objects.update_or_create(
                name=name,
                defaults={
                    "max_new_license_discount": new_license,
                    "max_renewal_margin": renewal,
                    "max_professional_services_margin": services,
                    "is_active": True,
                },
            )

        for value, label in SolutionFamily.choices:
            ProductFamily.objects.get_or_create(name=label, defaults={"family_type": value})

        packages = [
            ("Silver", "Standard SLA", "Business hours"),
            ("Gold", "Priority SLA", "Extended business hours"),
            ("Platinum", "Premium SLA", "24/7 for critical incidents"),
        ]
        for name, sla, availability in packages:
            SupportPackage.objects.get_or_create(name=name, defaults={"sla_response_time": sla, "availability": availability})

        self.stdout.write(self.style.SUCCESS("Initial PartnerHub data seeded successfully."))
