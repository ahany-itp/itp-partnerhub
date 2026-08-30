from django.contrib import messages
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import PermissionDenied
from django.contrib.auth import get_user_model, views as auth_views
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.urls import reverse_lazy
from apps.common.decorators import internal_required
from apps.common.crud_helpers import delete_object
from apps.common.permissions import CRUD_ACTIONS, CRUD_OPERATION_LABELS, get_permission_catalog, role_label
from apps.notifications.models import Notification
from .forms import (
    InternalUserCreateForm,
    LoginForm,
    MyProfileForm,
    NotificationPreferenceForm,
    TermsAcceptanceForm,
    UserForm,
)
from .models import UserRole

User = get_user_model()


class LoginView(auth_views.LoginView):
    template_name = "auth/login.html"
    authentication_form = LoginForm

    def get_success_url(self):
        return reverse_lazy("accounts:dashboard_redirect")


class PasswordResetView(auth_views.PasswordResetView):
    template_name = "auth/password_reset.html"
    email_template_name = "auth/password_reset_email.html"
    success_url = reverse_lazy("accounts:password_reset_done")


class PasswordResetDoneView(auth_views.PasswordResetDoneView):
    template_name = "auth/password_reset_done.html"


class PasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    template_name = "auth/password_reset_confirm.html"
    success_url = reverse_lazy("accounts:password_reset_complete")


class PasswordResetCompleteView(auth_views.PasswordResetCompleteView):
    template_name = "auth/password_reset_complete.html"


@login_required
def dashboard_redirect(request):
    if request.user.must_accept_terms:
        return redirect("accounts:accept_terms")
    if request.user.is_internal:
        return redirect("partners_admin:admin_dashboard")
    return redirect("partners:partner_dashboard")


@login_required
def accept_terms(request):
    if request.method == "POST":
        form = TermsAcceptanceForm(request.POST)
        if form.is_valid():
            request.user.accept_terms()
            messages.success(request, "Terms accepted successfully.")
            return redirect("accounts:dashboard_redirect")
    else:
        form = TermsAcceptanceForm()
    return render(request, "auth/accept_terms.html", {"form": form})


@login_required
def my_profile(request):
    if request.method == "POST":
        form = MyProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("accounts:my_profile")
    else:
        form = MyProfileForm(instance=request.user)
    return render(request, "settings/my_profile.html", {"form": form})


@login_required
def notification_preferences(request):
    if request.method == "POST":
        form = NotificationPreferenceForm(request.POST)
        if form.is_valid():
            messages.success(request, "Notification preferences saved.")
            return redirect("accounts:notification_preferences")
    else:
        form = NotificationPreferenceForm()
    return render(request, "settings/notification_preferences.html", {"form": form})


@login_required
def notification_center(request):
    notifications = Notification.objects.filter(recipient=request.user)
    return render(request, "notifications/center.html", {"notifications": notifications})


@internal_required
def internal_user_list(request):
    users = User.objects.all().select_related("partner")
    return render(request, "adminhub/users/list.html", {"users": users, "roles": UserRole.choices})


@internal_required
def internal_user_create(request):
    if request.method == "POST":
        form = InternalUserCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"User {user.email} created.")
            return redirect("accounts:internal_user_list")
    else:
        form = InternalUserCreateForm(initial={"is_active": True})
    return render(request, "adminhub/users/form.html", {"form": form, "title": "Add Internal User"})


@internal_required
def internal_user_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "User updated.")
            return redirect("accounts:internal_user_list")
    else:
        form = UserForm(instance=user)
    return render(request, "adminhub/users/form.html", {"form": form, "title": "Edit User"})


@internal_required
def internal_user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user == request.user:
        messages.error(request, "You cannot delete your own account from this screen.")
        return redirect("accounts:internal_user_list")
    return delete_object(request, user, reverse("accounts:internal_user_list"), "User")


@internal_required
def permission_matrix(request):
    """Super Admin UI for Create / Read / Update / Delete permissions.

    The matrix is stored in Django Groups, one group per business role. Runtime
    access checks use these editable group permissions, so changes here affect
    the portal immediately.
    """
    if not (request.user.is_superuser or request.user.role == UserRole.SUPER_ADMIN):
        raise PermissionDenied("Only Super Admin can manage the permission matrix.")

    # Ensure one group exists for every role.
    roles = []
    for role_value, role_display in UserRole.choices:
        group, _ = Group.objects.get_or_create(name=role_display)
        roles.append({"value": role_value, "label": role_display, "group": group})

    catalog = get_permission_catalog()

    if request.method == "POST":
        # Names look like: perm__partner_admin__leads.Lead__add
        selected = set(request.POST.keys())
        for role in roles:
            group = role["group"]
            group.permissions.clear()
            permissions_to_add = []
            for item in catalog:
                app_label = item["app_label"]
                model_name = item["model_name"]
                model_label = item["model_label"]
                for action in CRUD_ACTIONS:
                    field_name = f"perm__{role['value']}__{model_label}__{action}"
                    if field_name not in selected:
                        continue
                    try:
                        permission = Permission.objects.get(
                            content_type__app_label=app_label,
                            codename=f"{action}_{model_name.lower()}",
                        )
                    except Permission.DoesNotExist:
                        continue
                    permissions_to_add.append(permission)
            group.permissions.add(*permissions_to_add)
        messages.success(request, "CRUD permission matrix updated successfully.")
        return redirect("accounts:permission_matrix")

    # Build matrix rows with checked flags.
    rows = []
    for item in catalog:
        role_cells = []
        for role in roles:
            group_permissions = role["group"].permissions.filter(content_type__app_label=item["app_label"])
            permission_codenames = set(group_permissions.values_list("codename", flat=True))
            operations = []
            for action in CRUD_ACTIONS:
                codename = f"{action}_{item['model_name'].lower()}"
                operations.append({
                    "action": action,
                    "label": CRUD_OPERATION_LABELS[action],
                    "field_name": f"perm__{role['value']}__{item['model_label']}__{action}",
                    "checked": codename in permission_codenames,
                })
            role_cells.append({"role": role, "operations": operations})
        rows.append({"item": item, "role_cells": role_cells})

    return render(
        request,
        "adminhub/users/permissions_matrix.html",
        {
            "roles": roles,
            "rows": rows,
            "crud_actions": [{"action": action, "label": CRUD_OPERATION_LABELS[action]} for action in CRUD_ACTIONS],
            "title": "CRUD Permission Matrix",
        },
    )
