from django.contrib import admin
from .models import TechnicalRequest, TechnicalRequestAttachment, TechnicalRequestUpdate

@admin.register(TechnicalRequest)
class TechnicalRequestAdmin(admin.ModelAdmin):
    list_display = ("request_id", "partner", "opportunity", "request_type", "status", "preferred_date", "assigned_engineer")
    list_filter = ("request_type", "status", "partner")

admin.site.register(TechnicalRequestAttachment)
admin.site.register(TechnicalRequestUpdate)
