# Plan

## Current Milestone
Refine the unified `/planning` workflow with shared month state, wishes, final roster assignment, inline validation, exports, workload stats, and **per-shift-group plan versioning**.

## Next Steps
1. R2 fairness, the solver fixture, SolverRun persistence, the CP-SAT roster model (tier A and tier B ArbZG rest / weekly-average encodings — #164, PR #163, spec `docs/rollout/issues/32-solver-tier-b-encodings.md`), solver controls in `/planning` (#76), shift swap / giveaway requests (#77), the swap marketplace UI (#78), swap UI states (#99), and the planner unresolved giveaway pool (#100) are in place. Swap notifications and eager expiry remain #31 / #101.
2. Run Alembic migrations against Postgres after pulling `202609220001` (`shift_swap_requests`). `202609210003` adds `organizations.solver_objective_weights`. `202609210002` adds `solver_runs` plus the org solver time-budget ceiling.
3. Exercise `/planning` end to end with a real planning month, including delete-month and regenerate-roster confirmation flows.
4. Validate real hospital shift-template presets for weekday on-call, weekend day/night, holidays, and 24-hour duties.
5. The planner roster uses the shared grid (`frontend/components/grid/`). `?rosterView=` chooses template (default), day/night, or variant columns. The wishes matrix uses the same grid: the cell is filled with the day-status color, wish and no-go are filled chips, and the inspector lists that member's month. The selected month's period roster can be refreshed from current shift-group membership.
6. Desktop-first workbench and member app per `docs/decisions/0001-desktop-first-workbench.md` (#107, issues #110 to #125). #109 through #121 have landed. Native mobile app work (#122 to #125; PR #154 closed unmerged) is deferred for now; bearer device sessions, `/api/v1/me`, the shared `@shift-planner/*` packages, and the mobile-first web member companion remain on `main` ready for a future mobile extension (#123 can use `Organization.timezone`).

## Shipped
- Team member self-service for wishes/no-gos (`/my-planning`, `/api/v1/me/wishes`).
- OR-Tools CP-SAT roster suggestions: tier A (#75), `/planning` generate/apply (#76), and tier B ArbZG rest / weekly-average encodings (#164, PR #163, `docs/rollout/issues/32-solver-tier-b-encodings.md`).
- Excel (`.xlsx`) and calendar (`.ics`) exports for roster matrices, compliance reports, works-council aggregates, and personal shifts.

## Roadmap
- Native member app (Expo, deferred): duties, wishes, swaps, offline duty activity capture, push notifications (#122 to #125).
- Nurse scheduling and role-specific rule sets.
- LLM email parser that proposes matrix cells from pasted colleague emails.
- LLM-assisted roster draft generation using the final roster slot matrix.
- Multi-org routing in UI, REST, and MCP (beyond single `DEFAULT_ORGANIZATION_ID`); org admin invites and billing tied to `Organization`.
- Hosted production deployment with TLS and external authentication options.
