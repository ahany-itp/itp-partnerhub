from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from apps.common.decorators import internal_required, partner_required
from apps.leads.models import Lead
from apps.opportunities.models import Opportunity
from apps.pricing.models import PricingRequest
from apps.technical_requests.models import TechnicalRequest
from apps.renewals.models import Renewal
from apps.deal_protection.models import DealProtection
from apps.partners.models import Partner


def _partner_report_context(partner):
    return {
        "lead_count": Lead.objects.filter(partner=partner).count(),
        "opportunity_count": Opportunity.objects.filter(partner=partner).count(),
        "pricing_count": PricingRequest.objects.filter(partner=partner).count(),
        "technical_count": TechnicalRequest.objects.filter(partner=partner).count(),
        "renewal_count": Renewal.objects.filter(partner=partner).count(),
        "protected_count": DealProtection.objects.filter(partner=partner).count(),
    }


@login_required
@partner_required
def partner_reports(request):
    return render(request, "partner/reports/home.html", _partner_report_context(request.user.partner))


@login_required
@partner_required
def partner_report_detail(request, report_type):
    context = _partner_report_context(request.user.partner) | {"report_type": report_type}
    return render(request, "partner/reports/detail.html", context)


@internal_required
def admin_reports(request):
    return render(request, "adminhub/reports/home.html", {
        "lead_count": Lead.objects.count(),
        "opportunity_count": Opportunity.objects.count(),
        "partner_count": Partner.objects.count(),
        "pricing_count": PricingRequest.objects.count(),
        "technical_count": TechnicalRequest.objects.count(),
        "renewal_count": Renewal.objects.count(),
        "protected_count": DealProtection.objects.count(),
    })


@internal_required
def admin_report_detail(request, report_type):
    return render(request, "adminhub/reports/detail.html", {"report_type": report_type})
