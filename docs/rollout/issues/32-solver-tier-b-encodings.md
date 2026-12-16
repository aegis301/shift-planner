---
title: "R3: Encode Tier B statutory rules in CP-SAT (min_rest_period, rest_after_long_duty, weekly_average_cap)"
labels: rollout-r3, backend, solver
---

## Context

Issue #75 shipped the CP-SAT roster model with Tier A constraints only — the set exercised by
the TV-Ärzte (TdL) fixture. The ArbZG rest and averaging rules (`min_rest_period`,
`rest_after_long_duty`, `weekly_average_cap`) were deferred because the original TdL fixture did
not activate them and encoding untested constraints into CP-SAT risks silent drift between the
solver and `Rule.evaluate`.

Issue #26 added the `arbzg` profile to `backend/app/services/solver_fixture.py` using the
`ArbZG-Grundmodell` preset, which exercises `WORKTIME_MIN_REST`, `WORKTIME_REST_AFTER_LONG_DUTY`,
`WORKTIME_WEEKLY_AVERAGE`, and `WORKTIME_DOCUMENTATION_GAP`, including a cross-month rest
boundary and an over/under weekly-average pair. Tier B can now be encoded and verified against
real fixture data.

## Scope

Implement `to_cpsat` and set `cpsat_supported = True` on the three Tier B rules in
`backend/app/services/rules/statutory.py`, directly next to each rule's `evaluate`:

- **`MinRestPeriodRule` (`WORKTIME_MIN_REST`)**:
  - Pairwise exclusion (for `severity == "error"`) or pairwise penalty (for `severity == "warning"`;
    `info` omitted) between non-`rufdienst` occupancy slots whose gap is shorter than the
    configured `hours` (enforcing the full rest threshold prevents both `WORKTIME_MIN_REST` and
    `WORKTIME_REST_COMPENSATION_PENDING`), including cross-month constant history slots.
  - When `call_out_handling != "ignore"`, also respects `call_out` `TimeEntry` intervals on
    constant `rufdienst` assignments.
  - Never makes the CP-SAT model infeasible when both slots in a violating pair are already
    locked (fixed target assignments under `overwrite_existing=False` or history constants).
- **`RestAfterLongDutyRule` (`WORKTIME_REST_AFTER_LONG_DUTY`)**:
  - Pairwise exclusion (`error`) or penalty (`warning`) between any slot of duration
    `>= trigger_hours` and any following slot starting within `mandatory_rest_hours` (matching
    `evaluate`, which includes all timed slots including `rufdienst` and spans month boundaries).
  - Preserves feasibility when both slots in a violating pair are locked.
- **`WeeklyAverageCapRule` (`WORKTIME_WEEKLY_AVERAGE`)**:
  - Linear sum over `reference_period_months` combining history/stored statutory minute constants
    with target-month decision variables weighted by `statutory_work_minutes` (never tariff
    credit), using the exact `ROUND_HALF_UP` integer cap threshold `((2 * cap + 1) * days - 1) // 14`.
  - For `severity == "error"`: hard upper bound on free target-month statutory minutes
    (`free_sum <= max(0, max_total - base_minutes)`), keeping the model feasible when a member is
    already over cap from history alone.
  - For `severity == "warning"`: penalizes overflow hours (`60 * overflow_hours >= base_minutes + free_sum - max_total`)
    weighted by `weights.warning`, keeping unfilled-slot slack dominant.

No schema or migration changes are required.

## Out of scope

- `OptOutWeeklyCapRule` (`WORKTIME_WEEKLY_AVERAGE_OPT_OUT`), `MaxConsecutiveWorkDaysRule`,
  `MaxDutiesPerPeriodRule`, and `DocumentationRequirementRule` (stays post-solve).
- Changing `MaxDailyWorkingTimeRule` or the `infeasible` fixture profile.
- Filling the two unstaffable `bd24` slots below. They are deliberate. Do not change the seed
  or the fixture to staff them.
- Frontend or MCP API shape changes.

## Deliberate infeasibility: `bd24` on 2026-10-01 and 2026-10-21

`seed_solver_fixture --profile infeasible --rng-seed 1` for 2026-10 leaves `bd24` with an empty
eligible set on **2026-10-01** and **2026-10-21** (`eligible_member_ids_for_slot`). That is the
profile's intended partial roster. The solver reports both as unfilled slack. Do not change the
seed or the fixture to fill them.

`bd24` carries an `error`-severity `team_member_property_requirement` (`facharzt` equals `ja`),
so only three of the ten members are candidates. With `--rng-seed 1` those three are members 2,
3 and 5, and each of those days blocks all three before CP-SAT runs:

- **2026-10-01.** The fixture writes a `bd24` no-go for every `facharzt=ja` member on the first
  `bd24` date (`ROSTER_TEMPLATE_NO_GO_CONFLICT`).
- **2026-10-21.** The same seed's wishes and day statuses block the three candidates one by one:
  member 2 has `lehre` on 2026-10-21 (`ROSTER_MATRIX_UNAVAILABLE_OVERLAP`), member 3 has a
  `bd24` no-go on 2026-10-21 (`ROSTER_TEMPLATE_NO_GO_CONFLICT`), and member 5 has `urlaub` on
  2026-10-22, which overlaps the overnight `bd24` (08:00–08:00) (`ROSTER_MATRIX_UNAVAILABLE_OVERLAP`).

The Tier B encodings do not move either hole. The `infeasible` profile adopts the TV-Ärzte (TdL)
preset, which does not activate `min_rest_period`, `rest_after_long_duty` or `weekly_average_cap`.
The holes are also empty eligibility masks, so there is no decision variable for those slots for
a later constraint to fill.

## Acceptance criteria

- [ ] `WORKTIME_MIN_REST`, `WORKTIME_REST_AFTER_LONG_DUTY`, and `WORKTIME_WEEKLY_AVERAGE` are
      included in `cpsat_supported_codes(rules)` on the `arbzg` profile, while
      `WORKTIME_DOCUMENTATION_GAP` remains absent from `cpsat_supported_codes(rules)` and present
      in `post_check_findings`.
- [ ] Building the CP-SAT model on `arbzg` never calls `Rule.evaluate` or `evaluate_plan_state`.
- [ ] Solving `arbzg` with `overwrite_existing=True` produces zero `WORKTIME_MIN_REST`,
      `WORKTIME_REST_COMPENSATION_PENDING`, and `WORKTIME_REST_AFTER_LONG_DUTY` findings in
      `post_check_findings` (including across the month boundary), keeps the at-cap member
      (`under_id`) within the weekly average cap, and assigns zero additional positive-statutory
      minutes to the already-over-cap member (`over_id`).
- [ ] Solving `arbzg` with `overwrite_existing=False` remains feasible with pre-planted target
      assignments preserved and introduces zero new rest violations on solver-chosen slots.
- [ ] `MinRestPeriodRule.to_cpsat` skips `rufdienst` occupancy, enforces `call_out` interruptions
      when `call_out_handling="interrupt"` and ignores them when `call_out_handling="ignore"`,
      and handles `error`, `warning`, and `info` severities.
- [ ] `RestAfterLongDutyRule.to_cpsat` blocks/penalizes duties following a long duty within
      `mandatory_rest_hours` (including `rufdienst` and cross-month slots) and allows slots after
      shorter duties or with sufficient rest.
- [ ] `WeeklyAverageCapRule.to_cpsat` uses statutory working time rather than tariff credit,
      matches `evaluate()`'s exact `ROUND_HALF_UP` boundary under `severity="error"`, and stays
      feasible when history already exceeds the cap.
- [ ] Determinism (`num_search_workers=1`, `random_seed=1`) holds on `arbzg`, and TdL profiles
      (`comfortable`, `tight`, `infeasible`) remain unchanged (including the two `bd24` holes on
      `2026-10-01` and `2026-10-21` in `infeasible`).
- [ ] `cd backend && ruff check app && pytest` passes cleanly; `docs/rollout/STATE.md`,
      `AGENTS.md`, and `CHANGELOG.md` are updated.

## Dependencies

Blocked by #75 (Tier A CP-SAT model) and #26 (`arbzg` fixture profile).

## Implementation prompt

```text
You are working in the `aegis301/shift-planner` repository, on top of `main`.
Ignore the abandoned `feat/ai-assistant` branch entirely — nothing in this task depends on it,
and no code from it should be revived.

Read `AGENTS.md` and `docs/rollout/STATE.md` first and follow them strictly.

Task: encode the Tier B statutory rules (`min_rest_period`, `rest_after_long_duty`,
`weekly_average_cap`) for the CP-SAT roster solver.

1. Read `backend/app/services/rules/statutory.py`, `backend/app/services/solver/model.py`,
   `backend/app/services/solver/solve.py`, and `backend/app/tests/test_solver.py`.
2. Implement `to_cpsat` and set `cpsat_supported = True` on `MinRestPeriodRule`,
   `RestAfterLongDutyRule`, and `WeeklyAverageCapRule` in `backend/app/services/rules/statutory.py`,
   next to each rule's `evaluate`.
3. Never call `evaluate()` during variable construction or model building. Keep statutory
   working time and tariff credit strictly separate. Keep the model feasible when locked
   assignments (history or `overwrite_existing=False`) already violate a rule.
4. Add pytest coverage in `backend/app/tests/test_solver.py` proving every acceptance criterion,
   and run `seed_solver_fixture` for `arbzg`, `comfortable`, `tight`, and `infeasible` before and
   after.
5. Run `cd backend && ruff check app && pytest` and update `docs/rollout/STATE.md`, `AGENTS.md`,
   and `CHANGELOG.md`.
6. The infeasible profile's two unstaffable `bd24` slots (2026-10-01 and 2026-10-21 with
   `--rng-seed 1`) are deliberate infeasibility. Do not change the seed or the fixture to fill
   them. See "Deliberate infeasibility" in the issue body.
```
