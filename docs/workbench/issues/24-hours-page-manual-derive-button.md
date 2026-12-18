---
title: "Planner /hours page has no manual Derive entries button"
labels: docs, frontend
type: docs fix
---

## Type

Docs fix (auto-derivation is already active; only add a button if manual re-derivation is needed from the UI).

## Current behaviour

`frontend/components/HoursLedgerPanel.tsx` (lines 310–585) derives roster and day-status entries automatically and provides **Correct** (inline edit), **Derived vs effective** (reconciliation), and **Add manual entry**, without a separate manual "Derive entries" button.

## Expected behaviour

`AGENTS.md` (**Time entry ledger**) documents `POST /api/v1/time-entries/derive`, and the user documentation plan mentioned "deriving entries" as an action on `/hours`.

## Affected docs

- `docs/user-guide/de/10-planning-analysis-swaps-and-hours.md`
- `docs/user-guide/en/10-planning-analysis-swaps-and-hours.md`

## Resolution

Confirm that automatic derivation is sufficient for `/hours` (already documented in `10-planning-analysis-swaps-and-hours.md`), or add a manual trigger button calling `POST /api/v1/time-entries/derive` and update the guide.
