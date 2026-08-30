from django.urls import path
from . import views

app_name = "resources"
urlpatterns = [
    path("", views.resource_center, name="resource_center"),
    path("<uuid:pk>/", views.resource_detail, name="resource_detail"),
    path("<uuid:pk>/download/", views.resource_download, name="resource_download"),
    path("admin/manager/", views.resource_manager, name="resource_manager"),
    path("admin/upload/", views.resource_upload, name="resource_upload"),
    path("admin/<uuid:pk>/edit/", views.resource_edit, name="resource_edit"),
    path("admin/<uuid:pk>/delete/", views.resource_delete, name="resource_delete"),
]
