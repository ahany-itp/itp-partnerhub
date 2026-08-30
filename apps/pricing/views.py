from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from apps.common.decorators import internal_required, partner_required
from apps.common.crud_helpers import delete_object
from .forms import PricingApprovalForm, PricingRequestForm
from .models import PricingRequest

@login_required
@partner_required
def pricing_request_list(request):
    pricing_requests = PricingRequest.objects.filter(partner=request.user.partner).select_related("opportunity")
    return render(request, "partner/pricing/list.html", {"pricing_requests": pricing_requests})

@login_required
@partner_required
def pricing_request_create(request):
    if request.method == "POST":
        form = PricingRequestForm(request.POST)
        if form.is_valid():
            pricing = form.save(commit=False)
            pricing.partner = request.user.partner
            pricing.created_by = request.user
            pricing.updated_by = request.user
            pricing.save()
            messages.success(request, "Pricing request submitted.")
            return redirect("pricing:pricing_request_detail", pk=pricing.pk)
    else:
        form = PricingRequestForm()
        form.fields["opportunity"].queryset = request.user.partner.opportunities.all()
    return render(request, "partner/pricing/form.html", {"form": form})


@login_required
@partner_required
def pricing_request_edit(request, pk):
    pricing = get_object_or_404(PricingRequest, pk=pk, partner=request.user.partner)
    if request.method == "POST":
        form = PricingRequestForm(request.POST, instance=pricing)
        form.fields["opportunity"].queryset = request.user.partner.opportunities.all()
        if form.is_valid():
            obj = form.save(commit=False)
            obj.updated_by = request.user
            obj.save()
            messages.success(request, "Pricing request updated.")
            return redirect("pricing:pricing_request_detail", pk=obj.pk)
    else:
        form = PricingRequestForm(instance=pricing)
        form.fields["opportunity"].queryset = request.user.partner.opportunities.all()
    return render(request, "partner/pricing/form.html", {"form": form, "title": "Edit Pricing Request"})


@login_required
@partner_required
def pricing_request_delete(request, pk):
    pricing = get_object_or_404(PricingRequest, pk=pk, partner=request.user.partner)
    return delete_object(request, pricing, reverse("pricing:pricing_request_list"), "Pricing request")

@login_required
@partner_required
def pricing_request_detail(request, pk):
    pricing = get_object_or_404(PricingRequest.objects.select_related("opportunity", "partner"), pk=pk, partner=request.user.partner)
    return render(request, "partner/pricing/detail.html", {"pricing": pricing})

@internal_required
def pricing_approval_queue(request):
    pricing_requests = PricingRequest.objects.select_related("partner", "opportunity")
    return render(request, "adminhub/pricing/queue.html", {"pricing_requests": pricing_requests})

@internal_required
def pricing_approval_detail(request, pk):
    pricing = get_object_or_404(PricingRequest.objects.select_related("partner", "opportunity"), pk=pk)
    form = PricingApprovalForm()
    return render(request, "adminhub/pricing/detail.html", {"pricing": pricing, "form": form})

@internal_required
def pricing_decision(request, pk):
    pricing = get_object_or_404(PricingRequest, pk=pk)
    if request.method == "POST":
        form = PricingApprovalForm(request.POST)
        if form.is_valid():
            approval = form.save(commit=False)
            approval.pricing_request = pricing
            approval.created_by = request.user
            approval.updated_by = request.user
            approval.save()
            if approval.decision == "approve":
                pricing.status = PricingRequest.Status.APPROVED
                pricing.approved_discount = approval.approved_discount
            elif approval.decision == "reject":
                pricing.status = PricingRequest.Status.REJECTED
            else:
                pricing.status = PricingRequest.Status.FINANCE_REVIEW
            pricing.approval_notes = approval.note
            pricing.updated_by = request.user
            pricing.save()
            messages.success(request, "Pricing decision saved.")
    return redirect("pricing:pricing_approval_queue")


@internal_required
def pricing_admin_delete(request, pk):
    pricing = get_object_or_404(PricingRequest, pk=pk)
    return delete_object(request, pricing, reverse("pricing:pricing_approval_queue"), "Pricing request")
