from django import template
from apps.common.permissions import normalize_crud_action, route_required_permission, user_has_crud_permission

register = template.Library()


@register.filter
def can_crud(user, value):
    """Check a user's CRUD permission in templates.

    Usage:
      {% if request.user|can_crud:'catalog.ProductService:add' %}
      {% if request.user|can_crud:'catalog.ProductService:create' %}
      {% if request.user|can_crud:'route:catalog:product_create' %}
    """
    if not value:
        return False
    if value.startswith("route:"):
        route_name = value.removeprefix("route:")
        required = route_required_permission(route_name, "GET")
        if not required:
            return False
        model_label, action = required
        return user_has_crud_permission(user, model_label, action)
    try:
        model_label, action = value.split(":", 1)
    except ValueError:
        return False
    action = normalize_crud_action(action)
    if not action:
        return False
    return user_has_crud_permission(user, model_label, action)


@register.simple_tag(takes_context=True)
def can_route(context, route_name, method="GET"):
    """Check whether the current user can access a named route."""
    request = context.get("request")
    if not request:
        return False
    required = route_required_permission(route_name, method)
    if not required:
        return False
    model_label, action = required
    return user_has_crud_permission(request.user, model_label, action)


@register.simple_tag(takes_context=True)
def can_model(context, model_label, operation):
    """Check Create/Read/Update/Delete for a model label.

    operation accepts business names: create, read, update, delete.
    """
    request = context.get("request")
    if not request:
        return False
    action = normalize_crud_action(operation)
    if not action:
        return False
    return user_has_crud_permission(request.user, model_label, action)
