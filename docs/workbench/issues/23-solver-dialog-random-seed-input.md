---
title: "Solver Generate dialog does not expose a random_seed input"
labels: frontend, solver, docs
type: UI fix
---

## Type

UI fix (or docs fix if server-generated seeds without a UI override are intentional).

## Current behaviour

`frontend/components/SolverGenerateDialog.tsx` (lines 220–260) exposes `Time budget (seconds)`, `Overwrite existing assignments`, and `Objective weights`. It does not render an input for `random_seed`; `random_seed` and `num_search_workers = 1` are generated and persisted server-side.

## Expected behaviour

`AGENTS.md` (**Solver runs**) states that parameters always store `num_search_workers` (default `1`) and a `random_seed` (generated per run if omitted), and the user documentation plan expected `random_seed` to be configurable from the solver dialog for reproducibility.

## Affected docs

- `docs/user-guide/de/09-planning-roster-and-solver.md`
- `docs/user-guide/en/09-planning-roster-and-solver.md`
- `docs/user-guide/assets/planning-solver-dialog.png`

## Resolution

Either add an optional `random_seed` field to `SolverGenerateDialog.tsx` (and refresh `09-planning-roster-and-solver.md` and `planning-solver-dialog.png`), or confirm that server-side generation without a UI input is intended (current guide already documents that).
