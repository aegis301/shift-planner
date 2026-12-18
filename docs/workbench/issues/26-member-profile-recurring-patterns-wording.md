---
title: "Recurring planning patterns help text on /profile contradicts AGENTS.md"
labels: decision, frontend, docs
type: decision for Christian
---

## Type

Decision for Christian (UI copy fix in `packages/i18n` vs. changing pattern behavior).

## Current behaviour

`packages/i18n/en.json` (line 383, key `memberPlanningPatternsHelp`) and its German counterpart display on `/profile`:

> "Apply during roster assignment and validation. They do not auto-fill the wishes matrix. Changes save automatically."

`docs/user-guide/en/06-member-profile.md` (line 31) and `docs/user-guide/de/06-member-profile.md` quote this current UI help text.

## Expected behaviour

`AGENTS.md` (**Shift Template Rule**) states that `iso_week_cycle` and legacy `allowed_calendar_week_parity` "write wishes cells on off weeks/days, merged with `recurring_weekday_status` by pattern order; `recurring_weekday_status` fills wishes cells on selected weekdays and is not a separate roster rule". Only `avoid_time_window` does not write wishes cells.

## Affected docs

- `docs/user-guide/de/06-member-profile.md`
- `docs/user-guide/en/06-member-profile.md`
- `packages/i18n/de.json` and `packages/i18n/en.json` (`memberPlanningPatternsHelp`)

## Resolution

Decide whether to update `memberPlanningPatternsHelp` in `packages/i18n/{de,en}.json` to match the actual materialization behavior in `AGENTS.md` (and update `06-member-profile.md` in the same PR), or change which patterns auto-fill wishes cells.
