from django.contrib import admin
from .models import PartnerResource, ResourceDownload

@admin.register(PartnerResource)
class PartnerResourceAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "language", "is_published", "created_at")
    list_filter = ("category", "language", "is_published")
    search_fields = ("title", "description")

admin.site.register(ResourceDownload)
