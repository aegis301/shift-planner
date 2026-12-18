import json
import os
from contextlib import contextmanager
from datetime import UTC, date, datetime, time
from typing import Any

from fastmcp import FastMCP
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import SessionLocal
from app.models import Organization, ShiftGroup, User
from app.schemas import (
    ContractGroupCreate,
    ContractGroupUpdate,
    DutyActivityAccessPolicyUpdate,
    DutyActivityCreate,
    DutyActivityUpdate,
    EmploymentPeriodWrite,
    FairnessPolicyUpdate,
    OrganizationHolidayCreate,
    OrganizationHolidayRead,
    OrganizationHolidayUpdate,
    OrganizationReadForAdmin,
    PlanningCellBulkUpsert,
    PlanningCellUpsert,
    PlanningPeriodCreate,
    PlanningShiftIntentBulkUpsert,
    PlanningShiftIntentUpsert,
    RosterSlotAssignmentClear,
    RosterSlotAssignmentUpsert,
    ShiftGroupCreate,
    ShiftGroupMembershipWrite,
    ShiftSwapRequestCreate,
    ShiftTemplateCreate,
    ShiftTemplateUpdate,
    ShiftVariantCreate,
    ShiftVariantUpdate,
    SolverRunCreate,
    TeamMemberCreate,
    TeamMemberPeriodNoteUpsert,
    TeamMemberPlanningPatternsReplace,
    TeamMemberPlanningPatternUpsertItem,
    TeamMemberPropertyDefinitionCreate,
    TeamMemberPropertyDefinitionUpdate,
    TeamMemberPropertyMatrixFilter,
    TeamMemberPropertyValuesReplace,
    TeamMemberPropertyValueUpsertItem,
    TimeAccountOpeningUpsert,
    TimeEntryCreate,
    TimeEntryDeriveRequest,
    TimeEntryUpdate,
    WorkTimeConsentCreate,
    WorkTimeConsentRevoke,
    WorkTimeRuleSetCreate,
    WorkTimeRuleSetUpdate,
)
from app.schemas.domain import TeamMemberPropertyDefinitionRead
from app.services.authz import ROLE_ADMIN
from app.services.compliance_report import build_compliance_report
from app.services.contract_groups import (
    contract_group_to_read,
    create_contract_group,
    delete_contract_group,
    ensure_default_contract_group,
    list_contract_groups,
    update_contract_group,
)
from app.services.duty_activity import (
    duty_activity_to_read,
    record_duty_activity,
    update_duty_activity,
)
from app.services.duty_activity_privacy import (
    build_works_council_duty_rows,
    filter_duty_activity_entries,
    purge_expired_duty_activity_episodes,
    read_duty_activity_access_policy,
    update_duty_activity_access_policy,
    works_council_row_to_dict,
)
from app.services.duty_utilization import period_utilization
from app.services.employment_periods import (
    employment_period_to_read,
    get_time_account_opening,
    list_employment_periods,
    replace_employment_periods,
    time_account_opening_to_read,
    upsert_time_account_opening,
)
from app.services.fairness import (
    build_fairness_accounts,
    read_fairness_policy,
    update_fairness_policy,
)
from app.services.hours_ledger import get_hours_ledger
from app.services.matrix import (
    bulk_upsert_planning_cells,
    bulk_upsert_planning_shift_intents,
    get_planning_matrix,
    list_team_member_period_notes,
    save_team_member_period_note,
    upsert_planning_cell,
)
from app.services.member_planning_patterns import (
    list_team_member_planning_patterns,
    pattern_to_read,
    read_organization_member_pattern_policy,
    replace_team_member_planning_patterns,
)
from app.services.organization_holidays import (
    create_organization_holiday,
    delete_organization_holiday,
    list_organization_holidays,
    update_organization_holiday,
)
from app.services.organizations import update_organization_settings
from app.services.plan_versions import list_plan_versions, manual_save_plan_version
from app.services.planning import (
    create_planning_period,
    delete_planning_period,
    list_planning_periods,
    publish_shift_group_planning,
    set_shift_group_planning_to_draft,
    set_shift_group_planning_to_preliminary,
)
from app.services.planning_period_rosters import (
    PeriodRosterRefreshConfirmationRequired,
    PeriodRosterRefreshPublishedError,
    period_roster_refresh_preview_payload,
    preview_period_roster_refresh,
    refresh_period_shift_group_roster,
)
from app.services.roster_candidates import list_slot_candidates
from app.services.roster_change_sets import (
    RosterChangeInput,
    apply_roster_change_set,
    list_roster_change_sets,
    revert_roster_change_set,
)
from app.services.roster_matrix import (
    RosterSyncPublishedError,
    clear_roster_slot_assignment,
    get_roster_matrix,
    reset_roster_slots_for_period,
    sync_roster_slots_for_period,
    upsert_roster_slot_assignment,
)
from app.services.shift_groups import (
    _membership_read,
    _stint_active_on,
    create_shift_group,
    list_shift_groups,
    replace_group_shift_templates,
    replace_group_team_member_memberships,
    replace_group_team_members,
)
from app.services.notifications import (
    get_delivery_health,
    purge_expired_notifications,
)
from app.services.shift_swaps import (
    ShiftSwapConflictError,
    ShiftSwapNotFoundError,
    accept_shift_swap,
    applied_swap_to_read,
    apply_shift_swap,
    approve_shift_swap,
    claim_shift_swap,
    create_shift_swap,
    eligible_member_ids_for_request,
    expire_due_shift_swaps,
    get_shift_swap,
    list_shift_swaps,
    list_unresolved_shift_swaps,
    open_shift_swap,
    reject_shift_swap,
    shift_swap_to_read,
    warn_due_shift_swaps,
    withdraw_shift_swap,
)
from app.services.shift_templates import (
    ShiftConstraintInvalidError,
    ShiftTemplateCodeConflictError,
    create_shift_template,
    create_shift_variant,
    delete_shift_template,
    delete_shift_variant,
    list_shift_templates,
    preview_slots_for_month,
    update_shift_template,
    update_shift_variant,
)
from app.services.solver_runs import (
    SolverRunConflictError,
    SolverRunNotFoundError,
    SolverRunPublishedError,
    applied_assignments_to_read,
    apply_solver_run,
    cancel_solver_run,
    get_solver_run,
    list_solver_runs,
    queue_solver_run,
    solver_run_to_read,
)
from app.services.team_member_property_definitions import (
    create_team_member_property_definition,
    delete_team_member_property_definition,
    list_team_member_property_definitions,
    update_team_member_property_definition,
)
from app.services.team_member_property_matrix import get_team_member_property_matrix
from app.services.team_member_property_values import (
    list_property_values_for_member,
    replace_team_member_property_values,
)
from app.services.team_members import (
    create_team_member,
    delete_team_member,
    list_team_members,
    team_member_to_read,
)
from app.services.time_entries import (
    create_manual_entry,
    derive_entries,
    list_time_entries,
    time_entry_to_read,
    update_time_entry,
)
from app.services.users import admin_reset_account_password
from app.services.validation import validate_roster
from app.services.work_time_consents import (
    list_work_time_consents,
    record_work_time_consent,
    revoke_work_time_consent,
    work_time_consent_to_read,
)
from app.services.work_time_presets import (
    adopt_work_time_rule_set_preset,
    list_work_time_rule_set_presets,
    work_time_rule_set_preset_to_read,
)
from app.services.work_time_rule_sets import (
    create_work_time_rule_set,
    delete_work_time_rule_set,
    list_work_time_rule_sets,
    update_work_time_rule_set,
    work_time_rule_set_to_read,
)

mcp = FastMCP("Shift Planner")


@contextmanager
def db_session():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def require_token(token: str) -> None:
    if token != settings.mcp_admin_token:
        raise PermissionError("Invalid MCP admin token")


def mcp_reveals_duty_activity() -> bool:
    """MCP has no user, so individual duty activity episodes stay hidden unless configured."""
    return settings.mcp_duty_activity_individual_read


def mcp_organization_id() -> int:
    if settings.mcp_organization_id is not None:
        return settings.mcp_organization_id
    return settings.default_organization_id


def serialize_model(model: Any) -> dict[str, Any]:
    output: dict[str, Any] = {}
    for column in model.__table__.columns:
        value = getattr(model, column.name)
        if isinstance(value, datetime):
            aware = value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)
            value = aware.isoformat()
        elif hasattr(value, "isoformat"):
            value = value.isoformat()
        output[column.name] = value
    return output


@mcp.tool
def health() -> dict[str, str]:
    """Return MCP server health."""
    return {"status": "ok", "service": "shift-planner-mcp"}


@mcp.resource("shift-planner://organization")
def organization_resource() -> dict[str, Any]:
    """Return the MCP target organization, including its IANA time zone."""
    with db_session() as db:
        org = db.get(Organization, mcp_organization_id())
        if org is None:
            raise ValueError("Organization not found")
        return OrganizationReadForAdmin.model_validate(org).model_dump(mode="json")


@mcp.tool
def update_organization_settings_tool(
    token: str,
    name: str | None = None,
    organization_slug: str | None = None,
    timezone: str | None = None,
) -> dict[str, Any]:
    """Update organization name, code, or IANA time zone. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        org = db.get(Organization, mcp_organization_id())
        if org is None:
            raise ValueError("Organization not found")
        updated = update_organization_settings(
            db,
            org,
            name=name,
            organization_slug=organization_slug,
            timezone=timezone,
            actor="mcp",
            source="mcp",
        )
        return OrganizationReadForAdmin.model_validate(updated).model_dump(mode="json")


@mcp.resource("shift-planner://organization-holidays")
def organization_holidays_resource() -> list[dict[str, Any]]:
    """List dates the MCP target organization treats as holidays on top of the NRW calendar."""
    with db_session() as db:
        return [
            OrganizationHolidayRead.model_validate(row).model_dump(mode="json")
            for row in list_organization_holidays(db, organization_id=mcp_organization_id())
        ]


@mcp.tool
def create_organization_holiday_tool(token: str, holiday_date: date, label: str) -> dict[str, Any]:
    """Treat a date as a holiday for slot generation, holiday credit, and fairness. Existing
    unpublished months are re-planned for that day and assignees kept; `roster_sync` summarizes
    it and lists skipped published shift groups. Requires MCP admin token."""
    require_token(token)
    payload = OrganizationHolidayCreate(holiday_date=holiday_date, label=label)
    with db_session() as db:
        row, roster_sync = create_organization_holiday(
            db, payload, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
        )
        return {
            **OrganizationHolidayRead.model_validate(row).model_dump(mode="json"),
            "roster_sync": roster_sync.model_dump(mode="json"),
        }


@mcp.tool
def update_organization_holiday_tool(
    token: str,
    holiday_id: int,
    holiday_date: date | None = None,
    label: str | None = None,
) -> dict[str, Any]:
    """Move or rename an organization holiday. Moving re-plans the old and the new day in existing
    unpublished months. Requires MCP admin token."""
    require_token(token)
    payload = OrganizationHolidayUpdate(holiday_date=holiday_date, label=label)
    with db_session() as db:
        result = update_organization_holiday(
            db, holiday_id, payload, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
        )
        if result is None:
            raise ValueError("Organization holiday not found")
        row, roster_sync = result
        return {
            **OrganizationHolidayRead.model_validate(row).model_dump(mode="json"),
            "roster_sync": roster_sync.model_dump(mode="json"),
        }


@mcp.tool
def delete_organization_holiday_tool(token: str, holiday_id: int) -> dict[str, Any]:
    """Delete an organization holiday and re-plan that day in existing unpublished months.
    Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        roster_sync = delete_organization_holiday(
            db, holiday_id, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
        )
        if roster_sync is None:
            return {"deleted": False}
        return {"deleted": True, "roster_sync": roster_sync.model_dump(mode="json")}


@mcp.resource("shift-planner://team-members")
def team_members_resource() -> list[dict[str, Any]]:
    """List all team members in the default organization."""
    with db_session() as db:
        return [
            team_member_to_read(member).model_dump(mode="json")
            for member in list_team_members(db, organization_id=mcp_organization_id())
        ]


@mcp.resource("shift-planner://shift-templates")
def shift_templates_resource() -> list[dict[str, Any]]:
    """List all shift templates with variant metadata."""
    with db_session() as db:
        return [
            {
                **serialize_model(template),
                "variants": [serialize_model(variant) for variant in template.variants],
            }
            for template in list_shift_templates(db, organization_id=mcp_organization_id())
        ]


@mcp.resource("shift-planner://planning-periods")
def planning_periods_resource() -> list[dict[str, Any]]:
    """List monthly planning periods."""
    with db_session() as db:
        return [
            serialize_model(period) for period in list_planning_periods(db, organization_id=mcp_organization_id())
        ]


@mcp.resource("shift-planner://dashboard/admin")
def dashboard_admin_resource() -> dict[str, Any]:
    """Organization admin dashboard aggregates (KPIs, planning pipeline, year shift distribution)."""
    from app.services.dashboard import get_admin_dashboard

    with db_session() as db:
        return get_admin_dashboard(db, organization_id=mcp_organization_id()).model_dump(mode="json")


@mcp.resource("shift-planner://shift-groups")
def shift_groups_resource() -> list[dict[str, Any]]:
    """List shift groups with active team member ids and dated membership stints."""
    today = date.today()
    with db_session() as db:
        return [
            {
                **serialize_model(group),
                "team_member_ids": sorted(
                    {
                        link.team_member_id
                        for link in group.team_member_links
                        if _stint_active_on(link, today)
                    }
                ),
                "team_member_memberships": [
                    _membership_read(link).model_dump(mode="json") for link in group.team_member_links
                ],
                "shift_template_ids": sorted({link.shift_template_id for link in group.template_links}),
            }
            for group in list_shift_groups(db, organization_id=mcp_organization_id())
        ]


@mcp.resource("shift-planner://matrix/{planning_period_id}")
def matrix_resource(planning_period_id: int) -> dict[str, Any]:
    """Return the monthly planning matrix with days, `team_members`, and cells."""
    with db_session() as db:
        return get_planning_matrix(
            db, planning_period_id, organization_id=mcp_organization_id()
        ).model_dump(mode="json")


@mcp.resource("shift-planner://matrix/{planning_period_id}/shift-group/{shift_group_id}")
def matrix_filtered_resource(planning_period_id: int, shift_group_id: int) -> dict[str, Any]:
    """Return the planning matrix filtered to one shift group."""
    with db_session() as db:
        return get_planning_matrix(
            db, planning_period_id, organization_id=mcp_organization_id(), shift_group_id=shift_group_id
        ).model_dump(mode="json")


@mcp.resource("shift-planner://roster-matrix/{planning_period_id}")
def roster_matrix_resource(planning_period_id: int) -> dict[str, Any]:
    """Return the final roster matrix with days, shift slots, `team_members`, and assignments."""
    with db_session() as db:
        return get_roster_matrix(db, planning_period_id, organization_id=mcp_organization_id()).model_dump(
            mode="json"
        )


@mcp.resource("shift-planner://roster-matrix/{planning_period_id}/shift-group/{shift_group_id}")
def roster_matrix_filtered_resource(planning_period_id: int, shift_group_id: int) -> dict[str, Any]:
    """Return the final roster matrix filtered to one shift group."""
    with db_session() as db:
        return get_roster_matrix(
            db, planning_period_id, organization_id=mcp_organization_id(), shift_group_id=shift_group_id
        ).model_dump(mode="json")


@mcp.resource("shift-planner://period-roster/{planning_period_id}/shift-group/{shift_group_id}")
def period_roster_refresh_preview_resource(planning_period_id: int, shift_group_id: int) -> dict[str, Any]:
    """Preview who would be added or removed by refreshing this month's shift-group roster from current membership."""
    with db_session() as db:
        preview = preview_period_roster_refresh(
            db,
            planning_period_id=planning_period_id,
            organization_id=mcp_organization_id(),
            shift_group_id=shift_group_id,
        )
        return period_roster_refresh_preview_payload(preview)


@mcp.resource("shift-planner://team-member-period-notes/{planning_period_id}")
def team_member_period_notes_resource(planning_period_id: int) -> list[dict[str, Any]]:
    """Return monthly notes per team member for a planning period."""
    with db_session() as db:
        return [
            serialize_model(note)
            for note in list_team_member_period_notes(
                db, planning_period_id=planning_period_id, organization_id=mcp_organization_id()
            )
        ]


@mcp.resource("shift-planner://team-member-period-notes/{planning_period_id}/shift-group/{shift_group_id}")
def team_member_period_notes_filtered_resource(planning_period_id: int, shift_group_id: int) -> list[dict[str, Any]]:
    """Return period notes filtered to team members in a shift group."""
    with db_session() as db:
        return [
            serialize_model(note)
            for note in list_team_member_period_notes(
                db,
                planning_period_id=planning_period_id,
                organization_id=mcp_organization_id(),
                shift_group_id=shift_group_id,
            )
        ]


@mcp.resource("shift-planner://team-members/{team_member_id}/planning-patterns")
def team_member_planning_patterns_resource(team_member_id: int) -> list[dict[str, Any]]:
    """Return recurring planning patterns for one team member."""
    with db_session() as db:
        rows = list_team_member_planning_patterns(
            db, team_member_id=team_member_id, organization_id=mcp_organization_id()
        )
        return [pattern_to_read(row).model_dump(mode="json") for row in rows]


@mcp.resource("shift-planner://team-member-property-definitions")
def team_member_property_definitions_resource() -> list[dict[str, Any]]:
    """Return org-scoped team member property definitions (competency fields)."""
    with db_session() as db:
        rows = list_team_member_property_definitions(db, organization_id=mcp_organization_id())
        return [TeamMemberPropertyDefinitionRead.model_validate(row).model_dump(mode="json") for row in rows]


@mcp.resource("shift-planner://team-member-property-matrix")
def team_member_property_matrix_resource() -> dict[str, Any]:
    """Return active team members and property definitions with their values."""
    with db_session() as db:
        return get_team_member_property_matrix(
            db,
            organization_id=mcp_organization_id(),
        ).model_dump(mode="json")


@mcp.tool
def filter_team_member_property_matrix_tool(
    filters: list[dict[str, Any]],
    active_members_only: bool = True,
    active_definitions_only: bool = True,
) -> dict[str, Any]:
    """Filter team members by typed property conditions combined with AND semantics."""
    parsed_filters = [
        TeamMemberPropertyMatrixFilter.model_validate(property_filter)
        for property_filter in filters
    ]
    with db_session() as db:
        return get_team_member_property_matrix(
            db,
            organization_id=mcp_organization_id(),
            active_members_only=active_members_only,
            active_definitions_only=active_definitions_only,
            filters=parsed_filters,
        ).model_dump(mode="json")


@mcp.resource("shift-planner://team-members/{team_member_id}/property-values")
def team_member_property_values_resource(team_member_id: int) -> list[dict[str, Any]]:
    """Return property values for one team member (includes definition metadata)."""
    with db_session() as db:
        return [
            row.model_dump(mode="json")
            for row in list_property_values_for_member(
                db, team_member_id=team_member_id, organization_id=mcp_organization_id()
            )
        ]


@mcp.tool
def create_team_member_property_definition_tool(
    token: str,
    name: str,
    type: str,
    options: list[str] | None = None,
    editable_by_team_member: bool = True,
    display_order: int = 0,
    is_active: bool = True,
) -> dict[str, Any]:
    """Create a team member property definition. Types: number, date, select, multi_select, text. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        row = create_team_member_property_definition(
            db,
            TeamMemberPropertyDefinitionCreate(
                name=name,
                type=type,
                options=options or [],
                editable_by_team_member=editable_by_team_member,
                display_order=display_order,
                is_active=is_active,
            ),
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        return TeamMemberPropertyDefinitionRead.model_validate(row).model_dump(mode="json")


@mcp.tool
def update_team_member_property_definition_tool(
    token: str,
    definition_id: int,
    name: str | None = None,
    type: str | None = None,
    options: list[str] | None = None,
    editable_by_team_member: bool | None = None,
    display_order: int | None = None,
    is_active: bool | None = None,
) -> dict[str, Any]:
    """Update a team member property definition. Requires MCP admin token."""
    require_token(token)
    payload = TeamMemberPropertyDefinitionUpdate(
        name=name,
        type=type,
        options=options,
        editable_by_team_member=editable_by_team_member,
        display_order=display_order,
        is_active=is_active,
    )
    with db_session() as db:
        row = update_team_member_property_definition(
            db,
            definition_id,
            payload,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        if row is None:
            raise ValueError("Property definition not found")
        return TeamMemberPropertyDefinitionRead.model_validate(row).model_dump(mode="json")


@mcp.tool
def delete_team_member_property_definition_tool(token: str, definition_id: int) -> dict[str, bool]:
    """Deactivate or delete a property definition. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        ok = delete_team_member_property_definition(
            db,
            definition_id,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        if not ok:
            raise ValueError("Property definition not found")
        return {"deleted": True}


@mcp.tool
def replace_team_member_property_values_tool(
    token: str,
    team_member_id: int,
    values: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Replace team member property values (partial upsert by property_definition_id). Requires MCP admin token."""
    require_token(token)
    payload = TeamMemberPropertyValuesReplace(
        values=[TeamMemberPropertyValueUpsertItem.model_validate(item) for item in values]
    )
    with db_session() as db:
        rows = replace_team_member_property_values(
            db,
            team_member_id=team_member_id,
            organization_id=mcp_organization_id(),
            payload=payload,
            actor="mcp",
            source="mcp",
            allow_definition_ids=None,
        )
        return [row.model_dump(mode="json") for row in rows]


def _change_set_payload(row) -> dict[str, Any]:
    return {
        "id": row.id,
        "organization_id": row.organization_id,
        "planning_period_id": row.planning_period_id,
        "shift_group_id": row.shift_group_id,
        "status": row.status,
        "mode": row.mode,
        "source": row.source,
        "label": row.label,
        "reverts_change_set_id": row.reverts_change_set_id,
        "items": [
            {
                "id": item.id,
                "roster_slot_id": item.roster_slot_id,
                "before_team_member_id": item.before_team_member_id,
                "after_team_member_id": item.after_team_member_id,
                "outcome": item.outcome,
                "refusal_code": item.refusal_code,
                "findings": item.findings,
            }
            for item in row.items
        ],
    }


@mcp.resource("shift-planner://roster-change-sets/{planning_period_id}/shift-group/{shift_group_id}")
def roster_change_sets_resource(planning_period_id: int, shift_group_id: int) -> list[dict[str, Any]]:
    """List recent roster change sets for one planning period and shift group."""
    with db_session() as db:
        rows = list_roster_change_sets(
            db,
            planning_period_id,
            shift_group_id,
            organization_id=mcp_organization_id(),
        )
        return [_change_set_payload(row) for row in rows]


@mcp.tool
def apply_roster_change_set_tool(
    token: str,
    planning_period_id: int,
    shift_group_id: int,
    items: list[dict[str, Any]],
    mode: str = "all_or_nothing",
    label: str | None = None,
) -> dict[str, Any]:
    """Apply a roster change set. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        change_set = apply_roster_change_set(
            db,
            organization_id=mcp_organization_id(),
            planning_period_id=planning_period_id,
            shift_group_id=shift_group_id,
            items=[
                RosterChangeInput(
                    roster_slot_id=int(item["roster_slot_id"]),
                    team_member_id=item.get("team_member_id"),
                    manual_override=bool(item.get("manual_override", False)),
                    comment=item.get("comment"),
                )
                for item in items
            ],
            mode=mode,
            actor="mcp",
            source="mcp",
            created_by_user_id=None,
            label=label,
        )
        return _change_set_payload(change_set)


@mcp.tool
def revert_roster_change_set_tool(token: str, change_set_id: int) -> dict[str, Any]:
    """Revert a roster change set. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        change_set = revert_roster_change_set(
            db,
            change_set_id,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="revert",
            created_by_user_id=None,
        )
        return _change_set_payload(change_set)


@mcp.tool
def get_slot_candidates_tool(planning_period_id: int, roster_slot_id: int, shift_group_id: int) -> dict[str, Any]:
    """List who can take one roster slot, with eligibility, findings, wishes, and assignment history."""
    with db_session() as db:
        payload = list_slot_candidates(
            db,
            roster_slot_id,
            organization_id=mcp_organization_id(),
            shift_group_id=shift_group_id,
        )
        if payload.planning_period_id != planning_period_id:
            raise ValueError("Roster slot not found")
        return payload.model_dump(mode="json")


@mcp.tool
def get_validation_warnings(planning_period_id: int, shift_group_id: int | None = None) -> list[dict[str, Any]]:
    """Validate a planning period and return structured warnings (matrix, roster, no-go, duplicate day, consecutive weekends, template constraints, member planning patterns). Optionally filter to one shift group."""
    with db_session() as db:
        return [
            warning.model_dump(mode="json")
            for warning in validate_roster(
                db, planning_period_id, organization_id=mcp_organization_id(), shift_group_id=shift_group_id
            )
        ]


@mcp.tool
def create_team_member_tool(
    token: str,
    first_name: str,
    last_name: str,
    email: str,
    employment_percentage: int = 100,
    notes: str | None = None,
) -> dict[str, Any]:
    """Create a team member row. Shift-group membership is set with `set_shift_group_memberships_tool`. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        member = create_team_member(
            db,
            TeamMemberCreate(
                first_name=first_name,
                last_name=last_name,
                email=email,
                employment_percentage=employment_percentage,
                notes=notes,
            ),
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        db.refresh(member, attribute_names=["shift_group_links", "employment_periods"])
        return team_member_to_read(member).model_dump(mode="json")


@mcp.tool
def create_shift_group_tool(
    token: str,
    code: str,
    name: str,
    display_order: int = 0,
    is_active: bool = True,
) -> dict[str, Any]:
    """Create a shift group. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        group = create_shift_group(
            db,
            ShiftGroupCreate(code=code, name=name, display_order=display_order, is_active=is_active),
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        db.refresh(group, attribute_names=["team_member_links", "template_links"])
        return {
            **serialize_model(group),
            "team_member_ids": sorted({link.team_member_id for link in group.team_member_links}),
            "shift_template_ids": sorted({link.shift_template_id for link in group.template_links}),
        }


@mcp.tool
def set_shift_group_team_members_tool(token: str, shift_group_id: int, team_member_ids: list[int]) -> dict[str, Any]:
    """Replace team members assigned to a shift group. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        replace_group_team_members(
            db, shift_group_id, team_member_ids, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
        )
        match = db.get(ShiftGroup, shift_group_id)
        if match is None:
            return {"shift_group_id": shift_group_id, "team_member_ids": [], "shift_template_ids": []}
        db.refresh(match, attribute_names=["team_member_links", "template_links"])
        return {
            **serialize_model(match),
            "team_member_ids": sorted({link.team_member_id for link in match.team_member_links}),
            "shift_template_ids": sorted({link.shift_template_id for link in match.template_links}),
        }


@mcp.tool
def set_shift_group_memberships_tool(
    token: str, shift_group_id: int, memberships: list[dict[str, Any]]
) -> dict[str, Any]:
    """Replace dated shift-group memberships. Each row needs `team_member_id`, `start_date` (YYYY-MM-DD), and optional `end_date` (null = open-ended). Requires MCP admin token."""
    require_token(token)
    rows = [
        ShiftGroupMembershipWrite(
            team_member_id=int(row["team_member_id"]),
            start_date=date.fromisoformat(str(row["start_date"])),
            end_date=date.fromisoformat(str(row["end_date"])) if row.get("end_date") else None,
        )
        for row in memberships
    ]
    with db_session() as db:
        replace_group_team_member_memberships(
            db, shift_group_id, rows, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
        )
        match = db.get(ShiftGroup, shift_group_id)
        if match is None:
            return {"shift_group_id": shift_group_id, "team_member_memberships": [], "shift_template_ids": []}
        db.refresh(match, attribute_names=["team_member_links", "template_links"])
        return {
            **serialize_model(match),
            "team_member_memberships": [
                _membership_read(link).model_dump(mode="json") for link in match.team_member_links
            ],
            "shift_template_ids": sorted({link.shift_template_id for link in match.template_links}),
        }


@mcp.tool
def set_shift_group_templates_tool(token: str, shift_group_id: int, shift_template_ids: list[int]) -> dict[str, Any]:
    """Replace shift templates covered by a shift group. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        replace_group_shift_templates(
            db, shift_group_id, shift_template_ids, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
        )
        match = db.get(ShiftGroup, shift_group_id)
        if match is None:
            return {"shift_group_id": shift_group_id, "team_member_ids": [], "shift_template_ids": []}
        db.refresh(match, attribute_names=["team_member_links", "template_links"])
        return {
            **serialize_model(match),
            "team_member_ids": sorted({link.team_member_id for link in match.team_member_links}),
            "shift_template_ids": sorted({link.shift_template_id for link in match.template_links}),
        }


@mcp.tool
def delete_team_member_tool(token: str, team_member_id: int) -> dict[str, bool]:
    """Delete a team member and clear related wishes, notes, and assignments. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        return {
            "deleted": delete_team_member(
                db, team_member_id, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
            )
        }


@mcp.tool
def create_shift_template_tool(
    token: str,
    code: str,
    name: str,
    category: str = "bereitschaftsdienst",
    display_order: int = 0,
    constraints: list[dict[str, Any]] | None = None,
    valuation_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a shift template. Requires MCP admin token. Constraints may include requires_coupled_shift (paired_shift_variant_id, partner_day_offset, severity)."""
    require_token(token)
    with db_session() as db:
        try:
            template = create_shift_template(
                db,
                ShiftTemplateCreate(
                    code=code,
                    name=name,
                    category=category,  # type: ignore[arg-type]
                    display_order=display_order,
                    constraints=constraints or [],
                    valuation_override=valuation_override,
                ),
                organization_id=mcp_organization_id(),
                actor="mcp",
                source="mcp",
            )
        except ShiftConstraintInvalidError as exc:
            raise ValueError(exc.message) from exc
        except ShiftTemplateCodeConflictError as exc:
            raise ValueError(f"Shift template code already exists: {exc.code}") from exc
        return serialize_model(template)


@mcp.tool
def update_shift_template_tool(
    token: str,
    shift_template_id: int,
    code: str | None = None,
    name: str | None = None,
    category: str | None = None,
    display_order: int | None = None,
    is_active: bool | None = None,
    constraints: list[dict[str, Any]] | None = None,
    valuation_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Update a shift template. Requires MCP admin token. Constraints may include requires_coupled_shift."""
    require_token(token)
    with db_session() as db:
        try:
            payload = ShiftTemplateUpdate.model_validate(
                {
                    key: value
                    for key, value in {
                        "code": code,
                        "name": name,
                        "category": category,
                        "display_order": display_order,
                        "is_active": is_active,
                        "constraints": constraints,
                        "valuation_override": valuation_override,
                    }.items()
                    if value is not None
                }
            )
            template = update_shift_template(
                db,
                shift_template_id,
                payload,
                organization_id=mcp_organization_id(),
                actor="mcp",
                source="mcp",
            )
        except ShiftConstraintInvalidError as exc:
            raise ValueError(exc.message) from exc
        except ShiftTemplateCodeConflictError as exc:
            raise ValueError(f"Shift template code already exists: {exc.code}") from exc
        if template is None:
            raise ValueError("Shift template not found")
        return serialize_model(template)


@mcp.tool
def delete_shift_template_tool(token: str, shift_template_id: int) -> dict[str, bool]:
    """Delete a shift template, its variants, generated slots, and assignments. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        return {
            "deleted": delete_shift_template(
                db, shift_template_id, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
            )
        }


@mcp.tool
def create_shift_variant_tool(
    token: str,
    shift_template_id: int,
    label: str,
    start_day_class: str,
    starts_at: str,
    ends_at: str,
    end_day_class: str | None = None,
    start_weekdays: list[str] | None = None,
    end_weekdays: list[str] | None = None,
    include_holidays: bool = False,
    end_day_offset: int = 0,
    required_count: int = 1,
    constraints: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Create a shift template variant. Requires MCP admin token. Constraints may include requires_coupled_shift (paired variant in same org; not self)."""
    require_token(token)
    with db_session() as db:
        try:
            variant = create_shift_variant(
                db,
                shift_template_id,
                ShiftVariantCreate(
                    label=label,
                    start_day_class=start_day_class,  # type: ignore[arg-type]
                    end_day_class=end_day_class,  # type: ignore[arg-type]
                    start_weekdays=start_weekdays,  # type: ignore[arg-type]
                    end_weekdays=end_weekdays,  # type: ignore[arg-type]
                    include_holidays=include_holidays,
                    starts_at=time.fromisoformat(starts_at),
                    ends_at=time.fromisoformat(ends_at),
                    end_day_offset=end_day_offset,
                    required_count=required_count,
                    constraints=constraints or [],
                ),
                organization_id=mcp_organization_id(),
                actor="mcp",
                source="mcp",
            )
        except ShiftConstraintInvalidError as exc:
            raise ValueError(exc.message) from exc
        if variant is None:
            raise ValueError("Shift template not found")
        return serialize_model(variant)


@mcp.tool
def update_shift_variant_tool(
    token: str,
    shift_variant_id: int,
    label: str | None = None,
    start_day_class: str | None = None,
    end_day_class: str | None = None,
    start_weekdays: list[str] | None = None,
    end_weekdays: list[str] | None = None,
    include_holidays: bool | None = None,
    starts_at: str | None = None,
    ends_at: str | None = None,
    end_day_offset: int | None = None,
    required_count: int | None = None,
    constraints: list[dict[str, Any]] | None = None,
    is_active: bool | None = None,
) -> dict[str, Any]:
    """Update a shift template variant. Requires MCP admin token. Constraints may include requires_coupled_shift."""
    require_token(token)
    with db_session() as db:
        try:
            variant = update_shift_variant(
                db,
                shift_variant_id,
                ShiftVariantUpdate(
                    label=label,
                    start_day_class=start_day_class,  # type: ignore[arg-type]
                    end_day_class=end_day_class,  # type: ignore[arg-type]
                    start_weekdays=start_weekdays,  # type: ignore[arg-type]
                    end_weekdays=end_weekdays,  # type: ignore[arg-type]
                    include_holidays=include_holidays,
                    starts_at=time.fromisoformat(starts_at) if starts_at else None,
                    ends_at=time.fromisoformat(ends_at) if ends_at else None,
                    end_day_offset=end_day_offset,
                    required_count=required_count,
                    constraints=constraints,
                    is_active=is_active,
                ),
                organization_id=mcp_organization_id(),
                actor="mcp",
                source="mcp",
            )
        except ShiftConstraintInvalidError as exc:
            raise ValueError(exc.message) from exc
        if variant is None:
            raise ValueError("Shift variant not found")
        return serialize_model(variant)


@mcp.tool
def preview_shift_slots_tool(year: int, month: int) -> list[dict[str, Any]]:
    """Preview generated concrete roster slots for a month."""
    with db_session() as db:
        return [
            slot.model_dump(mode="json")
            for slot in preview_slots_for_month(
                db, year=year, month=month, organization_id=mcp_organization_id()
            )
        ]


@mcp.tool
def create_planning_period_tool(token: str, year: int, month: int) -> dict[str, Any]:
    """Create or return a monthly planning period. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        period = create_planning_period(
            db,
            PlanningPeriodCreate(year=year, month=month),
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        return serialize_model(period)


@mcp.tool
def regenerate_planning_period_roster_tool(
    token: str, planning_period_id: int, shift_group_id: int | None = None
) -> dict[str, Any]:
    """Delete roster slots and assignments for a period (optionally one shift group), then regenerate slots from current templates."""
    require_token(token)
    with db_session() as db:
        reset_roster_slots_for_period(
            db,
            planning_period_id,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
            shift_group_id=shift_group_id,
        )
        return get_roster_matrix(
            db,
            planning_period_id,
            organization_id=mcp_organization_id(),
            shift_group_id=shift_group_id,
        ).model_dump(mode="json")


@mcp.tool
def sync_planning_period_roster_tool(
    token: str, planning_period_id: int, shift_group_id: int | None = None
) -> dict[str, Any]:
    """Sync roster slots from current shift templates for a period (optionally one shift group). Adds, updates, and removes template slots while preserving assignments on unchanged slots. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        try:
            sync_result = sync_roster_slots_for_period(
                db,
                planning_period_id,
                organization_id=mcp_organization_id(),
                actor="mcp",
                source="mcp",
                shift_group_id=shift_group_id,
            )
            matrix = get_roster_matrix(
                db,
                planning_period_id,
                organization_id=mcp_organization_id(),
                shift_group_id=shift_group_id,
            )
        except RosterSyncPublishedError as exc:
            raise ValueError(str(exc)) from exc
        return {
            "sync": {
                "added_count": sync_result.added_count,
                "removed_count": sync_result.removed_count,
                "updated_count": sync_result.updated_count,
                "assignments_cleared_count": sync_result.assignments_cleared_count,
            },
            "matrix": matrix.model_dump(mode="json"),
        }


@mcp.tool
def refresh_period_roster_tool(
    token: str, planning_period_id: int, shift_group_id: int, confirm_removals: bool = False
) -> dict[str, int]:
    """Refresh one month's shift-group roster from current membership. Adds joiners and removes leavers. Requires MCP admin token. Set confirm_removals when the preview lists wishes or assignments that will be deleted."""
    require_token(token)
    with db_session() as db:
        try:
            result = refresh_period_shift_group_roster(
                db,
                planning_period_id=planning_period_id,
                organization_id=mcp_organization_id(),
                shift_group_id=shift_group_id,
                confirm_removals=confirm_removals,
            )
        except PeriodRosterRefreshPublishedError as exc:
            raise ValueError(str(exc)) from exc
        except PeriodRosterRefreshConfirmationRequired as exc:
            preview = json.dumps(period_roster_refresh_preview_payload(exc.preview))
            raise ValueError(f"PERIOD_ROSTER_CONFIRM_REMOVALS {preview}") from exc
    return {"added_count": result.added_count, "removed_count": result.removed_count}


@mcp.tool
def delete_planning_period_tool(token: str, planning_period_id: int) -> dict[str, bool]:
    """Delete a planning period and all related wishes, notes, roster slots, and assignments."""
    require_token(token)
    with db_session() as db:
        return {
            "deleted": delete_planning_period(
                db, planning_period_id, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
            )
        }


@mcp.tool
def upsert_planning_cell_tool(
    token: str,
    planning_period_id: int,
    shift_group_id: int,
    team_member_id: int,
    cell_date: str,
    status: str,
    comment: str | None = None,
) -> dict[str, Any]:
    """Set one matrix cell status/comment for a shift group. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        cell = upsert_planning_cell(
            db,
            planning_period_id,
            PlanningCellUpsert(
                team_member_id=team_member_id,
                cell_date=date.fromisoformat(cell_date),
                status=status,  # type: ignore[arg-type]
                comment=comment,
            ),
            organization_id=mcp_organization_id(),
            shift_group_id=shift_group_id,
            actor="mcp",
            source="mcp",
        )
        return serialize_model(cell)


@mcp.tool
def bulk_upsert_planning_cells_tool(
    token: str,
    planning_period_id: int,
    shift_group_id: int,
    cells: list[dict[str, Any]],
) -> dict[str, Any]:
    """Set multiple matrix cells atomically for a shift group. Requires MCP admin token. Optional expected_updated_at skips a cell that changed."""
    require_token(token)
    payload = PlanningCellBulkUpsert(
        cells=[
            PlanningCellUpsert(
                team_member_id=int(cell["team_member_id"]),
                cell_date=date.fromisoformat(str(cell["cell_date"])),
                status=str(cell["status"]),  # type: ignore[arg-type]
                comment=cell.get("comment"),
                **(
                    {"expected_updated_at": cell.get("expected_updated_at")}
                    if "expected_updated_at" in cell
                    else {}
                ),
            )
            for cell in cells
        ]
    )
    with db_session() as db:
        written, conflicts = bulk_upsert_planning_cells(
            db,
            planning_period_id,
            payload,
            organization_id=mcp_organization_id(),
            shift_group_id=shift_group_id,
            actor="mcp",
            source="mcp",
        )
        return {
            "cells": [serialize_model(cell) for cell in written],
            "conflicts": [
                {"team_member_id": member_id, "cell_date": cell_date.isoformat(), "outcome": "conflict"}
                for member_id, cell_date in conflicts
            ],
        }


@mcp.tool
def bulk_upsert_planning_shift_intents_tool(
    token: str,
    planning_period_id: int,
    intents: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Create, update, or clear per-shift-group wish/no-go rows (kind null clears). Requires MCP admin token.

    Optional `band` is `all` (default), `day` or `night`. A wish or no-go needs the template to run on
    that date, and `day`/`night` needs it to run in both bands that date.
    """
    require_token(token)
    intent_rows: list[PlanningShiftIntentUpsert] = []
    for row in intents:
        raw_kind = row.get("kind")
        kind: str | None = str(raw_kind) if raw_kind is not None else None
        intent_rows.append(
            PlanningShiftIntentUpsert(
                team_member_id=int(row["team_member_id"]),
                cell_date=date.fromisoformat(str(row["cell_date"])),
                shift_group_id=int(row["shift_group_id"]),
                shift_template_id=int(row["shift_template_id"]),
                band=str(row.get("band") or "all"),  # type: ignore[arg-type]
                kind=kind,  # type: ignore[arg-type]
            )
        )
    payload = PlanningShiftIntentBulkUpsert(intents=intent_rows)
    with db_session() as db:
        return [
            serialize_model(item)
            for item in bulk_upsert_planning_shift_intents(
                db, planning_period_id, payload, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
            )
        ]


@mcp.tool
def save_team_member_period_note_tool(
    token: str,
    planning_period_id: int,
    shift_group_id: int,
    team_member_id: int,
    summary: str | None = None,
    wishes_response_received: bool = False,
    planning_preferences: str | None = None,
    sync_planning_preferences: bool = False,
) -> dict[str, Any]:
    """Save a team member's monthly matrix note for a shift group; optionally sync permanent planning preferences on the team member. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        note = save_team_member_period_note(
            db,
            planning_period_id,
            TeamMemberPeriodNoteUpsert(
                team_member_id=team_member_id,
                summary=summary,
                wishes_response_received=wishes_response_received,
                planning_preferences=planning_preferences,
                sync_planning_preferences=sync_planning_preferences,
            ),
            organization_id=mcp_organization_id(),
            shift_group_id=shift_group_id,
            actor="mcp",
            source="mcp",
        )
        return serialize_model(note)


@mcp.tool
def publish_shift_group_planning_tool(
    token: str,
    planning_period_id: int,
    shift_group_id: int,
    major_version: int | None = None,
    minor_version: int | None = None,
    note: str | None = None,
) -> dict[str, Any]:
    """Publish the roster for one shift group in a planning month. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        row = publish_shift_group_planning(
            db,
            planning_period_id,
            shift_group_id=shift_group_id,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
            major_version=major_version,
            minor_version=minor_version,
            note=note,
        )
        return serialize_model(row)


@mcp.tool
def set_shift_group_planning_preliminary_tool(
    token: str,
    planning_period_id: int,
    shift_group_id: int,
    major_version: int | None = None,
    minor_version: int | None = None,
    note: str | None = None,
    is_major_update: bool = False,
) -> dict[str, Any]:
    """Set one shift group's plan to preliminary. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        row = set_shift_group_planning_to_preliminary(
            db,
            planning_period_id,
            shift_group_id=shift_group_id,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
            major_version=major_version,
            minor_version=minor_version,
            note=note,
            is_major_update=is_major_update,
        )
        return serialize_model(row)


@mcp.tool
def list_plan_versions_tool(token: str, planning_period_id: int, shift_group_id: int) -> dict[str, Any]:
    """List saved plan versions for a shift group. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        payload = list_plan_versions(
            db,
            planning_period_id=planning_period_id,
            shift_group_id=shift_group_id,
            organization_id=mcp_organization_id(),
        )
        return payload.model_dump()


@mcp.tool
def save_plan_version_tool(
    token: str,
    planning_period_id: int,
    shift_group_id: int,
    major_version: int | None = None,
    minor_version: int | None = None,
    note: str | None = None,
) -> dict[str, Any]:
    """Manually save a plan version snapshot while preliminary. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        version = manual_save_plan_version(
            db,
            planning_period_id=planning_period_id,
            shift_group_id=shift_group_id,
            organization_id=mcp_organization_id(),
            created_by_user_id=None,
            actor="mcp",
            source="mcp",
            major_version=major_version,
            minor_version=minor_version,
            note=note,
        )
        return serialize_model(version)


@mcp.tool
def set_shift_group_planning_draft_tool(token: str, planning_period_id: int, shift_group_id: int) -> dict[str, Any]:
    """Set one shift group's plan back to draft. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        row = set_shift_group_planning_to_draft(
            db,
            planning_period_id,
            shift_group_id=shift_group_id,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        return serialize_model(row)


@mcp.tool
def replace_team_member_planning_patterns_tool(
    token: str,
    team_member_id: int,
    patterns: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Replace recurring planning patterns for a team member (`avoid_time_window` with `windows[]`; `iso_week_cycle` with `cycle_weeks`, `on_weeks`, `anchor_iso_year`, `anchor_iso_week`, optional `wishes_weekdays`, `allow_weekend_roster`, and `off_status`; legacy `allowed_calendar_week_parity`; `recurring_weekday_status`). Avoid time window is info-only on roster. `iso_week_cycle` and parity off-status write wishes-matrix cells in draft/preliminary months. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        org = db.get(Organization, mcp_organization_id())
        if org is None:
            raise ValueError("Organization not found")
        policy = read_organization_member_pattern_policy(org)
        payload = TeamMemberPlanningPatternsReplace(
            patterns=[TeamMemberPlanningPatternUpsertItem.model_validate(item) for item in patterns]
        )
        rows = replace_team_member_planning_patterns(
            db,
            team_member_id=team_member_id,
            organization_id=mcp_organization_id(),
            payload=payload,
            policy=policy,
            actor="mcp",
            source="mcp",
        )
        return [pattern_to_read(row).model_dump(mode="json") for row in rows]


@mcp.tool
def upsert_roster_slot_assignment_tool(
    token: str,
    roster_slot_id: int,
    team_member_id: int,
    comment: str | None = None,
    manual_override: bool = False,
) -> dict[str, Any]:
    """Assign a team member (team_member_id) to one final roster slot. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        assignment = upsert_roster_slot_assignment(
            db,
            RosterSlotAssignmentUpsert(
                roster_slot_id=roster_slot_id,
                team_member_id=team_member_id,
                comment=comment,
                manual_override=manual_override,
            ),
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        return serialize_model(assignment)


@mcp.tool
def clear_roster_slot_assignment_tool(token: str, roster_slot_id: int) -> dict[str, bool]:
    """Clear one final roster slot assignment. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        deleted = clear_roster_slot_assignment(
            db,
            RosterSlotAssignmentClear(roster_slot_id=roster_slot_id),
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        return {"deleted": deleted}


@mcp.tool
def delete_shift_variant_tool(token: str, shift_variant_id: int) -> dict[str, bool]:
    """Delete a shift variant and clear generated slots/assignments for it. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        return {
            "deleted": delete_shift_variant(
                db, shift_variant_id, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
            )
        }


@mcp.tool
def reset_organization_user_password_tool(
    token: str,
    target_user_id: int,
    password: str,
    password_confirm: str,
) -> dict[str, bool]:
    """Reset login password for a user in the MCP target organization. Requires MCP admin token."""
    require_token(token)
    if password != password_confirm:
        raise ValueError("passwords_do_not_match")
    if len(password) < 8:
        raise ValueError("password_too_short")
    with db_session() as db:
        actor = db.scalar(
            select(User)
            .where(
                User.organization_id == mcp_organization_id(),
                User.role == ROLE_ADMIN,
                User.is_active.is_(True),
            )
            .order_by(User.id)
        )
        if actor is None:
            raise ValueError("No admin user in MCP target organization")
        admin_reset_account_password(
            db, actor=actor, target_user_id=target_user_id, new_password=password
        )
        return {"ok": True}


@mcp.resource("shift-planner://work-time-rule-sets")
def work_time_rule_sets_resource() -> list[dict[str, Any]]:
    """List versioned statutory work-time rule sets in the MCP target organization."""
    with db_session() as db:
        return [
            work_time_rule_set_to_read(row).model_dump(mode="json")
            for row in list_work_time_rule_sets(db, organization_id=mcp_organization_id())
        ]


@mcp.resource("shift-planner://team-members/{team_member_id}/work-time-consents")
def work_time_consents_resource(team_member_id: int) -> list[dict[str, Any]]:
    """List working-time opt-out consents for one team member."""
    with db_session() as db:
        return [
            work_time_consent_to_read(row).model_dump(mode="json")
            for row in list_work_time_consents(
                db, team_member_id, organization_id=mcp_organization_id()
            )
        ]


@mcp.tool
def record_work_time_consent_tool(
    token: str,
    team_member_id: int,
    tier: str,
    valid_from: date,
    signed_document_reference: str | None = None,
    notice_period_months: int = 6,
    consent_type: str = "opt_out",
) -> dict[str, Any]:
    """Record an immutable working-time opt-out consent. Requires MCP admin token."""
    require_token(token)
    payload = WorkTimeConsentCreate(
        consent_type=consent_type,
        tier=tier,
        valid_from=valid_from,
        signed_document_reference=signed_document_reference,
        notice_period_months=notice_period_months,
    )
    with db_session() as db:
        row = record_work_time_consent(
            db,
            team_member_id,
            payload,
            organization_id=mcp_organization_id(),
            recorded_by_user_id=None,
            actor="mcp",
            source="mcp",
        )
        return work_time_consent_to_read(row).model_dump(mode="json")


@mcp.tool
def revoke_work_time_consent_tool(
    token: str,
    consent_id: int,
    revoked_at: date | None = None,
    notice_period_months: int | None = None,
) -> dict[str, Any]:
    """Revoke a working-time consent and list affected future published plans. Requires MCP admin token."""
    require_token(token)
    payload = WorkTimeConsentRevoke(revoked_at=revoked_at, notice_period_months=notice_period_months)
    with db_session() as db:
        row, findings = revoke_work_time_consent(
            db,
            consent_id,
            payload,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        return {
            "consent": work_time_consent_to_read(row).model_dump(mode="json"),
            "affected_plans": [item.model_dump(mode="json") for item in findings],
        }


@mcp.resource("shift-planner://work-time-rule-set-presets")
def work_time_rule_set_presets_resource() -> list[dict[str, Any]]:
    """List seed work-time rule-set presets."""
    with db_session() as db:
        return [
            work_time_rule_set_preset_to_read(row).model_dump(mode="json")
            for row in list_work_time_rule_set_presets(db)
        ]


@mcp.tool
def adopt_work_time_rule_set_preset_tool(
    token: str,
    code: str,
    is_active: bool | None = None,
) -> dict[str, Any]:
    """Copy a work-time preset into the MCP target organization. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        adopted = adopt_work_time_rule_set_preset(
            db,
            code,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
            is_active=is_active,
        )
        if adopted is None:
            raise ValueError("Work time rule set preset not found")
        return adopted.model_dump(mode="json")


@mcp.tool
def create_work_time_rule_set_tool(
    token: str,
    name: str,
    rules: list[dict[str, Any]] | None = None,
    is_active: bool | None = None,
) -> dict[str, Any]:
    """Create a work-time rule set. Requires MCP admin token."""
    require_token(token)
    payload = WorkTimeRuleSetCreate.model_validate(
        {"name": name, "rules": rules or [], "is_active": is_active}
    )
    with db_session() as db:
        row = create_work_time_rule_set(
            db, payload, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
        )
        return work_time_rule_set_to_read(row).model_dump(mode="json")


@mcp.tool
def update_work_time_rule_set_tool(
    token: str,
    rule_set_id: int,
    name: str | None = None,
    rules: list[dict[str, Any]] | None = None,
    is_active: bool | None = None,
) -> dict[str, Any]:
    """Update a work-time rule set, versioning if a plan snapshot references it. Requires MCP admin token."""
    require_token(token)
    payload = WorkTimeRuleSetUpdate.model_validate(
        {
            key: value
            for key, value in {"name": name, "rules": rules, "is_active": is_active}.items()
            if value is not None
        }
    )
    with db_session() as db:
        row = update_work_time_rule_set(
            db,
            rule_set_id,
            payload,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        if row is None:
            raise ValueError("Work time rule set not found")
        return work_time_rule_set_to_read(row).model_dump(mode="json")


@mcp.tool
def delete_work_time_rule_set_tool(token: str, rule_set_id: int) -> dict[str, bool]:
    """Delete an unreferenced work-time rule set. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        deleted = delete_work_time_rule_set(
            db, rule_set_id, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
        )
        return {"deleted": deleted}


@mcp.resource("shift-planner://contract-groups")
def contract_groups_resource() -> list[dict[str, Any]]:
    """List contract groups in the MCP target organization."""
    with db_session() as db:
        ensure_default_contract_group(db, organization_id=mcp_organization_id())
        db.commit()
        return [
            contract_group_to_read(row).model_dump(mode="json")
            for row in list_contract_groups(db, organization_id=mcp_organization_id())
        ]


@mcp.tool
def create_contract_group_tool(
    token: str,
    name: str,
    weekly_hours_at_100: float = 40,
    vacation_days_at_100: float = 30,
    display_order: int = 0,
    is_active: bool = True,
    regular_week_pattern: list[dict[str, Any]] | None = None,
    category_rules: list[dict[str, Any]] | None = None,
    status_mappings: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Create a contract group. Requires MCP admin token."""
    require_token(token)
    payload = ContractGroupCreate.model_validate(
        {
            "name": name,
            "weekly_hours_at_100": weekly_hours_at_100,
            "vacation_days_at_100": vacation_days_at_100,
            "display_order": display_order,
            "is_active": is_active,
            "regular_week_pattern": regular_week_pattern or [],
            "category_rules": category_rules or [],
            "status_mappings": status_mappings or [],
        }
    )
    with db_session() as db:
        row = create_contract_group(
            db, payload, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
        )
        return contract_group_to_read(row).model_dump(mode="json")


@mcp.tool
def update_contract_group_tool(
    token: str,
    contract_group_id: int,
    name: str | None = None,
    weekly_hours_at_100: float | None = None,
    vacation_days_at_100: float | None = None,
    display_order: int | None = None,
    is_active: bool | None = None,
    regular_week_pattern: list[dict[str, Any]] | None = None,
    category_rules: list[dict[str, Any]] | None = None,
    status_mappings: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Update a contract group. Requires MCP admin token."""
    require_token(token)
    payload = ContractGroupUpdate.model_validate(
        {
            key: value
            for key, value in {
                "name": name,
                "weekly_hours_at_100": weekly_hours_at_100,
                "vacation_days_at_100": vacation_days_at_100,
                "display_order": display_order,
                "is_active": is_active,
                "regular_week_pattern": regular_week_pattern,
                "category_rules": category_rules,
                "status_mappings": status_mappings,
            }.items()
            if value is not None
        }
    )
    with db_session() as db:
        row = update_contract_group(
            db,
            contract_group_id,
            payload,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        if row is None:
            raise ValueError("Contract group not found")
        return contract_group_to_read(row).model_dump(mode="json")


@mcp.tool
def delete_contract_group_tool(token: str, contract_group_id: int) -> dict[str, bool]:
    """Delete a contract group if it is not referenced. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        deleted = delete_contract_group(
            db, contract_group_id, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
        )
        return {"deleted": deleted}


@mcp.tool
def list_employment_periods_tool(team_member_id: int) -> list[dict[str, Any]]:
    """List dated employment periods for a team member."""
    with db_session() as db:
        return [
            employment_period_to_read(row).model_dump(mode="json")
            for row in list_employment_periods(
                db, team_member_id, organization_id=mcp_organization_id()
            )
        ]


@mcp.tool
def replace_employment_periods_tool(
    token: str,
    team_member_id: int,
    periods: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Replace employment periods for a team member. Requires MCP admin token."""
    require_token(token)
    parsed = [EmploymentPeriodWrite.model_validate(item) for item in periods]
    with db_session() as db:
        rows = replace_employment_periods(
            db,
            team_member_id,
            parsed,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        return [employment_period_to_read(row).model_dump(mode="json") for row in rows]


@mcp.tool
def get_time_account_opening_tool(team_member_id: int) -> dict[str, Any] | None:
    """Read the time-account opening balance for a team member."""
    with db_session() as db:
        row = get_time_account_opening(db, team_member_id, organization_id=mcp_organization_id())
        if row is None:
            return None
        return time_account_opening_to_read(row).model_dump(mode="json")


@mcp.tool
def upsert_time_account_opening_tool(
    token: str,
    team_member_id: int,
    as_of_date: date,
    overtime_minutes: int = 0,
    vacation_days_remaining: float = 0,
    sick_days_used_ytd: float = 0,
) -> dict[str, Any]:
    """Set the time-account opening balance for a team member. Requires MCP admin token."""
    require_token(token)
    payload = TimeAccountOpeningUpsert(
        as_of_date=as_of_date,
        overtime_minutes=overtime_minutes,
        vacation_days_remaining=vacation_days_remaining,
        sick_days_used_ytd=sick_days_used_ytd,
    )
    with db_session() as db:
        row = upsert_time_account_opening(
            db,
            team_member_id,
            payload,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
        )
        return time_account_opening_to_read(row).model_dump(mode="json")


@mcp.resource("shift-planner://time-entries/{team_member_id}")
def time_entries_resource(team_member_id: int) -> list[dict[str, Any]]:
    """Return time ledger entries for one team member."""
    with db_session() as db:
        rows = list_time_entries(
            db,
            organization_id=mcp_organization_id(),
            team_member_id=team_member_id,
        )
        rows = filter_duty_activity_entries(rows, reveal=mcp_reveals_duty_activity())
        return [time_entry_to_read(row).model_dump(mode="json") for row in rows]


@mcp.tool
def get_hours_ledger_tool(
    team_member_id: int,
    start_date: date,
    end_date: date,
    include_reconciliation: bool = True,
) -> dict[str, Any]:
    """Return hours ledger totals and entries for one team member in a date window."""
    with db_session() as db:
        return get_hours_ledger(
            db,
            organization_id=mcp_organization_id(),
            team_member_id=team_member_id,
            start_date=start_date,
            end_date=end_date,
            reveal_duty_activity=mcp_reveals_duty_activity(),
            include_reconciliation=include_reconciliation,
        ).model_dump(mode="json")


@mcp.tool
def upsert_time_entry_tool(
    token: str,
    team_member_id: int,
    entry_date: date,
    kind: str,
    time_entry_id: int | None = None,
    all_day: bool = False,
    duration_minutes: int = 0,
    counts_toward_contract: bool = True,
    consumes_vacation: bool = False,
    shift_template_category: str | None = None,
    planning_day_status_code: str | None = None,
    comment: str | None = None,
) -> dict[str, Any]:
    """Create or update a manual time entry. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        if time_entry_id is not None:
            payload = TimeEntryUpdate.model_validate(
                {
                    "kind": kind,
                    "all_day": all_day,
                    "duration_minutes": duration_minutes,
                    "counts_toward_contract": counts_toward_contract,
                    "consumes_vacation": consumes_vacation,
                    "shift_template_category": shift_template_category,
                    "planning_day_status_code": planning_day_status_code,
                    "comment": comment,
                }
            )
            row = update_time_entry(
                db,
                time_entry_id,
                payload,
                organization_id=mcp_organization_id(),
                actor="mcp",
                source="mcp",
            )
            if row is None:
                raise ValueError("Time entry not found")
            return time_entry_to_read(row).model_dump(mode="json")
        payload = TimeEntryCreate.model_validate(
            {
                "team_member_id": team_member_id,
                "entry_date": entry_date,
                "kind": kind,
                "all_day": all_day,
                "duration_minutes": duration_minutes,
                "counts_toward_contract": counts_toward_contract,
                "consumes_vacation": consumes_vacation,
                "shift_template_category": shift_template_category,
                "planning_day_status_code": planning_day_status_code,
                "comment": comment,
            }
        )
        row = create_manual_entry(
            db, payload, organization_id=mcp_organization_id(), actor="mcp", source="mcp"
        )
        return time_entry_to_read(row).model_dump(mode="json")


@mcp.resource("shift-planner://duty-utilization/{planning_period_id}")
def duty_utilization_resource(planning_period_id: int) -> dict[str, Any]:
    """Return duty utilization ratios, tariff bands, and coverage for one planning period."""
    with db_session() as db:
        return period_utilization(
            db,
            organization_id=mcp_organization_id(),
            planning_period_id=planning_period_id,
        ).model_dump(mode="json")


@mcp.resource("shift-planner://compliance-report/{planning_period_id}")
def compliance_report_resource(planning_period_id: int) -> dict[str, Any]:
    """Return the statutory compliance report for one planning period."""
    with db_session() as db:
        return build_compliance_report(
            db,
            planning_period_id,
            organization_id=mcp_organization_id(),
        ).model_dump(mode="json")


@mcp.resource("shift-planner://fairness/{planning_period_id}")
def fairness_accounts_resource(planning_period_id: int) -> dict[str, Any]:
    """Return rolling fairness accounts for one planning period."""
    with db_session() as db:
        return build_fairness_accounts(
            db,
            planning_period_id,
            organization_id=mcp_organization_id(),
        ).model_dump(mode="json")


@mcp.resource("shift-planner://fairness/{planning_period_id}/shift-group/{shift_group_id}")
def fairness_accounts_shift_group_resource(planning_period_id: int, shift_group_id: int) -> dict[str, Any]:
    """Return rolling fairness accounts for one planning period and shift group."""
    with db_session() as db:
        return build_fairness_accounts(
            db,
            planning_period_id,
            organization_id=mcp_organization_id(),
            shift_group_id=shift_group_id,
        ).model_dump(mode="json")


@mcp.resource("shift-planner://fairness-policy")
def fairness_policy_resource() -> dict[str, Any]:
    """Return the organization's fairness window and dimension policy."""
    with db_session() as db:
        org = db.get(Organization, mcp_organization_id())
        if org is None:
            raise ValueError("Organization not found")
        return read_fairness_policy(org).model_dump(mode="json")


@mcp.resource("shift-planner://duty-activity-access-policy")
def duty_activity_access_policy_resource() -> dict[str, Any]:
    """Return the organization's duty-activity visibility, retention, and purpose policy."""
    with db_session() as db:
        org = db.get(Organization, mcp_organization_id())
        if org is None:
            raise ValueError("Organization not found")
        return read_duty_activity_access_policy(org).model_dump(mode="json")


@mcp.resource("shift-planner://duty-activity/works-council/{planning_period_id}")
def works_council_duty_utilization_resource(planning_period_id: int) -> list[dict[str, Any]]:
    """Return aggregate works-council duty utilization rows (no individual attribution)."""
    with db_session() as db:
        return [
            works_council_row_to_dict(row)
            for row in build_works_council_duty_rows(
                db,
                organization_id=mcp_organization_id(),
                planning_period_id=planning_period_id,
            )
        ]


@mcp.tool
def update_duty_activity_access_policy_tool(
    token: str,
    individual_read_roles: list[str] | None = None,
    retention_months: int | None = None,
    purpose_statement: str | None = None,
    small_group_threshold: int | None = None,
) -> dict[str, Any]:
    """Update duty-activity access policy. Requires MCP admin token."""
    require_token(token)
    payload = DutyActivityAccessPolicyUpdate.model_validate(
        {
            key: value
            for key, value in {
                "individual_read_roles": individual_read_roles,
                "retention_months": retention_months,
                "purpose_statement": purpose_statement,
                "small_group_threshold": small_group_threshold,
            }.items()
            if value is not None
        }
    )
    with db_session() as db:
        org = db.get(Organization, mcp_organization_id())
        if org is None:
            raise ValueError("Organization not found")
        return update_duty_activity_access_policy(
            db,
            org,
            payload,
            actor="mcp",
            source="mcp",
        ).model_dump(mode="json")


@mcp.tool
def update_fairness_policy_tool(
    token: str,
    window_months: int | None = None,
    dimensions: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Update fairness window and dimensions. Requires MCP admin token."""
    require_token(token)
    payload = FairnessPolicyUpdate.model_validate(
        {
            key: value
            for key, value in {
                "window_months": window_months,
                "dimensions": dimensions,
            }.items()
            if value is not None
        }
    )
    with db_session() as db:
        org = db.get(Organization, mcp_organization_id())
        if org is None:
            raise ValueError("Organization not found")
        return update_fairness_policy(
            db,
            org,
            payload,
            actor="mcp",
            source="mcp",
        ).model_dump(mode="json")


@mcp.resource("shift-planner://solver-runs/{planning_period_id}/shift-group/{shift_group_id}")
def solver_runs_resource(planning_period_id: int, shift_group_id: int) -> list[dict[str, Any]]:
    """List solver runs for a planning period and shift group."""
    with db_session() as db:
        return [
            solver_run_to_read(run).model_dump(mode="json")
            for run in list_solver_runs(
                db,
                planning_period_id,
                organization_id=mcp_organization_id(),
                shift_group_id=shift_group_id,
            )
        ]


@mcp.resource("shift-planner://solver-runs/{planning_period_id}/run/{run_id}")
def solver_run_resource(planning_period_id: int, run_id: int) -> dict[str, Any]:
    """Return one solver run with parameters, objective breakdown, and unfilled slots."""
    with db_session() as db:
        try:
            run = get_solver_run(
                db,
                planning_period_id,
                run_id,
                organization_id=mcp_organization_id(),
            )
        except SolverRunNotFoundError as exc:
            raise ValueError(str(exc)) from exc
        return solver_run_to_read(run).model_dump(mode="json")


@mcp.tool
def run_roster_solver_tool(
    token: str,
    planning_period_id: int,
    shift_group_id: int,
    time_budget_seconds: int | None = None,
    num_search_workers: int | None = None,
    random_seed: int | None = None,
    overwrite_existing: bool = False,
    objective_weights: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Queue a roster solver run. Returns immediately with a run id. Requires MCP admin token."""
    require_token(token)
    payload = SolverRunCreate(
        shift_group_id=shift_group_id,
        time_budget_seconds=time_budget_seconds,
        num_search_workers=num_search_workers,
        random_seed=random_seed,
        overwrite_existing=overwrite_existing,
        objective_weights=objective_weights,
    )
    with db_session() as db:
        try:
            run = queue_solver_run(
                db,
                planning_period_id,
                payload,
                organization_id=mcp_organization_id(),
                actor="mcp",
                source="mcp",
                created_by_user_id=None,
            )
        except SolverRunPublishedError as exc:
            raise ValueError(str(exc)) from exc
        return solver_run_to_read(run).model_dump(mode="json")


@mcp.tool
def apply_solver_run_tool(token: str, planning_period_id: int, run_id: int) -> dict[str, Any]:
    """Apply a succeeded solver run through the ordinary assignment path. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        try:
            run, assignments = apply_solver_run(
                db,
                planning_period_id,
                run_id,
                organization_id=mcp_organization_id(),
                actor="mcp",
                source="mcp",
            )
        except (SolverRunPublishedError, SolverRunConflictError, SolverRunNotFoundError) as exc:
            raise ValueError(str(exc)) from exc
        return {
            "run": solver_run_to_read(run).model_dump(mode="json"),
            "assignments": [row.model_dump(mode="json") for row in applied_assignments_to_read(assignments)],
        }


@mcp.tool
def cancel_solver_run_tool(token: str, planning_period_id: int, run_id: int) -> dict[str, Any]:
    """Cancel a queued or running solver run. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        try:
            run = cancel_solver_run(
                db,
                planning_period_id,
                run_id,
                organization_id=mcp_organization_id(),
                actor="mcp",
                source="mcp",
            )
        except (SolverRunConflictError, SolverRunNotFoundError) as exc:
            raise ValueError(str(exc)) from exc
        return solver_run_to_read(run).model_dump(mode="json")


@mcp.tool
def purge_duty_activity_episodes_tool(
    token: str,
    as_of: date | None = None,
) -> dict[str, int]:
    """Delete duty-activity episodes past the organization's retention. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        deleted = purge_expired_duty_activity_episodes(
            db,
            organization_id=mcp_organization_id(),
            actor="mcp",
            source="mcp",
            as_of=as_of,
        )
        return {"deleted": deleted}


@mcp.tool
def record_duty_activity_tool(
    token: str,
    team_member_id: int,
    roster_slot_id: int,
    kind: str,
    started_at: datetime,
    ended_at: datetime | None = None,
    reason_code: str | None = None,
    reason_note: str | None = None,
) -> dict[str, Any]:
    """Record a call-out or in-duty activity episode. Omit ended_at to start a running episode. Requires MCP admin token."""
    require_token(token)
    payload = DutyActivityCreate.model_validate(
        {
            "team_member_id": team_member_id,
            "roster_slot_id": roster_slot_id,
            "kind": kind,
            "started_at": started_at,
            "ended_at": ended_at,
            "reason": None
            if reason_code is None and reason_note is None
            else {"code": reason_code, "note": reason_note},
        }
    )
    with db_session() as db:
        row = record_duty_activity(
            db,
            payload,
            organization_id=mcp_organization_id(),
            team_member_id=team_member_id,
            actor="mcp",
            source="mcp",
        )
        return duty_activity_to_read(row).model_dump(mode="json")


@mcp.tool
def update_duty_activity_tool(
    token: str,
    entry_id: int,
    team_member_id: int,
    ended_at: datetime | None = None,
    reason_code: str | None = None,
    reason_note: str | None = None,
) -> dict[str, Any]:
    """Stop or annotate a duty-activity episode. Requires MCP admin token."""
    require_token(token)
    payload = DutyActivityUpdate.model_validate(
        {
            key: value
            for key, value in {
                "ended_at": ended_at,
                "reason": None
                if reason_code is None and reason_note is None
                else {"code": reason_code, "note": reason_note},
            }.items()
            if value is not None
        }
    )
    with db_session() as db:
        row = update_duty_activity(
            db,
            entry_id,
            payload,
            organization_id=mcp_organization_id(),
            team_member_id=team_member_id,
            actor="mcp",
            source="mcp",
        )
        return duty_activity_to_read(row).model_dump(mode="json")


@mcp.tool
def derive_time_entries_tool(
    token: str,
    start_date: date,
    end_date: date,
    member_ids: list[int] | None = None,
) -> dict[str, bool]:
    """Reconcile derived roster and day-status time entries. Requires MCP admin token."""
    require_token(token)
    payload = TimeEntryDeriveRequest(start_date=start_date, end_date=end_date, member_ids=member_ids)
    with db_session() as db:
        derive_entries(
            db,
            organization_id=mcp_organization_id(),
            start_date=payload.start_date,
            end_date=payload.end_date,
            member_ids=payload.member_ids,
        )
        return {"ok": True}


@mcp.resource("shift-planner://shift-swaps/{planning_period_id}/shift-group/{shift_group_id}")
def shift_swaps_resource(planning_period_id: int, shift_group_id: int) -> list[dict[str, Any]]:
    """List shift swap requests for a planning period and shift group."""
    with db_session() as db:
        return [
            shift_swap_to_read(
                row,
                eligible_member_ids=eligible_member_ids_for_request(db, row),
            ).model_dump(mode="json")
            for row in list_shift_swaps(
                db,
                organization_id=mcp_organization_id(),
                planning_period_id=planning_period_id,
                shift_group_id=shift_group_id,
            )
        ]


@mcp.resource("shift-planner://shift-swaps/{planning_period_id}/shift-group/{shift_group_id}/unresolved")
def unresolved_shift_swaps_resource(planning_period_id: int, shift_group_id: int) -> list[dict[str, Any]]:
    """List open and targeted swap requests for a planning period and shift group."""
    with db_session() as db:
        return [
            row.model_dump(mode="json")
            for row in list_unresolved_shift_swaps(
                db,
                organization_id=mcp_organization_id(),
                planning_period_id=planning_period_id,
                shift_group_id=shift_group_id,
            )
        ]


@mcp.resource("shift-planner://shift-swaps/request/{request_id}")
def shift_swap_resource(request_id: int) -> dict[str, Any]:
    """Return one shift swap request."""
    with db_session() as db:
        try:
            row = get_shift_swap(db, request_id, organization_id=mcp_organization_id())
        except ShiftSwapNotFoundError as exc:
            raise ValueError(str(exc)) from exc
        return shift_swap_to_read(
            row,
            eligible_member_ids=eligible_member_ids_for_request(db, row),
        ).model_dump(mode="json")


@mcp.tool
def create_shift_swap_tool(
    token: str,
    planning_period_id: int,
    shift_group_id: int,
    kind: str,
    offered_slot_id: int,
    offered_by_team_member_id: int,
    target_team_member_id: int | None = None,
    counterparty_slot_id: int | None = None,
    open_immediately: bool = False,
) -> dict[str, Any]:
    """Create a giveaway or direct shift swap request. Requires MCP admin token."""
    require_token(token)
    payload = ShiftSwapRequestCreate(
        planning_period_id=planning_period_id,
        shift_group_id=shift_group_id,
        kind=kind,
        offered_slot_id=offered_slot_id,
        target_team_member_id=target_team_member_id,
        counterparty_slot_id=counterparty_slot_id,
        open_immediately=open_immediately,
    )
    with db_session() as db:
        try:
            row = create_shift_swap(
                db,
                payload,
                organization_id=mcp_organization_id(),
                offered_by_team_member_id=offered_by_team_member_id,
                actor="mcp",
                source="mcp",
                created_by_user_id=None,
            )
        except ShiftSwapConflictError as exc:
            raise ValueError(exc.message) from exc
        return shift_swap_to_read(
            row,
            eligible_member_ids=eligible_member_ids_for_request(db, row),
        ).model_dump(mode="json")


@mcp.tool
def open_shift_swap_tool(token: str, request_id: int) -> dict[str, Any]:
    """Open a draft swap (giveaway) or target it (direct). Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        try:
            row = open_shift_swap(
                db,
                request_id,
                organization_id=mcp_organization_id(),
                actor="mcp",
                source="mcp",
                actor_team_member_id=None,
            )
        except (ShiftSwapConflictError, ShiftSwapNotFoundError) as exc:
            raise ValueError(str(exc)) from exc
        return shift_swap_to_read(
            row,
            eligible_member_ids=eligible_member_ids_for_request(db, row),
        ).model_dump(mode="json")


@mcp.tool
def claim_shift_swap_tool(token: str, request_id: int, claimer_team_member_id: int) -> dict[str, Any]:
    """Claim an open giveaway. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        try:
            row = claim_shift_swap(
                db,
                request_id,
                organization_id=mcp_organization_id(),
                claimer_team_member_id=claimer_team_member_id,
                actor="mcp",
                source="mcp",
            )
        except (ShiftSwapConflictError, ShiftSwapNotFoundError) as exc:
            raise ValueError(str(exc)) from exc
        return shift_swap_to_read(row).model_dump(mode="json")


@mcp.tool
def accept_shift_swap_tool(token: str, request_id: int, actor_team_member_id: int) -> dict[str, Any]:
    """Accept a targeted direct swap. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        try:
            row = accept_shift_swap(
                db,
                request_id,
                organization_id=mcp_organization_id(),
                actor_team_member_id=actor_team_member_id,
                actor="mcp",
                source="mcp",
            )
        except (ShiftSwapConflictError, ShiftSwapNotFoundError, PermissionError) as exc:
            raise ValueError(str(exc)) from exc
        return shift_swap_to_read(row).model_dump(mode="json")


@mcp.tool
def withdraw_shift_swap_tool(
    token: str,
    request_id: int,
    actor_team_member_id: int | None = None,
    allow_planner: bool = False,
) -> dict[str, Any]:
    """Withdraw a swap request. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        try:
            row = withdraw_shift_swap(
                db,
                request_id,
                organization_id=mcp_organization_id(),
                actor_team_member_id=actor_team_member_id,
                actor="mcp",
                source="mcp",
                allow_planner=allow_planner,
            )
        except (ShiftSwapConflictError, ShiftSwapNotFoundError, PermissionError) as exc:
            raise ValueError(str(exc)) from exc
        return shift_swap_to_read(row).model_dump(mode="json")


@mcp.tool
def approve_shift_swap_tool(token: str, request_id: int) -> dict[str, Any]:
    """Approve a claimed or accepted swap. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        try:
            row = approve_shift_swap(
                db,
                request_id,
                organization_id=mcp_organization_id(),
                actor="mcp",
                source="mcp",
                resolved_by_user_id=None,
            )
        except (ShiftSwapConflictError, ShiftSwapNotFoundError) as exc:
            raise ValueError(str(exc)) from exc
        return shift_swap_to_read(row).model_dump(mode="json")


@mcp.tool
def reject_shift_swap_tool(token: str, request_id: int) -> dict[str, Any]:
    """Reject a swap request. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        try:
            row = reject_shift_swap(
                db,
                request_id,
                organization_id=mcp_organization_id(),
                actor="mcp",
                source="mcp",
                resolved_by_user_id=None,
                allow_planner=True,
            )
        except (ShiftSwapConflictError, ShiftSwapNotFoundError) as exc:
            raise ValueError(str(exc)) from exc
        return shift_swap_to_read(row).model_dump(mode="json")


@mcp.tool
def apply_shift_swap_tool(token: str, request_id: int) -> dict[str, Any]:
    """Apply an approved swap through the ordinary assignment path and bump the plan version. Requires MCP admin token."""
    require_token(token)
    with db_session() as db:
        try:
            row, assignments, version = apply_shift_swap(
                db,
                request_id,
                organization_id=mcp_organization_id(),
                actor="mcp",
                source="mcp",
                applied_by_user_id=None,
            )
        except (ShiftSwapConflictError, ShiftSwapNotFoundError) as exc:
            raise ValueError(str(exc)) from exc
        return applied_swap_to_read(row, assignments, version).model_dump(mode="json")


@mcp.resource("shift-planner://notifications/delivery-health")
def notification_delivery_health_resource() -> str:
    """Aggregate notification delivery counts and failure rate for the MCP organization (no personal inbox data)."""
    with db_session() as db:
        health = get_delivery_health(db, organization_id=mcp_organization_id())
        return json.dumps(health)


@mcp.tool
def run_swap_expiry_sweep_tool(token: str) -> dict[str, int]:
    """Run the swap expiry warning sweep, eager expiry sweep, and notification retention purge. Requires MCP admin token."""
    require_token(token)
    org_id = mcp_organization_id()
    with db_session() as db:
        warned = warn_due_shift_swaps(db, organization_id=org_id)
        expired = expire_due_shift_swaps(db, organization_id=org_id)
        purged = purge_expired_notifications(db)
        return {"warned": warned, "expired": expired, "purged": purged}


if __name__ == "__main__":
    transport = os.getenv("MCP_TRANSPORT")
    if transport == "http":
        mcp.run(
            transport="http",
            host=os.getenv("MCP_HOST", "127.0.0.1"),
            port=int(os.getenv("MCP_PORT", "8001")),
        )
    else:
        mcp.run()
