from datetime import date, datetime, time
from decimal import Decimal

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    Time,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), default="Default")
    slug: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    plan_tier: Mapped[str] = mapped_column(String(50), default="team")
    seat_limit: Mapped[int | None] = mapped_column(Integer, nullable=True)
    billing_customer_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    subscription_status: Mapped[str | None] = mapped_column(String(100), nullable=True)
    member_pattern_policy: Mapped[dict] = mapped_column(JSON, default=lambda: {"hard_types": []})
    duty_activity_access_policy: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "individual_read_roles": [],
            "retention_months": 24,
            "purpose_statement": "",
            "small_group_threshold": 5,
        },
    )
    fairness_policy: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "window_months": 12,
            "dimensions": [
                {
                    "id": "duties",
                    "metric": "duty_count",
                    "day_filter": "any",
                    "night": False,
                    "category": None,
                },
                {
                    "id": "weekend_holiday",
                    "metric": "duty_count",
                    "day_filter": "weekend_holiday",
                    "night": False,
                    "category": None,
                },
                {
                    "id": "night",
                    "metric": "duty_count",
                    "day_filter": "any",
                    "night": True,
                    "category": None,
                },
                {
                    "id": "statutory_hours",
                    "metric": "statutory_minutes",
                    "day_filter": "any",
                    "night": False,
                    "category": None,
                },
            ],
        },
    )
    solver_time_budget_ceiling_seconds: Mapped[int] = mapped_column(Integer, default=120)
    solver_objective_weights: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "unfilled": 10000,
            "duty_count": 250,
            "fairness": 8,
            "wish": 25,
            "avoid_time_window": 15,
            "warning": 40,
            "pair_warning": 70,
        },
    )
    timezone: Mapped[str] = mapped_column(String(64), nullable=False, default="Europe/Berlin", server_default="Europe/Berlin")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    users: Mapped[list["User"]] = relationship(back_populates="organization")
    team_members: Mapped[list["TeamMember"]] = relationship(back_populates="organization")
    shift_groups: Mapped[list["ShiftGroup"]] = relationship(back_populates="organization")
    shift_templates: Mapped[list["ShiftTemplate"]] = relationship(back_populates="organization")
    planning_periods: Mapped[list["PlanningPeriod"]] = relationship(back_populates="organization")
    join_requests: Mapped[list["OrganizationJoinRequest"]] = relationship(back_populates="organization")
    membership_invites: Mapped[list["OrganizationMembershipInvite"]] = relationship(back_populates="organization")
    contract_groups: Mapped[list["ContractGroup"]] = relationship(back_populates="organization")


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    locale: Mapped[str] = mapped_column(String(5), default="de")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    memberships: Mapped[list["User"]] = relationship(
        back_populates="account",
        cascade="all, delete-orphan",
    )


class ShiftGroup(Base):
    __tablename__ = "shift_groups"
    __table_args__ = (UniqueConstraint("organization_id", "code", name="uq_shift_group_org_code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    code: Mapped[str] = mapped_column(String(50), index=True)
    name: Mapped[str] = mapped_column(String(255))
    display_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    organization: Mapped["Organization"] = relationship(back_populates="shift_groups")
    team_member_links: Mapped[list["TeamMemberShiftGroup"]] = relationship(
        back_populates="shift_group", cascade="all, delete-orphan"
    )
    template_links: Mapped[list["ShiftGroupShiftTemplate"]] = relationship(
        back_populates="shift_group", cascade="all, delete-orphan"
    )
    planner_links: Mapped[list["UserShiftGroup"]] = relationship(
        back_populates="shift_group", cascade="all, delete-orphan"
    )


class TeamMemberShiftGroup(Base):
    __tablename__ = "team_member_shift_groups"

    id: Mapped[int] = mapped_column(primary_key=True)
    team_member_id: Mapped[int] = mapped_column(ForeignKey("team_members.id", ondelete="CASCADE"), index=True)
    shift_group_id: Mapped[int] = mapped_column(ForeignKey("shift_groups.id", ondelete="CASCADE"), index=True)
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    team_member: Mapped["TeamMember"] = relationship(back_populates="shift_group_links")
    shift_group: Mapped["ShiftGroup"] = relationship(back_populates="team_member_links")


class PlanningPeriodShiftGroupMember(Base):
    __tablename__ = "planning_period_shift_group_members"
    __table_args__ = (
        UniqueConstraint(
            "planning_period_id",
            "shift_group_id",
            "team_member_id",
            name="uq_planning_period_shift_group_member",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    planning_period_id: Mapped[int] = mapped_column(ForeignKey("planning_periods.id", ondelete="CASCADE"))
    shift_group_id: Mapped[int] = mapped_column(ForeignKey("shift_groups.id", ondelete="CASCADE"))
    team_member_id: Mapped[int] = mapped_column(ForeignKey("team_members.id", ondelete="CASCADE"))
    source: Mapped[str] = mapped_column(String(50), default="seeded")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    planning_period: Mapped["PlanningPeriod"] = relationship()
    shift_group: Mapped["ShiftGroup"] = relationship()
    team_member: Mapped["TeamMember"] = relationship()


class ShiftGroupShiftTemplate(Base):
    __tablename__ = "shift_group_shift_templates"
    __table_args__ = (UniqueConstraint("shift_group_id", "shift_template_id", name="uq_shift_group_template"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    shift_group_id: Mapped[int] = mapped_column(ForeignKey("shift_groups.id", ondelete="CASCADE"))
    shift_template_id: Mapped[int] = mapped_column(ForeignKey("shift_templates.id", ondelete="CASCADE"))

    shift_group: Mapped["ShiftGroup"] = relationship(back_populates="template_links")
    shift_template: Mapped["ShiftTemplate"] = relationship(back_populates="shift_group_links")


class User(Base):
    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("account_id", "organization_id", name="uq_user_account_organization"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    role: Mapped[str] = mapped_column(String(50), default="admin")
    locale: Mapped[str] = mapped_column(String(5), default="de")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    account: Mapped["Account"] = relationship(back_populates="memberships", lazy="joined")
    organization: Mapped["Organization"] = relationship(back_populates="users")
    planner_shift_group_links: Mapped[list["UserShiftGroup"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    linked_team_member: Mapped["TeamMember | None"] = relationship(
        back_populates="user",
        uselist=False,
        foreign_keys="TeamMember.user_id",
    )

    @property
    def email(self) -> str:
        return self.account.email


class UserShiftGroup(Base):
    __tablename__ = "user_shift_groups"
    __table_args__ = (UniqueConstraint("user_id", "shift_group_id", name="uq_user_shift_group"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    shift_group_id: Mapped[int] = mapped_column(ForeignKey("shift_groups.id", ondelete="CASCADE"))

    user: Mapped["User"] = relationship(back_populates="planner_shift_group_links")
    shift_group: Mapped["ShiftGroup"] = relationship(back_populates="planner_links")


class TeamMember(Base):
    __tablename__ = "team_members"
    __table_args__ = (UniqueConstraint("organization_id", "email", name="uq_team_member_org_email"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    first_name: Mapped[str] = mapped_column(String(255))
    last_name: Mapped[str] = mapped_column(String(255))
    nickname: Mapped[str | None] = mapped_column(String(64))
    email: Mapped[str] = mapped_column(String(255), index=True)
    notes: Mapped[str | None] = mapped_column(Text)
    planning_preferences: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), unique=True, index=True)
    calendar_token: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)
    duty_activity_purpose_acknowledged_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    organization: Mapped["Organization"] = relationship(back_populates="team_members")
    user: Mapped["User | None"] = relationship(back_populates="linked_team_member", foreign_keys=[user_id])
    shift_group_links: Mapped[list["TeamMemberShiftGroup"]] = relationship(
        back_populates="team_member", cascade="all, delete-orphan"
    )
    planning_patterns: Mapped[list["TeamMemberPlanningPattern"]] = relationship(
        back_populates="team_member", cascade="all, delete-orphan"
    )
    property_values: Mapped[list["TeamMemberPropertyValue"]] = relationship(
        back_populates="team_member", cascade="all, delete-orphan"
    )
    employment_periods: Mapped[list["EmploymentPeriod"]] = relationship(
        back_populates="team_member", cascade="all, delete-orphan"
    )
    time_account_opening: Mapped["TimeAccountOpening | None"] = relationship(
        back_populates="team_member", uselist=False, cascade="all, delete-orphan"
    )
    time_entries: Mapped[list["TimeEntry"]] = relationship(
        back_populates="team_member", cascade="all, delete-orphan"
    )
    work_time_consents: Mapped[list["WorkTimeConsent"]] = relationship(
        back_populates="team_member", cascade="all, delete-orphan"
    )


class ContractGroup(Base):
    __tablename__ = "contract_groups"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(255))
    display_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    weekly_hours_at_100: Mapped[Decimal] = mapped_column(Numeric(8, 2))
    vacation_days_at_100: Mapped[Decimal] = mapped_column(Numeric(8, 2))
    regular_week_pattern: Mapped[list] = mapped_column(JSON, default=list)
    category_rules: Mapped[list] = mapped_column(JSON, default=list)
    status_mappings: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    organization: Mapped["Organization"] = relationship(back_populates="contract_groups")
    employment_periods: Mapped[list["EmploymentPeriod"]] = relationship(back_populates="contract_group")


class EmploymentPeriod(Base):
    __tablename__ = "employment_periods"

    id: Mapped[int] = mapped_column(primary_key=True)
    team_member_id: Mapped[int] = mapped_column(ForeignKey("team_members.id", ondelete="CASCADE"), index=True)
    contract_group_id: Mapped[int] = mapped_column(ForeignKey("contract_groups.id", ondelete="RESTRICT"), index=True)
    employment_percentage: Mapped[int] = mapped_column(Integer)
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    team_member: Mapped["TeamMember"] = relationship(back_populates="employment_periods")
    contract_group: Mapped["ContractGroup"] = relationship(back_populates="employment_periods")


class TimeAccountOpening(Base):
    __tablename__ = "time_account_openings"

    id: Mapped[int] = mapped_column(primary_key=True)
    team_member_id: Mapped[int] = mapped_column(
        ForeignKey("team_members.id", ondelete="CASCADE"), unique=True, index=True
    )
    as_of_date: Mapped[date] = mapped_column(Date)
    overtime_minutes: Mapped[int] = mapped_column(Integer, default=0)
    vacation_days_remaining: Mapped[Decimal] = mapped_column(Numeric(8, 2), default=0)
    sick_days_used_ytd: Mapped[Decimal] = mapped_column(Numeric(8, 2), default=0)
    fairness_balances: Mapped[dict] = mapped_column(JSON, default=lambda: {})

    team_member: Mapped["TeamMember"] = relationship(back_populates="time_account_opening")


class WorkTimeConsent(Base):
    __tablename__ = "work_time_consents"
    __table_args__ = (Index("ix_work_time_consents_member_valid_from", "team_member_id", "valid_from"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    team_member_id: Mapped[int] = mapped_column(ForeignKey("team_members.id", ondelete="CASCADE"), index=True)
    consent_type: Mapped[str] = mapped_column(String(32), default="opt_out")
    tier: Mapped[str] = mapped_column(String(64))
    valid_from: Mapped[date] = mapped_column(Date)
    signed_document_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)
    recorded_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    revoked_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    notice_period_months: Mapped[int] = mapped_column(Integer, default=6)
    effective_until: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    team_member: Mapped["TeamMember"] = relationship(back_populates="work_time_consents")
    recorded_by: Mapped["User | None"] = relationship()


class TimeEntry(Base):
    __tablename__ = "time_entries"
    __table_args__ = (
        Index("ix_time_entries_member_date", "team_member_id", "entry_date"),
        Index("ix_time_entries_roster_slot_id", "roster_slot_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    team_member_id: Mapped[int] = mapped_column(ForeignKey("team_members.id", ondelete="CASCADE"))
    entry_date: Mapped[date] = mapped_column(Date)
    kind: Mapped[str] = mapped_column(String(32))
    source: Mapped[str] = mapped_column(String(32))
    all_day: Mapped[bool] = mapped_column(Boolean, default=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=0)
    statutory_minutes: Mapped[int] = mapped_column(Integer, default=0)
    credited_minutes: Mapped[int] = mapped_column(Integer, default=0)
    counts_toward_contract: Mapped[bool] = mapped_column(Boolean, default=True)
    consumes_vacation: Mapped[bool] = mapped_column(Boolean, default=False)
    shift_template_category: Mapped[str | None] = mapped_column(String(50), nullable=True)
    planning_day_status_code: Mapped[str | None] = mapped_column(String(32), nullable=True)
    roster_slot_id: Mapped[int | None] = mapped_column(
        ForeignKey("roster_slots.id", ondelete="CASCADE"), nullable=True
    )
    shift_group_id: Mapped[int | None] = mapped_column(
        ForeignKey("shift_groups.id", ondelete="SET NULL"), nullable=True
    )
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    reason: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    derived_snapshot: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    corrected_fields: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    team_member: Mapped["TeamMember"] = relationship(back_populates="time_entries")


class TeamMemberPropertyDefinition(Base):
    __tablename__ = "team_member_property_definitions"
    __table_args__ = (UniqueConstraint("organization_id", "name", name="uq_team_member_property_def_org_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(255))
    type: Mapped[str] = mapped_column(String(32))
    options: Mapped[list] = mapped_column(JSON, default=list)
    editable_by_team_member: Mapped[bool] = mapped_column(Boolean, default=True)
    display_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    values: Mapped[list["TeamMemberPropertyValue"]] = relationship(
        back_populates="property_definition", cascade="all, delete-orphan"
    )


class TeamMemberPropertyValue(Base):
    __tablename__ = "team_member_property_values"
    __table_args__ = (
        UniqueConstraint("team_member_id", "property_definition_id", name="uq_team_member_property_value_member_def"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    team_member_id: Mapped[int] = mapped_column(ForeignKey("team_members.id", ondelete="CASCADE"), index=True)
    property_definition_id: Mapped[int] = mapped_column(
        ForeignKey("team_member_property_definitions.id", ondelete="CASCADE"), index=True
    )
    value: Mapped[object | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    team_member: Mapped[TeamMember] = relationship(back_populates="property_values")
    property_definition: Mapped[TeamMemberPropertyDefinition] = relationship(back_populates="values")


class PlanningDayStatusDefinition(Base):
    __tablename__ = "planning_day_status_definitions"
    __table_args__ = (UniqueConstraint("organization_id", "code", name="uq_planning_day_status_org_code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    code: Mapped[str] = mapped_column(String(32))
    label: Mapped[str] = mapped_column(String(64))
    color_preset: Mapped[str] = mapped_column(String(32))
    blocks_roster_assignment: Mapped[bool] = mapped_column(Boolean, default=True)
    display_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class OrganizationHoliday(Base):
    """A date the organization treats as a holiday on top of the NRW calendar."""

    __tablename__ = "organization_holidays"
    __table_args__ = (UniqueConstraint("organization_id", "holiday_date", name="uq_organization_holidays_org_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    holiday_date: Mapped[date] = mapped_column(Date)
    label: Mapped[str] = mapped_column(String(128))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class TeamMemberPlanningPattern(Base):
    __tablename__ = "team_member_planning_patterns"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    team_member_id: Mapped[int] = mapped_column(ForeignKey("team_members.id", ondelete="CASCADE"), index=True)
    label: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    rule: Mapped[dict] = mapped_column(JSON)
    severity: Mapped[str] = mapped_column(String(20), default="warning")
    display_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    team_member: Mapped[TeamMember] = relationship(back_populates="planning_patterns")


class ShiftTemplate(Base):
    __tablename__ = "shift_templates"
    __table_args__ = (UniqueConstraint("organization_id", "code", name="uq_shift_template_org_code"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    code: Mapped[str] = mapped_column(String(50), index=True)
    name: Mapped[str] = mapped_column(String(255))
    category: Mapped[str] = mapped_column(String(50))
    constraints: Mapped[list] = mapped_column(JSON, default=list)
    valuation_override: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    display_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    organization: Mapped["Organization"] = relationship(back_populates="shift_templates")
    variants: Mapped[list["ShiftVariant"]] = relationship(back_populates="shift_template", cascade="all, delete-orphan")
    shift_group_links: Mapped[list["ShiftGroupShiftTemplate"]] = relationship(
        back_populates="shift_template", cascade="all, delete-orphan"
    )


class ShiftVariant(Base):
    __tablename__ = "shift_variants"

    id: Mapped[int] = mapped_column(primary_key=True)
    shift_template_id: Mapped[int] = mapped_column(ForeignKey("shift_templates.id"))
    label: Mapped[str] = mapped_column(String(255))
    start_day_class: Mapped[str] = mapped_column(String(50))
    end_day_class: Mapped[str | None] = mapped_column(String(50))
    start_weekdays: Mapped[list | None] = mapped_column(JSON, nullable=True)
    end_weekdays: Mapped[list | None] = mapped_column(JSON, nullable=True)
    include_holidays: Mapped[bool] = mapped_column(Boolean, default=False)
    starts_at: Mapped[time] = mapped_column(Time)
    ends_at: Mapped[time] = mapped_column(Time)
    end_day_offset: Mapped[int] = mapped_column(Integer, default=0)
    required_count: Mapped[int] = mapped_column(Integer, default=1)
    constraints: Mapped[list] = mapped_column(JSON, default=list)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    shift_template: Mapped[ShiftTemplate] = relationship(back_populates="variants")


class PlanningPeriod(Base):
    __tablename__ = "planning_periods"
    __table_args__ = (UniqueConstraint("organization_id", "year", "month", name="uq_planning_period_org_month"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    year: Mapped[int] = mapped_column(Integer)
    month: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(50), default="draft")
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    organization: Mapped["Organization"] = relationship(back_populates="planning_periods")


class PlanningPeriodShiftGroupStatus(Base):
    __tablename__ = "planning_period_shift_group_statuses"
    __table_args__ = (
        UniqueConstraint("planning_period_id", "shift_group_id", name="uq_planning_period_shift_group_status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    planning_period_id: Mapped[int] = mapped_column(ForeignKey("planning_periods.id", ondelete="CASCADE"))
    shift_group_id: Mapped[int] = mapped_column(ForeignKey("shift_groups.id", ondelete="CASCADE"))
    status: Mapped[str] = mapped_column(String(50), default="draft")
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    working_major_version: Mapped[int | None] = mapped_column(Integer)
    working_minor_version: Mapped[int | None] = mapped_column(Integer)
    first_published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    planning_period: Mapped[PlanningPeriod] = relationship()
    shift_group: Mapped["ShiftGroup"] = relationship()


class PlanningPlanVersion(Base):
    __tablename__ = "planning_plan_versions"
    __table_args__ = (
        UniqueConstraint(
            "planning_period_id",
            "shift_group_id",
            "major_version",
            "minor_version",
            name="uq_planning_plan_version",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    planning_period_id: Mapped[int] = mapped_column(ForeignKey("planning_periods.id", ondelete="CASCADE"))
    shift_group_id: Mapped[int] = mapped_column(ForeignKey("shift_groups.id", ondelete="CASCADE"))
    major_version: Mapped[int] = mapped_column(Integer)
    minor_version: Mapped[int] = mapped_column(Integer)
    lifecycle_phase: Mapped[str] = mapped_column(String(50))
    trigger: Mapped[str] = mapped_column(String(50))
    note: Mapped[str | None] = mapped_column(Text)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    work_time_rule_set_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("work_time_rule_sets.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    planning_period: Mapped[PlanningPeriod] = relationship()
    shift_group: Mapped["ShiftGroup"] = relationship()
    created_by: Mapped["User | None"] = relationship()


class PlanVersionRosterSlot(Base):
    __tablename__ = "plan_version_roster_slots"
    __table_args__ = (
        UniqueConstraint(
            "plan_version_id",
            "slot_date",
            "shift_variant_id",
            "position",
            name="uq_plan_version_roster_slot",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    plan_version_id: Mapped[int] = mapped_column(ForeignKey("planning_plan_versions.id", ondelete="CASCADE"))
    shift_template_id: Mapped[int | None] = mapped_column(Integer)
    shift_variant_id: Mapped[int | None] = mapped_column(Integer)
    slot_date: Mapped[date] = mapped_column(Date)
    position: Mapped[int] = mapped_column(Integer, default=1)
    label: Mapped[str | None] = mapped_column(String(255))
    starts_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    day_class: Mapped[str | None] = mapped_column(String(50))
    source: Mapped[str] = mapped_column(String(50), default="template")
    template_code: Mapped[str | None] = mapped_column(String(100))
    template_name: Mapped[str | None] = mapped_column(String(255))
    variant_label: Mapped[str | None] = mapped_column(String(255))


class PlanVersionRosterAssignment(Base):
    __tablename__ = "plan_version_roster_assignments"
    __table_args__ = (
        UniqueConstraint(
            "plan_version_id",
            "slot_date",
            "shift_variant_id",
            "position",
            name="uq_plan_version_roster_assignment",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    plan_version_id: Mapped[int] = mapped_column(ForeignKey("planning_plan_versions.id", ondelete="CASCADE"))
    slot_date: Mapped[date] = mapped_column(Date)
    shift_variant_id: Mapped[int] = mapped_column(Integer)
    position: Mapped[int] = mapped_column(Integer, default=1)
    team_member_id: Mapped[int] = mapped_column(Integer)
    comment: Mapped[str | None] = mapped_column(Text)
    manual_override: Mapped[bool] = mapped_column(Boolean, default=False)


class PlanVersionPlanningCell(Base):
    __tablename__ = "plan_version_planning_cells"
    __table_args__ = (
        UniqueConstraint(
            "plan_version_id",
            "team_member_id",
            "cell_date",
            name="uq_plan_version_planning_cell",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    plan_version_id: Mapped[int] = mapped_column(ForeignKey("planning_plan_versions.id", ondelete="CASCADE"))
    team_member_id: Mapped[int] = mapped_column(Integer)
    cell_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(50))
    comment: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(50), default="manual")


class PlanVersionShiftIntent(Base):
    __tablename__ = "plan_version_shift_intents"
    __table_args__ = (
        UniqueConstraint(
            "plan_version_id",
            "team_member_id",
            "cell_date",
            "shift_template_id",
            "band",
            name="uq_plan_version_shift_intent",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    plan_version_id: Mapped[int] = mapped_column(ForeignKey("planning_plan_versions.id", ondelete="CASCADE"))
    team_member_id: Mapped[int] = mapped_column(Integer)
    cell_date: Mapped[date] = mapped_column(Date)
    shift_template_id: Mapped[int] = mapped_column(Integer)
    band: Mapped[str] = mapped_column(String(10), default="all", server_default="all")
    kind: Mapped[str] = mapped_column(String(20))
    source: Mapped[str] = mapped_column(String(50), default="manual")


class PlanVersionMemberNote(Base):
    __tablename__ = "plan_version_member_notes"
    __table_args__ = (
        UniqueConstraint("plan_version_id", "team_member_id", name="uq_plan_version_member_note"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    plan_version_id: Mapped[int] = mapped_column(ForeignKey("planning_plan_versions.id", ondelete="CASCADE"))
    team_member_id: Mapped[int] = mapped_column(Integer)
    summary: Mapped[str | None] = mapped_column(Text)
    wishes_response_received: Mapped[bool] = mapped_column(Boolean, default=False)


class PlanVersionTeamMember(Base):
    __tablename__ = "plan_version_team_members"
    __table_args__ = (
        UniqueConstraint("plan_version_id", "team_member_id", name="uq_plan_version_team_member"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    plan_version_id: Mapped[int] = mapped_column(ForeignKey("planning_plan_versions.id", ondelete="CASCADE"))
    team_member_id: Mapped[int] = mapped_column(Integer)
    first_name: Mapped[str] = mapped_column(String(255))
    last_name: Mapped[str] = mapped_column(String(255))
    nickname: Mapped[str | None] = mapped_column(String(64))
    email: Mapped[str | None] = mapped_column(String(255))
    employment_percentage: Mapped[int | None] = mapped_column(Integer)
    planning_preferences: Mapped[str | None] = mapped_column(Text)


class WorkTimeRuleSetPreset(Base):
    __tablename__ = "work_time_rule_set_presets"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    values_confirmed: Mapped[bool] = mapped_column(Boolean, default=True)
    rules: Mapped[list] = mapped_column(JSON, default=list)
    contract_groups: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class WorkTimeRuleSet(Base):
    __tablename__ = "work_time_rule_sets"
    __table_args__ = (
        UniqueConstraint("organization_id", "name", "version", name="uq_work_time_rule_set_org_name_version"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(255))
    version: Mapped[int] = mapped_column(Integer, default=1)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)
    rules: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class RosterSlot(Base):
    __tablename__ = "roster_slots"
    __table_args__ = (
        UniqueConstraint("planning_period_id", "slot_date", "shift_variant_id", "position", name="uq_roster_slot"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    planning_period_id: Mapped[int] = mapped_column(ForeignKey("planning_periods.id"))
    shift_template_id: Mapped[int | None] = mapped_column(ForeignKey("shift_templates.id"))
    shift_variant_id: Mapped[int | None] = mapped_column(ForeignKey("shift_variants.id"))
    slot_date: Mapped[date] = mapped_column(Date)
    position: Mapped[int] = mapped_column(Integer, default=1)
    label: Mapped[str | None] = mapped_column(String(255))
    starts_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    day_class: Mapped[str | None] = mapped_column(String(50))
    source: Mapped[str] = mapped_column(String(50), default="system")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    planning_period: Mapped[PlanningPeriod] = relationship()
    shift_template: Mapped[ShiftTemplate | None] = relationship()
    shift_variant: Mapped[ShiftVariant | None] = relationship()


class RosterSlotAssignment(Base):
    __tablename__ = "roster_slot_assignments"

    id: Mapped[int] = mapped_column(primary_key=True)
    roster_slot_id: Mapped[int] = mapped_column(ForeignKey("roster_slots.id"), unique=True)
    team_member_id: Mapped[int] = mapped_column(ForeignKey("team_members.id"))
    comment: Mapped[str | None] = mapped_column(Text)
    manual_override: Mapped[bool] = mapped_column(Boolean, default=False)
    source: Mapped[str] = mapped_column(String(50), default="manual")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    roster_slot: Mapped[RosterSlot] = relationship()
    team_member: Mapped[TeamMember] = relationship()


class PlanningCell(Base):
    __tablename__ = "planning_cells"
    __table_args__ = (
        UniqueConstraint(
            "planning_period_id",
            "shift_group_id",
            "team_member_id",
            "cell_date",
            name="uq_planning_cell",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    planning_period_id: Mapped[int] = mapped_column(ForeignKey("planning_periods.id"))
    shift_group_id: Mapped[int] = mapped_column(ForeignKey("shift_groups.id", ondelete="CASCADE"))
    team_member_id: Mapped[int] = mapped_column(ForeignKey("team_members.id"))
    cell_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(50))
    comment: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(50), default="manual")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    team_member: Mapped[TeamMember] = relationship()
    shift_group: Mapped["ShiftGroup"] = relationship()
    planning_period: Mapped[PlanningPeriod] = relationship()


class PlanningShiftIntent(Base):
    __tablename__ = "planning_shift_intents"
    __table_args__ = (
        UniqueConstraint(
            "planning_period_id",
            "team_member_id",
            "cell_date",
            "shift_group_id",
            "shift_template_id",
            "band",
            name="uq_planning_shift_intent",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    planning_period_id: Mapped[int] = mapped_column(ForeignKey("planning_periods.id", ondelete="CASCADE"))
    team_member_id: Mapped[int] = mapped_column(ForeignKey("team_members.id", ondelete="CASCADE"))
    cell_date: Mapped[date] = mapped_column(Date)
    shift_group_id: Mapped[int] = mapped_column(ForeignKey("shift_groups.id", ondelete="CASCADE"))
    shift_template_id: Mapped[int] = mapped_column(ForeignKey("shift_templates.id", ondelete="CASCADE"))
    band: Mapped[str] = mapped_column(String(10), default="all", server_default="all")
    kind: Mapped[str] = mapped_column(String(20))
    source: Mapped[str] = mapped_column(String(50), default="manual")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    planning_period: Mapped[PlanningPeriod] = relationship()
    team_member: Mapped[TeamMember] = relationship()
    shift_group: Mapped[ShiftGroup] = relationship()
    shift_template: Mapped[ShiftTemplate] = relationship()


class TeamMemberPeriodNote(Base):
    __tablename__ = "team_member_period_notes"
    __table_args__ = (
        UniqueConstraint(
            "planning_period_id",
            "shift_group_id",
            "team_member_id",
            name="uq_team_member_period_note",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    planning_period_id: Mapped[int] = mapped_column(ForeignKey("planning_periods.id"))
    shift_group_id: Mapped[int] = mapped_column(ForeignKey("shift_groups.id", ondelete="CASCADE"))
    team_member_id: Mapped[int] = mapped_column(ForeignKey("team_members.id"))
    summary: Mapped[str | None] = mapped_column(Text)
    wishes_response_received: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    team_member: Mapped[TeamMember] = relationship()
    shift_group: Mapped["ShiftGroup"] = relationship()
    planning_period: Mapped[PlanningPeriod] = relationship()


class OrganizationJoinRequest(Base):
    __tablename__ = "organization_join_requests"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    requester_user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    first_name: Mapped[str] = mapped_column(String(255))
    last_name: Mapped[str] = mapped_column(String(255))
    message: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(32), default="pending")
    resolution: Mapped[str | None] = mapped_column(String(32))
    resolved_team_member_id: Mapped[int | None] = mapped_column(ForeignKey("team_members.id", ondelete="SET NULL"))
    resolved_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    organization: Mapped["Organization"] = relationship(back_populates="join_requests")
    requester: Mapped["User"] = relationship(foreign_keys=[requester_user_id])


class OrganizationMembershipInvite(Base):
    __tablename__ = "organization_membership_invites"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    invitee_account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    invited_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    role: Mapped[str] = mapped_column(String(50))
    first_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    employment_percentage: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    team_member_shift_group_ids: Mapped[list | None] = mapped_column(JSON, nullable=True)
    planner_shift_group_ids: Mapped[list | None] = mapped_column(JSON, nullable=True)
    precreated_team_member_id: Mapped[int | None] = mapped_column(
        ForeignKey("team_members.id", ondelete="SET NULL"), nullable=True, index=True
    )
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    organization: Mapped["Organization"] = relationship(back_populates="membership_invites")
    invitee_account: Mapped["Account"] = relationship(foreign_keys=[invitee_account_id])
    invited_by: Mapped["User | None"] = relationship(foreign_keys=[invited_by_user_id])
    precreated_team_member: Mapped["TeamMember | None"] = relationship(foreign_keys=[precreated_team_member_id])


class SolverRun(Base):
    __tablename__ = "solver_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    planning_period_id: Mapped[int] = mapped_column(ForeignKey("planning_periods.id", ondelete="CASCADE"), index=True)
    shift_group_id: Mapped[int] = mapped_column(ForeignKey("shift_groups.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(50), default="queued", index=True)
    parameters: Mapped[dict] = mapped_column(JSON, default=dict)
    proposed_assignments: Mapped[list] = mapped_column(JSON, default=list)
    objective_breakdown: Mapped[dict] = mapped_column(JSON, default=dict)
    unfilled_slots: Mapped[list] = mapped_column(JSON, default=list)
    post_check_findings: Mapped[list] = mapped_column(JSON, default=list)
    rule_set_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("work_time_rule_sets.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    failure_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    cancel_requested: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    queued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    applied_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    change_set_id: Mapped[int | None] = mapped_column(
        ForeignKey("roster_change_sets.id", ondelete="SET NULL"),
        nullable=True,
    )

    organization: Mapped["Organization"] = relationship()
    planning_period: Mapped["PlanningPeriod"] = relationship()
    shift_group: Mapped["ShiftGroup"] = relationship()
    created_by: Mapped["User | None"] = relationship()


class RosterChangeSet(Base):
    __tablename__ = "roster_change_sets"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    planning_period_id: Mapped[int] = mapped_column(ForeignKey("planning_periods.id", ondelete="CASCADE"), index=True)
    shift_group_id: Mapped[int | None] = mapped_column(
        ForeignKey("shift_groups.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    actor: Mapped[str] = mapped_column(String(255))
    source: Mapped[str] = mapped_column(String(50))
    mode: Mapped[str] = mapped_column(String(32))
    status: Mapped[str] = mapped_column(String(32), index=True)
    reverts_change_set_id: Mapped[int | None] = mapped_column(
        ForeignKey("roster_change_sets.id", ondelete="SET NULL"),
        nullable=True,
    )
    label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    items: Mapped[list["RosterChangeSetItem"]] = relationship(
        back_populates="change_set",
        cascade="all, delete-orphan",
    )


class RosterChangeSetItem(Base):
    __tablename__ = "roster_change_set_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    change_set_id: Mapped[int] = mapped_column(ForeignKey("roster_change_sets.id", ondelete="CASCADE"), index=True)
    roster_slot_id: Mapped[int] = mapped_column(ForeignKey("roster_slots.id", ondelete="CASCADE"), index=True)
    before_team_member_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    after_team_member_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    before_manual_override: Mapped[bool] = mapped_column(Boolean, default=False)
    after_manual_override: Mapped[bool] = mapped_column(Boolean, default=False)
    before_comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    after_comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    outcome: Mapped[str] = mapped_column(String(32))
    findings: Mapped[list] = mapped_column(JSON, default=list)
    refusal_code: Mapped[str | None] = mapped_column(String(64), nullable=True)

    change_set: Mapped[RosterChangeSet] = relationship(back_populates="items")


class ShiftSwapRequest(Base):
    __tablename__ = "shift_swap_requests"
    __table_args__ = (
        Index(
            "uq_shift_swap_requests_active_offered_slot",
            "offered_slot_id",
            unique=True,
            sqlite_where=text(
                "status IN ('draft', 'open', 'claimed', 'targeted', 'accepted', 'approved')"
            ),
            postgresql_where=text(
                "status IN ('draft', 'open', 'claimed', 'targeted', 'accepted', 'approved')"
            ),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), index=True)
    planning_period_id: Mapped[int] = mapped_column(ForeignKey("planning_periods.id", ondelete="CASCADE"), index=True)
    shift_group_id: Mapped[int] = mapped_column(ForeignKey("shift_groups.id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(50), default="draft", index=True)
    offered_by_team_member_id: Mapped[int] = mapped_column(ForeignKey("team_members.id", ondelete="CASCADE"), index=True)
    offered_slot_id: Mapped[int] = mapped_column(ForeignKey("roster_slots.id", ondelete="CASCADE"), index=True)
    target_team_member_id: Mapped[int | None] = mapped_column(
        ForeignKey("team_members.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    counterparty_slot_id: Mapped[int | None] = mapped_column(
        ForeignKey("roster_slots.id", ondelete="SET NULL"),
        nullable=True,
    )
    warning_findings: Mapped[list] = mapped_column(JSON, default=list)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    resolved_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    applied_plan_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("planning_plan_versions.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    organization: Mapped["Organization"] = relationship()
    planning_period: Mapped["PlanningPeriod"] = relationship()
    shift_group: Mapped["ShiftGroup"] = relationship()
    offered_by: Mapped["TeamMember"] = relationship(foreign_keys=[offered_by_team_member_id])
    offered_slot: Mapped["RosterSlot"] = relationship(foreign_keys=[offered_slot_id])
    target_member: Mapped["TeamMember | None"] = relationship(foreign_keys=[target_team_member_id])
    counterparty_slot: Mapped["RosterSlot | None"] = relationship(foreign_keys=[counterparty_slot_id])
    created_by: Mapped["User | None"] = relationship(foreign_keys=[created_by_user_id])
    resolved_by: Mapped["User | None"] = relationship(foreign_keys=[resolved_by_user_id])
    applied_plan_version: Mapped["PlanningPlanVersion | None"] = relationship()


class AuthDeviceSession(Base):
    __tablename__ = "auth_device_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(128))
    platform: Mapped[str] = mapped_column(String(16))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    last_used_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_reason: Mapped[str | None] = mapped_column(String(64), nullable=True)


class AuthRefreshToken(Base):
    __tablename__ = "auth_refresh_tokens"
    __table_args__ = (
        Index(
            "uq_auth_refresh_tokens_one_current",
            "device_session_id",
            unique=True,
            sqlite_where=text("rotated_at IS NULL"),
            postgresql_where=text("rotated_at IS NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    device_session_id: Mapped[int] = mapped_column(
        ForeignKey("auth_device_sessions.id", ondelete="CASCADE"), index=True
    )
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    issued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    rotated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    actor: Mapped[str] = mapped_column(String(255))
    source: Mapped[str] = mapped_column(String(50))
    action: Mapped[str] = mapped_column(String(100))
    entity_type: Mapped[str] = mapped_column(String(100))
    entity_id: Mapped[str | None] = mapped_column(String(100))
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Notification(Base):
    __tablename__ = "notifications"
    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "recipient_user_id",
            "dedupe_key",
            name="uq_notification_org_recipient_dedupe",
        ),
        Index(
            "ix_notifications_recipient_inbox",
            "recipient_user_id",
            "dismissed_at",
            "created_at",
        ),
        Index("ix_notifications_expires_at", "expires_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"), index=True
    )
    recipient_user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    event_type: Mapped[str] = mapped_column(String(64))
    category: Mapped[str] = mapped_column(String(32))
    subject_type: Mapped[str] = mapped_column(String(32), default="shift_swap_request")
    subject_id: Mapped[int] = mapped_column(Integer)
    actor_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    dismissed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    dedupe_key: Mapped[str] = mapped_column(String(160))

    organization: Mapped["Organization"] = relationship()
    recipient_user: Mapped["User"] = relationship(foreign_keys=[recipient_user_id])
    actor_user: Mapped["User | None"] = relationship(foreign_keys=[actor_user_id])
    deliveries: Mapped[list["NotificationDelivery"]] = relationship(
        back_populates="notification", cascade="all, delete-orphan"
    )


class NotificationDelivery(Base):
    __tablename__ = "notification_deliveries"
    __table_args__ = (
        Index("ix_notification_deliveries_due", "status", "deliver_after"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    notification_id: Mapped[int] = mapped_column(
        ForeignKey("notifications.id", ondelete="CASCADE"), index=True
    )
    channel: Mapped[str] = mapped_column(String(16), default="email")
    mode: Mapped[str] = mapped_column(String(16), default="immediate")
    status: Mapped[str] = mapped_column(String(24), default="pending")
    deliver_after: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    claimed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    claimed_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    attempt_count: Mapped[int] = mapped_column(Integer, default=0)
    last_attempt_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    provider_message_id: Mapped[str | None] = mapped_column(String(160), nullable=True)
    digest_key: Mapped[str | None] = mapped_column(String(120), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    notification: Mapped["Notification"] = relationship(back_populates="deliveries")


class UserNotificationPreference(Base):
    __tablename__ = "user_notification_preferences"
    __table_args__ = (
        UniqueConstraint("user_id", "category", name="uq_user_notification_preference"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    category: Mapped[str] = mapped_column(String(32))
    in_app_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    email_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    delivery_mode: Mapped[str] = mapped_column(String(16), default="immediate")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    user: Mapped["User"] = relationship()
