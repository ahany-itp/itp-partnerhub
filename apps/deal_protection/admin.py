from django.contrib import admin
from .models import DealProtection, ProtectionExtensionRequest

@admin.register(DealProtection)
class DealProtectionAdmin(admin.ModelAdmin):
    list_display = ("partner", "customer", "solution_family", "status", "start_date", "expiry_date")
    list_filter = ("status", "solution_family", "partner")
    search_fields = ("partner__name", "customer__name")

admin.site.register(ProtectionExtensionRequest)
