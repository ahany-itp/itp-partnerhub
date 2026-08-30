# ITP PartnerHub QA Testing Guide

## Purpose
This guide validates the local Django system end to end: environment, PostgreSQL, migrations, seed data, authentication, partner onboarding, lead approval, deal protection, opportunity creation, pricing, technical requests, renewals, reviews, and notifications.

## One-command local test
From the real Django folder that contains `manage.py`, run:

```bash
bash scripts/run_local_full_test.sh
```

The script will:

1. Create `.env` if missing.
2. Ensure migration folders exist.
3. Install Poetry dependencies.
4. Run `manage.py check`.
5. Generate migrations for custom apps.
6. Recreate the local `itp_partnerhub` database.
7. Run migrations.
8. Seed initial data.
9. Run an end-to-end smoke test.
10. Run Django automated tests in `apps.common`.

## Manual test sequence

```bash
poetry install
poetry run python manage.py check
poetry run python manage.py makemigrations accounts partners catalog leads deal_protection opportunities pricing technical_requests renewals resources reviews notifications audit
dropdb itp_partnerhub
createdb itp_partnerhub
poetry run python manage.py migrate
poetry run python manage.py seed_initial_data
poetry run python manage.py smoke_test_partnerhub --reset-smoke
poetry run python manage.py test apps.common
poetry run python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
http://127.0.0.1:8000/admin/
```

## Smoke test users

Internal user:

```text
channel.manager@it-pillars.test / TestPass12345!
```

Partner user:

```text
partner.admin@smoke.test / PartnerPass12345!
```

## What was fixed in this tested package

- Added a missing `partner/documents.html` template.
- Added real form tags and submit buttons to form pages so records can be saved.
- Added explicit action URLs for important workflow forms:
  - Lead approval decision
  - Pricing approval decision
  - Protected deal extension request
  - Opportunity update and activity forms
  - Monthly review action item form
- Added an end-to-end smoke-test management command.
- Added Django automated tests for seed data, login page, dashboard authentication, and lead approval workflow.
- Added a local full-test shell script.

## Do not use

Do not run:

```bash
poetry run python manage.py migrate --run-syncdb
```

Use migrations instead.
