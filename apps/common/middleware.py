from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect

from .permissions import PUBLIC_ROUTES, SYSTEM_ROUTES, route_required_permission, user_has_crud_permission


class CrudPermissionMiddleware:
    """Enforce CRUD permissions for every mapped web action.

    This middleware is intentionally fail-closed for application routes: every
    portal action should either be public/system or mapped to a model + CRUD
    operation in CRUD_PERMISSION_ROUTES. Django Admin keeps using Django's own
    permission system and is exempted.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def _is_exempt_route(self, request, view_name):
        if view_name in PUBLIC_ROUTES or view_name in SYSTEM_ROUTES:
            return True
        if view_name and view_name.startswith("admin:"):
            return True
        path = getattr(request, "path", "") or ""
        if path.startswith(settings.STATIC_URL) or path.startswith(settings.MEDIA_URL):
            return True
        return False

    def process_view(self, request, view_func, view_args, view_kwargs):
        match = getattr(request, "resolver_match", None)
        view_name = getattr(match, "view_name", None)

        if self._is_exempt_route(request, view_name):
            return None

        required = route_required_permission(view_name, request.method)
        if not required:
            if getattr(settings, "CRUD_PERMISSION_FAIL_CLOSED", True):
                raise PermissionDenied(f"No CRUD permission rule configured for route: {view_name}")
            return None

        if not request.user.is_authenticated:
            return redirect("accounts:login")

        model_label, action = required
        if not user_has_crud_permission(request.user, model_label, action):
            raise PermissionDenied(f"Missing permission: {model_label}.{action}")
        return None
