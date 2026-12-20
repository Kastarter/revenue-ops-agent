#!/usr/bin/env python3
"""Minimal regression eval runner for revenue-ops-agent."""
import subprocess
import sys

CASES = [
    ("baseline week", "data/billing.csv", "data/crm.csv"),
    ("tuesday chargeback", "data/billing_tuesday_chargeback.csv", "data/crm_tuesday_chargeback.csv"),
]

passed = 0
for name, b_path, c_path in CASES:
    res = subprocess.run(
        [sys.executable, "checks/reconcile.py", b_path, c_path],
        capture_output=True,
        text=True,
    )
    status = "PASS" if res.returncode == 0 else "FAIL"
    print(f"[{status}] {name}: {res.stdout.strip()}")
    if res.returncode == 0:
        passed += 1

print(f"{passed}/{len(CASES)} evals passed")
raise SystemExit(0 if passed == len(CASES) else 1)
