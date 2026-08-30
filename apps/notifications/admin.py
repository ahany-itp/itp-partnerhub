from django.contrib import admin
from .models import Notification, NotificationTemplate

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("recipient", "title", "level", "created_at", "read_at")
    list_filter = ("level", "read_at")
    search_fields = ("recipient__email", "title", "message")

admin.site.register(NotificationTemplate)
