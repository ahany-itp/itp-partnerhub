from django.urls import path
from . import views

app_name = "leads"
urlpatterns = [
    path("", views.lead_list, name="lead_list"),
    path("new/", views.lead_create, name="lead_create"),
    path("<uuid:pk>/", views.lead_detail, name="lead_detail"),
    path("<uuid:pk>/edit/", views.lead_edit, name="lead_edit"),
    path("<uuid:pk>/delete/", views.lead_delete, name="lead_delete"),
    path("<uuid:pk>/history/", views.lead_history, name="lead_history"),
    path("<uuid:pk>/more-info/<uuid:request_pk>/", views.lead_more_info_response, name="lead_more_info_response"),
    path("admin/review/", views.lead_review_queue, name="lead_review_queue"),
    path("admin/review/<uuid:pk>/", views.lead_review_detail, name="lead_review_detail"),
    path("admin/review/<uuid:pk>/decision/", views.lead_review_decision, name="lead_review_decision"),
    path("admin/review/<uuid:pk>/delete/", views.lead_admin_delete, name="lead_admin_delete"),
    path("admin/customers/", views.customer_list, name="customer_list"),
    path("admin/customers/new/", views.customer_create, name="customer_create"),
    path("admin/customers/merge/", views.customer_merge, name="customer_merge"),
    path("admin/customers/<uuid:pk>/", views.customer_detail, name="customer_detail"),
    path("admin/customers/<uuid:pk>/edit/", views.customer_edit, name="customer_edit"),
    path("admin/customers/<uuid:pk>/delete/", views.customer_delete, name="customer_delete"),
    path("admin/customers/<uuid:customer_pk>/contacts/new/", views.customer_contact_create, name="customer_contact_create"),
]
