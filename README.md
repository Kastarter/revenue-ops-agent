# revenue-ops-agent

The runnable open-source companion workspace for **How to Build Agents That Scale** (Part 2 of *The Sandbox Imperative* series).

It demonstrates the modern recipe for building AI agents: **data plus plain-English instructions in a structured folder**, operated by a minimal `read` / `write` / `bash` harness rather than a brittle multi-agent graph.

No frameworks, no dependencies, and zero Python code required on day one.

## Folder Structure

```text
revenue-ops-agent/
  INDEX.md                         # Map of what lives where (start here)
  data/
    billing.md                     # Accounting caveats & known quirks (read first)
    billing.csv                    # Baseline weekly billing export (integer cents)
    crm.csv                        # Baseline closed-won CRM deals
    billing_tuesday_chargeback.csv # Tuesday export introducing an unhandled chargeback
    crm_tuesday_chargeback.csv     # Matching Tuesday CRM export
  skills/
    weekly-revenue-check.md        # Plain-English reconciliation playbook
  checks/
    reconcile.py                   # Fail-fast verification script (exact integer cents)
  tools/
    export-billing                 # Thin CLI shim (copies sample locally; Policy Tunnel in prod)
    export-crm                     # Thin CLI shim for CRM export
  evals/
    run_evals.py                   # Regression eval runner (runs in CI on every PR)
  nightshift/
    pr-1-chargebacks.diff          # Example diff drafted by a nightshift agent
```

---

## Stage 1: Run It Today (Zero Code, Non-Technical Friendly)

You only need `INDEX.md`, `data/`, and `skills/` to start.

1. Click **Code -> Download ZIP** (or run `git clone https://github.com/Kastarter/revenue-ops-agent.git`).
2. Point any folder-aware AI tool (from desktop agent workspaces to developer harnesses like Claude Code or Codex) at `revenue-ops-agent/`.
3. Ask:

> Follow `skills/weekly-revenue-check.md` on `data/billing.csv` and `data/crm.csv`.

### What you should see (verifiable by hand in 10 seconds)

Because the agent reads `data/billing.md` first, it treats `credit_note` rows as negative integer cents and excludes `status=void` and `TEST-99`:

| Account | Net Billing | CRM Total | Variance ($) | Variance (%) | Status |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `ACME-01` | $8,500.00 | $8,500.00 | $0.00 | 0.00% | OK |
| `GLOBEX-02` | $6,200.00 | $6,200.00 | $0.00 | 0.00% | OK |
| `INITECH-03` | $5,300.00 | $5,250.00 | $50.00 | 0.95% | OK |
| **Total** | **$20,000.00** | **$19,950.00** | **$50.00** | **0.25%** | **PASS (<= 1.0%)** |

Try removing `data/billing.md` and running the same prompt: without the caveat file, agents frequently include `TEST-99` or `status=void` rows and produce totals over $30,000.

> **Local safety note:** Stick to non-sensitive files with command approvals enabled (or run inside a container). Unlike an enterprise sandbox, a bare local tool inherits your laptop permissions and network access.

---

## Stage 2: Deterministic Checks and Thin Export Shims

Graduate the exact same folder for engineering reliability by running the thin export shims and fail-fast Python check (Python 3 standard library only, zero `pip install`):

```bash
grep -rnE "credit_note|void|TEST-" data/billing.md
./tools/export-billing --out /tmp/billing.csv
./tools/export-crm --out /tmp/crm.csv
python3 checks/reconcile.py /tmp/billing.csv /tmp/crm.csv
```

Expected output:

```text
[exit 0] 3 accounts | billing=$20,000.00 crm=$19,950.00 | var=0.25% (all <=1.0%)
```

Locally, `tools/export-billing` copies the sample CSV to `/tmp`. In production, that same CLI shim sends a scoped read-only request over a host-managed private socket (`vsock` or Unix socket) to the **Policy Tunnel**, pulling 10,000+ live rows into `/tmp` without changing a single line of `skills/weekly-revenue-check.md` or `checks/reconcile.py`.

---

## Stage 3: The Nightshift Learning Flywheel (See Live PR #1)

On Tuesday, a new row type (`GLOBEX-02,chargeback,posted,-75000`) appears in `data/billing_tuesday_chargeback.csv`. Run the regression eval suite on `main`:

```bash
python3 evals/run_evals.py
```

`checks/reconcile.py` fails fast instead of silently dropping -$750.00:

```text
[PASS] baseline week: [exit 0] 3 accounts | billing=$20,000.00 crm=$19,950.00 | var=0.25% (all <=1.0%)
[FAIL] tuesday chargeback: [exit 1] unhandled rows found: GLOBEX-02:chargeback
1/2 evals passed
```

Inspect **[Pull Request #1](https://github.com/Kastarter/revenue-ops-agent/pull/1)** in this repository to see the exact diff a **nightshift agent** drafts overnight from Tuesday's redacted trace and analyst correction, complete with passing CI regression evals (`2/2 evals passed`, `billing=$19,250.00 crm=$19,200.00 | var=0.26%`) ready for morning human approval.

To test the patch locally without touching `main`:

```bash
git checkout nightshift/handle-chargebacks
python3 evals/run_evals.py
```

---

## Beyond a Single Folder

A folder plus a minimal sandboxed harness solves onboarding, accuracy, stability, and single-team learning. Scaling across dozens of enterprise agents introduces two problems a single folder cannot solve alone:

1. **Divergence across related agents** (for example, Finance merging PR #1 to include chargebacks while a separate Sales Commission folder still excludes them).
2. **External verifiability** (moving verification outside the agent's own folder into the platform layer).

Read the full series for the complete architecture:
- Part 1: [The Sandbox Imperative](https://www.humain.com/en/blogs/the-sandbox-imperative)
- Part 2: *How to Build Agents That Scale* (this repository)
- Part 3 (upcoming): *The Platform Ontology Layer*

## License

MIT
