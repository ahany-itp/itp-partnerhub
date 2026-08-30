from django.urls import path
from . import views

app_name = "partners"

urlpatterns = [
    path("dashboard/", views.partner_dashboard, name="partner_dashboard"),
    path("apply/", views.partner_application_landing, name="partner_application_landing"),
    path("apply/form/", views.partner_application_create, name="partner_application_create"),
    path("apply/success/", views.partner_application_success, name="application_success"),
    path("profile/", views.partner_profile, name="partner_profile"),
    path("documents/", views.partner_documents, name="partner_documents"),
    path("public-profile/", views.public_profile, name="public_profile"),
    path("business-plan/", views.business_plan, name="business_plan"),
    path("business-plan/new/", views.business_plan_create, name="business_plan_create"),
    path("business-plan/<uuid:pk>/", views.business_plan_detail, name="business_plan_detail"),
    path("business-plan/<uuid:pk>/edit/", views.business_plan_edit, name="business_plan_edit"),
    path("business-plan/<uuid:pk>/delete/", views.business_plan_delete, name="business_plan_delete"),
]
