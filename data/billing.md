# Billing Data Caveats

1. Amounts in `amount_cents` are integer cents (`125000` = `$1,250.00`).
2. Credit notes (`type=credit_note`) are NEGATIVE; include in net.
3. Exclude `status=void` rows and `TEST-` accounts.
4. Compute exact totals in integer cents (never sum floats).
5. Chargebacks (`type=chargeback`) are NEGATIVE; include in net.
