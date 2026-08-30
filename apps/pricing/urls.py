from django.urls import path
from . import views

app_name = "pricing"
urlpatterns = [
    path("", views.pricing_request_list, name="pricing_request_list"),
    path("new/", views.pricing_request_create, name="pricing_request_create"),
    path("<uuid:pk>/", views.pricing_request_detail, name="pricing_request_detail"),
    path("<uuid:pk>/edit/", views.pricing_request_edit, name="pricing_request_edit"),
    path("<uuid:pk>/delete/", views.pricing_request_delete, name="pricing_request_delete"),
    path("admin/queue/", views.pricing_approval_queue, name="pricing_approval_queue"),
    path("admin/<uuid:pk>/", views.pricing_approval_detail, name="pricing_approval_detail"),
    path("admin/<uuid:pk>/decision/", views.pricing_decision, name="pricing_decision"),
    path("admin/<uuid:pk>/delete/", views.pricing_admin_delete, name="pricing_admin_delete"),
]
