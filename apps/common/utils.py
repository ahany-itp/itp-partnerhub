from __future__ import annotations

from typing import Iterable
from django.db.models import Q, QuerySet


def apply_search(queryset: QuerySet, query: str | None, fields: Iterable[str]) -> QuerySet:
    """Small reusable search helper for HTML form-based filters."""
    if not query:
        return queryset
    q_object = Q()
    for field in fields:
        q_object |= Q(**{f"{field}__icontains": query})
    return queryset.filter(q_object)


def set_owner_fields(obj, user, created: bool = False):
    """Set audit owner fields consistently on OwnedModel subclasses."""
    if created and hasattr(obj, 'created_by'):
        obj.created_by = user
    if hasattr(obj, 'updated_by'):
        obj.updated_by = user
    return obj
