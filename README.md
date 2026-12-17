# Shift Planner

AI-first shift planning for healthcare teams, built with FastAPI, Next.js, Postgres, Docker Compose, and FastMCP.

- **User Guide (DE / EN):** [docs/user-guide/README.md](docs/user-guide/README.md) ([Deutsch](docs/user-guide/de/index.md) · [English](docs/user-guide/en/index.md) · [Glossary](docs/user-guide/GLOSSARY.md))

## Current Scope

The MVP supports **organizations** as the tenancy boundary: users, **`TeamMember`** profiles, shift groups, shift templates, and planning periods belong to an `organization_id` (default org `1` via `DEFAULT_ORGANIZATION_ID` in settings). Each organization has a globally unique **`slug`** (public code, e.g. `default`) used for join-by-code flows, **`POST /api/v1/auth/me/active-organization`**, and similar—**not** on the public **`/login`** form. **Self-service registration** begins with an **`Account`** and **`/onboarding`** (or legacy one-shot register endpoints): create a new org (founding **admin**) or join an existing org as an **applicant** until an admin approves a **join request** by creating a new `TeamMember` row or linking an existing unlinked `TeamMember`. An **admin** (`User.role` `admin`) manages team members, shift groups, templates, creates and deletes planning months, publish workflow, validation, and exports. A **planner** (`User.role` `planner`) uses the same planning UI for months that already exist: matrix, roster, publish, unpublish, regenerate roster, validation, and exports, scoped to shift groups linked in `user_shift_groups`. Planners see a **read-only team member list** (served by `/api/v1/team-members`) filtered to people who share at least one of those shift groups. The same person can be admin, planner, and linked team member in one org (capabilities on `GET /api/v1/auth/me` drive the shell). **`team_member`**-role accounts (`User.role` `team_member`, or planner/admin with a linked `TeamMember`) use `/my-planning` for wishes and no-gos, `/profile` for self-service fields, and read-only published roster for their shift groups. Two matrix surfaces: wishes (days × team members) and final roster (days × generated slots). Shift template categories are `Bereitschaftsdienst`/on-call, `Rufdienst`/stand-by, `Spätdienst`/late, and `Andere`/other.

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

OR-Tools is a backend runtime dependency (same image as the solver-worker). Rebuild the backend and worker images after pulling this change so `ortools` is installed in the container; bind mounts do not install new Python packages.

Services (host ports default to uncommon values to reduce clashes with other local apps; override via `.env`):

- Frontend: <http://localhost:18130> (`FRONTEND_HOST_PORT`) — role-based **Dashboard** at `/` (admin / planner / team member tabs with charts)
- Backend: <http://localhost:18180> (`BACKEND_HOST_PORT`)
- Solver worker: polls `queued` `SolverRun` rows (no published port)
- Backend health: <http://localhost:18180/health>
- API docs: <http://localhost:18180/docs>
- MCP service: <http://localhost:18181/mcp> (`MCP_HOST_PORT`) when run through Docker Compose.
- Postgres: localhost:5433 on the host (`POSTGRES_HOST_PORT`), `postgres:5432` inside Docker Compose.

If you change `FRONTEND_HOST_PORT` or `BACKEND_HOST_PORT`, update `BACKEND_CORS_ORIGINS` and `NEXT_PUBLIC_API_BASE_URL` in `.env` to match.

Docker Compose development uses bind mounts for the backend, frontend, and MCP code. The frontend runs Next.js dev mode with hot reload, and the backend runs Uvicorn with reload. The MCP container may need a restart after MCP server code changes.

## Cloudflare Tunnel for local dev

To reach the dev stack from outside your machine (without publishing host ports on the LAN), run a named tunnel after `docker compose up`. Configure the `dev-tunnel` ingress in your Cloudflare / `cloudflared` config to forward to local services (typically the frontend at `http://localhost:18130`; add a second ingress for the backend at `http://localhost:18180` if the browser calls the API on a separate hostname).

```bash
cloudflared tunnel --protocol http2 run dev-tunnel
```

If the public hostname differs from `localhost`, set `BACKEND_CORS_ORIGINS` and `NEXT_PUBLIC_API_BASE_URL` in `.env` to your tunnel URL(s) so the browser can call the API and receive session cookies.

## Production deployment

Use `docker compose -f docker-compose.prod.yml --env-file .env up -d --build` with a production `.env` (see [.env.example](.env.example)). Details: Caddy routing, Cloudflare, GitHub Actions CI/CD, backups, and required secrets are documented in [deploy/README.md](deploy/README.md). Continuous integration runs in [.github/workflows/ci.yml](.github/workflows/ci.yml); optional server deploy runs from [.github/workflows/deploy.yml](.github/workflows/deploy.yml) on `workflow_dispatch` or `v*` tags.

Pull request CI checks out the PR and **merges the latest target branch** (`main`) before lint, typecheck, tests, and the container smoke job, so two independently green branches cannot hide a combined type error. After each push to `main`, [.github/workflows/refresh-pr-ci.yml](.github/workflows/refresh-pr-ci.yml) re-runs CI on open same-repo PRs so those merges happen again against the new `main`. That still races if someone merges a PR before the re-run finishes: in GitHub → Settings → Branches (or Rulesets) protect `main` with required checks (`backend`, `frontend`, `container-smoke`) and **Require branches to be up to date before merging**. A **merge queue** is even stronger; CI also listens for `merge_group` so queue entries are tested.

## Backend Development

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
python -m app.scripts.seed_admin
python -m app.scripts.seed_team_member_users
python -m app.scripts.seed_work_time_presets
python -m app.scripts.seed_planner_user
python -m app.scripts.seed_solver_fixture --profile comfortable
python -m app.scripts.seed_solver_fixture --profile tight
python -m app.scripts.seed_solver_fixture --profile infeasible
python -m app.scripts.seed_solver_fixture --profile arbzg
uvicorn app.main:app --reload --port 18180
python -m app.scripts.solver_worker
ruff check app
pytest
```

Backend lint rules live in [backend/pyproject.toml](backend/pyproject.toml) (`[tool.ruff.lint]`): pycodestyle errors, pyflakes, isort, pyupgrade, bugbear, flake8-simplify, perflint, and Ruff-specific checks. FastAPI dependency markers (`Depends`, `Query`, `Body`, …) are registered as immutable calls so `B008` does not fire on route signatures. Run `ruff check app --fix` before pushing; CI runs `ruff check app`.

If your machine already runs Postgres on port `5432`, keep `POSTGRES_HOST_PORT=5433` in `.env`. The backend and MCP containers still use `postgres:5432` internally. Containers still listen on `8000` / `3000` / `8001` internally; only the published host ports use `18180` / `18130` / `18181` by default.

## Frontend Development

The JavaScript app is an npm workspace. Install from the repository root. `frontend/` stays the Next.js app. Shared code lives in `packages/api-client`, `packages/i18n`, and `packages/domain`.

```bash
npm ci
npm run dev --workspace frontend
npm run lint
npm run typecheck
npm run test
npm run build
npm run api:generate
npm run api:check
npm run docs:check
```

`npm ci` uses the root `package-lock.json`. `npm run test` runs Vitest in the frontend and in each package. `npm run test:watch` in `frontend/` keeps the web tests running. Regenerating the lockfile needs npm 11; npm 10 can `npm ci` that lockfile but its installer crashes while resolving Vitest peers.

Shared controls live in `frontend/components/ui/` (Radix dialogs, menus, popovers, a `cmdk` combobox, and form controls). Tokens are CSS variables in `frontend/app/globals.css`, mapped in `tailwind.config.ts` (`bg-surface`, `text-muted`, `border-default`, `rounded-token-md`). `<html data-density="comfortable">` is the default; `compact` changes the cell spacing tokens. The inventory is `frontend/components/ui/README.md`.

Planning screens read server state through TanStack Query (`frontend/lib/queryKeys.ts`, `frontend/lib/queries/`). The client is created in `frontend/app/ClientRoot.tsx` (30 second stale time, one retry, no retry on 401 or 403). React Query Devtools render in development, except under Playwright. Switching the active organization clears the cache.

`/planning` is the desktop workbench: a context bar, the wishes/roster/analysis view, and an inspector for the selected duty, member, day, or finding. `Ctrl/Cmd+K` opens the command palette. `/hours` uses the same bar and shows the selected member's ledger in the inspector. `/my` is the member home and `/my-planning` is the member companion. Route groups live under `frontend/app/(workbench)`, `frontend/app/(member)`, and `frontend/app/(shared)`; the URLs are unchanged.

`GET /api/v1/roster-matrix/{planning_period_id}/slots/{roster_slot_id}/candidates?shift_group_id=` lists every period-roster member for that slot with status `ok`, `warning`, `blocked`, or `ineligible`. `blocked` is the same refusal as assigning that member. Every `blocked` and `ineligible` candidate carries `refusal` with `code` (`not_on_period_roster`, `not_in_covering_group`, `no_go`, `unavailable_day_status`, `blocking_rule`) and, for rule refusals, `rule_code`; the planning inspector shows that reason next to the name. Group coverage is checked on the slot date, not on today. The service builds `PlanState` once per request. MCP `get_slot_candidates_tool` returns the same payload.

`npm run api:generate` writes `packages/api-client/openapi.json` and `packages/api-client/schema.d.ts` from the FastAPI app (`python -m app.scripts.export_openapi` in `backend/`, or `docker compose exec` when that interpreter cannot import the app). Run it after a backend schema change and commit both files. `npm run api:check` regenerates them in a temp directory and diffs. CI uploads the backend export and fails if `packages/api-client/` drifts. Friendly names are in `packages/api-client/src/types.ts`, re-exported from `frontend/lib/api/types.ts`. The web `apiClient` uses cookie auth. `createApiClient` in `@shift-planner/api-client` also accepts a bearer auth strategy. `ApiError` is shared.

### End-to-end tests

Playwright end-to-end tests live in `frontend/e2e`. They sign in as three users in the comfortable solver fixture for October 2026 and check that the main flows render and respond — including the `/planning` planner workflow (`planning-workflow.spec.ts`: period switching, `?shiftGroup=` selection, Wishes, Roster assignment and inspector, inline validation output, and the Analysis tab), grid interactions (`roster-grid.spec.ts`, `wishes-grid.spec.ts`), resizable panes (`split-panes.spec.ts`), and role smoke checks (`smoke.spec.ts`). They do not compare full-page screenshots. Start Compose, seed those users, install Chromium once on this machine, then run the suite:

```bash
docker compose up -d postgres backend frontend
docker compose exec -e E2E_SEED_PASSWORD=local-e2e-password backend python -m app.scripts.seed_e2e
npx playwright install chromium --prefix frontend
cd frontend
E2E_SEED_PASSWORD=local-e2e-password npm run test:e2e
```

`npm run test:e2e` does not download browsers. In the cloud dev container Chromium is already at `/opt/pw-browsers`; set `PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers` there instead of running `playwright install`.

To validate the bilingual user guide (`docs/user-guide/{de,en}/`) and regenerate its shared English screenshots (`docs/user-guide/assets/`):

```bash
npm run docs:check
docker compose exec -e E2E_SEED_PASSWORD=local-e2e-password backend python -m app.scripts.seed_docs
E2E_SEED_PASSWORD=local-e2e-password npm run docs:screenshots
```

CI runs the same browser inside `mcr.microsoft.com/playwright:v1.63.0-noble` (host network, so it reaches Compose on `localhost`). On a Mac the container reaches the published ports through `host.docker.internal`. The Next dev server only serves page scripts for hosts listed in `ALLOWED_DEV_ORIGINS`. The Compose default and `.env.example` include `localhost` and `host.docker.internal`; a local `.env` that sets `ALLOWED_DEV_ORIGINS` has to list `host.docker.internal` as well. A failed run still uploads the page screenshot and the Playwright trace.

The App Router root layout wraps the app in one **`LocaleShell`** (see `app/ClientRoot.tsx`) so locale and `/api/v1/auth/me` session state are not reset on every navigation. Individual pages do not nest another `LocaleShell`.

## MCP Development

```bash
cd mcp-server
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
PYTHONPATH=../backend python -m mcp_app.server
pytest
```

Mutating MCP tools require `MCP_ADMIN_TOKEN`. Read resources are local-first and share backend service behavior. Local CLI runs use FastMCP stdio by default; Docker Compose sets `MCP_TRANSPORT=http`. MCP reads and mutations use **`MCP_ORGANIZATION_ID`** when set, otherwise **`DEFAULT_ORGANIZATION_ID`** (default `1`), so tools target a single configured org (not the signed-in web user’s org). MCP has no signed-in user, so `shift-planner://time-entries/{team_member_id}` and `get_hours_ledger_tool` omit individual `call_out` / `in_duty_activity` episodes (totals still count them) unless **`MCP_DUTY_ACTIVITY_INDIVIDUAL_READ=true`**.

## Planning Workflow

Use `/planning` for the planner workflow and `/my-planning` for linked team members. One selected planning month controls wishes, final roster assignment (with the month's workload table beside the roster grid), inline validation, CSV exports, the **compliance report**, **fairness accounts**, and **solver generate / apply** on the Analysis tab. The planner page supports both a full stacked view and a tabbed view for Wishes, Roster, and Analysis.

Wishes matrix **day statuses** are configured per organization (`GET|POST|PATCH|DELETE /api/v1/planning-day-status-definitions`; admin UI **Team** → **Tagesstatus**). Each status has a stable `code`, DE/EN labels, a color preset, and `blocks_roster_assignment` (when true, roster assignment on that day is blocked). New orgs start with `urlaub`, `forschung`, `lehre`, and `frei`.

**Contract groups** (`GET|POST|PATCH|DELETE /api/v1/contract-groups`) store weekly hours, vacation days, category credit rules (including `statutory_factor`), and day-status mappings. Dated **employment periods** and a per-member **time-account opening** replace `team_members.employment_percentage`. Admin UI: **Team** → **Verträge** and the staff-directory row detail. MCP: `shift-planner://contract-groups` and token-gated mutating tools.

**Time entries** (`GET|POST /api/v1/time-entries`, `PATCH|DELETE /api/v1/time-entries/{id}`, reconciliation, `POST .../derive`, `GET .../ledger`) store the dated work/absence ledger, including **`statutory_minutes`** and **`credited_minutes`**. Roster and day-status rows are derived; members manage their own entries (`team_member_portal=true`). The ledger read returns opening balance, contract-target minutes, separate statutory/credited totals, a running overtime account, and entries (`derived_snapshot` stays visible after corrections). UI: **`/my-hours`** (linked team members) and **`/hours`** (planners/admins, `shift_group_id` required for planners). MCP: `shift-planner://time-entries/{team_member_id}`, `get_hours_ledger_tool`, and token-gated upsert/derive. Dual valuation (`work_time_valuation.py`) computes both minute figures from contract-group category rules, with an optional per-template `valuation_override`.

**Duty activity** (`GET|POST /api/v1/duty-activity`, `DELETE /api/v1/duty-activity/{id}`, `GET /api/v1/duty-activity/utilization/{planning_period_id}`) records Rufbereitschaft **`call_out`** and Bereitschaftsdienst **`in_duty_activity`** episodes on the same ledger (`source` `duty_activity`). Both require `roster_slot_id`, `started_at`, and `ended_at` inside the assigned slot; overlapping episodes on one slot are rejected. A call-out stores statutory minutes and `counts_toward_contract` from the contract-group `call_outs_count_as_work` flag; in-duty activity adds no statutory time and feeds utilization. Per-slot and per-template aggregates return `worked_minutes / duty_minutes`, the tariff band from the active rule set’s `duty_utilization_bands`, an explicit `exceeds_on_call_threshold` flag, and **coverage** (recorded duties / all assigned duties). Linked members manage their own episodes after acknowledging the org purpose statement (`GET|POST /api/v1/duty-activity/purpose`). Start may omit `ended_at` (running episode); `PATCH /api/v1/duty-activity/{id}` sets `ended_at` and optional reason. One-tap capture lives on `/my-planning` and the team-member dashboard; retrospective entry is on the My shifts tab. `GET /api/v1/duty-activity/slots/{id}/utilization` returns the rule-set band for the assigned member. Individual episode reads for any other member default to **403** unless `DutyActivityAccessPolicy.individual_read_roles` grants `admin` and/or `planner`; every successful individual read and every policy change is audited. Retention purge: `python -m app.scripts.purge_duty_activity` (or MCP `purge_duty_activity_episodes_tool`). Works-council export (`GET /api/v1/exports/duty-activity/works-council/{planning_period_id}.xlsx|.pdf`) is aggregate-only with small-group suppression. Admin UI: **Team** → **Diensttätigkeit**. Linked members see the purpose card on `/profile`. MCP: `shift-planner://duty-utilization/{planning_period_id}`, `shift-planner://duty-activity-access-policy`, `shift-planner://duty-activity/works-council/{planning_period_id}`, token-gated `record_duty_activity_tool`, `update_duty_activity_tool`, `update_duty_activity_access_policy_tool`, `purge_duty_activity_episodes_tool`. Alembic `202609110003`.

**Work-time rule sets** (`GET|POST|PATCH|DELETE /api/v1/work-time-rule-sets`) store versioned statutory configuration (`WorkTimeRuleSet`). Only one set is active per organization; editing a set referenced by a plan snapshot creates a new version. Plan versions store `work_time_rule_set_version_id`. Seed presets (`ArbZG-Grundmodell`, `TV-Ärzte (TdL)`, `TV-Ärzte (VKA)`) live in `work_time_rule_set_presets`; `POST /api/v1/work-time-rule-sets/presets/{code}/adopt` copies one into the org (and TdL/VKA also seed Stufe contract groups). Admin UI: **Team** → **Arbeitszeitregeln**. MCP: `shift-planner://work-time-rule-sets`, `shift-planner://work-time-rule-set-presets`, and token-gated create/update/delete/adopt. Rule evaluation is not in this layer.

`GET /api/v1/matrix/{id}` always returns `shift_templates`, `template_slot_days`, and `shift_intents` for wish/no-go editing: **with** `shift_group_id`, they are limited to that group; **without** it (admin full-org view), templates are every template linked to any shift group, each `template_slot_days` row includes `shift_group_id`, and intents list all rows for team members in the matrix. Use `PUT /api/v1/matrix/{id}/shift-intents/bulk` with `{ "intents": [ { "team_member_id", "cell_date", "shift_group_id", "shift_template_id", "band": "all" | "day" | "night", "kind": "wish" | "no_go" | null } ] }` — `kind` null removes that intent row. A wish or no-go is rejected (400) when the template has no slot on that date; `day` / `night` (default `all`) is only accepted when the template runs both a day and a night shift that date, which `template_slot_days[].has_day` / `has_night` report. Writing `all` replaces the band rows, and writing one band over an `all` row keeps the other band at the old kind.

Team member month notes now store only month-specific summaries. Permanent preference text is stored on `team_members.planning_preferences` and reused in `/profile` and the matrix note modal.

Shift templates are configured under Shift Types. A template has one or more variants that define applicability (`weekday`, `weekend`, `holiday`, or `any`), start/end times, overnight offsets, and required count. Holidays use the North Rhine-Westphalia German holiday calendar and behave like weekend rules unless explicit holiday variants exist. Admins add organization holidays (conferences, clinic-wide training days) under **Shifts** → **Holidays** (`GET|POST|PATCH|DELETE /api/v1/organization-holidays`; MCP `shift-planner://organization-holidays` plus token-gated `create_organization_holiday_tool`, `update_organization_holiday_tool`, `delete_organization_holiday_tool`). Those dates count as holidays everywhere the NRW calendar does. Creating, moving or deleting a holiday re-plans that day in existing unpublished months right away and keeps assignees on shifts that still exist; published shift groups are left unchanged and reported in the `roster_sync` part of the response.

Templates and variants can each define constraints with per-rule **`severity`**: `info`, `warning`, or `error` (`error` blocks roster assignment; the others do not). Requests may still send legacy **`enforcement`** (`warning` / `block`); it is normalized to severity. Current rule types:

- `no_additional_same_day`
- `min_rest_hours` (requires `min_rest_hours`)
- `unavailable_overlap_policy` (`unavailable_overlap_mode`: `allow`, `warn`, `block`; overrides global wishes-matrix overlap blocking for this template/variant; legacy `no_cross_day_into_unavailable_day` maps to the same policy)
- `max_assignments_per_month` (requires `max_assignments_per_month`, counts same-template assignments in the selected month)
- `requires_coupled_shift` (requires `paired_shift_variant_id`, optional `partner_day_offset` default `1`, range `-7`..`7`; same person must also be assigned to the partner variant on the offset calendar day, including when that day is in the next planning month)
- `team_member_property_requirement` (requires JSON **`property_requirement`**: nested **`all`** / **`any`** / **`atom`** nodes; atoms reference **`team_member_property_definitions`** with typed operators such as `gte` on numbers or `one_of` on select; missing values fail the expression; validation code **`ROSTER_CONSTRAINT_TEAM_MEMBER_PROPERTIES`**; you may add **multiple** such rules per template or variant)

These constraints are evaluated for assignment preflight and validation warnings through a shared backend rule engine over a date window (`PlanState`), so rest and coupling also see assignments in the adjacent month. **`error`** severity blocks roster assignment at preflight. **Global rule:** roster assignments are blocked when the shift overlaps any wishes-matrix day whose status has `blocks_roster_assignment` (`ROSTER_MATRIX_UNAVAILABLE_OVERLAP`), unless a template/variant sets `unavailable_overlap_policy` to `allow` or `warn`.

Team members may also define recurring **planning patterns** on their profile or via `GET/PUT /api/v1/team-members/{id}/planning-patterns`: `avoid_time_window` (always non-blocking info hints on roster; **stack several weekday+time bands** in `windows[]`), **`iso_week_cycle`** (anchored multi-week on/off cycle with `cycle_weeks`, `on_weeks`, `anchor_iso_year`, `anchor_iso_week`, optional `wishes_weekdays`, `allow_weekend_roster`, and `off_status` for wishes on off weeks/days), legacy `allowed_calendar_week_parity` (even/odd ISO weeks), and `recurring_weekday_status` (weekdays plus a wishes day status). Recurring weekday and cycle wishes materialization is merged by pattern **`display_order`** (later patterns override earlier ones on the same day). New planning months pick up these rules when the month is created. Organization admins choose whether `iso_week_cycle` and calendar-week parity may use blocking `error` via `GET/PATCH /api/v1/organization/member-pattern-policy` (time windows cannot be hard errors).

**Team member properties (competencies):** Admins define custom fields per organization at `GET|POST|PATCH|DELETE /api/v1/team-member-property-definitions` (types: `number`, `date`, `select`, `multi_select`, `text`; options required for select types). Values are stored per team member at `GET|PUT /api/v1/team-members/{id}/property-values`; the admin-only `GET /api/v1/team-member-property-matrix` and MCP resource `shift-planner://team-member-property-matrix` return the org-wide sparse matrix. Type-aware, AND-combined server-side filtering uses `POST /api/v1/team-member-property-matrix/search` or the read-only MCP `filter_team_member_property_matrix_tool`. Each definition may set `editable_by_team_member` so linked members can maintain their own values on `/profile` while admins edit all fields in the staff directory. UI: Organization → Team → Properties opens an inline-editable, filterable values table with a separate field-definitions tab; values also appear in the team member editor and profile.

**Team member nickname:** Optional `team_members.nickname` is editable on `/profile` (`PATCH /api/v1/auth/me/team-member`) and by admins on `TeamMember` CRUD. Wishes matrix, final roster, planning validation/workload, and roster exports show **nickname** when set, otherwise **last name** (compact column headers). Staff directory and admin lists still use full first + last name.

Validation also emits **`ROSTER_CONSECUTIVE_WEEKENDS`** (warning) when a team member is assigned on two consecutive calendar weekends (Saturday–Sunday pairs anchored by each weekend’s Saturday).

When an organization has an active **work-time rule set**, month validation and assignment preflight also evaluate statutory rules over `PlanState` using **statutory** minutes (`TimeEntry.statutory_minutes` or `statutory_work_minutes`), never tariff credit. Codes: **`WORKTIME_MAX_DAILY`**, **`WORKTIME_MIN_REST`**, **`WORKTIME_REST_COMPENSATION_PENDING`**, **`WORKTIME_REST_AFTER_LONG_DUTY`**, **`WORKTIME_WEEKLY_AVERAGE`**, **`WORKTIME_WEEKLY_AVERAGE_OPT_OUT`**, **`WORKTIME_CONSECUTIVE_DAYS`**, **`WORKTIME_MAX_DUTIES`**, **`WORKTIME_DOCUMENTATION_GAP`**. **`WORKTIME_MAX_DUTIES`** counts only the configured template **`categories`** (default **`bereitschaftsdienst`**). Weekly-average lookback uses pre-aggregated per-day statutory totals rather than a year of roster slots. **`opt_out_weekly_cap`** resolves **`applicable_weekly_cap`** per date from the **`WorkTimeConsent`** register (base tier without effective consent; signed opt-out tier until `effective_until` after revocation). **`error`** severity blocks roster assignment at preflight.

**Compliance report** (`GET /api/v1/compliance-report/{planning_period_id}`, XLSX/PDF under `/api/v1/exports/compliance-report/{id}.xlsx|.pdf`) is built from the same `evaluate_plan_state` findings and rule-layer metrics (statutory vs tariff credit, rolling weekly average and cap source, rest/compensation, consecutive days, duty counts, documentation coverage). The active rule-set **name and version** and a generation timestamp are printed on every export. Admins may omit `shift_group_id`; planners must pass one of their groups. Planning workspace Analysis tab. MCP: `shift-planner://compliance-report/{planning_period_id}`.

**Fairness accounts** (`GET /api/v1/fairness/{planning_period_id}`) return rolling actual / expected / deviation per member and dimension (total duties, weekend/holiday, night, statutory minutes). Expectation is summed **per month** from employment percentage, `weekly_hours_at_100`, and that month’s period roster — never a window-level average. History uses pre-aggregated `TimeEntry` rows (`source=roster`) plus statutory minute totals; it does not load twelve months of roster slots. Org JSON `fairness_policy` (`GET|PATCH /api/v1/organization/fairness-policy`) holds the window (default 12 months) and dimension list, so adding a dimension needs no migration. Openings: `TimeAccountOpening.fairness_balances` and `overtime_minutes` for statutory hours. Budget: 30 members over 12 months in under 2s with a member-count-independent query set. MCP: `shift-planner://fairness/{planning_period_id}`, `shift-planner://fairness-policy`, token-gated `update_fairness_policy_tool`. Planners must pass `shift_group_id`. The planning Analysis tab shows the rolling table (sortable by deviation) beside month-only shift counts; the roster picker shows the slot-relevant deviation from the same period fetch.

**Solver runs** (`POST /api/v1/planning-periods/{id}/solver-runs`, `GET .../solver-runs`, `GET .../solver-runs/{run_id}`, `POST .../solver-runs/{run_id}/apply`, `POST .../solver-runs/{run_id}/cancel`) queue asynchronous roster generation. The request returns immediately with a run id. A Compose **solver-worker** (`python -m app.scripts.solver_worker`) claims `queued` rows. Parameters always include `num_search_workers` (default `1`) and `random_seed`. Optional `objective_weights` on create override org defaults for that run only (`GET /api/v1/organization/solver-config` returns ceiling, default budget, and weights). The worker builds an OR-Tools CP-SAT model from rule `to_cpsat` and service eligibility masks (period roster, cover-template); `evaluate()` is not used to construct variables. No-gos are hard and are not an objective term. Unfilled slots use slack. Apply writes one roster change set (`source` `solver`, optional `mode`, default `best_effort`) and is never automatic. `POST /api/v1/roster-matrix/{period}/change-sets` is the bulk write; `POST /api/v1/roster-matrix/change-sets/{id}/revert` undoes it. Single-cell assignment and clear are one-item change sets. Published shift groups return **409**. Planning workspace: generate from the toolbar, poll, inspect breakdown / unfilled slots / post-check findings, apply behind confirmation. MCP: `shift-planner://solver-runs/{planning_period_id}/shift-group/{shift_group_id}`, `shift-planner://solver-runs/{planning_period_id}/run/{run_id}`, `run_roster_solver_tool`, `apply_solver_run_tool`, `cancel_solver_run_tool`. Alembic `202609210002`, `202609210003`.

**Shift swaps** (`POST /api/v1/shift-swaps`, `GET .../shift-swaps`, `GET .../shift-swaps/unresolved`, `GET .../shift-swaps/{id}`, `POST .../{id}/open|claim|accept|decline|withdraw|approve|reject|apply`, `GET .../shift-swaps/eligible-members`) persist giveaway and direct 1:1 exchange requests. Members offer a duty they currently hold; opening a giveaway publishes it to the group, opening a direct request targets a named member. Claiming a giveaway is atomic so exactly one concurrent claim wins. Eligibility is the same mask the solver uses; legality overlays the hypothetical post-swap `PlanState` and runs the rule registry (`error` refuses and names the violation, `warning` is stored for the approver). Apply writes ordinary roster assignments (source `shift_swap`) and snapshots a new plan version (`trigger` `swap_apply`) even when the group is published. Linked members offer from **My shifts** or an own roster cell, claim open giveaways, and track request status on `/my-planning`. A missing shift group, an unlinked account, and a draft plan each name the fix; draft offer buttons stay disabled and past slots stay hidden. Planners see unresolved `open`/`targeted` requests (duty date, days until duty, request age) and the approval queue on the Analysis tab of `/planning`. An empty queue is distinct from a missing shift group, and planners who are also team members get a link to `/my-planning`. Eligible partners are ranked by fairness deviation when accounts can be built. MCP: `shift-planner://shift-swaps/{planning_period_id}/shift-group/{shift_group_id}`, `.../unresolved`, `shift-planner://shift-swaps/request/{request_id}`, plus token-gated transition tools. Alembic `202609220001`.

**Working-time consents** (`GET|POST /api/v1/team-members/{id}/work-time-consents`, `POST .../{consent_id}/revoke`) store immutable opt-out records (`tier`, `valid_from`, document reference, recording admin, `revoked_at`, `notice_period_months`, derived `effective_until`). Admin writes; the linked team member may read. Revocation scans future published plan versions and returns findings without changing those plans. Admin UI: staff-directory row detail. Read-only card on `/profile`. MCP: `shift-planner://team-members/{id}/work-time-consents`, `record_work_time_consent_tool`, `revoke_work_time_consent_tool`.

Roster slot `starts_at` / `ends_at` are UTC instants of the variant's wall-clock times on `slot_date` in `organizations.timezone` (IANA, default `Europe/Berlin`). Admins set the zone on **Team** → organization settings (`GET|PATCH /api/v1/organization`); `GET /api/v1/auth/me` returns `organization_timezone` for user sessions; MCP reads `shift-planner://organization` and updates it with `update_organization_settings_tool`. The UI formats those instants in the organization zone, so a Berlin shift reads the same in a Berlin browser and a New York browser. A 24 h wall-clock duty that contains the autumn clock change counts as 25 statutory hours, and one that contains the spring change counts as 23. Alembic `202609260001` adds the column and reinterprets existing roster, plan-version, and `source=roster` time-entry bounds; duty-activity and manual rows stay as stored.

The planner roster is a grid: one row per day. The context bar and `?rosterView=` choose the columns. Template (the default) is one column per template and position, and a cell stacks every slot that day. Day/night adds a day column and a night column when that template has both somewhere in the month. Variant keeps one column per variant and position. Arrow keys move the selection. Up and Down move through a stack before the next day. Enter edits the active slot, and paste, clear, and fill send one change set for that slot. Undo and redo use that change set. The planner wishes matrix is the same kind of grid, with one column per team member. A cell is filled with its day-status color, and a blocking status adds a block mark. Wish and no-go are filled chips there and on the roster cell. Typing filters day statuses, and a range or a paste is one bulk cell write. Undo and redo send the `updated_at` the planner last saw; a cell someone else changed is skipped and named on screen. The inspector edits the selected day's comment and wishes, lists that person's comments and wishes for the month, and a row there selects that day. The roster slot panel shows the assignee's status, wish or no-go, and comment. Month notes stay in the inspector. A published shift group is read-only, and the context bar says why. The team member picker shows a color dot for that person’s day-level wishes status and labels for wish/no-go on the slot’s template. Day-level unavailable statuses, template no-gos (unless Manual override is checked on the cell), and template/variant constraints are highlighted as conflicts. The team member picker shows a color dot for that person’s day-level wishes status and labels for wish/no-go on the slot’s template. Day-level unavailable statuses, template no-gos (unless Manual override is checked on the cell), and template/variant constraints are highlighted as conflicts.

The frontend no longer has standalone `/requests`, `/roster`, `/validation`, or `/exports/print` pages. Validation remains available through `GET /api/v1/validation/{planning_period_id}` and the MCP tool `get_validation_warnings` (both call `validate_roster`), and `/planning` uses it for inline conflict summaries.

The `/planning` toolbar includes destructive month actions behind confirmation dialogs: deleting a planning month removes its wishes, notes, generated roster slots, and assignments; regenerating a month clears roster assignments and rebuilds roster slots from the current shift templates. **Generate roster** queues a CP-SAT run (hidden for **published** shift groups); applying the proposal is a second confirmation and a normal roster write. Planning months use a **per-shift-group** 3-state lifecycle: `draft`, `preliminary`, `published` (stored in `planning_period_shift_group_statuses`). Publishing one Dienstgruppe does not change another group's status. Wishes day cells and month notes are also scoped by `shift_group_id`. Team members can read roster data for a group in `preliminary` and `published`; wishes and feedback are writable for that group while it is `draft` or `preliminary`. **Published** plans are read-only for planners and admins on the usual roster/wishes write paths; reopen to `preliminary` to edit (working version bumps, e.g. `1.0` → `1.1`). Applying an approved shift swap is the exception: it writes assignments and snapshots a new version without reopening. **Plan versions** snapshot roster + wishes per shift group (`0.1` on first preliminary share, `1.0` on first publish); use **Save version** while preliminary or browse **Versions** history.

Relevant CSV exports (planning users):

- Wishes matrix: `/api/v1/exports/matrix/{planning_period_id}.csv`
- Final roster matrix: `/api/v1/exports/roster-matrix/{planning_period_id}.csv`

Published roster file exports (planning users and linked team-member portal users):

- Final roster Excel: `/api/v1/exports/roster-matrix/{planning_period_id}.xlsx`
- Final roster PDF: `/api/v1/exports/roster-matrix/{planning_period_id}.pdf`

Personal iCalendar exports (linked team-member portal users only; same preliminary/published visibility as roster reads):

- Calendar subscription for the signed-in member: `POST /api/v1/me/calendar-token` (creates or rotates `team_members.calendar_token`), then `GET /api/v1/me/calendar.ics?token=…`. The ICS route accepts only that token. It lists the caller's duty times and template names for the past month and the coming year, with no colleagues and no duty activity. `DELETE /api/v1/me/calendar-token` invalidates the link. The member export dialog uses this pair.
- Single assigned shift (cookie session): `/api/v1/exports/roster-slots/{roster_slot_id}.ics`
- All visible assigned shifts (shift group scope): `/api/v1/exports/my-shifts.ics?shift_group_id=…`
- Visible assigned shifts in a date range: same endpoint with optional `start_date` and `end_date` query params (ISO dates, both required together)
- Assigned shifts in one planning month: `/api/v1/exports/my-shifts/{planning_period_id}.ics?shift_group_id=…`

Query parameter `shift_group_id`: **admins** may omit it for a full-org matrix, matrix notes, roster, validation, fairness accounts, and CSV exports. **Planners** (non-admin) must pass `shift_group_id` on `GET /api/v1/matrix/{id}`, matrix note routes under `/api/v1/matrix/{id}/notes`, `GET /api/v1/roster-matrix/{id}`, `GET /api/v1/validation/{id}`, `GET /api/v1/fairness/{id}`, and on both CSV export routes; the value must be one of their `user_shift_groups`. For roster XLSX/PDF exports, planners follow the same shift-group scope rules, while team-member portal users must pass `shift_group_id` and are checked against team-member shift-group membership. Creating or deleting a planning month (`POST` / `DELETE /api/v1/planning-periods`) is **admin-only**; status transitions, `POST /api/v1/planning-periods/{id}/sync-roster` (add/remove/update template slots while preserving assignments on unchanged slots), and destructive `POST /api/v1/planning-periods/{id}/regenerate-roster` remain available to any user with planning access (admin or planner).

Shift groups are managed at `GET|POST|PATCH|DELETE /api/v1/shift-groups` (`GET` for any planning user, scoped for planners; create/update/delete and membership `PUT`s are admin-only). Membership is **dated**: `PUT /api/v1/shift-groups/{id}/memberships` takes `{ "memberships": [ { "team_member_id", "start_date", "end_date" | null } ] }` (`null` end date = open-ended, several non-overlapping periods per person for rotations, `400` on overlap). That route is the only membership writer, and the shift-group page is the only UI that edits membership; the team-member editor shows the periods read-only. The simpler `PUT /api/v1/shift-groups/{id}/team-members` with `team_member_ids` is a thin wrapper over it, interpreted as "active today" (adds start today, removes end today, keeps older periods). `PATCH /api/v1/team-members/{id}` rejects `shift_group_ids` with `422`; `POST /api/v1/team-members`, invites, and join-request approval may still pass `shift_group_ids` to seed the first stint from today. Reads return `team_member_ids` (active today) plus `team_member_memberships` with the dates; `TeamMember` rows carry `shift_group_ids` and `shift_group_memberships`. Roster assignments require the assignee to be on that month's period roster for a group covering the slot’s template. The period roster is a snapshot from when the month was created. `GET /api/v1/planning-periods/{id}/period-roster/preview?shift_group_id=` and `POST .../period-roster/refresh` (body `{ "confirm_removals": true }`) add people who joined the shift group and remove people who left. A removal that would delete wishes, intents, notes, or assignments is refused until `confirm_removals` is true. Cells, intents, and notes for that shift group are then deleted. An assignment stays when the person is still on the period roster of another group that covers the template, and it also stays when deleting it would change a published covering group. Derived roster and day-status time entries for the removed people are reconciled for that month in the same transaction. Published shift groups return 409. MCP reads the same preview at `shift-planner://period-roster/{planning_period_id}/shift-group/{shift_group_id}`; `refresh_period_roster_tool` applies it and requires `MCP_ADMIN_TOKEN`.

The old request/roster form APIs and simple shift-type API have been removed. Current workflow code should target `/api/v1/matrix`, `/api/v1/roster-matrix`, `/api/v1/shift-templates`, and `/api/v1/shift-groups`.

## Migrations

Create a migration after changing backend models:

```bash
cd backend
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

Current cleanup note: migration `202604290001` removes the old simple shift type, availability request, direct roster assignment tables, and incompatible roster slots from existing databases. If you still need data from those tables in a local database, manually recreate it as shift templates, matrix cells, or generated roster assignments before running `alembic upgrade head`.

Migration `202604300001` adds `shift_groups`, `doctor_shift_groups`, and `shift_group_shift_templates`.

Migration `202604300002` adds `planning_shift_intents` and maps legacy `planning_cells.status` values outside Urlaub/Forschung/Lehre/Frei to `frei`.

Migration `202604300003` adds optional `doctors.user_id` (unique, links a doctor login) and `planning_periods.published_at`.

Migration `202604300004` splits doctor display names into `first_name` and `last_name`.

Migration `202605010001` adds `organizations` (with `plan_tier`, optional `seat_limit`, and subscription-related columns for future billing), `user_shift_groups`, `organization_id` on core tenant tables, composite uniqueness per org (for example shift group code, template code, doctor email, planning year/month), and `User.role` value `planner`.

Migration `202605020001` adds **`organizations.slug`**, **`organization_join_requests`**, switches `users.email` uniqueness to **per organization** (`organization_id`, `email`), and backfills `slug` for existing organizations.

Migration `202605050001` renames **`doctors`** → **`team_members`**, related join tables and FK columns (**`team_member_id`**), period notes, join-request resolution column, and sets `users.role` from **`doctor`** to **`team_member`** where applicable.

Migration `202609210001` drops leftover doctors-era unique index **`ix_doctors_email`** (global unique team-member email) that the rename left in place. Run `alembic upgrade head` on any database that existed before the rename; databases created fresh from Alembic never had this index.

Migration `202609210002` adds **`solver_runs`** and **`organizations.solver_time_budget_ceiling_seconds`** (default 120).

Migration `202609210003` adds **`organizations.solver_objective_weights`**.

Migration `202609260001` adds **`organizations.timezone`** (default `Europe/Berlin`) and, on Postgres, reinterprets `roster_slots`, `plan_version_roster_slots`, and `time_entries` with `source=roster` from wall-clock-labelled-UTC into real instants in that zone. `duty_activity` and `manual` entries are left unchanged.

Migration `202606080002` adds JSON `constraints` columns on `shift_templates` and `shift_variants`.

## Users and roles

- `User.role` is `admin` (full admin API and UI), `planner` (planning UI and scoped reads; no team-member/template/shift-group mutations), `team_member` (wishes and self-profile; roster reads in `preliminary` and `published` for their shift groups, feedback comments writable only in `preliminary`), or **`applicant`** (signed up to join an org; no planning or team portal until an admin approves the join request). `TeamMember.user_id` links a team member profile to a user; only admins assign or clear that link when creating or editing a `TeamMember` (or via join-request approval). Linking a user to a `TeamMember` checks org **seat limits** when `organizations.seat_limit` is set.
- **Sign-in:** `POST /api/v1/auth/login` sends **`email`** and **`password`** only (no **`organization_slug`** on the login request). **`shift_planner_session`** carries either **`User.id`** (version **`typ`** **`user`**) or, when there are **no memberships**, **`Account.id`** (**`typ`** **`account`**). Responses are **`AccountSessionRead`** (**`auth_kind`** **`account`**) or **`UserRead`** (**`auth_kind`** **`user`**). **`0`** memberships → account cookie + **`AccountSessionRead`**; **`1`** → user cookie + **`UserRead`**; **`N`** → user cookie bound to **one deterministic** membership (**`organization.slug`** ascending, then **`users.id`** ascending) + **`UserRead`**. Endpoints depending on **`get_current_user`** return **`403`** with **`{"code":"account_session_incomplete"}`** for an account cookie; **`GET /api/v1/auth/me`** accepts both. **`POST /api/v1/auth/me/active-organization`** (membership cookie + **`organization_slug`**) rotates **`User.id`**. **`POST /api/v1/auth/me/add-organization-membership`** (membership cookie) with **`organization_slug`, `password`, names, optional `message`** adds applicant membership + pending request and rotates session. **`GET /api/v1/auth/me`** matches login body shapes (**`memberships`** and org fields appear on **`user`**). **`POST /api/v1/auth/me/join-request`** applies to **`applicant`** with user session when no pending request.
- **Member API:** `GET /api/v1/me/home`, `GET /api/v1/me/duties?from=&to=`, `GET|PUT /api/v1/me/wishes/{planning_period_id}` (cells, intents, note, and `POST .../cells/clear`), `GET /api/v1/me/swaps`, and `GET /api/v1/me/hours?from=&to=` resolve the linked team member from the cookie or bearer token. They take no `team_member_id` and return only that member's data. A user with no linked profile gets `403` `{"code":"no_linked_team_member"}`. A wishes write for someone else is `403` `not_self`; a published group is `403` `published`. Swap rows include `allowed_actions` and `disabled_reasons`. The web member area (`/my`, `/my-planning`, `/my-hours`) uses these routes. The colleague roster on `/my-planning` still calls `GET /api/v1/roster-matrix/{id}?team_member_portal=true`, because `/me` does not include other people's assignments. There are no MCP tools for `/me`: the MCP server has no person, and the same data stays on the existing admin resources. Alembic `202609300002` adds `team_members.calendar_token`.
- **Bearer tokens:** Native clients call `POST /api/v1/auth/token` with `{ "email", "password", "device_name", "platform" }` (`platform` is `ios`, `android`, `web`, or `other`). The response is `{ "access_token", "refresh_token", "token_type": "bearer", "expires_in", "session" }` where `session` matches login. Send `Authorization: Bearer <access_token>`. If a cookie is also present, the bearer token is the session. Refresh with `POST /api/v1/auth/token/refresh` and `{ "refresh_token" }`; each refresh rotates the token, and presenting an already rotated token revokes that device. `POST /api/v1/auth/token/revoke` revokes the calling device. `GET /api/v1/auth/me/devices` and `DELETE /api/v1/auth/me/devices/{id}` list and revoke devices. Switching organization or finishing onboarding with a bearer token returns a new `access_token` in the body. The browser cookie flow is unchanged. Login has no rate limit, and neither does the token route.

```bash
curl -s -X POST http://localhost:18180/api/v1/auth/token \
  -H 'Content-Type: application/json' \
  -d '{"email":"admin@example.com","password":"change-me","device_name":"Pixel 8","platform":"android"}'
```

- **Create own organization anytime:** Any signed-in membership can create a brand-new organization and become admin there via **`POST /api/v1/auth/me/create-organization-membership`** with **`organization_name`** and **`organization_slug`**. The session switches to the new admin membership on success.
- **Delete account:** **`POST /api/v1/auth/delete-account`** with **`password`** works when the cookie is membership or account-only; clears cookie. Sole-admin blocking applies as before.
- **Password recovery:** No email reset. Admins set a new password for another user in the org via **`POST /api/v1/organization/users/{id}/reset-password`** (staff directory UI). Users change their own password when signed in via **`POST /api/v1/auth/me/change-password`**. Passwords are per **`Account`** (global email login). Those actions revoke every bearer device session for the account. Removing a membership revokes device sessions for that membership. Deleting the account revokes its device sessions. Browser cookies stay valid until they expire.
- **Registration:** **`POST /api/v1/auth/register`** with **`email`, `password`, `password_confirm`, `locale`** creates **`Account`** only (**`password_confirm`** must equal **`password`**) and sets an account cookie. **`POST /api/v1/auth/me/onboarding/create-organization`** (account cookie): new org plus admin **`User`**, cookie becomes membership. **`POST /api/v1/auth/me/onboarding/join-organization`** (account cookie): applicant **`User`** plus pending request, cookie becomes membership. **`POST /api/v1/auth/register/create-organization`** / **`POST /api/v1/auth/register/join-organization`** keep one-shot behavior. Frontend: **`/register`**, **`/onboarding`** ( **`/register/create`** and **`/register/join`** redirect); **`GET /api/v1/organizations/lookup?slug=`** for join lookups.
- **Join requests (admin):** `GET /api/v1/organization/join-requests`, `POST .../approve-create-team-member`, `POST .../approve-link-team-member`, `POST .../reject`, and **`POST /api/v1/organization/join-requests/{id}/cancel`** for the requester. **`GET /api/v1/auth/me/join-request`** returns the caller’s pending request, if any. **Membership invites (admin-initiated, existing accounts only):** **`GET|POST /api/v1/organization/invites`**, **`DELETE /api/v1/organization/invites/{id}`** (revoke pending; revoking also removes an **unlinked** pre-created **`TeamMember`** from **`prepare_team_member_profile`**). Default **`role`** is **`team_member`** with **email only**; **`prepare_team_member_profile`** optionally creates that unlinked profile first (names + **`shift_group_ids`**), linked on accept. **`planner`** invites still require **`planner_shift_group_ids`**. Invitees: **`GET /api/v1/auth/me/organization-invites`** (includes **`needs_profile_on_accept`**, **`accept_shift_groups`** when the invitee must supply a profile at accept time), **`POST .../organization-invites/{id}/accept`** with optional JSON **`{ first_name, last_name, shift_group_ids, employment_percentage?, notes? }`** for minimal **`team_member`** invites, **`POST .../decline`**. **Delete organization (admin):** **`DELETE /api/v1/organization`** with body **`{ "confirm_organization_name" }`** matching the org **`name`** exactly; refused when the org id equals **`DEFAULT_ORGANIZATION_ID`**. Admin **remove user** deletes the **`User`** account (that login no longer exists; the person must use **Join organization** again). **Unlink login** on the staff directory only removes **`TeamMember.user_id`**; the user can still sign in. Org settings: **`GET|PATCH /api/v1/organization`** (admin). **`GET /api/v1/organization/users`** lists all users in the org with **user id**, email, role, **`is_active`**, and linked team member profile (for re-linking after clearing `TeamMember.user_id` in the team member editor). **`GET /api/v1/organization/staff-directory`** returns one row per normalized email, merging `TeamMember` and login data with **`link_status`**. Admin UI groups **team** work under **`/organization/team`** (staff directory with row detail for profiles and access; **`/organization/team/members`** redirects to the same page; **join requests** and **Organization** tabs for invites + destructive delete) and **shifts** under **`/organization/shifts`** (tabs for shift groups and types). Staff directory actions include **unlink** team-member login, **`DELETE /api/v1/organization/users/{id}`** to remove an account (guards for self and sole admin), and **`PATCH /api/v1/organization/users/{id}`** with `{ "role" }` to promote or demote among **`admin`**, **`planner`**, and **`team_member`** (cannot demote the sole admin). Legacy **`/organization`**, **`/organization/users`**, **`/shift-groups`**, and **`/shift-types`** redirect into those sections.
- `GET|PATCH /api/v1/auth/me/team-member` applies when the session has a linked `TeamMember` (any allowed role for that link).
- Planning status endpoints (require `shift_group_id` query param): `POST /api/v1/planning-periods/{id}/draft`, `POST /api/v1/planning-periods/{id}/preliminary`, `POST /api/v1/planning-periods/{id}/publish` (optional JSON body: `major_version`, `minor_version`, `note`, `is_major_update` on preliminary reopen). Legacy `POST /api/v1/planning-periods/{id}/unpublish` maps to `preliminary`. Plan versions: `GET /api/v1/planning-periods/{id}/versions?shift_group_id=`, `POST /api/v1/planning-periods/{id}/versions?shift_group_id=`, `GET .../versions/{version_id}`, `GET .../versions/{version_id}/matrix`, `GET .../versions/{version_id}/roster-matrix`, `GET .../versions/{version_id}/export/{matrix.csv|roster-matrix.csv|roster-matrix.xlsx|roster-matrix.pdf}`. `GET /api/v1/planning-periods` includes `shift_group_statuses[]` per month (with `working_major_version` / `working_minor_version`).
- `GET /api/v1/roster-matrix/{id}`: users with planning access (`admin` / `planner`) use planning scope as before unless the query includes `team_member_portal=true` (the my-planning UI sends this for read-only roster). With `team_member_portal=true`, a **linked** team member session requires `shift_group_id`, group membership, and a month in `preliminary` or `published` (`403` while `draft`). Pure `team_member` users always follow that team-member read path.
- `GET /api/v1/exports/roster-matrix/{id}.xlsx` and `GET /api/v1/exports/roster-matrix/{id}.pdf` are roster exports for team-member portal visibility states (`preliminary` and `published`). They use the same planning/team-member portal access split and shift-group scope rules as roster reads; team-member portal callers should pass `team_member_portal=true`.
- Seed team-member logins: set `TEAM_MEMBER_SEED_PASSWORD` in `.env`, then run `python -m app.scripts.seed_team_member_users` (Docker Compose runs it after migrations). It creates a `team_member`-role user per active unlinked `TeamMember` email with the same `organization_id` as that row (or `DEFAULT_ORGANIZATION_ID` if missing) and links `TeamMember.user_id`. Skip when the email is already a user.
- Work-time presets: `python -m app.scripts.seed_work_time_presets` (Docker Compose runs it after migrations). Idempotent; adopt copies from **Team** → **Arbeitszeitregeln**.
- Optional planner demo: set `PLANNER_SEED_EMAIL` and `PLANNER_SEED_PASSWORD` in `.env`. Docker Compose passes these into the **backend** container so `seed_planner_user` hashes the same password you use in the browser. Run `docker compose exec backend python -m app.scripts.seed_planner_user` (or add it to the backend command); re-running updates an existing planner’s password and shift-group links. Default email is `planner@example.com` when `PLANNER_SEED_EMAIL` is unset or empty.
- Solver fixture (R3): `python -m app.scripts.seed_solver_fixture --profile comfortable|tight|infeasible|arbzg` creates a fresh org (`solver-fixture-<profile>-<rng-seed>`). The first three adopt TdL rules, dated employment, 6 published history months, and an unassigned target month. `arbzg` adopts **ArbZG-Grundmodell** and plants target-month assignments so `WORKTIME_MIN_REST`, `WORKTIME_REST_AFTER_LONG_DUTY`, `WORKTIME_WEEKLY_AVERAGE`, and `WORKTIME_DOCUMENTATION_GAP` fire (including a rest pair across the previous month). `--rng-seed` (default `1`) makes runs reproducible. Refuses `DEFAULT_ORGANIZATION_ID` and orgs that already have plan versions unless `--force` is passed. Not run by Docker Compose.

## Documentation Rule

When behavior, setup, architecture, API shape, MCP capabilities, or roadmap changes, update `README.md`, `AGENTS.md`, `CHANGELOG.md`, `PLAN.md`, or `BRAINSTORM.md` as appropriate.
