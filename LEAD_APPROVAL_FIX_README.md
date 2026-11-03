# ITP PartnerHub: repeat-approval IntegrityError fix

## Problem
`IntegrityError: duplicate key value violates unique constraint "opportunities_opportunity_lead_id_key"` when approving a lead that already has an opportunity.

## Solution
Replaces `apps/leads/services.py` with an approval function that:
- Locks the lead row in an atomic transaction to serialize simultaneous approvals.
- Reuses an existing opportunity without resetting stage or financial data.
- Creates DealProtection only if missing and preserves existing protection expiry/status.
- Updates lead status/history only when a change is actually needed.
- Preserves converted lead status.

Adds `apps/leads/test_approve_regression.py` containing 3 regression tests.

## Apply to your existing Mac project

Stop Django with Ctrl+C, then copy the **contents** of the extracted fix folder into `~/Downloads/itp_test-3`, for example:

```bash
cd ~/Downloads/itp_test-3
cp apps/leads/services.py apps/leads/services.py.before_approval_fix
cp -R ~/Downloads/itp_partnerhub_lead_approval_fix/apps .
poetry run python manage.py check
poetry run python manage.py test
poetry run python manage.py runserver
```

**No migration or database reset is needed.**

Optional: replace the inaccurate success message in `apps/leads/views.py`:
`Lead approved and protected opportunity created.`
with:
`Lead approval processed; the opportunity and protection are ready.`

This patch was syntax checked in the assistant's sandbox; run Django tests in your local Poetry environment to validate against your database and project.
