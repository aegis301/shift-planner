from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest
from ortools.sat.python import cp_model
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.models import PlanningPeriod, RosterSlot
from app.models.base import Base
from app.schemas import RosterSlotAssignmentUpsert
from app.schemas.domain import (
    SolverObjectiveWeights,
    WorkTimeRuleMinRestPeriod,
    WorkTimeRuleRestAfterLongDuty,
    WorkTimeRuleWeeklyAverageCap,
)
from app.services.roster_matrix import list_roster_slot_assignments, upsert_roster_slot_assignment
from app.services.rules import build_plan_state
from app.services.rules.builtin import (
    ConsecutiveWeekendsRule,
    DuplicateDayRule,
    TemplateNoGoConflictRule,
)
from app.services.rules.registry import resolve_active_rules
from app.services.rules.shift_constraints import (
    MaxAssignmentsPerMonthRule,
    MinRestHoursRule,
    NoAdditionalSameDayRule,
    RequiresCoupledShiftRule,
    TeamMemberPropertyRequirementRule,
    UnavailableOverlapPolicyRule,
)
from app.services.rules.state import (
    PlanState,
    frozen_mapping,
    index_assignments_by_member,
    index_slots_by_date,
)
from app.services.rules.statutory import (
    MaxDailyWorkingTimeRule,
    MinRestPeriodRule,
    RestAfterLongDutyRule,
    WeeklyAverageCapRule,
)
from app.services.solver.model import (
    SolverCpSatContext,
    build_solver_context,
    cpsat_supported_codes,
    create_decision_variables,
    planning_window,
)
from app.services.solver.objective import apply_objective
from app.services.solver.solve import list_solver_target_slots, solve_roster
from app.services.solver.weights import (
    read_solver_objective_weights,
    resolve_solver_objective_weights,
)
from app.services.solver_fixture import eligible_member_ids_for_slot, seed_solver_fixture

SPIKE_SEED = dict(rng_seed=1, year=2026, month=10, history_months=2)
TIER_B_CODES = {"WORKTIME_MIN_REST", "WORKTIME_REST_AFTER_LONG_DUTY", "WORKTIME_WEEKLY_AVERAGE"}
EVALUATE_CLASSES = (
    NoAdditionalSameDayRule,
    MinRestHoursRule,
    UnavailableOverlapPolicyRule,
    MaxAssignmentsPerMonthRule,
    RequiresCoupledShiftRule,
    TeamMemberPropertyRequirementRule,
    TemplateNoGoConflictRule,
    DuplicateDayRule,
    ConsecutiveWeekendsRule,
    MaxDailyWorkingTimeRule,
    MinRestPeriodRule,
    RestAfterLongDutyRule,
    WeeklyAverageCapRule,
)


def _memory_db() -> tuple[Session, object]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    return testing_session(), engine


@pytest.fixture()
def db():
    session, engine = _memory_db()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def _run_for(result, *, random_seed: int = 1, overwrite_existing: bool = False):
    return SimpleNamespace(
        organization_id=result.organization_id,
        planning_period_id=result.target_period_id,
        shift_group_id=result.shift_group_ids[0],
        parameters={
            "time_budget_seconds": 30,
            "num_search_workers": 1,
            "random_seed": random_seed,
            "overwrite_existing": overwrite_existing,
        },
    )


def _deadline(seconds: float = 30) -> datetime:
    return datetime.now(UTC) + timedelta(seconds=seconds)


def _solve(db: Session, result, *, random_seed: int = 1, overwrite_existing: bool = False):
    return solve_roster(
        db,
        _run_for(result, random_seed=random_seed, overwrite_existing=overwrite_existing),
        is_cancelled=lambda: False,
        deadline=_deadline(),
    )


@pytest.mark.parametrize("profile", ["comfortable", "arbzg"])
def test_variable_construction_does_not_call_evaluate(db, monkeypatch, profile):
    result = seed_solver_fixture(db, profile=profile, **SPIKE_SEED)
    calls: list[str] = []

    def boom(self, state):
        del state
        calls.append(type(self).__name__)
        raise AssertionError("evaluate() called during variable construction")

    for cls in EVALUATE_CLASSES:
        monkeypatch.setattr(cls, "evaluate", boom)

    def boom_plan(*args, **kwargs):
        del args, kwargs
        raise AssertionError("evaluate_plan_state called during variable construction")

    monkeypatch.setattr("app.services.rules.registry.evaluate_plan_state", boom_plan)
    period = db.get(PlanningPeriod, result.target_period_id)
    assert period is not None
    start, end = planning_window(period)
    state = build_plan_state(
        db,
        organization_id=result.organization_id,
        start_date=start,
        end_date=end,
    )
    slots = list_solver_target_slots(
        db,
        planning_period_id=result.target_period_id,
        shift_group_id=result.shift_group_ids[0],
        organization_id=result.organization_id,
    )
    from app.models import Organization

    org = db.get(Organization, result.organization_id)
    build_solver_context(
        db,
        state=state,
        target_slots=slots,
        weights=read_solver_objective_weights(org),
        overwrite_existing=False,
    )
    assert calls == []


@pytest.mark.parametrize("profile", ["comfortable", "tight", "infeasible"])
def test_proposed_assignments_pass_preflight(db, profile):
    result = seed_solver_fixture(db, profile=profile, **SPIKE_SEED)
    solved = _solve(db, result)
    for row in solved.proposed_assignments:
        slot = db.get(RosterSlot, int(row["roster_slot_id"]))
        try:
            upsert_roster_slot_assignment(
                db,
                RosterSlotAssignmentUpsert(
                    roster_slot_id=int(row["roster_slot_id"]),
                    team_member_id=int(row["team_member_id"]),
                    comment=row.get("comment"),
                    manual_override=bool(row.get("manual_override", False)),
                ),
                organization_id=result.organization_id,
                actor="test",
                source="test",
            )
        except ValueError as exc:
            assert slot is not None
            assert slot.starts_at is not None and slot.ends_at is not None
            assert slot.ends_at - slot.starts_at > timedelta(hours=24)
            assert slot.slot_date.isoformat() == "2026-10-24"
            assert "daily limit" in str(exc)


@pytest.mark.parametrize("profile", ["comfortable", "tight"])
def test_post_check_empty_for_cpsat_supported_rules(db, profile):
    result = seed_solver_fixture(db, profile=profile, **SPIKE_SEED)
    solved = _solve(db, result)
    period = db.get(PlanningPeriod, result.target_period_id)
    assert period is not None
    start, end = planning_window(period)
    rules = resolve_active_rules(result.organization_id, start, end, db=db)
    supported = cpsat_supported_codes(rules)
    dst_daily = {
        row["code"]
        for row in solved.post_check_findings
        if row["code"] == "WORKTIME_MAX_DAILY"
        and row.get("date") == "2026-10-24"
        and int((row.get("details") or {}).get("statutory_minutes") or 0) > 24 * 60
    }
    found = {row["code"] for row in solved.post_check_findings} - dst_daily
    assert not (found & supported)


def test_two_runs_on_identical_input_produce_identical_roster(db):
    result = seed_solver_fixture(db, profile="comfortable", **SPIKE_SEED)
    first = _solve(db, result, random_seed=1)
    second = _solve(db, result, random_seed=1)

    def assignment_key(row: dict) -> tuple[int, int]:
        return int(row["roster_slot_id"]), int(row["team_member_id"])

    assert sorted(first.proposed_assignments, key=assignment_key) == sorted(
        second.proposed_assignments, key=assignment_key
    )
    assert first.unfilled_slots == second.unfilled_slots


@pytest.mark.parametrize("profile", ["comfortable", "tight"])
def test_tdl_profiles_fill_all_slots_within_five_seconds(db, profile):
    result = seed_solver_fixture(db, profile=profile, **SPIKE_SEED)
    started = datetime.now(UTC)
    solved = _solve(db, result)
    elapsed = (datetime.now(UTC) - started).total_seconds()
    slot_count = len(
        list_solver_target_slots(
            db,
            planning_period_id=result.target_period_id,
            shift_group_id=result.shift_group_ids[0],
            organization_id=result.organization_id,
        )
    )
    assert elapsed < 5.0
    assert len(solved.proposed_assignments) == slot_count
    assert solved.unfilled_slots == []


def test_infeasible_returns_known_bd24_holes_and_binding_constraints(db):
    result = seed_solver_fixture(db, profile="infeasible", **SPIKE_SEED)
    solved = _solve(db, result)
    slots = list_solver_target_slots(
        db,
        planning_period_id=result.target_period_id,
        shift_group_id=result.shift_group_ids[0],
        organization_id=result.organization_id,
    )
    expected_holes = sorted(
        {
            slot.slot_date.isoformat()
            for slot in slots
            if slot.shift_template is not None
            and slot.shift_template.code == "bd24"
            and not eligible_member_ids_for_slot(db, slot, organization_id=result.organization_id)
        }
    )
    assert len(solved.proposed_assignments) == 82
    assert len(solved.unfilled_slots) == 2
    assert len(solved.proposed_assignments) + len(solved.unfilled_slots) == len(slots)
    hole_dates = []
    for row in solved.unfilled_slots:
        slot = db.get(RosterSlot, int(row["roster_slot_id"]))
        assert slot is not None
        assert slot.shift_template is not None
        assert slot.shift_template.code == "bd24"
        hole_dates.append(slot.slot_date.isoformat())
        codes = set(row["binding_constraints"])
        assert "ROSTER_CONSTRAINT_TEAM_MEMBER_PROPERTIES" in codes
        assert "ROSTER_TEMPLATE_NO_GO_CONFLICT" in codes
    assert sorted(hole_dates) == expected_holes


def test_objective_components_reported_without_nogo(db):
    result = seed_solver_fixture(db, profile="comfortable", **SPIKE_SEED)
    solved = _solve(db, result)
    assert "unfilled" in solved.objective_breakdown
    assert "duty_count" in solved.objective_breakdown
    assert "fairness" in solved.objective_breakdown
    assert "nogo" not in solved.objective_breakdown
    assert "no_go" not in solved.objective_breakdown
    assert "ROSTER_TEMPLATE_NO_GO_CONFLICT" not in solved.objective_breakdown


def test_resolve_solver_objective_weights_prefers_run_parameters():
    org = SimpleNamespace(solver_objective_weights={"unfilled": 10000, "duty_count": 250})
    overridden = resolve_solver_objective_weights(
        org,
        {"objective_weights": {"unfilled": 42}},
    )
    assert overridden.unfilled == 42
    assert overridden.duty_count == 250
    defaulted = resolve_solver_objective_weights(org, {"overwrite_existing": False})
    assert defaulted.unfilled == 10000
    assert defaulted.duty_count == 250


def test_tier_b_rules_supported_and_documentation_remains_post_check(db):
    result = seed_solver_fixture(db, profile="arbzg", **SPIKE_SEED)
    period = db.get(PlanningPeriod, result.target_period_id)
    assert period is not None
    start, end = planning_window(period)
    rules = resolve_active_rules(result.organization_id, start, end, db=db)
    supported = cpsat_supported_codes(rules)
    assert supported >= TIER_B_CODES
    assert "WORKTIME_DOCUMENTATION_GAP" not in supported
    solved = _solve(db, result, overwrite_existing=True)
    found = {row["code"] for row in solved.post_check_findings}
    assert "WORKTIME_DOCUMENTATION_GAP" in found


def test_arbzg_overwrite_eliminates_rest_violations_and_protects_weekly_cap(db):
    result = seed_solver_fixture(db, profile="arbzg", **SPIKE_SEED)
    solved = _solve(db, result, overwrite_existing=True)
    slot_count = len(
        list_solver_target_slots(
            db,
            planning_period_id=result.target_period_id,
            shift_group_id=result.shift_group_ids[0],
            organization_id=result.organization_id,
        )
    )
    assert len(solved.proposed_assignments) == slot_count
    assert solved.unfilled_slots == []
    codes = {row["code"] for row in solved.post_check_findings}
    assert "WORKTIME_MIN_REST" not in codes
    assert "WORKTIME_REST_COMPENSATION_PENDING" not in codes
    assert "WORKTIME_REST_AFTER_LONG_DUTY" not in codes
    over_id = result.member_ids[1]
    under_id = result.member_ids[2]
    weekly_findings = [
        row for row in solved.post_check_findings if row["code"] == "WORKTIME_WEEKLY_AVERAGE"
    ]
    assert {row["team_member_id"] for row in weekly_findings} == {over_id}
    assert under_id not in {row["team_member_id"] for row in weekly_findings}
    over_slots = [
        db.get(RosterSlot, int(row["roster_slot_id"]))
        for row in solved.proposed_assignments
        if int(row["team_member_id"]) == over_id
    ]
    assert all(
        slot is not None and slot.shift_template is not None and slot.shift_template.category == "rufdienst"
        for slot in over_slots
    )


def test_arbzg_preserve_existing_stays_feasible_with_no_new_rest_violations(db):
    result = seed_solver_fixture(db, profile="arbzg", **SPIKE_SEED)
    planted = {
        row.roster_slot_id: row.team_member_id
        for row in list_roster_slot_assignments(db, planning_period_id=result.target_period_id)
    }
    assert planted
    solved = _solve(db, result, overwrite_existing=False)
    proposed_map = {
        int(row["roster_slot_id"]): int(row["team_member_id"])
        for row in solved.proposed_assignments
    }
    assert solved.unfilled_slots == []
    for slot_id, member_id in planted.items():
        assert proposed_map[slot_id] == member_id
    for finding in solved.post_check_findings:
        if finding["code"] not in ("WORKTIME_MIN_REST", "WORKTIME_REST_AFTER_LONG_DUTY"):
            continue
        details = finding.get("details") or {}
        assert int(details["roster_slot_id"]) in planted


def test_arbzg_two_runs_produce_identical_roster(db):
    result = seed_solver_fixture(db, profile="arbzg", **SPIKE_SEED)
    first = _solve(db, result, random_seed=1, overwrite_existing=True)
    second = _solve(db, result, random_seed=1, overwrite_existing=True)

    def assignment_key(row: dict) -> tuple[int, int]:
        return int(row["roster_slot_id"]), int(row["team_member_id"])

    assert sorted(first.proposed_assignments, key=assignment_key) == sorted(
        second.proposed_assignments, key=assignment_key
    )
    assert first.unfilled_slots == second.unfilled_slots


def _synthetic_slot(
    *,
    slot_id: int,
    slot_date: date,
    starts_at: datetime,
    ends_at: datetime,
    category: str = "bereitschaftsdienst",
) -> SimpleNamespace:
    template = SimpleNamespace(id=slot_id, category=category, valuation_override=None)
    return SimpleNamespace(
        id=slot_id,
        slot_date=slot_date,
        starts_at=starts_at,
        ends_at=ends_at,
        day_class="weekday",
        shift_template_id=slot_id,
        shift_template=template,
        shift_variant_id=slot_id,
        shift_variant=None,
        label=f"slot-{slot_id}",
    )


def _synthetic_state(
    *,
    start_date: date,
    end_date: date,
    member_ids: list[int],
    slots: list[SimpleNamespace],
    assignments: list[SimpleNamespace] | None = None,
    time_entries_by_member_id: dict[int, tuple[object, ...]] | None = None,
    employment_periods_by_member_id: dict[int, tuple[object, ...]] | None = None,
    statutory_minutes_by_member_date: dict[tuple[int, date], int] | None = None,
) -> PlanState:
    assignment_rows = list(assignments or ())
    return PlanState(
        organization_id=1,
        start_date=start_date,
        end_date=end_date,
        load_start=start_date - timedelta(days=2),
        load_end=end_date + timedelta(days=2),
        shift_group_id=1,
        members_by_id=frozen_mapping({mid: SimpleNamespace(id=mid) for mid in member_ids}),
        slots_by_id=frozen_mapping({slot.id: slot for slot in slots}),
        slots_by_date=index_slots_by_date(slots),
        assignments_by_id=frozen_mapping({row.id: row for row in assignment_rows}),
        assignments_by_slot_id=frozen_mapping({row.roster_slot_id: row for row in assignment_rows}),
        assignments_by_member_id=index_assignments_by_member(assignment_rows),
        cells_by_member_date_group=frozen_mapping({}),
        day_status_by_code=frozen_mapping({}),
        patterns_by_member_id=frozen_mapping({}),
        property_values_by_member_id=frozen_mapping({}),
        property_definitions_by_id=frozen_mapping({}),
        shift_intents=(),
        time_entries_by_member_id=frozen_mapping(time_entries_by_member_id or {}),
        employment_periods_by_member_id=frozen_mapping(employment_periods_by_member_id or {}),
        statutory_minutes_by_member_date=frozen_mapping(statutory_minutes_by_member_date or {}),
        duty_counts_by_member_date=frozen_mapping({}),
        period_roster_member_ids=frozen_mapping({}),
        work_time_consents_by_member_id=frozen_mapping({}),
        timezone="UTC",
    )


def _solve_synthetic_rule(
    rule,
    *,
    state: PlanState,
    target_slots: list[SimpleNamespace],
    eligible_by_slot: dict[int, set[int]],
    constant_assignments: dict[int, int] | None = None,
) -> tuple[int, dict[int, int | None], dict[str, int]]:
    ctx = SolverCpSatContext(
        state=state,
        target_slots=target_slots,
        weights=SolverObjectiveWeights(),
        fixed_assignments={},
        constant_assignments=constant_assignments or {},
        eligible_by_slot=eligible_by_slot,
        fairness_duty_cost={},
    )
    create_decision_variables(ctx)
    ctx.phase = "constrain"
    rule.to_cpsat(ctx, ctx.variables, state)
    apply_objective(ctx)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 1
    status = solver.Solve(ctx.cp_model)
    assigned: dict[int, int | None] = {}
    for slot in target_slots:
        chosen = None
        for member_id in sorted(eligible_by_slot[slot.id]):
            var = ctx.var(slot.id, member_id)
            if var is not None and solver.Value(var) == 1:
                chosen = member_id
                break
        assigned[slot.id] = chosen
    breakdown = {name: int(solver.Value(term)) for name, term in ctx.objective_terms.items()}
    return status, assigned, breakdown


def test_min_rest_period_to_cpsat_rufdienst_call_out_and_severities():
    prev_ruf = _synthetic_slot(
        slot_id=1,
        slot_date=date(2026, 9, 30),
        starts_at=datetime(2026, 9, 30, 8, 0, tzinfo=UTC),
        ends_at=datetime(2026, 10, 1, 8, 0, tzinfo=UTC),
        category="rufdienst",
    )
    target_morning = _synthetic_slot(
        slot_id=2,
        slot_date=date(2026, 10, 1),
        starts_at=datetime(2026, 10, 1, 9, 0, tzinfo=UTC),
        ends_at=datetime(2026, 10, 1, 17, 0, tzinfo=UTC),
        category="other",
    )
    call_out = SimpleNamespace(
        kind="call_out",
        roster_slot_id=1,
        started_at=datetime(2026, 10, 1, 1, 0, tzinfo=UTC),
        ended_at=datetime(2026, 10, 1, 3, 0, tzinfo=UTC),
    )
    state_no_callout = _synthetic_state(
        start_date=date(2026, 10, 1),
        end_date=date(2026, 10, 31),
        member_ids=[1],
        slots=[prev_ruf, target_morning],
    )
    error_rule = MinRestPeriodRule(
        WorkTimeRuleMinRestPeriod(
            severity="error",
            hours=Decimal("11"),
            reducible_to_hours=Decimal("10"),
            compensation_window_days=31,
            call_out_handling="interrupt",
        )
    )
    status, assigned, _ = _solve_synthetic_rule(
        error_rule,
        state=state_no_callout,
        target_slots=[target_morning],
        eligible_by_slot={2: {1}},
        constant_assignments={1: 1},
    )
    assert status == cp_model.OPTIMAL
    assert assigned[2] == 1

    state_with_callout = _synthetic_state(
        start_date=date(2026, 10, 1),
        end_date=date(2026, 10, 31),
        member_ids=[1],
        slots=[prev_ruf, target_morning],
        time_entries_by_member_id={1: (call_out,)},
    )
    status, assigned, _ = _solve_synthetic_rule(
        error_rule,
        state=state_with_callout,
        target_slots=[target_morning],
        eligible_by_slot={2: {1}},
        constant_assignments={1: 1},
    )
    assert status == cp_model.OPTIMAL
    assert assigned[2] is None

    ignore_rule = MinRestPeriodRule(
        WorkTimeRuleMinRestPeriod(
            severity="error",
            hours=Decimal("11"),
            reducible_to_hours=None,
            compensation_window_days=31,
            call_out_handling="ignore",
        )
    )
    _, assigned, _ = _solve_synthetic_rule(
        ignore_rule,
        state=state_with_callout,
        target_slots=[target_morning],
        eligible_by_slot={2: {1}},
        constant_assignments={1: 1},
    )
    assert assigned[2] == 1

    warning_rule = MinRestPeriodRule(
        WorkTimeRuleMinRestPeriod(
            severity="warning",
            hours=Decimal("11"),
            reducible_to_hours=None,
            compensation_window_days=31,
            call_out_handling="interrupt",
        )
    )
    _, assigned, breakdown = _solve_synthetic_rule(
        warning_rule,
        state=state_with_callout,
        target_slots=[target_morning],
        eligible_by_slot={2: {1}},
        constant_assignments={1: 1},
    )
    assert assigned[2] == 1
    assert breakdown["WORKTIME_MIN_REST"] == SolverObjectiveWeights().pair_warning

    info_rule = MinRestPeriodRule(
        WorkTimeRuleMinRestPeriod(
            severity="info",
            hours=Decimal("11"),
            reducible_to_hours=None,
            compensation_window_days=31,
            call_out_handling="interrupt",
        )
    )
    _, assigned, breakdown = _solve_synthetic_rule(
        info_rule,
        state=state_with_callout,
        target_slots=[target_morning],
        eligible_by_slot={2: {1}},
        constant_assignments={1: 1},
    )
    assert assigned[2] == 1
    assert "WORKTIME_MIN_REST" not in breakdown


def test_rest_after_long_duty_to_cpsat_long_short_rufdienst_and_warning():
    long_prev = _synthetic_slot(
        slot_id=1,
        slot_date=date(2026, 9, 30),
        starts_at=datetime(2026, 9, 30, 8, 0, tzinfo=UTC),
        ends_at=datetime(2026, 10, 1, 8, 0, tzinfo=UTC),
        category="rufdienst",
    )
    short_prev = _synthetic_slot(
        slot_id=2,
        slot_date=date(2026, 9, 30),
        starts_at=datetime(2026, 9, 30, 22, 0, tzinfo=UTC),
        ends_at=datetime(2026, 10, 1, 8, 0, tzinfo=UTC),
        category="other",
    )
    next_soon = _synthetic_slot(
        slot_id=3,
        slot_date=date(2026, 10, 1),
        starts_at=datetime(2026, 10, 1, 12, 0, tzinfo=UTC),
        ends_at=datetime(2026, 10, 1, 20, 0, tzinfo=UTC),
        category="other",
    )
    next_ok = _synthetic_slot(
        slot_id=4,
        slot_date=date(2026, 10, 1),
        starts_at=datetime(2026, 10, 1, 19, 0, tzinfo=UTC),
        ends_at=datetime(2026, 10, 2, 3, 0, tzinfo=UTC),
        category="other",
    )
    state = _synthetic_state(
        start_date=date(2026, 10, 1),
        end_date=date(2026, 10, 31),
        member_ids=[1, 2],
        slots=[long_prev, short_prev, next_soon, next_ok],
    )
    error_rule = RestAfterLongDutyRule(
        WorkTimeRuleRestAfterLongDuty(
            severity="error",
            trigger_hours=Decimal("12"),
            mandatory_rest_hours=Decimal("11"),
        )
    )
    status, assigned, _ = _solve_synthetic_rule(
        error_rule,
        state=state,
        target_slots=[next_soon, next_ok],
        eligible_by_slot={3: {1, 2}, 4: {1}},
        constant_assignments={1: 1, 2: 2},
    )
    assert status == cp_model.OPTIMAL
    assert assigned[3] == 2
    assert assigned[4] == 1

    warning_rule = RestAfterLongDutyRule(
        WorkTimeRuleRestAfterLongDuty(
            severity="warning",
            trigger_hours=Decimal("12"),
            mandatory_rest_hours=Decimal("11"),
        )
    )
    _, assigned, breakdown = _solve_synthetic_rule(
        warning_rule,
        state=state,
        target_slots=[next_soon],
        eligible_by_slot={3: {1}},
        constant_assignments={1: 1},
    )
    assert assigned[3] == 1
    assert breakdown["WORKTIME_REST_AFTER_LONG_DUTY"] == SolverObjectiveWeights().pair_warning


def test_weekly_average_cap_to_cpsat_statutory_not_tariff_exact_boundary_and_history_over_cap():
    contract_group = SimpleNamespace(
        category_rules=[
            {
                "category": "bereitschaftsdienst",
                "counts_toward_contract": True,
                "credit_mode": "factor",
                "credit_factor": "0.60",
                "holiday_credit_bonus": "0",
                "statutory_factor": "1",
                "call_outs_count_as_work": False,
            }
        ]
    )
    employment = SimpleNamespace(
        start_date=date(2026, 1, 1),
        end_date=None,
        employment_percentage=100,
        contract_group=contract_group,
    )
    bd_slot = _synthetic_slot(
        slot_id=10,
        slot_date=date(2026, 10, 5),
        starts_at=datetime(2026, 10, 5, 8, 0, tzinfo=UTC),
        ends_at=datetime(2026, 10, 6, 8, 0, tzinfo=UTC),
        category="bereitschaftsdienst",
    )
    days = (date(2026, 10, 31) - date(2026, 4, 30)).days + 1
    max_total = ((2 * 48 * 60 + 1) * days - 1) // 14
    state = _synthetic_state(
        start_date=date(2026, 10, 1),
        end_date=date(2026, 10, 31),
        member_ids=[1, 2, 3],
        slots=[bd_slot],
        employment_periods_by_member_id={1: (employment,), 2: (employment,), 3: (employment,)},
        statutory_minutes_by_member_date={
            (1, date(2026, 5, 1)): max_total - 1000,
            (2, date(2026, 5, 1)): max_total - 1440,
            (3, date(2026, 5, 1)): max_total + 500,
        },
    )
    error_rule = WeeklyAverageCapRule(
        WorkTimeRuleWeeklyAverageCap(
            severity="error",
            hours=Decimal("48"),
            reference_period_months=6,
        )
    )
    status, assigned, _ = _solve_synthetic_rule(
        error_rule,
        state=state,
        target_slots=[bd_slot],
        eligible_by_slot={10: {1, 2, 3}},
    )
    assert status == cp_model.OPTIMAL
    assert assigned[10] == 2

    status_over, assigned_over, _ = _solve_synthetic_rule(
        error_rule,
        state=state,
        target_slots=[bd_slot],
        eligible_by_slot={10: {1, 3}},
    )
    assert status_over == cp_model.OPTIMAL
    assert assigned_over[10] is None

    assignment = SimpleNamespace(id=1, roster_slot_id=10, team_member_id=2, roster_slot=bd_slot)
    state_assigned = _synthetic_state(
        start_date=date(2026, 10, 1),
        end_date=date(2026, 10, 31),
        member_ids=[2],
        slots=[bd_slot],
        assignments=[assignment],
        employment_periods_by_member_id={2: (employment,)},
        statutory_minutes_by_member_date={(2, date(2026, 5, 1)): max_total - 1440},
    )
    assert error_rule.evaluate(state_assigned) == []
