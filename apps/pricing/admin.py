from django.contrib import admin
from .models import PricingApproval, PricingAttachment, PricingRequest, PricingRequestLine

class PricingRequestLineInline(admin.TabularInline):
    model = PricingRequestLine
    extra = 0

@admin.register(PricingRequest)
class PricingRequestAdmin(admin.ModelAdmin):
    list_display = ("request_id", "partner", "opportunity", "status", "requested_discount", "approved_discount", "valid_until")
    list_filter = ("status", "partner")
    inlines = [PricingRequestLineInline]

admin.site.register(PricingApproval)
admin.site.register(PricingAttachment)
