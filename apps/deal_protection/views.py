from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from apps.common.decorators import internal_required, partner_required
from apps.common.crud_helpers import delete_object
from .forms import ProtectionExtensionRequestForm
from .models import DealProtection, ProtectionExtensionRequest


@login_required
@partner_required
def protected_deal_list(request):
    protections = DealProtection.objects.filter(partner=request.user.partner).select_related("customer", "opportunity")
    return render(request, "partner/protection/list.html", {"protections": protections})


@login_required
@partner_required
def protected_deal_detail(request, pk):
    protection = get_object_or_404(DealProtection.objects.select_related("customer", "opportunity"), pk=pk, partner=request.user.partner)
    return render(request, "partner/protection/detail.html", {"protection": protection, "extension_form": ProtectionExtensionRequestForm()})


@login_required
@partner_required
def protected_deal_delete(request, pk):
    protection = get_object_or_404(DealProtection, pk=pk, partner=request.user.partner)
    return delete_object(request, protection, reverse("deal_protection:protected_deal_list"), "Protected deal")


@login_required
@partner_required
def request_extension(request, pk):
    protection = get_object_or_404(DealProtection, pk=pk, partner=request.user.partner)
    if request.method == "POST":
        form = ProtectionExtensionRequestForm(request.POST)
        if form.is_valid():
            extension = form.save(commit=False)
            extension.protection = protection
            extension.created_by = request.user
            extension.updated_by = request.user
            extension.save()
            messages.success(request, "Extension request submitted.")
    return redirect("deal_protection:protected_deal_detail", pk=protection.pk)


@internal_required
def admin_protection_registry(request):
    protections = DealProtection.objects.select_related("partner", "customer", "opportunity")
    return render(request, "adminhub/protection/registry.html", {"protections": protections})


@internal_required
def extension_requests(request):
    requests = ProtectionExtensionRequest.objects.select_related("protection", "protection__partner", "protection__customer")
    return render(request, "adminhub/protection/extensions.html", {"requests": requests})


@internal_required
def extension_decision(request, pk):
    extension = get_object_or_404(ProtectionExtensionRequest, pk=pk)
    decision = request.POST.get("decision")
    if decision == "approve":
        extension.status = ProtectionExtensionRequest.Status.APPROVED
        protection = extension.protection
        protection.protection_days += extension.requested_days
        protection.expiry_date = None
        protection.save()
        messages.success(request, "Extension approved.")
    elif decision == "reject":
        extension.status = ProtectionExtensionRequest.Status.REJECTED
        messages.success(request, "Extension rejected.")
    extension.reviewer_notes = request.POST.get("reviewer_notes", "")
    extension.updated_by = request.user
    extension.save(update_fields=["status", "reviewer_notes", "updated_by", "updated_at"])
    return redirect("deal_protection:extension_requests")


@internal_required
def admin_protection_delete(request, pk):
    protection = get_object_or_404(DealProtection, pk=pk)
    return delete_object(request, protection, reverse("deal_protection:admin_protection_registry"), "Protected deal")
