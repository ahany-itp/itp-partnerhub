from django.urls import path
from . import views

app_name = "notifications"
urlpatterns = [
    path("admin/templates/", views.template_list, name="template_list"),
    path("admin/log/", views.notification_log, name="notification_log"),
]
