---
title: "Member home (/my) screenshot is empty because seed_docs has no upcoming duties"
labels: decision, docs, seed
type: decision for Christian
---

## Type

Decision for Christian (seed future duties or pin Playwright clock vs. keep empty state).

## Current behaviour

`backend/app/scripts/seed_docs.py` seeds fixed calendar months from `seed_e2e.py` (assigned history up to `2026-09`, unassigned target `2026-10`). When `frontend/e2e/docs-screenshots.spec.ts` captures `docs/user-guide/assets/member-home.png` after `2026-10`, `GET /api/v1/me/home` returns no upcoming duties, so the screenshot shows the empty state ("No upcoming shifts in the next few weeks").

## Expected behaviour

`docs/user-guide/en/02-member-home.md` (lines 16–18) and `docs/user-guide/de/02-member-home.md` would ideally show a populated **Upcoming shifts** card on `/my` rather than an empty state.

## Affected docs

- `docs/user-guide/de/02-member-home.md`
- `docs/user-guide/en/02-member-home.md`
- `docs/user-guide/de/index.md`
- `docs/user-guide/en/index.md`
- `docs/user-guide/assets/member-home.png`

## Resolution

Decide whether to (a) seed an upcoming assigned period relative to the current date in `seed_docs.py`, (b) freeze the Playwright clock during `docs-screenshots.spec.ts` to a date inside `2026-09`, or (c) keep the current empty-state screenshot and explanatory caption.
