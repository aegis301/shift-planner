---
title: "Date-range interval bar (PlanningDayIntervalBar) is not rendered on /planning"
labels: docs, frontend, ux
type: docs fix
---

## Type

Docs fix (if grid range fill is the intended desktop workflow) or UI fix (if `PlanningDayIntervalBar` should also be rendered on `/planning`).

## Current behaviour

`PlanningDayIntervalBar` is rendered only in `frontend/components/member/MemberPlanning.tsx` (line 246, `/my-planning`) and is not rendered in `frontend/components/planning/PlannerWorkspace.tsx` (`/planning`). On `/planning`, multi-day fills use Wishes grid range selection with `Ctrl/Cmd+D`, `Ctrl/Cmd+R`, or copy/paste.

## Expected behaviour

The bilingual user documentation plan (`08-planning-wishes-matrix.md` and screenshot #16 `planning-wishes-interval`) expected the date-range interval bar (`Tagesstatus für Zeitraum` / `Day status for date range`) to be available on `/planning`.

## Affected docs

- `docs/user-guide/de/08-planning-wishes-matrix.md`
- `docs/user-guide/en/08-planning-wishes-matrix.md`
- `docs/user-guide/assets/planning-wishes-roster-refresh.png` (captured in place of `planning-wishes-interval.png`)

## Resolution

Confirm whether grid range selection replaces `PlanningDayIntervalBar` on `/planning`. If yes, no UI change is needed (`08-planning-wishes-matrix.md` already documents the grid workflow). If no, wire `PlanningDayIntervalBar` into `PlannerWorkspace.tsx` and update the guide and screenshot.
