from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard_redirect, name="dashboard_redirect"),
    path("terms/", views.accept_terms, name="accept_terms"),
    path("profile/", views.my_profile, name="my_profile"),
    path("notification-preferences/", views.notification_preferences, name="notification_preferences"),
    path("notifications/", views.notification_center, name="notification_center"),
    path("password-reset/", views.PasswordResetView.as_view(), name="password_reset"),
    path("password-reset/done/", views.PasswordResetDoneView.as_view(), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", views.PasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("reset/done/", views.PasswordResetCompleteView.as_view(), name="password_reset_complete"),
    path("internal-users/", views.internal_user_list, name="internal_user_list"),
    path("internal-users/new/", views.internal_user_create, name="internal_user_create"),
    path("internal-users/<int:pk>/edit/", views.internal_user_edit, name="internal_user_edit"),
    path("internal-users/<int:pk>/delete/", views.internal_user_delete, name="internal_user_delete"),
    path("permissions/", views.permission_matrix, name="permission_matrix"),
]
