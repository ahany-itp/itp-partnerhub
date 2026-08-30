from django.urls import path
from . import views

app_name = "renewals"
urlpatterns = [
    path("", views.renewal_list, name="renewal_list"),
    path("<uuid:pk>/", views.renewal_detail, name="renewal_detail"),
    path("admin/dashboard/", views.renewal_dashboard, name="renewal_dashboard"),
    path("admin/new/", views.renewal_create, name="renewal_create"),
    path("admin/<uuid:pk>/", views.renewal_admin_detail, name="renewal_admin_detail"),
    path("admin/<uuid:pk>/delete/", views.renewal_delete, name="renewal_delete"),
]
