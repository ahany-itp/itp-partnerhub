from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from apps.common.decorators import internal_required, partner_required
from apps.common.crud_helpers import delete_object
from .forms import PartnerResourceForm
from .models import PartnerResource, ResourceDownload


@login_required
@partner_required
def resource_center(request):
    resources = PartnerResource.objects.filter(is_published=True)
    return render(request, "partner/resources/list.html", {"resources": resources})


@login_required
@partner_required
def resource_detail(request, pk):
    resource = get_object_or_404(PartnerResource, pk=pk, is_published=True)
    return render(request, "partner/resources/detail.html", {"resource": resource})


@login_required
@partner_required
def resource_download(request, pk):
    resource = get_object_or_404(PartnerResource, pk=pk, is_published=True)
    ResourceDownload.objects.create(resource=resource, partner=request.user.partner, created_by=request.user, updated_by=request.user)
    return FileResponse(resource.file.open("rb"), as_attachment=True, filename=resource.file.name.split("/")[-1])


@internal_required
def resource_manager(request):
    resources = PartnerResource.objects.all()
    return render(request, "adminhub/resources/manager.html", {"resources": resources})


@internal_required
def resource_upload(request):
    if request.method == "POST":
        form = PartnerResourceForm(request.POST, request.FILES)
        if form.is_valid():
            resource = form.save(commit=False)
            resource.created_by = request.user
            resource.updated_by = request.user
            resource.save()
            form.save_m2m()
            messages.success(request, "Resource uploaded.")
            return redirect("resources:resource_manager")
    else:
        form = PartnerResourceForm()
    return render(request, "adminhub/resources/form.html", {"form": form, "title": "Upload Resource"})


@internal_required
def resource_edit(request, pk):
    resource = get_object_or_404(PartnerResource, pk=pk)
    if request.method == "POST":
        form = PartnerResourceForm(request.POST, request.FILES, instance=resource)
        if form.is_valid():
            form.save()
            messages.success(request, "Resource updated.")
            return redirect("resources:resource_manager")
    else:
        form = PartnerResourceForm(instance=resource)
    return render(request, "adminhub/resources/form.html", {"form": form, "title": "Edit Resource"})


@internal_required
def resource_delete(request, pk):
    resource = get_object_or_404(PartnerResource, pk=pk)
    return delete_object(request, resource, reverse("resources:resource_manager"), "Resource")
