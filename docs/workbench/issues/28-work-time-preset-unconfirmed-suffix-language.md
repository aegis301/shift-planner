---
title: "Work-time rule descriptions show German unconfirmed suffix in English UI"
labels: frontend, i18n, ux
type: UI fix
---

## Type

UI fix.

## Current behaviour

On `/organization/team/work-time-rules` (admin, `frontend/components/WorkTimeRuleSetsPanel.tsx`), the preset card titled **TV-Ärzte (VKA) · Values unconfirmed** (`packages/i18n/en.json`, `workTimePresetUnconfirmed`) shows German text in the rule bullet descriptions. The English UI displays:

> § 7 TV-Ärzte (VKA) — Werte vor Verwendung bestätigen

Cause: `backend/app/services/work_time_preset_catalog.py` (line 81) hardcodes the German suffix into each rule's `source_note` when `confirmed` is false:

```python
suffix = "" if confirmed else " — Werte vor Verwendung bestätigen"
```

`WorkTimeRuleSetsPanel.tsx` (line 260 and line 657) renders `rule.source_note` verbatim, so the German string reaches the English UI. Because the value is persisted in the rule row when a preset is adopted, the German text also stays in already-adopted rule sets.

## Expected behaviour

`AGENTS.md` (**Statutory rule sets and presets**) states that presets are seed data an organization adopts. The UI locale switch (DE/EN) applies to system strings in `packages/i18n` only, and org content is not translated (see **Org-defined display names** in `AGENTS.md`). An unconfirmed-values notice is a system string, so it must come from `packages/i18n`:

- `packages/i18n/en.json`: `"Confirm values before use"`
- `packages/i18n/de.json`: `"Werte vor Verwendung bestätigen"`

AGENTS.md also requires every user-visible frontend string to exist in both dictionaries (**Internationalization**).

## Affected docs

- `docs/user-guide/en/` admin guide for work-time rules (the admin guide worker is documenting this page)
- `docs/user-guide/de/` admin guide for work-time rules
- `docs/user-guide/assets/` any screenshot of the TV-Ärzte (VKA) preset card, if one is captured

## Resolution

Keep `source_note` as the statutory citation only (for example `§ 7 TV-Ärzte (VKA)`). Render the unconfirmed notice in `WorkTimeRuleSetsPanel.tsx` from a translated key such as `workTimePresetUnconfirmedRuleNote` added to both `packages/i18n/de.json` and `packages/i18n/en.json`, driven by the preset's `values_confirmed` flag. Remove the hardcoded suffix in `work_time_preset_catalog.py`. Because adopted rule sets already store the German suffix, decide whether to clean that stored text with a data migration or to strip the known suffix at render time. The fix is a UI and i18n change; it does not require a decision for Christian.
