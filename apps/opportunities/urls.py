from django.urls import path
from . import views

app_name = "opportunities"
urlpatterns = [
    path("", views.opportunity_list, name="opportunity_list"),
    path("<uuid:pk>/", views.opportunity_detail, name="opportunity_detail"),
    path("<uuid:pk>/update/", views.opportunity_update, name="opportunity_update"),
    path("<uuid:pk>/delete/", views.opportunity_delete, name="opportunity_delete"),
    path("<uuid:pk>/activity/", views.opportunity_add_activity, name="opportunity_add_activity"),
    path("admin/pipeline/", views.admin_pipeline, name="admin_pipeline"),
    path("admin/<uuid:pk>/", views.admin_opportunity_detail, name="admin_opportunity_detail"),
    path("admin/<uuid:pk>/update/", views.admin_opportunity_update, name="admin_opportunity_update"),
    path("admin/<uuid:pk>/delete/", views.admin_opportunity_delete, name="admin_opportunity_delete"),
]
