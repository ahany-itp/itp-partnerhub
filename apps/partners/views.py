from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from apps.common.decorators import internal_required, partner_required
from apps.common.crud_helpers import delete_object
from apps.leads.models import Lead
from apps.opportunities.models import Opportunity
from apps.deal_protection.models import DealProtection
from apps.pricing.models import PricingRequest
from apps.technical_requests.models import TechnicalRequest
from apps.renewals.models import Renewal
from .forms import (
    PartnerAdminForm,
    PartnerApplicationForm,
    PartnerApplicationReviewForm,
    PartnerBusinessPlanForm,
    PartnerBusinessPlanReviewForm,
    PartnerDocumentForm,
    PartnerDocumentReviewForm,
    PartnerProfileForm,
    PartnerTierForm,
)
from .models import Partner, PartnerApplication, PartnerBusinessPlan, PartnerDocument, PartnerTier
from .services import approve_partner_application

User = get_user_model()


@login_required
@partner_required
def partner_dashboard(request):
    partner = request.user.partner
    context = {
        "partner": partner,
        "lead_count": Lead.objects.filter(partner=partner).count(),
        "opportunity_count": Opportunity.objects.filter(partner=partner).count(),
        "protected_count": DealProtection.objects.filter(partner=partner).count(),
        "pricing_pending": PricingRequest.objects.filter(partner=partner).exclude(status=PricingRequest.Status.APPROVED).count(),
        "technical_pending": TechnicalRequest.objects.filter(partner=partner).exclude(status=TechnicalRequest.Status.COMPLETED).count(),
        "renewal_count": Renewal.objects.filter(partner=partner).count(),
    }
    return render(request, "partner/dashboard.html", context)


@internal_required
def admin_dashboard(request):
    context = {
        "partners_count": Partner.objects.count(),
        "pending_applications": PartnerApplication.objects.filter(status=PartnerApplication.Status.SUBMITTED).count(),
        "lead_queue": Lead.objects.exclude(status__in=[Lead.Status.DRAFT, Lead.Status.CONVERTED]).count(),
        "pricing_queue": PricingRequest.objects.exclude(status=PricingRequest.Status.APPROVED).count(),
        "technical_queue": TechnicalRequest.objects.exclude(status=TechnicalRequest.Status.COMPLETED).count(),
        "protected_count": DealProtection.objects.count(),
    }
    return render(request, "adminhub/dashboard.html", context)


def partner_application_landing(request):
    tiers = PartnerTier.objects.filter(is_active=True)
    return render(request, "public/partner_application_landing.html", {"tiers": tiers})


def partner_application_create(request):
    if request.method == "POST":
        form = PartnerApplicationForm(request.POST)
        if form.is_valid():
            app = form.save(commit=False)
            app.status = PartnerApplication.Status.SUBMITTED
            app.save()
            messages.success(request, "Application submitted successfully.")
            return redirect("partners:application_success")
    else:
        form = PartnerApplicationForm()
    return render(request, "public/partner_application_form.html", {"form": form})


def partner_application_success(request):
    return render(request, "public/partner_application_success.html")


@internal_required
def partner_application_queue(request):
    applications = PartnerApplication.objects.all()
    return render(request, "adminhub/partner_applications/list.html", {"applications": applications})


@internal_required
def partner_application_detail(request, pk):
    application = get_object_or_404(PartnerApplication, pk=pk)
    form = PartnerApplicationReviewForm()
    return render(request, "adminhub/partner_applications/detail.html", {"application": application, "form": form})


@internal_required
def partner_application_decision(request, pk):
    application = get_object_or_404(PartnerApplication, pk=pk)
    if request.method == "POST":
        form = PartnerApplicationReviewForm(request.POST)
        if form.is_valid():
            decision = form.cleaned_data["decision"]
            application.review_notes = form.cleaned_data.get("review_notes", "")
            application.updated_by = request.user
            if decision == "approve":
                tier = form.cleaned_data.get("tier") or PartnerTier.objects.filter(is_active=True).last()
                approve_partner_application(
                    application,
                    tier=tier,
                    reviewer=request.user,
                    channel_manager=form.cleaned_data.get("channel_manager") or request.user,
                    pre_sales=form.cleaned_data.get("pre_sales"),
                )
                messages.success(request, "Partner application approved and partner account created.")
            elif decision == "more_info":
                application.status = PartnerApplication.Status.MORE_INFO
                application.save(update_fields=["status", "review_notes", "updated_by", "updated_at"])
                messages.success(request, "More information requested from applicant.")
            else:
                application.status = PartnerApplication.Status.REJECTED
                application.save(update_fields=["status", "review_notes", "updated_by", "updated_at"])
                messages.success(request, "Partner application rejected.")
    return redirect("partners_admin:partner_application_queue")


@internal_required
def partner_application_approve(request, pk):
    return partner_application_decision(request, pk)


@internal_required
def partner_application_reject(request, pk):
    return partner_application_decision(request, pk)


@login_required
@partner_required
def partner_profile(request):
    partner = request.user.partner
    if request.method == "POST":
        form = PartnerProfileForm(request.POST, request.FILES, instance=partner)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.updated_by = request.user
            obj.save()
            messages.success(request, "Profile updated.")
            return redirect("partners:partner_profile")
    else:
        form = PartnerProfileForm(instance=partner)
    return render(request, "partner/profile.html", {"partner": partner, "form": form})


@login_required
@partner_required
def partner_documents(request):
    partner = request.user.partner
    if request.method == "POST":
        form = PartnerDocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.partner = partner
            doc.created_by = request.user
            doc.updated_by = request.user
            doc.save()
            messages.success(request, "Document uploaded.")
            return redirect("partners:partner_documents")
    else:
        form = PartnerDocumentForm()
    documents = PartnerDocument.objects.filter(partner=partner)
    return render(request, "partner/documents.html", {"documents": documents, "form": form})


@login_required
@partner_required
def public_profile(request):
    return render(request, "partner/public_profile.html", {"partner": request.user.partner})


@login_required
@partner_required
def business_plan(request):
    partner = request.user.partner
    plans = PartnerBusinessPlan.objects.filter(partner=partner)
    return render(request, "partner/business_plan/list.html", {"plans": plans})


@login_required
@partner_required
def business_plan_create(request):
    partner = request.user.partner
    if request.method == "POST":
        form = PartnerBusinessPlanForm(request.POST)
        if form.is_valid():
            plan = form.save(commit=False)
            plan.partner = partner
            plan.version = (PartnerBusinessPlan.objects.filter(partner=partner).count() or 0) + 1
            plan.status = PartnerBusinessPlan.Status.SUBMITTED
            plan.created_by = request.user
            plan.updated_by = request.user
            plan.save()
            messages.success(request, "Business plan submitted.")
            return redirect("partners:business_plan")
    else:
        form = PartnerBusinessPlanForm()
    return render(request, "partner/business_plan/form.html", {"form": form, "title": "Create Business Plan"})


@login_required
@partner_required
def business_plan_detail(request, pk):
    plan = get_object_or_404(PartnerBusinessPlan, pk=pk, partner=request.user.partner)
    return render(request, "partner/business_plan/detail.html", {"plan": plan})


@login_required
@partner_required
def business_plan_edit(request, pk):
    plan = get_object_or_404(PartnerBusinessPlan, pk=pk, partner=request.user.partner)
    if request.method == "POST":
        form = PartnerBusinessPlanForm(request.POST, instance=plan)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.updated_by = request.user
            obj.save()
            messages.success(request, "Business plan updated.")
            return redirect("partners:business_plan_detail", pk=plan.pk)
    else:
        form = PartnerBusinessPlanForm(instance=plan)
    return render(request, "partner/business_plan/form.html", {"form": form, "title": "Edit Business Plan"})


@login_required
@partner_required
def business_plan_delete(request, pk):
    plan = get_object_or_404(PartnerBusinessPlan, pk=pk, partner=request.user.partner)
    return delete_object(request, plan, reverse("partners:business_plan"), "Business plan")


@internal_required
def partner_create(request):
    if request.method == "POST":
        form = PartnerAdminForm(request.POST, request.FILES)
        if form.is_valid():
            partner = form.save(commit=False)
            partner.created_by = request.user
            partner.updated_by = request.user
            partner.save()
            messages.success(request, "Partner created.")
            return redirect("partners_admin:partner_detail", pk=partner.pk)
    else:
        form = PartnerAdminForm()
    return render(request, "adminhub/partners/form.html", {"form": form, "title": "Add Partner"})


@internal_required
def partner_directory(request):
    partners = Partner.objects.select_related("tier", "assigned_channel_manager")
    return render(request, "adminhub/partners/list.html", {"partners": partners})


@internal_required
def partner_detail(request, pk):
    partner = get_object_or_404(Partner.objects.select_related("tier"), pk=pk)
    context = {
        "partner": partner,
        "lead_count": partner.leads.count(),
        "opportunity_count": partner.opportunities.count(),
        "protected_count": partner.deal_protections.count(),
        "users": partner.users.all(),
        "plans": partner.business_plans.all(),
        "documents": partner.documents.all(),
    }
    return render(request, "adminhub/partners/detail.html", context)


@internal_required
def partner_edit(request, pk):
    partner = get_object_or_404(Partner, pk=pk)
    if request.method == "POST":
        form = PartnerAdminForm(request.POST, request.FILES, instance=partner)
        if form.is_valid():
            form.save()
            messages.success(request, "Partner updated.")
            return redirect("partners_admin:partner_detail", pk=partner.pk)
    else:
        form = PartnerAdminForm(instance=partner)
    return render(request, "adminhub/partners/form.html", {"form": form, "title": "Edit Partner"})


@internal_required
def partner_suspend(request, pk):
    partner = get_object_or_404(Partner, pk=pk)
    partner.status = "suspended" if partner.status != "suspended" else "active"
    partner.updated_by = request.user
    partner.save(update_fields=["status", "updated_by", "updated_at"])
    messages.success(request, "Partner status updated.")
    return redirect("partners_admin:partner_detail", pk=partner.pk)


@internal_required
def partner_delete(request, pk):
    partner = get_object_or_404(Partner, pk=pk)
    return delete_object(request, partner, reverse("partners_admin:partner_directory"), "Partner")


@internal_required
def partner_document_review(request, pk):
    document = get_object_or_404(PartnerDocument, pk=pk)
    if request.method == "POST":
        form = PartnerDocumentReviewForm(request.POST, instance=document)
        if form.is_valid():
            form.save()
            messages.success(request, "Document review saved.")
            return redirect("partners_admin:partner_detail", pk=document.partner_id)
    else:
        form = PartnerDocumentReviewForm(instance=document)
    return render(request, "adminhub/partners/document_review.html", {"form": form, "document": document})


@internal_required
def partner_business_plan_review(request, pk):
    plan = get_object_or_404(PartnerBusinessPlan, pk=pk)
    if request.method == "POST":
        form = PartnerBusinessPlanReviewForm(request.POST, instance=plan)
        if form.is_valid():
            form.save()
            messages.success(request, "Business plan review saved.")
            return redirect("partners_admin:partner_detail", pk=plan.partner_id)
    else:
        form = PartnerBusinessPlanReviewForm(instance=plan)
    return render(request, "adminhub/partners/business_plan_review.html", {"form": form, "plan": plan})


@internal_required
def tier_list(request):
    tiers = PartnerTier.objects.all()
    return render(request, "adminhub/tiers/list.html", {"tiers": tiers})


@internal_required
def tier_create(request):
    if request.method == "POST":
        form = PartnerTierForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Tier created.")
            return redirect("partners_admin:tier_list")
    else:
        form = PartnerTierForm()
    return render(request, "adminhub/tiers/form.html", {"form": form, "title": "Add Partner Tier"})


@internal_required
def tier_edit(request, pk):
    tier = get_object_or_404(PartnerTier, pk=pk)
    if request.method == "POST":
        form = PartnerTierForm(request.POST, instance=tier)
        if form.is_valid():
            form.save()
            messages.success(request, "Tier updated.")
            return redirect("partners_admin:tier_list")
    else:
        form = PartnerTierForm(instance=tier)
    return render(request, "adminhub/tiers/form.html", {"form": form, "title": "Edit Partner Tier"})


@internal_required
def tier_delete(request, pk):
    tier = get_object_or_404(PartnerTier, pk=pk)
    return delete_object(request, tier, reverse("partners_admin:tier_list"), "Partner tier")
