# CRUD Actions UI Patch

Adds visible Add, Open, Edit, and Delete controls across PartnerHub list pages.

## Added
- Add buttons in list page headers for modules that support creation.
- Row-level Open/Edit/Delete actions for products, families, support packages, users, partners, customers, leads, pricing requests, technical requests, renewals, resources, monthly reviews, opportunities, protected deals, and business plans.
- POST-based delete routes protected by CRUD permissions and CSRF.
- Shared delete confirmation helper and template.
- Permission-route mappings for all new edit/delete endpoints.

## Apply
Copy this patch into your working `~/Downloads/itp_test-3` project, then run:

```bash
poetry run python manage.py check
poetry run python manage.py test
poetry run python manage.py runserver
```

No database migration is required.
