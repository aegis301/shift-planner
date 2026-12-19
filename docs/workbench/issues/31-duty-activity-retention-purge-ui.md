---
title: "Duty activity retention purge has no UI button; it runs only through the CLI or MCP"
labels: decision, frontend, admin, privacy
type: decision for Christian
---

## Type

Decision for Christian: add an admin purge button, or document the CLI and MCP path.

## Current behaviour

`/organization/team/duty-activity` (`frontend/app/(workbench)/organization/team/duty-activity/page.tsx`, rendering `frontend/components/DutyActivityPrivacyPanel.tsx`) sets the retention window (`retention_months`, default 24, line 31). It has no button to run the purge. The purge exists in three places, and none is reachable from the UI:

- service: `purge_expired_duty_activity_episodes` in `backend/app/services/duty_activity_privacy.py` (line 147), which writes an audit action `purge` (line 176);
- CLI: `python -m app.scripts.purge_duty_activity` (`backend/app/scripts/purge_duty_activity.py`);
- MCP: a token-gated purge tool in `mcp-server/mcp_app/server.py`.

No REST route calls the purge (`grep` of `backend/app/api` finds none).

## Expected behaviour

`AGENTS.md` (**Duty activity log**) says the retention purge lives in `duty_activity_privacy.py` and `python -m app.scripts.purge_duty_activity`, and that the MCP purge tool is token-gated (`purge_duty_activity_episodes_tool`). It does not require a UI. `AGENTS.md` (**AI-First / FastMCP Rule**) requires a web UI path for features, but its destructive-action rule for this codebase asks for explicit UI confirmation (**Shift Template Rule** for template deletion and roster regenerate). A purge is destructive and irreversible, so it would need the same confirmation step if exposed in the UI.

## Options

**Option A: add an admin purge button.** Add `POST /api/v1/duty-activity/purge` (admin only, returns the count removed), call the existing service function, and add a confirmation dialog to `DutyActivityPrivacyPanel.tsx` that shows the cut-off date (retention window applied) before running. Tradeoff: a new destructive endpoint and a new confirmation flow, plus an i18n key pair in `packages/i18n`.

**Option B: document the CLI and MCP path.** Keep the UI unchanged. Document in the admin guide that the retention window is set on this page, that purging runs through `python -m app.scripts.purge_duty_activity` or the MCP purge tool, and that the purge is run on a schedule. Tradeoff: no code change, but admins without shell or MCP access cannot run it.

## Recommendation

Option B for now. The purge is a retention job, not a planner action, and the CLI already runs the same audited service function. An admin button would add a destructive endpoint and confirmation flow to the UI for an operation that should run on a schedule. Revisit if an admin needs to purge on demand without shell access.

## Affected docs

- `docs/user-guide/en/11-admin-team-and-contracts.md` and `docs/user-guide/de/11-admin-team-and-contracts.md` (Duty activity and retention; merged in PR #171)
- No member guide page covers retention today (`docs/user-guide/en/05-member-duty-activity-and-hours.md` does not mention it), so the admin guide is the only affected page.
