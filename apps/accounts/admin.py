from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("email", "username", "role", "partner", "is_active", "is_staff")
    list_filter = ("role", "is_active", "is_staff", "partner")
    search_fields = ("email", "username", "first_name", "last_name", "partner__name")
    ordering = ("email",)
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("PartnerHub", {"fields": ("role", "partner", "phone", "job_title", "department", "is_email_verified", "must_accept_terms", "terms_accepted_at", "activated_at")}),
    )
