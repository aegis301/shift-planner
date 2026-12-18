---
title: "Organization page has no UI for fairness policy or solver configuration"
labels: decision, frontend, admin
type: decision for Christian
---

## Type

Decision for Christian: add an admin UI, or document these settings as API and MCP only.

## Current behaviour

`/organization/team/organization` (`frontend/app/(workbench)/organization/team/organization/page.tsx`, rendering `frontend/components/OrganizationManagementPanel.tsx`) edits the organization name, timezone (`organizationTimezoneLabel`, line 355), member pattern policy (`memberPatternPolicyTitle`, line 377), membership invites (`orgManagementInvites`, line 422), and deletion. It has no control for:

- the fairness policy (dimensions and rolling window length). `frontend/components` has no reference to `/api/v1/organization/fairness-policy`. The backend exposes `GET` and `PATCH` (`backend/app/api/v1/organization_admin.py`, lines 215 and 237), and MCP has `update_fairness_policy_tool`;
- the solver configuration. The frontend reads `GET /api/v1/organization/solver-config` only, in `frontend/lib/solver.ts` and `frontend/lib/queries/planning.ts` (line 336), to seed the planning form. The default objective weights and the time-budget ceiling (`solver_time_budget_ceiling_seconds`) are not editable anywhere in the UI. The backend has only a `GET` route for this (`organization_admin.py`, line 226), so there is no PATCH route to call from the UI, the API, or MCP.

## Expected behaviour

`AGENTS.md` (**Fairness accounts**) says the dimensions and window length are organization JSON (`fairness_policy`; `GET|PATCH /api/v1/organization/fairness-policy`), and `AGENTS.md` (**Solver runs**) says objective weights live on `Organization.solver_objective_weights` and the time-budget ceiling is `Organization.solver_time_budget_ceiling_seconds` (default 120). Neither statement mentions a UI. `AGENTS.md` (**AI-First / FastMCP Rule**) requires a web UI, REST API, and MCP path for each feature. The solver configuration has REST read access and no write path, so it does not meet that rule today.

## Options

**Option A: add an admin UI.** Add a fairness-policy section and a solver-configuration section to `OrganizationManagementPanel.tsx`, backed by the existing fairness-policy `PATCH`. For solver config, first add a `PATCH` route and a service function in `backend/app/services/`, then the MCP tool for parity. Tradeoff: more surface and validation, and the solver weights need clear guardrails (unfilled weight must stay dominant).

**Option B: document as API and MCP only.** Keep the UI unchanged. Document in the admin guide that fairness policy is changed through `PATCH /api/v1/organization/fairness-policy` or `update_fairness_policy_tool`, and state that the solver configuration is read-only through the API and cannot be changed until a write route exists. Tradeoff: no code change, but the solver defaults stay unchangeable by any path.

## Recommendation

Option A for the fairness policy, because the write route and MCP tool already exist and only the UI is missing. For solver configuration, decide separately whether a write path is wanted at all, since it is a `GET`-only route today.

## Affected docs

- `docs/user-guide/en/11-admin-team-and-contracts.md` and `docs/user-guide/de/11-admin-team-and-contracts.md` (merged in PR #171)
- `docs/user-guide/en/09-planning-roster-and-solver.md` and `docs/user-guide/de/09-planning-roster-and-solver.md` (objective weights are described as "pre-filled from organization defaults")
- `docs/user-guide/en/10-planning-analysis-swaps-and-hours.md` and `docs/user-guide/de/10-planning-analysis-swaps-and-hours.md` (fairness accounts)
