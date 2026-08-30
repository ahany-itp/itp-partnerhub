from datetime import timedelta
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import UserRole
from apps.catalog.models import ProductFamily, ProductService
from apps.common.choices import SolutionFamily
from apps.deal_protection.models import DealProtection
from apps.leads.models import CustomerAccount, Lead
from apps.leads.services import approve_lead
from apps.opportunities.models import Opportunity
from apps.partners.models import Partner, PartnerTier

User = get_user_model()


class PartnerHubCoreProcessTests(TestCase):
    def setUp(self):
        call_command("seed_initial_data", verbosity=0)
        self.internal_user = User.objects.create_user(
            username="internal@test.local",
            email="internal@test.local",
            password="TestPass12345!",
            role=UserRole.CHANNEL_MANAGER,
            is_staff=True,
        )
        self.tier = PartnerTier.objects.get(name="Growth")
        self.partner = Partner.objects.create(
            name="Test Partner",
            tier=self.tier,
            status="active",
            main_contact_email="partner@test.local",
            created_by=self.internal_user,
            updated_by=self.internal_user,
        )
        self.partner_user = User.objects.create_user(
            username="partner@test.local",
            email="partner@test.local",
            password="PartnerPass12345!",
            role=UserRole.PARTNER_ADMIN,
            partner=self.partner,
        )
        self.family = ProductFamily.objects.get(name="ManageEngine")
        self.product = ProductService.objects.create(
            name="Test Product",
            family=self.family,
            product_type=ProductService.ProductType.LICENSE,
            created_by=self.internal_user,
            updated_by=self.internal_user,
        )
        self.customer = CustomerAccount.objects.create(
            name="Test Customer",
            domain="testcustomer.example.com",
            created_by=self.partner_user,
            updated_by=self.partner_user,
        )

    def test_seed_data_creates_default_tiers(self):
        self.assertTrue(PartnerTier.objects.filter(name="Elite").exists())
        self.assertTrue(PartnerTier.objects.filter(name="Professional").exists())
        self.assertTrue(PartnerTier.objects.filter(name="Growth").exists())

    def test_approve_lead_creates_opportunity_and_deal_protection(self):
        lead = Lead.objects.create(
            partner=self.partner,
            customer=self.customer,
            status=Lead.Status.SUBMITTED,
            solution_family=SolutionFamily.MANAGE_ENGINE,
            product=self.product,
            estimated_value=100000,
            expected_close_date=timezone.localdate() + timedelta(days=30),
            created_by=self.partner_user,
            updated_by=self.partner_user,
        )
        opportunity = approve_lead(lead, reviewer=self.internal_user)
        lead.refresh_from_db()
        self.assertEqual(lead.status, Lead.Status.PROTECTED)
        self.assertTrue(Opportunity.objects.filter(pk=opportunity.pk).exists())
        self.assertTrue(DealProtection.objects.filter(lead=lead, opportunity=opportunity).exists())

    def test_login_page_loads(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)

    def test_partner_dashboard_requires_login(self):
        response = self.client.get(reverse("partners:partner_dashboard"))
        self.assertEqual(response.status_code, 302)


class CrudPermissionTests(TestCase):
    def setUp(self):
        call_command("seed_initial_data", verbosity=0)
        self.family = ProductFamily.objects.get(name="ManageEngine")
        self.tier = PartnerTier.objects.get(name="Growth")
        self.partner = Partner.objects.create(
            name="Permission Test Partner",
            tier=self.tier,
            status="active",
            main_contact_email="perm-partner@test.local",
        )
        self.partner_admin = User.objects.create_user(
            username="partner-admin@test.local",
            email="partner-admin@test.local",
            password="PartnerPass12345!",
            role=UserRole.PARTNER_ADMIN,
            partner=self.partner,
        )
        self.executive = User.objects.create_user(
            username="executive@test.local",
            email="executive@test.local",
            password="ExecPass12345!",
            role=UserRole.EXECUTIVE_VIEWER,
            is_staff=True,
        )
        self.finance = User.objects.create_user(
            username="finance@test.local",
            email="finance@test.local",
            password="FinancePass12345!",
            role=UserRole.FINANCE_MANAGER,
            is_staff=True,
        )

    def test_partner_admin_can_view_partner_dashboard(self):
        self.client.login(email="partner-admin@test.local", password="PartnerPass12345!")
        response = self.client.get(reverse("partners:partner_dashboard"))
        self.assertEqual(response.status_code, 200)

    def test_partner_admin_cannot_access_admin_catalog_create(self):
        self.client.login(email="partner-admin@test.local", password="PartnerPass12345!")
        response = self.client.get(reverse("catalog:product_create"))
        self.assertEqual(response.status_code, 403)

    def test_executive_viewer_can_view_but_not_create_catalog(self):
        self.client.login(email="executive@test.local", password="ExecPass12345!")
        self.assertEqual(self.client.get(reverse("catalog:product_list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("catalog:product_create")).status_code, 403)

    def test_finance_manager_can_view_pricing_but_not_manage_catalog(self):
        self.client.login(email="finance@test.local", password="FinancePass12345!")
        self.assertEqual(self.client.get(reverse("pricing:pricing_approval_queue")).status_code, 200)
        self.assertEqual(self.client.get(reverse("catalog:product_create")).status_code, 403)

from django.contrib.auth.models import Group, Permission
from django.urls import get_resolver

from apps.common.permissions import (
    CRUD_ACTIONS,
    CRUD_PERMISSION_ROUTES,
    PUBLIC_ROUTES,
    SYSTEM_ROUTES,
    get_permission_catalog,
    route_required_permission,
    user_has_crud_permission,
)


class CrudOptionsMatrixTests(TestCase):
    def setUp(self):
        call_command("seed_initial_data", verbosity=0)
        self.super_admin = User.objects.create_user(
            username="super-admin@test.local",
            email="super-admin@test.local",
            password="AdminPass12345!",
            role=UserRole.SUPER_ADMIN,
            is_staff=True,
        )
        self.executive = User.objects.create_user(
            username="exec-readonly@test.local",
            email="exec-readonly@test.local",
            password="ExecPass12345!",
            role=UserRole.EXECUTIVE_VIEWER,
            is_staff=True,
        )

    def test_every_business_object_has_create_read_update_delete_options(self):
        catalog = get_permission_catalog()
        self.assertGreater(len(catalog), 10)
        for item in catalog:
            actions = {operation["action"] for operation in item["operations"]}
            self.assertEqual(actions, set(CRUD_ACTIONS))

    def test_every_crud_route_points_to_valid_permission(self):
        for route_name in CRUD_PERMISSION_ROUTES:
            required = route_required_permission(route_name, "GET")
            self.assertIsNotNone(required, route_name)
            model_label, action = required
            self.assertIn(action, CRUD_ACTIONS)
            app_label, model_name = model_label.split(".", 1)
            Permission.objects.filter(content_type__app_label=app_label).exists()

    def test_permission_matrix_page_loads_for_super_admin(self):
        self.client.login(email="super-admin@test.local", password="AdminPass12345!")
        response = self.client.get(reverse("accounts:permission_matrix"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create")
        self.assertContains(response, "Read")
        self.assertContains(response, "Update")
        self.assertContains(response, "Delete")

    def test_runtime_uses_editable_group_permission_not_static_role_only(self):
        # Executive viewers start with read-only permissions.
        self.assertTrue(user_has_crud_permission(self.executive, "catalog.ProductService", "read"))
        self.assertFalse(user_has_crud_permission(self.executive, "catalog.ProductService", "create"))

        # Remove the read permission from the group; the runtime check must now deny it.
        group = Group.objects.get(name="Executive Viewer")
        permission = Permission.objects.get(content_type__app_label="catalog", codename="view_productservice")
        group.permissions.remove(permission)
        for cache_name in ("_perm_cache", "_user_perm_cache", "_group_perm_cache"):
            if hasattr(self.executive, cache_name):
                delattr(self.executive, cache_name)
        self.assertFalse(user_has_crud_permission(self.executive, "catalog.ProductService", "read"))
