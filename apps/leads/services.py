from django.db import transaction
from django.utils import timezone
from apps.deal_protection.models import DealProtection
from apps.opportunities.models import Opportunity
from .models import CustomerAccount, CustomerContact, DuplicateLeadMatch, Lead, LeadStatusHistory


def normalize_domain(domain):
    return (domain or "").lower().replace("https://", "").replace("http://", "").replace("www.", "").strip("/")


def create_lead_from_form(form, partner, user, submit=False):
    data = form.cleaned_data
    domain = normalize_domain(data.get("customer_domain"))
    customer, _ = CustomerAccount.objects.get_or_create(
        domain=domain,
        defaults={
            "name": data["customer_name"],
            "website": data.get("customer_website", ""),
            "country": data.get("customer_country", ""),
            "city": data.get("customer_city", ""),
            "industry": data.get("customer_industry", ""),
            "company_size": data.get("customer_size", ""),
            "created_by": user,
            "updated_by": user,
        },
    )
    if not customer.name:
        customer.name = data["customer_name"]
        customer.save(update_fields=["name"])

    contact = None
    if data.get("contact_name") or data.get("contact_email"):
        contact = CustomerContact.objects.create(
            customer=customer,
            name=data.get("contact_name") or "Unknown Contact",
            email=data.get("contact_email", ""),
            phone=data.get("contact_phone", ""),
            job_title=data.get("contact_job_title", ""),
            created_by=user,
            updated_by=user,
        )

    lead = form.save(commit=False)
    lead.partner = partner
    lead.customer = customer
    lead.contact = contact
    lead.created_by = user
    lead.updated_by = user
    if submit:
        lead.status = Lead.Status.SUBMITTED
        lead.submitted_at = timezone.now()
    lead.save()
    LeadStatusHistory.objects.create(lead=lead, new_status=lead.status, changed_by=user, note="Lead created")
    return lead


def detect_duplicate_leads(lead):
    matches = []
    domain = normalize_domain(lead.customer.domain)
    if domain:
        existing_leads = Lead.objects.filter(customer__domain=domain).exclude(pk=lead.pk)
        for existing in existing_leads[:10]:
            match = DuplicateLeadMatch.objects.create(
                lead=lead,
                matched_lead=existing,
                matched_customer=existing.customer,
                reason="Customer domain already exists",
                confidence=90,
            )
            matches.append(match)
    existing_customer = CustomerAccount.objects.filter(name__iexact=lead.customer.name).exclude(pk=lead.customer.pk).first()
    if existing_customer:
        match = DuplicateLeadMatch.objects.create(
            lead=lead,
            matched_customer=existing_customer,
            reason="Similar customer name exists",
            confidence=70,
        )
        matches.append(match)
    return matches


@transaction.atomic
def approve_lead(lead, reviewer, protection_days=90, note=""):
    """Approve exactly once per lead; safely reuse previously created records.

    Locking the Lead makes concurrent approval requests serialize. Both related
    objects are unique per Lead, so repeated approval must not create them again.
    """
    # Re-read from the database to avoid making decisions on a stale view object.
    lead = Lead.objects.select_for_update().get(pk=lead.pk)

    opportunity = Opportunity.objects.filter(lead=lead).first()
    if opportunity is None:
        opportunity = Opportunity.objects.create(
            lead=lead,
            partner=lead.partner,
            customer=lead.customer,
            primary_product=lead.product,
            solution_family=lead.solution_family,
            estimated_value=lead.estimated_value,
            expected_close_date=lead.expected_close_date,
            stage=Opportunity.Stage.LEAD_APPROVED,
            created_by=reviewer,
            updated_by=reviewer,
        )

    # Keep existing expiry dates, extensions, status and related records intact.
    # If an opportunity was created manually, approving it can still create the
    # missing deal-protection record without duplicating the opportunity.
    DealProtection.objects.get_or_create(
        lead=lead,
        defaults={
            "opportunity": opportunity,
            "partner": lead.partner,
            "customer": lead.customer,
            "solution_family": lead.solution_family,
            "protection_days": protection_days,
            "created_by": reviewer,
            "updated_by": reviewer,
        },
    )

    # Do not add a second identical status-history entry on a repeat click.
    # Do not regress a converted lead back to Protected.
    if lead.status not in (Lead.Status.PROTECTED, Lead.Status.CONVERTED):
        old_status = lead.status
        lead.status = Lead.Status.PROTECTED
        lead.reviewed_at = timezone.now()
        lead.review_notes = note
        lead.updated_by = reviewer
        lead.save(update_fields=["status", "reviewed_at", "review_notes", "updated_by", "updated_at"])
        LeadStatusHistory.objects.create(
            lead=lead,
            old_status=old_status,
            new_status=lead.status,
            changed_by=reviewer,
            note=note,
        )

    return opportunity


def reject_lead(lead, reviewer, reason):
    old_status = lead.status
    lead.status = Lead.Status.REJECTED
    lead.rejection_reason = reason
    lead.reviewed_at = timezone.now()
    lead.updated_by = reviewer
    lead.save(update_fields=["status", "rejection_reason", "reviewed_at", "updated_by", "updated_at"])
    LeadStatusHistory.objects.create(lead=lead, old_status=old_status, new_status=lead.status, changed_by=reviewer, note=reason)
