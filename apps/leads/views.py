from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from apps.common.decorators import internal_required, partner_required
from apps.common.crud_helpers import delete_object
from .forms import CustomerAccountForm, CustomerContactForm, LeadForm, LeadInformationResponseForm, LeadReviewForm
from .models import CustomerAccount, CustomerContact, Lead, LeadInformationRequest
from .services import approve_lead, create_lead_from_form, detect_duplicate_leads, reject_lead


@login_required
@partner_required
def lead_list(request):
    leads = Lead.objects.filter(partner=request.user.partner).select_related("customer", "product")
    return render(request, "partner/leads/list.html", {"leads": leads})


@login_required
@partner_required
def lead_create(request):
    if request.method == "POST":
        form = LeadForm(request.POST)
        action = request.POST.get("action")
        if form.is_valid():
            lead = create_lead_from_form(form, request.user.partner, request.user, submit=(action == "submit"))
            matches = detect_duplicate_leads(lead)
            if matches:
                lead.status = Lead.Status.POTENTIAL_DUPLICATE
                lead.save(update_fields=["status"])
                messages.warning(request, "Potential duplicate found. IT Pillars will review this lead.")
            else:
                messages.success(request, "Lead saved successfully.")
            return redirect("leads:lead_detail", pk=lead.pk)
    else:
        form = LeadForm()
    return render(request, "partner/leads/form.html", {"form": form})


@login_required
@partner_required
def lead_detail(request, pk):
    lead = get_object_or_404(Lead.objects.select_related("customer", "partner", "product"), pk=pk, partner=request.user.partner)
    return render(request, "partner/leads/detail.html", {"lead": lead})


@login_required
@partner_required
def lead_edit(request, pk):
    lead = get_object_or_404(Lead.objects.select_related("customer", "contact"), pk=pk, partner=request.user.partner)
    initial = {
        "customer_name": lead.customer.name,
        "customer_domain": lead.customer.domain,
        "customer_website": lead.customer.website,
        "customer_country": lead.customer.country,
        "customer_city": lead.customer.city,
        "customer_industry": lead.customer.industry,
        "customer_size": lead.customer.company_size,
    }
    if lead.contact:
        initial.update({
            "contact_name": lead.contact.name,
            "contact_email": lead.contact.email,
            "contact_phone": lead.contact.phone,
            "contact_job_title": lead.contact.job_title,
        })
    if request.method == "POST":
        form = LeadForm(request.POST, instance=lead)
        if form.is_valid():
            lead = form.save(commit=False)
            lead.updated_by = request.user
            lead.save()
            customer = lead.customer
            customer.name = form.cleaned_data["customer_name"]
            customer.domain = form.cleaned_data.get("customer_domain", "")
            customer.website = form.cleaned_data.get("customer_website", "")
            customer.country = form.cleaned_data.get("customer_country", "")
            customer.city = form.cleaned_data.get("customer_city", "")
            customer.industry = form.cleaned_data.get("customer_industry", "")
            customer.company_size = form.cleaned_data.get("customer_size", "")
            customer.updated_by = request.user
            customer.save()
            messages.success(request, "Lead updated.")
            return redirect("leads:lead_detail", pk=lead.pk)
    else:
        form = LeadForm(instance=lead, initial=initial)
    return render(request, "partner/leads/form.html", {"form": form, "title": "Edit Lead"})


@login_required
@partner_required
def lead_delete(request, pk):
    lead = get_object_or_404(Lead, pk=pk, partner=request.user.partner)
    return delete_object(request, lead, reverse("leads:lead_list"), "Lead")


@login_required
@partner_required
def lead_history(request, pk):
    lead = get_object_or_404(Lead, pk=pk, partner=request.user.partner)
    return render(request, "partner/leads/history.html", {"lead": lead})


@login_required
@partner_required
def lead_more_info_response(request, pk, request_pk):
    lead = get_object_or_404(Lead, pk=pk, partner=request.user.partner)
    info_request = get_object_or_404(LeadInformationRequest, pk=request_pk, lead=lead)
    if request.method == "POST":
        form = LeadInformationResponseForm(request.POST, instance=info_request)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.is_resolved = True
            obj.updated_by = request.user
            obj.save()
            lead.status = Lead.Status.UNDER_REVIEW
            lead.save(update_fields=["status", "updated_at"])
            messages.success(request, "Response submitted.")
            return redirect("leads:lead_detail", pk=lead.pk)
    else:
        form = LeadInformationResponseForm(instance=info_request)
    return render(request, "partner/leads/more_info_response.html", {"lead": lead, "form": form, "info_request": info_request})


@internal_required
def lead_review_queue(request):
    leads = Lead.objects.exclude(status=Lead.Status.DRAFT).select_related("partner", "customer", "product")
    return render(request, "adminhub/leads/review_queue.html", {"leads": leads})


@internal_required
def lead_review_detail(request, pk):
    lead = get_object_or_404(Lead.objects.select_related("partner", "customer", "product"), pk=pk)
    form = LeadReviewForm()
    return render(request, "adminhub/leads/review_detail.html", {"lead": lead, "form": form})


@internal_required
def lead_review_decision(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    if request.method == "POST":
        form = LeadReviewForm(request.POST)
        if form.is_valid():
            decision = form.cleaned_data["decision"]
            note = form.cleaned_data.get("note", "")
            if decision == "approve":
                approve_lead(lead, request.user, protection_days=form.cleaned_data.get("protection_days") or 90, note=note)
                messages.success(request, "Lead approved and protected opportunity created.")
            elif decision == "reject":
                reject_lead(lead, request.user, note)
                messages.success(request, "Lead rejected.")
            else:
                lead.status = Lead.Status.MORE_INFO
                lead.review_notes = note
                lead.updated_by = request.user
                lead.save(update_fields=["status", "review_notes", "updated_by", "updated_at"])
                LeadInformationRequest.objects.create(lead=lead, message=note, created_by=request.user, updated_by=request.user)
                messages.success(request, "More information requested.")
    return redirect("leads:lead_review_queue")


@internal_required
def lead_admin_delete(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    return delete_object(request, lead, reverse("leads:lead_review_queue"), "Lead")


@internal_required
def customer_list(request):
    customers = CustomerAccount.objects.all()
    return render(request, "adminhub/customers/list.html", {"customers": customers})


@internal_required
def customer_detail(request, pk):
    customer = get_object_or_404(CustomerAccount, pk=pk)
    return render(request, "adminhub/customers/detail.html", {"customer": customer})


@internal_required
def customer_create(request):
    if request.method == "POST":
        form = CustomerAccountForm(request.POST)
        if form.is_valid():
            customer = form.save(commit=False)
            customer.created_by = request.user
            customer.updated_by = request.user
            customer.save()
            messages.success(request, "Customer created.")
            return redirect("leads:customer_detail", pk=customer.pk)
    else:
        form = CustomerAccountForm()
    return render(request, "adminhub/customers/form.html", {"form": form, "title": "Add Customer"})


@internal_required
def customer_edit(request, pk):
    customer = get_object_or_404(CustomerAccount, pk=pk)
    if request.method == "POST":
        form = CustomerAccountForm(request.POST, instance=customer)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.updated_by = request.user
            obj.save()
            messages.success(request, "Customer updated.")
            return redirect("leads:customer_detail", pk=customer.pk)
    else:
        form = CustomerAccountForm(instance=customer)
    return render(request, "adminhub/customers/form.html", {"form": form, "title": "Edit Customer"})


@internal_required
def customer_delete(request, pk):
    customer = get_object_or_404(CustomerAccount, pk=pk)
    return delete_object(request, customer, reverse("leads:customer_list"), "Customer")


@internal_required
def customer_contact_create(request, customer_pk=None):
    if request.method == "POST":
        form = CustomerContactForm(request.POST)
        if form.is_valid():
            contact = form.save(commit=False)
            contact.created_by = request.user
            contact.updated_by = request.user
            contact.save()
            messages.success(request, "Customer contact created.")
            return redirect("leads:customer_detail", pk=contact.customer_id)
    else:
        initial = {"customer": customer_pk} if customer_pk else {}
        form = CustomerContactForm(initial=initial)
    return render(request, "adminhub/customers/contact_form.html", {"form": form, "title": "Add Customer Contact"})


@internal_required
def customer_merge(request):
    if request.method == "POST":
        source = get_object_or_404(CustomerAccount, pk=request.POST.get("source"))
        target = get_object_or_404(CustomerAccount, pk=request.POST.get("target"))
        if source == target:
            messages.error(request, "Source and target cannot be the same.")
        else:
            with transaction.atomic():
                source.contacts.update(customer=target)
                source.leads.update(customer=target)
                source.opportunities.update(customer=target)
                source.deal_protections.update(customer=target)
                source.renewals.update(customer=target)
                source.delete()
            messages.success(request, "Customer accounts merged.")
            return redirect("leads:customer_detail", pk=target.pk)
    customers = CustomerAccount.objects.all()
    return render(request, "adminhub/customers/merge.html", {"customers": customers})
