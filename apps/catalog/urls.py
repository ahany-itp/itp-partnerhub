from django.urls import path
from . import views

app_name = "catalog"
urlpatterns = [
    path("", views.catalog_dashboard, name="dashboard"),
    path("families/", views.product_family_list, name="product_family_list"),
    path("families/new/", views.product_family_create, name="product_family_create"),
    path("families/<uuid:pk>/edit/", views.product_family_edit, name="product_family_edit"),
    path("families/<uuid:pk>/delete/", views.product_family_delete, name="product_family_delete"),
    path("products/", views.product_list, name="product_list"),
    path("products/new/", views.product_create, name="product_create"),
    path("products/<uuid:pk>/edit/", views.product_edit, name="product_edit"),
    path("products/<uuid:pk>/delete/", views.product_delete, name="product_delete"),
    path("products/import/", views.product_import, name="product_import"),
    path("support-packages/", views.support_package_list, name="support_package_list"),
    path("support-packages/new/", views.support_package_create, name="support_package_create"),
    path("support-packages/<uuid:pk>/edit/", views.support_package_edit, name="support_package_edit"),
    path("support-packages/<uuid:pk>/delete/", views.support_package_delete, name="support_package_delete"),
]
