# Skill: Weekly Revenue Check

## Goal
Reconcile weekly net billing against CRM closed-won totals and flag any account with a variance above 1%.

## Where to look first
1. Read `data/billing.md` before inspecting any CSV file.
2. Inspect `data/billing.csv` and `data/crm.csv` (or `/tmp/billing.csv` and `/tmp/crm.csv` when running against live exports).

## Steps and rules
1. Exclude rows where `status=void` or `account_id` starts with `TEST-`.
2. Include `type=credit_note` rows as negative integer cents when computing net billing.
3. Compute per-account and total net billing in exact integer cents and compare against CRM `closed_won_cents`.
4. If `checks/reconcile.py` is present, run it and confirm `[exit 0]` before answering.

## Output format
Return a compact Markdown table with columns: Account, Net Billing, CRM Total, Variance ($), Variance (%), and Status. List any flagged account with its exact variance.
