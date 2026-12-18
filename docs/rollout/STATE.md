# Project state and roadmap

Read this first when picking up work on the compliance / fairness / solver / swaps rollout.
It says where the project stands, what happens next, and which decisions are already made so
they do not get relitigated. It is a living file: update the "Status" and "Roadmap" sections
when something lands.

Companion documents:

- `AGENTS.md` — how this repository is built and the standing rules for working an issue.
  Everything in the section **Working an issue** applies to every task and is not repeated here.
- `docs/rollout/ROLLOUT.md` — the rollout plan: problem statement, feature definitions F0–F8,
  release table R1–R4, risks, sources.
- `docs/rollout/issues/` — the full specification of every issue, including its implementation
  prompt. `created-issues.json` maps file prefix to GitHub issue number.
- `docs/rollout/solver-spike-findings.md` — the CP-SAT spike. Issue #75 is built on it.

Last updated: 2026-12-18.

## What this rollout is

Shift-planner already plans shifts. This rollout makes the plans defensible:

1. **Working-time law and tariff compliance** — evaluate German statutory rules (ArbZG) and
   tariff rules (TV-Ärzte) over a real time axis, per organization, with configurable rule sets.
2. **Rolling fairness** — 12-month rolling accounts, so "who gets the bad duties" is a number
   rather than an argument.
3. **Automatic roster generation** — a CP-SAT solver that proposes a full month, which the
   planner then edits.
4. **Shift swaps** — a giveaway pool plus direct 1:1 swaps, both checked for legality before
   they are offered.

Two things carry the whole design:

- **`PlanState` + the `Rule` protocol.** Every rule is a class with `code`, `severity`,
  `lookback`, `roster_lookback`, `evaluate(state)` and an optional `to_cpsat(...)`. `PlanState`
  is built from a **date window**, never from a `planning_period_id` — that is what makes a rule
  able to look across month boundaries, and it is why month-scoped evaluation was removed.
- **Dual valuation.** Statutory working time (ArbZG) and tariff credit (TV-Ärzte) are two
  independent numbers for the same duty. They are never summed and never collapsed into one
  figure. A Bereitschaftsdienst can be 24 h of statutory working time and 14.4 h of tariff
  credit at the same time, and both are correct.

## Status

`main` carries R1, R2, the solver fixture, the CP-SAT spike findings, SolverRun persistence,
the CP-SAT roster model (tier A), solver controls in `/planning`, shift swap requests, the
swap marketplace UI, swap UI states that name why an offer or the approval queue is
unavailable, duty activity privacy on every time entry read path, and swap legality that sees
a member's duties in other shift groups. Roster slot times are UTC instants of the organization time zone (`organizations.timezone`, default `Europe/Berlin`); this change lands **#109**. The frontend test harness (Vitest, Playwright smoke flows, and golden screenshots) lands **#110**.

Shipped:

- Time axis, contract groups, employment periods, opening balances, time entry ledger
- Statutory rule sets and presets (per-organization, `TV-Ärzte (TdL)` and ArbZG-Grundmodell)
- Opt-out consents, duty activity log, compliance report
- Rolling 12-month fairness accounts
- `seed_solver_fixture.py` with `comfortable` / `tight` / `infeasible` profiles plus an ArbZG
  profile that exercises rest, weekly-average and documentation rules
- Two production defects found along the way and fixed: `WORKTIME_MAX_DUTIES` counted every
  assignment instead of only Bereitschaftsdienste, and a leftover `ix_doctors_email` made member
  emails globally unique instead of unique per organization
- SolverRun persistence and the Compose solver-worker
- CP-SAT roster model, tier A (`#75`)
- Solver generate / inspect / apply in `/planning` plus MCP parity (`#76`)
- Shift swap and giveaway requests with legality checks (`#77`)
- Swap marketplace UI and planner approval queue (`#78`)
- Swap UI states that explain a missing group, an unlinked account, a draft plan, and an empty approval queue (`#99`)
- Duty activity privacy enforced on every `TimeEntry` read path (REST list / ledger / reconciliation and MCP), not only on `/api/v1/duty-activity`
- Swap legality and claimant eligibility load in-scope members' duties from every shift group, so rest and daily limits are not bypassed across groups
- Planner unresolved swap pool: `open` and `targeted` requests by duty date, with withdraw (`#100`)
- Organization IANA time zone and roster slot instants (`#109`). A 24 h wall-clock duty across the autumn clock change is 25 statutory hours and can exceed the 24 h extended daily cap; the solver fixture leaves that history slot unassigned.
- Frontend test harness: Vitest, Playwright smoke flows against `seed_e2e`, and golden screenshots (`#110`), extended with the `/planning` planner workflow e2e flow (`planning-workflow.spec.ts`)
- Organization holidays: dates an organization treats as a holiday on top of the NRW calendar, used by slot generation, holiday credit, fairness and workload (`#147`); changes re-plan existing unpublished months and keep assignees (`#151`)
- Day/night wishes and no-gos, wishes only for shifts that run that day, and a no-go for every shift of a day (`#149`)
- Hot-fix: workload table beside the roster grid, shift-group coverage checked on the slot date with a refusal reason per blocked candidate, and the shift-group page as the only membership editor
- CP-SAT roster model, tier B (`#164`): `min_rest_period`, `rest_after_long_duty`, and `weekly_average_cap` encoded via `to_cpsat` in `statutory.py`. The infeasible fixture with `--rng-seed 1` / 2026-10 leaves `bd24` unstaffable on **2026-10-01** and **2026-10-21**. Those two holes are deliberate infeasibility (property requirement plus no-gos and blocking day statuses on the three `facharzt=ja` members). Do not change the seed or the fixture to fill them. Tier B does not move them: the profile uses the TdL preset, and the slots have an empty eligibility mask.
- Bilingual user documentation (`docs/user-guide/{de,en}/`) covering Getting Started, Team Member Companion, Planner Workbench, Organization & Shift Administration, and Settings & Troubleshooting, with automated English Playwright screenshots (`npm run docs:screenshots`) and CI parity/link/asset validation (`npm run docs:check`).
- Swap notifications and eager expiry (`#101`): durable recipient-private in-app notifications (`Notification`, `NotificationDelivery`, `UserNotificationPreference`), emission inside `shift_swaps.py` transactions, category-by-channel preferences, provider-neutral SMTP adapter, scheduled `notification-worker` (warnings at 3 days, eager expiry for all expireable statuses including `approved`, 90-day retention purge), shell bell popover + Settings preferences card, and MCP aggregate delivery-health resource + guarded sweep tool.

## Roadmap

| Order | Issue | What | Notes |
|---|---|---|---|
| 1 | #74 | SolverRun persistence + async execution | shipped |
| 2 | #75 | Build the CP-SAT model from the rule layer — **Tier A only** | shipped |
| 3 | #164 | Tier B encodings: `min_rest_period`, `rest_after_long_duty`, `weekly_average_cap` | this change |
| 4 | #76 | Solver controls in the planning workspace and MCP | shipped |
| 5 | #77 | Shift swap and giveaway requests with legality checks | shipped |
| 6 | #78 | Swap marketplace UI and planner approval queue | shipped |
| 7 | #99 | Swap UI states that explain why the exchange is unavailable | shipped |
| 8 | *(fix)* | Swap legality sees duties in other shift groups | shipped |
| 9 | #100 | Planner view of unresolved giveaways and unanswered proposals | shipped |
| 10 | #147 | Organization holidays ("treat as holiday") | shipped |
| 11 | #151 | Organization holidays update existing rosters | this change |
| 11 | #149 | Day/night wishes, existing shifts only, no-go for every shift | this change |
| 12 | #101 | Swap notifications and eager expiry | shipped |

Backlog, not part of the rollout: #34, #44, #51, #52, #53, #54.

### Desktop-first workbench and member app (ADR 0001)

Decided 2026-09-25 in `docs/decisions/0001-desktop-first-workbench.md` (concept issue #107): the
planner workbench becomes desktop-first, the member area stays mobile-first on the web, and a
native member app is built with Expo. Specs are in `docs/workbench/issues/`, and the order and
dependencies are in the ADR's **Work plan** table.

| Issue | What | State |
|---|---|---|
| #109 | Slot times as real instants in the org time zone (defect) | shipped |
| #110 | Frontend test harness and golden screenshots | shipped |
| #111 | Generated API types from OpenAPI | shipped |
| #112 | UI foundation: Radix primitives, tokens | shipped |
| #113 | TanStack Query for server state | shipped |
| #114 | Route split: workbench and member area | shipped |
| #115 | Context bar, inspector, command palette | shipped |
| #116 | Roster change sets (bulk writes, revert) | shipped |
| #117 | Grid primitive and roster matrix | shipped |
| #118 | Wishes matrix on the grid | shipped |
| #119 | Bearer tokens and device sessions | shipped |
| #120 | Member API `/api/v1/me` | shipped |
| #121 | npm workspace and shared packages | shipped |
| #156 | Resizable workbench panes (roster grid, workload, inspector in one panel) | this change |
| #122 | Expo member app scaffold | deferred |
| #123 | Offline duty activity capture | deferred |
| #124 | Member app: wishes, swaps, hours, calendar | deferred |
| #125 | Push as a channel of #101's notifications (design: PR #127; needs #101 implemented) | deferred |

#109 through #121 have shipped. Building and deploying the native mobile app (#122 to #125; PR #154 closed unmerged) is deferred for now. The mobile-ready foundation stays on `main` for when it is picked up later: bearer device sessions (#119), the `/api/v1/me` member API (#120), the shared `@shift-planner/*` packages (#121), and the mobile-first web member companion. The npm workspace is `frontend` plus `packages/*`. `mobile/` is not listed until that directory exists. #123 can use `Organization.timezone` for offline capture. `/api/v1/me` is the member API for the web member area and the future native app. It has no MCP tools, because MCP has no person. The selected month's period roster can be refreshed from current shift-group membership. Assignments that another covering group still needs, including a published group, stay, and derived hours for a removed member are reconciled in that transaction. MCP can preview and apply the refresh. The roster grid defaults to one column per template and position (`?rosterView=template`). Day/night splits a template only when it has both, and variant view still shows each variant. The wishes cell uses the day-status fill, a blocking status adds a block mark, and the inspector lists that member's comments and wishes for the month (#145). Wish and no-go are filled chips on the wishes grid and the roster cell. The roster slot panel shows the assignee's status, wish or no-go, and comment for that day.

**Why #75 is split.** The spike showed that encoding all 18 rules at once is the way to get a
model nobody can debug. Tier A is the set the TdL fixture actually exercises and that the spike
proved solvable in under a second. Tier B is the ArbZG rest and averaging family, which needs
its own fixture profile to be testable at all — that profile now exists, but mixing the two into
one issue means a PR whose failures cannot be attributed.

### UI and docs discrepancies

- [`docs/workbench/issues/21-dashboard-missing-member-tab.md`](../workbench/issues/21-dashboard-missing-member-tab.md) — Dashboard `/` has no Team Member tab (`AGENTS.md` mismatch; docs fix)
- [`docs/workbench/issues/22-planning-wishes-interval-bar.md`](../workbench/issues/22-planning-wishes-interval-bar.md) — Date-range interval bar (`PlanningDayIntervalBar`) not rendered on `/planning` (docs fix or UI fix)
- [`docs/workbench/issues/23-solver-dialog-random-seed-input.md`](../workbench/issues/23-solver-dialog-random-seed-input.md) — Solver Generate dialog does not expose a `random_seed` input (UI fix)
- [`docs/workbench/issues/24-hours-page-manual-derive-button.md`](../workbench/issues/24-hours-page-manual-derive-button.md) — Planner `/hours` page has no manual "Derive entries" button (docs fix)
- [`docs/workbench/issues/25-seed-docs-target-month-unassigned.md`](../workbench/issues/25-seed-docs-target-month-unassigned.md) — `seed_docs` target month `2026-10` is unassigned (`0%` fill rate on dashboard screenshot; decision for Christian)
- [`docs/workbench/issues/28-work-time-preset-unconfirmed-suffix-language.md`](../workbench/issues/28-work-time-preset-unconfirmed-suffix-language.md) — Work-time rule descriptions show the German "Werte vor Verwendung bestätigen" suffix in English UI (UI fix)
- [`docs/workbench/issues/29-organization-fairness-and-solver-config-ui.md`](../workbench/issues/29-organization-fairness-and-solver-config-ui.md) — Organization page has no UI for fairness policy or solver configuration (decision for Christian)
- [`docs/workbench/issues/30-membership-invites-vs-join-requests-placement.md`](../workbench/issues/30-membership-invites-vs-join-requests-placement.md) — Membership invites are on the organization page, not the join requests page (docs fix, recommended)
- [`docs/workbench/issues/31-duty-activity-retention-purge-ui.md`](../workbench/issues/31-duty-activity-retention-purge-ui.md) — Duty activity retention purge has no UI button; runs only through CLI or MCP (decision for Christian)

### Open decisions

- [`docs/workbench/issues/26-member-profile-recurring-patterns-wording.md`](../workbench/issues/26-member-profile-recurring-patterns-wording.md) — Recurring planning patterns help text on `/profile` contradicts `AGENTS.md` (decision for Christian)
- [`docs/workbench/issues/27-seed-docs-member-home-upcoming-duties.md`](../workbench/issues/27-seed-docs-member-home-upcoming-duties.md) — Member home (`/my`) screenshot is empty because `seed_docs` has no upcoming duties (decision for Christian)

## Decisions already made

Do not reopen these without a reason that is new:

- **The planner workbench is desktop-first; the member companion is mobile-first (native Expo app deferred).** See `docs/decisions/0001-desktop-first-workbench.md`. Building and deploying the native Expo app (#122 to #125) is postponed for now, while the mobile-first web member companion and the mobile-ready foundation (bearer auth, `/api/v1/me`, shared `@shift-planner/*` packages) remain on `main`.

- **Fairness is rolling over 12 months**, not per-period or per-year.
- **Rule sets are configurable per organization.** There is no single hardcoded German rule set;
  presets seed an organization and are then owned by it.
- **The solver runs fully automatically and the planner post-edits.** It does not propose
  fragments for a human to assemble.
- **Swaps are a giveaway pool plus direct 1:1 swaps.** Both paths, not one.
- **Unfilled slots are a heavily penalized slack variable**, not a hard cover constraint, so a
  deliberately infeasible month still returns a partial roster. Coverage remains the dominant
  objective term (default weight 10 000).
- **Solver reproducibility is `num_search_workers = 1` plus a stored `random_seed`**, both
  persisted on the run. Multi-worker CP-SAT is not reproducible at the roster level even when the
  objective value is, and a planner who re-runs and gets a different plan will not trust the
  feature.
- **Weight ordering** (from the spike): unfilled (dominant) → no-gos → duty-count overflow →
  fairness deviation → unmet wishes. No-gos are currently `error`, so they are hard and are *not*
  in the objective. Pick one or the other, never both.
- **Severity is mapped from `ValidationWarning`, not from `Rule.severity`.**
- **Eligibility comes from `to_cpsat` or explicit masks.** Overlaying `evaluate()` on every
  (slot, member) pair takes 40–60 s on the fixture and does not terminate with opt-out enabled.

## Traps this project has already hit

- **`git branch --contains <sha>` lies after a squash merge.** It matches exact SHAs, not
  content. A commit whose changes are on `main` inside a squashed commit will look missing. Check
  the file content, not the ref graph.
- **Chain shell commands with `&&`.** A failed `git switch` followed by an unconditional
  `gh pr create` opens a pull request against the wrong branch.
- **`pytest` never runs Alembic.** The suite builds SQLite via `Base.metadata.create_all`. A
  migration is only verified by `container-smoke` in CI, or by hand against Postgres.
- **CI only triggers on pull requests and pushes to `main`.** Long-lived feature branches are
  checked by nothing until a PR exists.
- **Scratch code belongs in `backend/scratch/`** (git-ignored) and never in `app/`. The spike
  once added a DNS-probe fallback in `backend/app/db/session.py` that silently redirected the
  application to `127.0.0.1:5433`. Pass `DATABASE_URL=...` on the command line instead.

## Prompting an agent for an issue

Each issue body already contains its own implementation prompt, and `AGENTS.md` carries the
standing rules. What still has to be said out loud, because it is not in either:

1. **Which branch to start from and what is already on it.** "Branch off `main` at <sha>" —
   agents otherwise inherit whatever is checked out.
2. **Which decision above applies**, when the issue text predates it. #75 in particular must be
   read together with `solver-spike-findings.md`, not on its own.
3. **The scope boundary in the negative.** Name the files or subsystems that must not change.
   Scope drift in this repository has consistently been an agent "helpfully" fixing something
   adjacent.
4. **How the acceptance criteria get proven.** If a criterion needs Postgres and a migration run,
   say so; the agent will otherwise show a green `pytest` and call it done.
5. **Whether a finding should stop the work.** For anything solver-shaped the answer is usually
   yes: report and stop rather than work around it.
