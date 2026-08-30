from django.contrib import admin
from .models import Renewal, RenewalActivity

@admin.register(Renewal)
class RenewalAdmin(admin.ModelAdmin):
    list_display = ("renewal_id", "customer", "partner", "product", "expiry_date", "renewal_value", "status")
    list_filter = ("status", "partner", "expiry_date")
    search_fields = ("renewal_id", "customer__name", "partner__name")

admin.site.register(RenewalActivity)
