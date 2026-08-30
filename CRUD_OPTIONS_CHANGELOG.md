# CRUD Options Update

## Added

- Super Admin CRUD Permission Matrix screen at `/accounts/permissions/`.
- Four explicit options for every business object: Create, Read, Update, Delete.
- Runtime enforcement based on editable Django Group permissions.
- Fail-closed middleware so new system actions must be mapped before use.
- Template helpers for route and model CRUD checks.
- Tests for CRUD catalog completeness, permission matrix access and dynamic group-based enforcement.

## Fixed

- Removed invalid `reports.Report` permission reference.
- Reports permissions now use existing business data permissions.
- Added `home` route to system routes for fail-closed middleware.

## Important

Run `seed_initial_data` after migrations to create/sync default role groups and permissions.
If you edit permissions from the UI, do not run `seed_initial_data` again unless you want to reset groups back to default role permissions.
