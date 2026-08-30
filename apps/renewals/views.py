from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from apps.common.decorators import internal_required, partner_required
from apps.common.crud_helpers import delete_object
from .forms import RenewalForm, RenewalActivityForm
from .models import Renewal


@login_required
@partner_required
def renewal_list(request):
    renewals = Renewal.objects.filter(partner=request.user.partner).select_related("customer", "product")
    return render(request, "partner/renewals/list.html", {"renewals": renewals})


@login_required
@partner_required
def renewal_detail(request, pk):
    renewal = get_object_or_404(Renewal, pk=pk, partner=request.user.partner)
    return render(request, "partner/renewals/detail.html", {"renewal": renewal, "activity_form": RenewalActivityForm(initial={"renewal": renewal})})


@internal_required
def renewal_dashboard(request):
    renewals = Renewal.objects.select_related("customer", "partner", "product")
    return render(request, "adminhub/renewals/dashboard.html", {"renewals": renewals})


@internal_required
def renewal_create(request):
    if request.method == "POST":
        form = RenewalForm(request.POST)
        if form.is_valid():
            renewal = form.save(commit=False)
            renewal.created_by = request.user
            renewal.updated_by = request.user
            renewal.save()
            messages.success(request, "Renewal created.")
            return redirect("renewals:renewal_dashboard")
    else:
        form = RenewalForm()
    return render(request, "adminhub/renewals/form.html", {"form": form, "title": "Create Renewal"})


@internal_required
def renewal_admin_detail(request, pk):
    renewal = get_object_or_404(Renewal, pk=pk)
    if request.method == "POST":
        form = RenewalForm(request.POST, instance=renewal)
        if form.is_valid():
            form.save()
            messages.success(request, "Renewal updated.")
            return redirect("renewals:renewal_admin_detail", pk=renewal.pk)
    else:
        form = RenewalForm(instance=renewal)
    return render(request, "adminhub/renewals/detail.html", {"renewal": renewal, "form": form})


@internal_required
def renewal_delete(request, pk):
    renewal = get_object_or_404(Renewal, pk=pk)
    return delete_object(request, renewal, reverse("renewals:renewal_dashboard"), "Renewal")
