from django.contrib import admin
from .models import ProductFamily, ProductService, SupportPackage

@admin.register(ProductFamily)
class ProductFamilyAdmin(admin.ModelAdmin):
    list_display = ("name", "family_type", "is_active")
    list_filter = ("family_type", "is_active")

@admin.register(ProductService)
class ProductServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "family", "product_type", "margin_eligible", "requires_technical_review", "is_active")
    list_filter = ("family", "product_type", "is_active")
    search_fields = ("name", "sku")

@admin.register(SupportPackage)
class SupportPackageAdmin(admin.ModelAdmin):
    list_display = ("name", "sla_response_time", "availability", "is_active")
