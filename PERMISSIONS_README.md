# ITP PartnerHub CRUD Permission System

This version uses a central Create / Read / Update / Delete permission system for the whole portal.

## Business meaning

| Business option | Django permission action | Meaning |
|---|---|---|
| Create | `add` | User can create a record or submit a new request. |
| Read | `view` | User can open lists, details, dashboards and reports. |
| Update | `change` | User can edit, approve, reject, assign, change status, or respond to an item. |
| Delete | `delete` | User can delete, suspend, remove or cancel where the business process allows it. |

## Runtime enforcement

Every portal route is mapped in:

```text
apps/common/permissions.py
```

The important structure is:

```python
CRUD_PERMISSION_ROUTES = {
    "catalog:product_create": ("catalog.ProductService", {"GET": "add", "POST": "add"}),
    "catalog:product_edit": ("catalog.ProductService", {"GET": "view", "POST": "change"}),
}
```

The middleware in:

```text
apps/common/middleware.py
```

checks the logged-in user's permission before every view runs.

The middleware is fail-closed. Any new non-public PartnerHub route must be added to `CRUD_PERMISSION_ROUTES`, otherwise the route returns `403 PermissionDenied`.

## Editable permission matrix

Super Admin can manage the matrix from:

```text
/accounts/permissions/
```

or from the sidebar:

```text
Admin > Permissions
```

The matrix shows each business object with four options for every role:

```text
Create | Read | Update | Delete
```

When saved, the matrix updates Django Groups. Runtime checks use these editable Group permissions.

## Adding a new module or action

1. Add the model label to `ALL_MODEL_LABELS`.
2. Add default role permissions in `ROLE_CRUD_MATRIX`.
3. Add every URL/view to `CRUD_PERMISSION_ROUTES`.
4. Run:

```bash
poetry run python manage.py makemigrations
poetry run python manage.py migrate
poetry run python manage.py seed_initial_data
poetry run python manage.py test
```

## Template usage

Hide/show buttons using:

```django
{% load permission_tags %}
{% if request.user|can_crud:"route:catalog:product_create" %}
  <a class="btn primary" href="{% url 'catalog:product_create' %}">Create Product</a>
{% endif %}
```

or by model:

```django
{% if request.user|can_crud:"catalog.ProductService:create" %}
  Create button
{% endif %}
```

Supported words:

```text
create, read, update, delete
```

They are automatically mapped to Django's:

```text
add, view, change, delete
```
