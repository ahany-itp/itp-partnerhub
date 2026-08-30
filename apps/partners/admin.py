from django.contrib import admin
from .models import Partner, PartnerApplication, PartnerBusinessPlan, PartnerDocument, PartnerTier


@admin.register(PartnerTier)
class PartnerTierAdmin(admin.ModelAdmin):
    list_display = ("name", "max_new_license_discount", "max_renewal_margin", "max_professional_services_margin", "is_active")


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ("partner_id", "name", "tier", "status", "country", "city", "assigned_channel_manager")
    list_filter = ("tier", "status", "country")
    search_fields = ("partner_id", "name", "main_contact_email")


@admin.register(PartnerApplication)
class PartnerApplicationAdmin(admin.ModelAdmin):
    list_display = ("company_name", "status", "country", "main_contact_email", "created_at")
    list_filter = ("status", "country")
    search_fields = ("company_name", "main_contact_email")


@admin.register(PartnerDocument)
class PartnerDocumentAdmin(admin.ModelAdmin):
    list_display = ("document_type", "partner", "application", "status", "expiry_date")
    list_filter = ("document_type", "status")


@admin.register(PartnerBusinessPlan)
class PartnerBusinessPlanAdmin(admin.ModelAdmin):
    list_display = ("partner", "version", "status", "expected_annual_revenue", "created_at")
    list_filter = ("status",)
