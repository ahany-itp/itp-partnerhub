from django.urls import path
from . import views

app_name = "reports"
urlpatterns = [
    path("", views.partner_reports, name="partner_reports"),
    path("admin/", views.admin_reports, name="admin_reports"),
    path("admin/<slug:report_type>/", views.admin_report_detail, name="admin_report_detail"),
    path("<slug:report_type>/", views.partner_report_detail, name="partner_report_detail"),
]
