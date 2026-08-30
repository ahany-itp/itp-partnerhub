from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from apps.common.decorators import internal_required, partner_required
from apps.common.crud_helpers import delete_object
from .forms import OpportunityActivityForm, OpportunityUpdateForm
from .models import Opportunity


@login_required
@partner_required
def opportunity_list(request):
    opportunities = Opportunity.objects.filter(partner=request.user.partner).select_related("customer", "primary_product")
    return render(request, "partner/opportunities/list.html", {"opportunities": opportunities})


@login_required
@partner_required
def opportunity_detail(request, pk):
    opportunity = get_object_or_404(Opportunity.objects.select_related("customer", "partner", "primary_product"), pk=pk, partner=request.user.partner)
    return render(request, "partner/opportunities/detail.html", {"opportunity": opportunity, "update_form": OpportunityUpdateForm(instance=opportunity), "activity_form": OpportunityActivityForm()})


@login_required
@partner_required
def opportunity_update(request, pk):
    opportunity = get_object_or_404(Opportunity, pk=pk, partner=request.user.partner)
    if request.method == "POST":
        form = OpportunityUpdateForm(request.POST, instance=opportunity)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.updated_by = request.user
            if obj.stage in [Opportunity.Stage.CLOSED_WON, Opportunity.Stage.CLOSED_LOST, Opportunity.Stage.CANCELLED] and not obj.closed_at:
                obj.closed_at = timezone.now()
            obj.save()
            messages.success(request, "Opportunity updated.")
    return redirect("opportunities:opportunity_detail", pk=pk)


@login_required
@partner_required
def opportunity_delete(request, pk):
    opportunity = get_object_or_404(Opportunity, pk=pk, partner=request.user.partner)
    return delete_object(request, opportunity, reverse("opportunities:opportunity_list"), "Opportunity")


@login_required
@partner_required
def opportunity_add_activity(request, pk):
    opportunity = get_object_or_404(Opportunity, pk=pk, partner=request.user.partner)
    if request.method == "POST":
        form = OpportunityActivityForm(request.POST)
        if form.is_valid():
            activity = form.save(commit=False)
            activity.opportunity = opportunity
            activity.created_by = request.user
            activity.updated_by = request.user
            activity.save()
            messages.success(request, "Activity added.")
    return redirect("opportunities:opportunity_detail", pk=pk)


@internal_required
def admin_pipeline(request):
    opportunities = Opportunity.objects.select_related("partner", "customer", "primary_product")
    return render(request, "adminhub/opportunities/pipeline.html", {"opportunities": opportunities})


@internal_required
def admin_opportunity_detail(request, pk):
    opportunity = get_object_or_404(Opportunity.objects.select_related("partner", "customer", "primary_product"), pk=pk)
    return render(request, "adminhub/opportunities/detail.html", {"opportunity": opportunity, "update_form": OpportunityUpdateForm(instance=opportunity), "activity_form": OpportunityActivityForm()})


@internal_required
def admin_opportunity_update(request, pk):
    opportunity = get_object_or_404(Opportunity, pk=pk)
    if request.method == "POST":
        form = OpportunityUpdateForm(request.POST, instance=opportunity)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.updated_by = request.user
            obj.save()
            messages.success(request, "Opportunity updated.")
    return redirect("opportunities:admin_opportunity_detail", pk=pk)


@internal_required
def admin_opportunity_delete(request, pk):
    opportunity = get_object_or_404(Opportunity, pk=pk)
    return delete_object(request, opportunity, reverse("opportunities:admin_pipeline"), "Opportunity")
