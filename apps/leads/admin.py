from django.contrib import admin
from .models import CustomerAccount, CustomerContact, DuplicateLeadMatch, Lead, LeadAttachment, LeadInformationRequest, LeadStatusHistory

@admin.register(CustomerAccount)
class CustomerAccountAdmin(admin.ModelAdmin):
    list_display = ("name", "domain", "country", "city", "industry")
    search_fields = ("name", "domain")

@admin.register(CustomerContact)
class CustomerContactAdmin(admin.ModelAdmin):
    list_display = ("name", "customer", "email", "phone", "job_title")
    search_fields = ("name", "email", "customer__name")

@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("lead_id", "partner", "customer", "status", "solution_family", "estimated_value", "expected_close_date")
    list_filter = ("status", "solution_family", "partner")
    search_fields = ("lead_id", "customer__name", "customer__domain", "partner__name")

admin.site.register(LeadAttachment)
admin.site.register(LeadInformationRequest)
admin.site.register(LeadStatusHistory)
admin.site.register(DuplicateLeadMatch)
