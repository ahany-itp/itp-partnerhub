from django.urls import path
from . import views

app_name = "reviews"
urlpatterns = [
    path("", views.partner_reviews, name="partner_reviews"),
    path("admin/dashboard/", views.admin_reviews_dashboard, name="admin_reviews_dashboard"),
    path("admin/new/", views.monthly_review_create, name="monthly_review_create"),
    path("admin/<uuid:pk>/", views.monthly_review_detail, name="monthly_review_detail"),
    path("admin/<uuid:pk>/edit/", views.monthly_review_edit, name="monthly_review_edit"),
    path("admin/<uuid:pk>/delete/", views.monthly_review_delete, name="monthly_review_delete"),
    path("admin/<uuid:pk>/action-items/new/", views.action_item_create, name="action_item_create"),
    path("admin/action-items/", views.action_items, name="action_items"),
    path("admin/action-items/<uuid:pk>/delete/", views.action_item_delete, name="action_item_delete"),
]
