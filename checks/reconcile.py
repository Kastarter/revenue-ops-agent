#!/usr/bin/env python3
"""Deterministic reconciliation check using exact integer cents."""
import csv
import sys
from collections import defaultdict

ALLOWED_TYPES = {"invoice", "credit_note", "chargeback"}
ALLOWED_STATUSES = {"posted", "void"}
THRESHOLD_PCT = 1.0


def fmt_usd(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}${cents // 100:,}.{cents % 100:02d}"


def pct_diff(a: int, b: int) -> float:
    if a == b:
        return 0.0
    return (abs(a - b) / abs(b) * 100.0) if b != 0 else 100.0


def load_billing(path: str) -> tuple[dict[str, int], list[str]]:
    totals: dict[str, int] = defaultdict(int)
    errors: list[str] = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            acct = row["account_id"].strip()
            status = row["status"].strip()
            if status not in ALLOWED_STATUSES:
                errors.append(f"{acct}:status={status}")
                continue
            if status == "void" or acct.startswith("TEST-"):
                continue
            row_type = row["type"].strip()
            if row_type not in ALLOWED_TYPES:
                errors.append(f"{acct}:{row_type}")
                continue
            totals[acct] += int(row["amount_cents"])
    return totals, errors


def load_crm(path: str) -> dict[str, int]:
    totals: dict[str, int] = defaultdict(int)
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            totals[row["account_id"].strip()] += int(row["closed_won_cents"])
    return totals


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: reconcile.py <billing.csv> <crm.csv>", file=sys.stderr)
        return 2
    billing, errors = load_billing(sys.argv[1])
    crm = load_crm(sys.argv[2])
    if errors:
        print(f"[exit 1] unhandled rows found: {', '.join(errors)}")
        return 1

    accounts = sorted(set(billing) | set(crm))
    flagged: list[str] = []
    for acct in accounts:
        acct_pct = pct_diff(billing.get(acct, 0), crm.get(acct, 0))
        if acct_pct > THRESHOLD_PCT:
            flagged.append(f"{acct} ({acct_pct:.2f}%)")

    b_sum, c_sum = sum(billing.values()), sum(crm.values())
    var_pct = pct_diff(b_sum, c_sum)
    if flagged or var_pct > THRESHOLD_PCT:
        print(
            f"[exit 1] flagged: {', '.join(flagged)} | "
            f"billing={fmt_usd(b_sum)} crm={fmt_usd(c_sum)} ({var_pct:.2f}%)"
        )
        return 1

    print(
        f"[exit 0] {len(accounts)} accounts | "
        f"billing={fmt_usd(b_sum)} crm={fmt_usd(c_sum)} | "
        f"var={var_pct:.2f}% (all <={THRESHOLD_PCT:.1f}%)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
