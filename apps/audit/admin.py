from django.contrib import admin
from .models import AuditLog

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("action", "user", "object_type", "object_id", "ip_address", "created_at")
    list_filter = ("action", "object_type", "created_at")
    search_fields = ("action", "description", "user__email", "object_id")
    readonly_fields = ("user", "action", "object_type", "object_id", "description", "ip_address", "metadata", "created_at", "updated_at")
