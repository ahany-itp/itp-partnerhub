# ITP PartnerHub

Django/PostgreSQL backend and server-rendered frontend starter for IT Pillars' partner relationship, lead registration, deal protection, pricing, technical request, renewals, resources, reports, and administration platform.

## Stack
- Python 3.12+
- Django 5.2 LTS
- PostgreSQL
- Poetry
- HTML/CSS/JavaScript templates

## Setup
```bash
poetry config virtualenvs.in-project true
poetry install
cp .env.example .env
createdb itp_partnerhub
poetry run python manage.py makemigrations
poetry run python manage.py migrate
poetry run python manage.py seed_initial_data
poetry run python manage.py createsuperuser
poetry run python manage.py runserver
```

## Main areas included
- Authentication and role-based routing
- Partner applications, partner profiles, documents, business plans, tiers
- Lead registration, review, duplicate handling, information requests
- Deal protection and extension requests
- Opportunity pipeline and activity tracking
- Pricing requests and approvals
- Technical demo/POC/BOQ/assessment requests
- Renewals
- Resource center with downloads
- Monthly reviews and action items
- Catalog and support package management
- Customer account management and merge workflow
- Reports placeholders and KPI cards
- Notifications and audit logs

## Notes
This codebase is a full-system implementation scaffold. Production hardening should include automated tests, stricter permission policies, async email, background reminders, file virus scanning, and deployment settings.
