from django.urls import path
from . import views

app_name = "partners"

urlpatterns = [
    path("dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("partner-applications/", views.partner_application_queue, name="partner_application_queue"),
    path("partner-applications/<uuid:pk>/", views.partner_application_detail, name="partner_application_detail"),
    path("partner-applications/<uuid:pk>/decision/", views.partner_application_decision, name="partner_application_decision"),
    path("partner-applications/<uuid:pk>/approve/", views.partner_application_approve, name="partner_application_approve"),
    path("partner-applications/<uuid:pk>/reject/", views.partner_application_reject, name="partner_application_reject"),
    path("partners/", views.partner_directory, name="partner_directory"),
    path("partners/new/", views.partner_create, name="partner_create"),
    path("partners/<uuid:pk>/", views.partner_detail, name="partner_detail"),
    path("partners/<uuid:pk>/edit/", views.partner_edit, name="partner_edit"),
    path("partners/<uuid:pk>/suspend/", views.partner_suspend, name="partner_suspend"),
    path("partners/<uuid:pk>/delete/", views.partner_delete, name="partner_delete"),
    path("documents/<uuid:pk>/review/", views.partner_document_review, name="partner_document_review"),
    path("business-plans/<uuid:pk>/review/", views.partner_business_plan_review, name="partner_business_plan_review"),
    path("tiers/", views.tier_list, name="tier_list"),
    path("tiers/new/", views.tier_create, name="tier_create"),
    path("tiers/<uuid:pk>/edit/", views.tier_edit, name="tier_edit"),
    path("tiers/<uuid:pk>/delete/", views.tier_delete, name="tier_delete"),
]
