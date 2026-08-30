from django.urls import path
from . import views

app_name = "deal_protection"
urlpatterns = [
    path("", views.protected_deal_list, name="protected_deal_list"),
    path("<uuid:pk>/", views.protected_deal_detail, name="protected_deal_detail"),
    path("<uuid:pk>/extension/", views.request_extension, name="request_extension"),
    path("<uuid:pk>/delete/", views.protected_deal_delete, name="protected_deal_delete"),
    path("admin/registry/", views.admin_protection_registry, name="admin_protection_registry"),
    path("admin/registry/<uuid:pk>/delete/", views.admin_protection_delete, name="admin_protection_delete"),
    path("admin/extensions/", views.extension_requests, name="extension_requests"),
    path("admin/extensions/<uuid:pk>/decision/", views.extension_decision, name="extension_decision"),
]
