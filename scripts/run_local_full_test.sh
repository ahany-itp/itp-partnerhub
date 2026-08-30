#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "== ITP PartnerHub local test runner =="
echo "Project: $PROJECT_DIR"

if [ ! -f manage.py ]; then
  echo "ERROR: manage.py not found. Run this script from the real Django project folder."
  exit 1
fi

if [ ! -f .env ]; then
  echo "Creating .env for local macOS/Homebrew PostgreSQL..."
  cat > .env <<'EOF'
SECRET_KEY=change-me
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
DB_NAME=itp_partnerhub
DB_USER=hhhh
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=5432
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=no-reply@it-pillars.com
EOF
fi

mkdir -p apps/accounts/migrations apps/partners/migrations apps/catalog/migrations apps/leads/migrations \
  apps/deal_protection/migrations apps/opportunities/migrations apps/pricing/migrations \
  apps/technical_requests/migrations apps/renewals/migrations apps/resources/migrations \
  apps/reviews/migrations apps/notifications/migrations apps/audit/migrations

touch apps/accounts/migrations/__init__.py apps/partners/migrations/__init__.py apps/catalog/migrations/__init__.py \
  apps/leads/migrations/__init__.py apps/deal_protection/migrations/__init__.py apps/opportunities/migrations/__init__.py \
  apps/pricing/migrations/__init__.py apps/technical_requests/migrations/__init__.py apps/renewals/migrations/__init__.py \
  apps/resources/migrations/__init__.py apps/reviews/migrations/__init__.py apps/notifications/migrations/__init__.py apps/audit/migrations/__init__.py

if command -v brew >/dev/null 2>&1; then
  brew services start postgresql || brew services start postgresql@18 || true
fi

poetry install
poetry run python manage.py check
poetry run python manage.py makemigrations accounts partners catalog leads deal_protection opportunities pricing technical_requests renewals resources reviews notifications audit

# Fresh local DB. This deletes only the local itp_partnerhub database.
dropdb itp_partnerhub 2>/dev/null || true
createdb itp_partnerhub

poetry run python manage.py migrate
poetry run python manage.py seed_initial_data
poetry run python manage.py smoke_test_partnerhub --reset-smoke
poetry run python manage.py test apps.common

echo ""
echo "ALL TESTS PASSED"
echo "Run server with: poetry run python manage.py runserver"
echo "Admin URL: http://127.0.0.1:8000/admin/"
echo "Smoke internal login: channel.manager@it-pillars.test / TestPass12345!"
echo "Smoke partner login: partner.admin@smoke.test / PartnerPass12345!"
