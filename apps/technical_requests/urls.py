from django.urls import path
from . import views

app_name = "technical_requests"
urlpatterns = [
    path("", views.technical_request_list, name="technical_request_list"),
    path("new/", views.technical_request_create, name="technical_request_create"),
    path("<uuid:pk>/", views.technical_request_detail, name="technical_request_detail"),
    path("<uuid:pk>/edit/", views.technical_request_edit, name="technical_request_edit"),
    path("<uuid:pk>/delete/", views.technical_request_delete, name="technical_request_delete"),
    path("admin/board/", views.technical_request_board, name="technical_request_board"),
    path("admin/<uuid:pk>/", views.technical_request_admin_detail, name="technical_request_admin_detail"),
    path("admin/<uuid:pk>/delete/", views.technical_request_admin_delete, name="technical_request_admin_delete"),
]
