from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.db.session import SessionLocal
from app.models import (
    OrganizationHoliday,
    OrganizationJoinRequest,
    PlanningPeriod,
    RosterSlot,
    RosterSlotAssignment,
    ShiftSwapRequest,
    TeamMember,
    TimeEntry,
)
from app.schemas import DutyActivityCreate, OrganizationHolidayCreate
from app.scripts.seed_e2e import (
    E2E_ADMIN_EMAIL,
    E2E_MONTH,
    E2E_YEAR,
    E2ESeedPasswordError,
    E2ESeedResult,
    _upsert_user,
    seed_e2e,
)
from app.services.authz import ROLE_ADMIN, ROLE_APPLICANT
from app.services.duty_activity import DUTY_ACTIVITY_KINDS, record_duty_activity, slot_span
from app.services.duty_activity_privacy import acknowledge_duty_activity_purpose
from app.services.join_requests import STATUS_PENDING, create_pending_join_request
from app.services.organization_holidays import create_organization_holiday
from app.services.organizations import create_organization_record, get_organization_by_slug
from app.services.shift_swaps import (
    SWAP_KIND_DIRECT,
    SWAP_KIND_GIVEAWAY,
    SWAP_STATUS_ACCEPTED,
    SWAP_STATUS_OPEN,
)
from app.services.solver_fixture import SolverFixtureError, SolverFixtureSafetyError

DOCS_ACTOR = "seed_docs"
DOCS_SOURCE = "script"
DOCS_HOLIDAY_DATE = date(E2E_YEAR, E2E_MONTH, 30)
DOCS_HOLIDAY_LABEL = "Klinik-Brückentag"
DOCS_APPLICANT_EMAIL = "docs-applicant@example.com"
DOCS_APPLICANT_FIRST_NAME = "Clara"
DOCS_APPLICANT_LAST_NAME = "Neumann"
DOCS_APPLICANT_MESSAGE = "Rotation in der Anästhesie ab November"
DOCS_SECONDARY_ORG_SLUG = "zentrale-notaufnahme"
DOCS_SECONDARY_ORG_NAME = "Zentrale Notaufnahme"


@dataclass(frozen=True)
class DocsSeedResult:
    base: E2ESeedResult
    history_period_id: int
    holiday_id: int
    join_request_id: int
    duty_activity_entry_id: int
    open_swap_id: int
    accepted_swap_id: int
    secondary_organization_id: int


def seed_docs(db: Session, *, password: str) -> DocsSeedResult:
    base = seed_e2e(db, password=password)
    history_period = _latest_history_period(db, base.organization_id)
    holiday = _ensure_holiday(db, base.organization_id)
    join_request = _ensure_join_request(db, base.organization_id, password=password)
    secondary_org_id = _ensure_secondary_organization(db, password=password)
    duty_entry = _ensure_duty_activity(
        db,
        organization_id=base.organization_id,
        history_period_id=history_period.id,
        team_member_id=base.linked_team_member_id,
    )
    open_swap, accepted_swap = _ensure_swaps(
        db,
        organization_id=base.organization_id,
        history_period_id=history_period.id,
        shift_group_id=base.shift_group_id,
        linked_team_member_id=base.linked_team_member_id,
    )
    return DocsSeedResult(
        base=base,
        history_period_id=history_period.id,
        holiday_id=holiday.id,
        join_request_id=join_request.id,
        duty_activity_entry_id=duty_entry.id,
        open_swap_id=open_swap.id,
        accepted_swap_id=accepted_swap.id,
        secondary_organization_id=secondary_org_id,
    )


def _latest_history_period(db: Session, organization_id: int) -> PlanningPeriod:
    period = db.scalar(
        select(PlanningPeriod)
        .where(
            PlanningPeriod.organization_id == organization_id,
            (PlanningPeriod.year < E2E_YEAR)
            | ((PlanningPeriod.year == E2E_YEAR) & (PlanningPeriod.month < E2E_MONTH)),
        )
        .order_by(PlanningPeriod.year.desc(), PlanningPeriod.month.desc())
        .limit(1)
    )
    if period is None:
        raise SolverFixtureError("No published history planning period found")
    return period


def _ensure_holiday(db: Session, organization_id: int) -> OrganizationHoliday:
    existing = db.scalar(
        select(OrganizationHoliday).where(
            OrganizationHoliday.organization_id == organization_id,
            OrganizationHoliday.holiday_date == DOCS_HOLIDAY_DATE,
        )
    )
    if existing is not None:
        return existing
    row, _ = create_organization_holiday(
        db,
        OrganizationHolidayCreate(holiday_date=DOCS_HOLIDAY_DATE, label=DOCS_HOLIDAY_LABEL),
        organization_id=organization_id,
        actor=DOCS_ACTOR,
        source=DOCS_SOURCE,
    )
    return row


def _ensure_join_request(
    db: Session,
    organization_id: int,
    *,
    password: str,
) -> OrganizationJoinRequest:
    applicant = _upsert_user(
        db,
        email=DOCS_APPLICANT_EMAIL,
        password=password,
        organization_id=organization_id,
        role=ROLE_APPLICANT,
    )
    existing = db.scalar(
        select(OrganizationJoinRequest).where(
            OrganizationJoinRequest.organization_id == organization_id,
            OrganizationJoinRequest.requester_user_id == applicant.id,
            OrganizationJoinRequest.status == STATUS_PENDING,
        )
    )
    if existing is not None:
        return existing
    row = create_pending_join_request(
        db,
        organization_id=organization_id,
        requester_user_id=applicant.id,
        first_name=DOCS_APPLICANT_FIRST_NAME,
        last_name=DOCS_APPLICANT_LAST_NAME,
        message=DOCS_APPLICANT_MESSAGE,
    )
    db.commit()
    db.refresh(row)
    return row


def _ensure_duty_activity(
    db: Session,
    *,
    organization_id: int,
    history_period_id: int,
    team_member_id: int,
) -> TimeEntry:
    member = db.get(TeamMember, team_member_id)
    if member is None:
        raise SolverFixtureError(f"Team member {team_member_id} not found")
    acknowledge_duty_activity_purpose(db, member, actor=DOCS_ACTOR, source=DOCS_SOURCE)
    existing = db.scalar(
        select(TimeEntry)
        .join(RosterSlot, RosterSlot.id == TimeEntry.roster_slot_id)
        .where(
            TimeEntry.organization_id == organization_id,
            TimeEntry.team_member_id == team_member_id,
            TimeEntry.kind.in_(DUTY_ACTIVITY_KINDS),
            RosterSlot.planning_period_id == history_period_id,
        )
        .order_by(TimeEntry.id.asc())
        .limit(1)
    )
    if existing is not None:
        return existing
    slot = db.scalar(
        select(RosterSlot)
        .options(joinedload(RosterSlot.shift_template))
        .join(RosterSlotAssignment, RosterSlotAssignment.roster_slot_id == RosterSlot.id)
        .where(
            RosterSlot.planning_period_id == history_period_id,
            RosterSlotAssignment.team_member_id == team_member_id,
        )
        .order_by(RosterSlot.slot_date.asc(), RosterSlot.id.asc())
        .limit(1)
    )
    if slot is None:
        raise SolverFixtureError("No assigned history slot found for linked team member")
    starts_at, ends_at = slot_span(slot)
    episode_start = starts_at + timedelta(hours=1)
    episode_end = min(ends_at, episode_start + timedelta(hours=2))
    if episode_end <= episode_start:
        episode_start = starts_at
        episode_end = ends_at
    category = slot.shift_template.category if slot.shift_template is not None else None
    kind = "call_out" if category == "rufdienst" else "in_duty_activity"
    return record_duty_activity(
        db,
        DutyActivityCreate(
            roster_slot_id=slot.id,
            kind=kind,
            started_at=episode_start,
            ended_at=episode_end,
            notes="Emergency OR induction",
        ),
        organization_id=organization_id,
        team_member_id=team_member_id,
        actor=DOCS_ACTOR,
        source=DOCS_SOURCE,
    )


def _ensure_swaps(
    db: Session,
    *,
    organization_id: int,
    history_period_id: int,
    shift_group_id: int,
    linked_team_member_id: int,
) -> tuple[ShiftSwapRequest, ShiftSwapRequest]:
    existing_open = db.scalar(
        select(ShiftSwapRequest)
        .where(
            ShiftSwapRequest.organization_id == organization_id,
            ShiftSwapRequest.planning_period_id == history_period_id,
            ShiftSwapRequest.shift_group_id == shift_group_id,
            ShiftSwapRequest.kind == SWAP_KIND_GIVEAWAY,
            ShiftSwapRequest.status == SWAP_STATUS_OPEN,
        )
        .order_by(ShiftSwapRequest.id.asc())
        .limit(1)
    )
    existing_accepted = db.scalar(
        select(ShiftSwapRequest)
        .where(
            ShiftSwapRequest.organization_id == organization_id,
            ShiftSwapRequest.planning_period_id == history_period_id,
            ShiftSwapRequest.shift_group_id == shift_group_id,
            ShiftSwapRequest.kind == SWAP_KIND_DIRECT,
            ShiftSwapRequest.status == SWAP_STATUS_ACCEPTED,
        )
        .order_by(ShiftSwapRequest.id.asc())
        .limit(1)
    )
    if existing_open is not None and existing_accepted is not None:
        return existing_open, existing_accepted

    assignments = list(
        db.execute(
            select(RosterSlot, RosterSlotAssignment)
            .join(RosterSlotAssignment, RosterSlotAssignment.roster_slot_id == RosterSlot.id)
            .where(RosterSlot.planning_period_id == history_period_id)
            .order_by(RosterSlot.slot_date.desc(), RosterSlot.id.desc())
        ).all()
    )
    if not assignments:
        raise SolverFixtureError("No assigned history slots found for docs swaps")

    used_slot_ids: set[int] = set()
    if existing_open is not None:
        used_slot_ids.add(existing_open.offered_slot_id)
    if existing_accepted is not None:
        used_slot_ids.add(existing_accepted.offered_slot_id)

    if existing_open is None:
        giveaway_pair = next(
            (
                (slot, assignment)
                for slot, assignment in assignments
                if assignment.team_member_id != linked_team_member_id
                and slot.id not in used_slot_ids
            ),
            None,
        )
        if giveaway_pair is None:
            raise SolverFixtureError("No colleague slot available for docs giveaway swap")
        giveaway_slot, giveaway_assignment = giveaway_pair
        used_slot_ids.add(giveaway_slot.id)
        existing_open = ShiftSwapRequest(
            organization_id=organization_id,
            planning_period_id=history_period_id,
            shift_group_id=shift_group_id,
            kind=SWAP_KIND_GIVEAWAY,
            status=SWAP_STATUS_OPEN,
            offered_by_team_member_id=giveaway_assignment.team_member_id,
            offered_slot_id=giveaway_slot.id,
            warning_findings=[],
        )
        db.add(existing_open)

    if existing_accepted is None:
        member_pair = next(
            (
                (slot, assignment)
                for slot, assignment in assignments
                if assignment.team_member_id == linked_team_member_id
                and slot.id not in used_slot_ids
            ),
            None,
        )
        colleague_pair = next(
            (
                (slot, assignment)
                for slot, assignment in assignments
                if assignment.team_member_id != linked_team_member_id
                and slot.id not in used_slot_ids
            ),
            None,
        )
        if member_pair is None or colleague_pair is None:
            raise SolverFixtureError("Not enough assigned slots for docs direct swap")
        member_slot, member_assignment = member_pair
        colleague_slot, colleague_assignment = colleague_pair
        existing_accepted = ShiftSwapRequest(
            organization_id=organization_id,
            planning_period_id=history_period_id,
            shift_group_id=shift_group_id,
            kind=SWAP_KIND_DIRECT,
            status=SWAP_STATUS_ACCEPTED,
            offered_by_team_member_id=member_assignment.team_member_id,
            offered_slot_id=member_slot.id,
            target_team_member_id=colleague_assignment.team_member_id,
            counterparty_slot_id=colleague_slot.id,
            warning_findings=[],
        )
        db.add(existing_accepted)

    db.commit()
    db.refresh(existing_open)
    db.refresh(existing_accepted)
    return existing_open, existing_accepted


def _ensure_secondary_organization(db: Session, *, password: str) -> int:
    org = get_organization_by_slug(db, DOCS_SECONDARY_ORG_SLUG)
    if org is not None and org.id == settings.default_organization_id:
        raise SolverFixtureSafetyError("Refusing to write into DEFAULT_ORGANIZATION_ID")
    if org is None:
        org = create_organization_record(
            db,
            name=DOCS_SECONDARY_ORG_NAME,
            slug=DOCS_SECONDARY_ORG_SLUG,
        )
        db.flush()
        if org.id == settings.default_organization_id:
            raise SolverFixtureSafetyError("Refusing to write into DEFAULT_ORGANIZATION_ID")
    _upsert_user(
        db,
        email=E2E_ADMIN_EMAIL,
        password=password,
        organization_id=org.id,
        role=ROLE_ADMIN,
    )
    db.commit()
    return org.id


def main() -> None:
    password = os.environ.get("E2E_SEED_PASSWORD", "").strip()
    if not password:
        print("E2E_SEED_PASSWORD is required", file=sys.stderr)
        raise SystemExit(2)
    try:
        with SessionLocal() as db:
            result = seed_docs(db, password=password)
    except SolverFixtureSafetyError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2) from exc
    except (SolverFixtureError, E2ESeedPasswordError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1) from exc
    print(
        f"Seeded docs overlay for {result.base.organization_slug} "
        f"holiday {result.holiday_id} join_request {result.join_request_id} "
        f"duty_activity {result.duty_activity_entry_id} "
        f"swaps {result.open_swap_id},{result.accepted_swap_id}"
    )


if __name__ == "__main__":
    main()
