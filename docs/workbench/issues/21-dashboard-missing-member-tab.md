---
title: "Dashboard / has no Team Member tab"
labels: docs, frontend
type: docs fix
---

## Type

Docs fix (update `AGENTS.md` to match the route split, unless a third tab on `/` is still desired).

## Current behaviour

`frontend/components/Dashboard.tsx` (lines 20, 32–44, 168–171) defines `type DashboardTab = "admin" | "planner"` only. Team-member home lives at `/my` (reachable via the account menu → **Member area**), and team-member-only users land on `/my`.

## Expected behaviour

`AGENTS.md` (**Dashboard**) states:

> `/` is a data-driven home with capability-gated tabs (admin / planner / team member), mirroring the planning workspace tab pattern.

## Affected docs

- `docs/user-guide/de/07-workbench-overview.md`
- `docs/user-guide/en/07-workbench-overview.md`
- `AGENTS.md` (**Dashboard**)

## Resolution

Update `AGENTS.md` (**Dashboard**) to document that `/` has `admin` and `planner` tabs while the team-member home is `/my`. `07-workbench-overview.md` already documents the current UI.
