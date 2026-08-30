from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from apps.common.decorators import internal_required, partner_required
from apps.common.crud_helpers import delete_object
from .forms import TechnicalRequestAssignmentForm, TechnicalRequestForm
from .models import TechnicalRequest

@login_required
@partner_required
def technical_request_list(request):
    requests = TechnicalRequest.objects.filter(partner=request.user.partner).select_related("opportunity", "assigned_engineer")
    return render(request, "partner/technical_requests/list.html", {"requests": requests})

@login_required
@partner_required
def technical_request_create(request):
    if request.method == "POST":
        form = TechnicalRequestForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.partner = request.user.partner
            obj.created_by = request.user
            obj.updated_by = request.user
            obj.save()
            messages.success(request, "Technical request submitted.")
            return redirect("technical_requests:technical_request_detail", pk=obj.pk)
    else:
        form = TechnicalRequestForm()
        form.fields["opportunity"].queryset = request.user.partner.opportunities.all()
    return render(request, "partner/technical_requests/form.html", {"form": form})


@login_required
@partner_required
def technical_request_edit(request, pk):
    req = get_object_or_404(TechnicalRequest, pk=pk, partner=request.user.partner)
    if request.method == "POST":
        form = TechnicalRequestForm(request.POST, instance=req)
        form.fields["opportunity"].queryset = request.user.partner.opportunities.all()
        if form.is_valid():
            obj = form.save(commit=False)
            obj.updated_by = request.user
            obj.save()
            messages.success(request, "Technical request updated.")
            return redirect("technical_requests:technical_request_detail", pk=obj.pk)
    else:
        form = TechnicalRequestForm(instance=req)
        form.fields["opportunity"].queryset = request.user.partner.opportunities.all()
    return render(request, "partner/technical_requests/form.html", {"form": form, "title": "Edit Technical Request"})


@login_required
@partner_required
def technical_request_delete(request, pk):
    req = get_object_or_404(TechnicalRequest, pk=pk, partner=request.user.partner)
    return delete_object(request, req, reverse("technical_requests:technical_request_list"), "Technical request")

@login_required
@partner_required
def technical_request_detail(request, pk):
    req = get_object_or_404(TechnicalRequest, pk=pk, partner=request.user.partner)
    return render(request, "partner/technical_requests/detail.html", {"request_obj": req})

@internal_required
def technical_request_board(request):
    requests = TechnicalRequest.objects.select_related("partner", "opportunity", "assigned_engineer")
    return render(request, "adminhub/technical_requests/board.html", {"requests": requests})

@internal_required
def technical_request_admin_detail(request, pk):
    req = get_object_or_404(TechnicalRequest, pk=pk)
    if request.method == "POST":
        form = TechnicalRequestAssignmentForm(request.POST, instance=req)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.updated_by = request.user
            obj.save()
            messages.success(request, "Technical request updated.")
            return redirect("technical_requests:technical_request_board")
    else:
        form = TechnicalRequestAssignmentForm(instance=req)
    return render(request, "adminhub/technical_requests/detail.html", {"request_obj": req, "form": form})


@internal_required
def technical_request_admin_delete(request, pk):
    req = get_object_or_404(TechnicalRequest, pk=pk)
    return delete_object(request, req, reverse("technical_requests:technical_request_board"), "Technical request")
