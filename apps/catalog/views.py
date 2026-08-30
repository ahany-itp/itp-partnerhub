import csv
from io import TextIOWrapper
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from apps.common.decorators import internal_required
from apps.common.crud_helpers import delete_object
from .forms import ProductFamilyForm, ProductServiceForm, SupportPackageForm
from .models import ProductFamily, ProductService, SupportPackage


@internal_required
def catalog_dashboard(request):
    return render(request, "adminhub/catalog/dashboard.html", {
        "families_count": ProductFamily.objects.count(),
        "products_count": ProductService.objects.count(),
        "support_packages_count": SupportPackage.objects.count(),
    })


@internal_required
def product_family_list(request):
    families = ProductFamily.objects.all()
    return render(request, "adminhub/catalog/families.html", {"families": families})




@internal_required
def product_family_create(request):
    if request.method == "POST":
        form = ProductFamilyForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Product family created.")
            return redirect("catalog:product_family_list")
    else:
        form = ProductFamilyForm()
    return render(request, "adminhub/catalog/family_form.html", {"form": form, "title": "Add Product Family"})


@internal_required
def product_family_edit(request, pk):
    family = get_object_or_404(ProductFamily, pk=pk)
    if request.method == "POST":
        form = ProductFamilyForm(request.POST, instance=family)
        if form.is_valid():
            form.save()
            messages.success(request, "Product family updated.")
            return redirect("catalog:product_family_list")
    else:
        form = ProductFamilyForm(instance=family)
    return render(request, "adminhub/catalog/family_form.html", {"form": form, "title": "Edit Product Family"})


@internal_required
def product_family_delete(request, pk):
    family = get_object_or_404(ProductFamily, pk=pk)
    return delete_object(request, family, reverse("catalog:product_family_list"), "Product family")

@internal_required
def product_list(request):
    return render(request, "adminhub/catalog/products.html", {"products": ProductService.objects.select_related("family")})


@internal_required
def product_create(request):
    if request.method == "POST":
        form = ProductServiceForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.created_by = request.user
            product.updated_by = request.user
            product.save()
            messages.success(request, "Product/service created.")
            return redirect("catalog:product_list")
    else:
        form = ProductServiceForm()
    return render(request, "adminhub/catalog/product_form.html", {"form": form, "title": "Add Product / Service"})


@internal_required
def product_edit(request, pk):
    product = get_object_or_404(ProductService, pk=pk)
    if request.method == "POST":
        form = ProductServiceForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product/service updated.")
            return redirect("catalog:product_list")
    else:
        form = ProductServiceForm(instance=product)
    return render(request, "adminhub/catalog/product_form.html", {"form": form, "title": "Edit Product / Service"})


@internal_required
def product_delete(request, pk):
    product = get_object_or_404(ProductService, pk=pk)
    return delete_object(request, product, reverse("catalog:product_list"), "Product/service")


@internal_required
def support_package_list(request):
    packages = SupportPackage.objects.all()
    return render(request, "adminhub/catalog/support_packages.html", {"packages": packages})


@internal_required
def support_package_create(request):
    if request.method == "POST":
        form = SupportPackageForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.created_by = request.user
            obj.updated_by = request.user
            obj.save()
            messages.success(request, "Support package saved.")
            return redirect("catalog:support_package_list")
    else:
        form = SupportPackageForm()
    return render(request, "adminhub/catalog/support_package_form.html", {"form": form, "title": "Add Support Package"})


@internal_required
def support_package_edit(request, pk):
    package = get_object_or_404(SupportPackage, pk=pk)
    if request.method == "POST":
        form = SupportPackageForm(request.POST, instance=package)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.updated_by = request.user
            obj.save()
            messages.success(request, "Support package updated.")
            return redirect("catalog:support_package_list")
    else:
        form = SupportPackageForm(instance=package)
    return render(request, "adminhub/catalog/support_package_form.html", {"form": form, "title": "Edit Support Package"})


@internal_required
def support_package_delete(request, pk):
    package = get_object_or_404(SupportPackage, pk=pk)
    return delete_object(request, package, reverse("catalog:support_package_list"), "Support package")


@internal_required
def product_import(request):
    preview_rows = []
    if request.method == "POST" and request.FILES.get("file"):
        uploaded = request.FILES["file"]
        try:
            if uploaded.name.endswith(".csv"):
                wrapper = TextIOWrapper(uploaded.file, encoding="utf-8")
                rows = csv.DictReader(wrapper)
            else:
                from openpyxl import load_workbook
                wb = load_workbook(uploaded, data_only=True)
                sheet = wb.active
                headers = [str(c.value).strip() for c in sheet[1]]
                rows = (dict(zip(headers, [c.value for c in row])) for row in sheet.iter_rows(min_row=2))
            created = 0
            for row in rows:
                name = (row.get("name") or row.get("Name") or "").strip()
                family_name = (row.get("family") or row.get("Family") or "ManageEngine").strip()
                product_type = (row.get("product_type") or row.get("Type") or "license").strip().lower()
                if not name:
                    continue
                family, _ = ProductFamily.objects.get_or_create(name=family_name, defaults={"family_type": "manageengine"})
                ProductService.objects.get_or_create(
                    name=name,
                    family=family,
                    defaults={"product_type": product_type, "created_by": request.user, "updated_by": request.user},
                )
                created += 1
            messages.success(request, f"Imported {created} products/services.")
            return redirect("catalog:product_list")
        except Exception as exc:
            messages.error(request, f"Import failed: {exc}")
    return render(request, "adminhub/catalog/import.html", {"preview_rows": preview_rows})
