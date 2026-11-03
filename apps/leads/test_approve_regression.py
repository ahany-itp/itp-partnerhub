"""Regression tests for safe, repeatable lead approval."""
from django.contrib.auth import get_user_model
from django.test import TestCase
from apps.common.choices import SolutionFamily
from apps.deal_protection.models import DealProtection
from apps.leads.models import CustomerAccount, Lead, LeadStatusHistory
from apps.leads.services import approve_lead
from apps.opportunities.models import Opportunity
from apps.partners.models import Partner


class LeadApprovalRegressionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.reviewer = get_user_model().objects.create_user(
            username="approval-reviewer", email="approval-reviewer@test.example", password="test-only-password"
        )
        cls.partner = Partner.objects.create(name="Approval Test Partner")
        cls.customer = CustomerAccount.objects.create(name="Approval Test Customer")

    def create_submitted_lead(self):
        return Lead.objects.create(
            partner=self.partner,
            customer=self.customer,
            solution_family=SolutionFamily.MANAGE_ENGINE,
            status=Lead.Status.SUBMITTED,
        )

    def test_first_approval_creates_opportunity_and_protection(self):
        lead = self.create_submitted_lead()
        opportunity = approve_lead(lead, self.reviewer, protection_days=90)
        lead.refresh_from_db()
        self.assertEqual(lead.status, Lead.Status.PROTECTED)
        self.assertEqual(Opportunity.objects.filter(lead=lead).count(), 1)
        self.assertEqual(DealProtection.objects.filter(lead=lead, opportunity=opportunity).count(), 1)
        self.assertEqual(LeadStatusHistory.objects.filter(lead=lead, new_status=Lead.Status.PROTECTED).count(), 1)

    def test_repeat_approval_does_not_duplicate_or_reset_existing_records(self):
        lead = self.create_submitted_lead()
        first = approve_lead(lead, self.reviewer, protection_days=90)
        first.stage = Opportunity.Stage.NEGOTIATION
        first.save(update_fields=["stage", "updated_at"])
        protection = DealProtection.objects.get(lead=lead)
        original_expiry = protection.expiry_date

        second = approve_lead(lead, self.reviewer, protection_days=30)
        first.refresh_from_db()
        protection.refresh_from_db()
        self.assertEqual(first.pk, second.pk)
        self.assertEqual(first.stage, Opportunity.Stage.NEGOTIATION)
        self.assertEqual(protection.expiry_date, original_expiry)
        self.assertEqual(Opportunity.objects.filter(lead=lead).count(), 1)
        self.assertEqual(DealProtection.objects.filter(lead=lead).count(), 1)
        self.assertEqual(LeadStatusHistory.objects.filter(lead=lead, new_status=Lead.Status.PROTECTED).count(), 1)

    def test_existing_opportunity_and_missing_protection_is_repaired(self):
        lead = self.create_submitted_lead()
        existing = Opportunity.objects.create(
            lead=lead,
            partner=self.partner,
            customer=self.customer,
            solution_family=lead.solution_family,
            stage=Opportunity.Stage.QUALIFIED,
        )
        result = approve_lead(lead, self.reviewer)
        lead.refresh_from_db()
        existing.refresh_from_db()
        self.assertEqual(result.pk, existing.pk)
        self.assertEqual(existing.stage, Opportunity.Stage.QUALIFIED)
        self.assertEqual(lead.status, Lead.Status.PROTECTED)
        self.assertEqual(DealProtection.objects.filter(lead=lead, opportunity=existing).count(), 1)
