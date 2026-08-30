# ITP PartnerHub Test Report

## Static tests performed in this environment

The execution environment did not have Django packages available and cannot install packages from the internet, so the full Django server/database test could not be executed here. I performed the tests that can be run without external packages and added a runnable local test suite for your machine.

## Results

Passed:

- Python syntax compilation for all project files.
- All Django `render()` template references exist.
- All `{% static %}` asset references exist.
- All `{% url %}` template references match defined URL names.
- No template includes `includes/form.html` without a surrounding `<form>` tag.
- Added missing `templates/partner/documents.html`.
- Added local smoke-test management command.
- Added automated Django tests.
- Added one-command local QA runner.

## Important fixes made

The main UI issue was that many form screens displayed form fields but did not include a `<form>` wrapper, CSRF token, submit button, or correct action URL. That meant users could view fields but could not reliably add or save records.

The fixed package adds proper forms to key create/edit and workflow pages.

## Local full test command

Run this on your Mac from the folder containing `manage.py`:

```bash
bash scripts/run_local_full_test.sh
```

This will run the complete local process:

1. Create `.env` if missing.
2. Start PostgreSQL if possible.
3. Install dependencies.
4. Run `manage.py check`.
5. Generate migrations.
6. Recreate the local database.
7. Run migrations.
8. Seed initial data.
9. Run the end-to-end smoke test.
10. Run automated Django tests.

## Test users created by the smoke test

Internal user:

```text
channel.manager@it-pillars.test / TestPass12345!
```

Partner user:

```text
partner.admin@smoke.test / PartnerPass12345!
```
