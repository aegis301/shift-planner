---
title: "seed_docs target month 2026-10 is unassigned (0% fill rate on dashboard screenshot)"
labels: docs, seed
type: decision for Christian
---

## Type

Decision for Christian (keep unassigned seed state vs. seed partial assignments for the dashboard screenshot).

## Current behaviour

`backend/app/scripts/seed_docs.py` builds on `seed_e2e.py`, where the target month `2026-10` is deliberately unassigned (`0%` fill rate, `82` open slots). As a result, `docs/user-guide/assets/workbench-dashboard.png` shows `0%` fill rate and `82` open slots on the Planning dashboard.

## Expected behaviour

A realistic planner dashboard screenshot would typically show a partially or fully staffed current month, while `seed_e2e.py` needs `2026-10` unassigned so e2e and solver flows can assign slots from scratch.

## Affected docs

- `docs/user-guide/de/07-workbench-overview.md`
- `docs/user-guide/en/07-workbench-overview.md`
- `docs/user-guide/assets/workbench-dashboard.png`

## Resolution

Decide whether to keep `2026-10` unassigned in `seed_docs.py` (with the current caption explaining the seeded state) or have `seed_docs.py` populate a separate partially staffed period for `workbench-dashboard.png`.
