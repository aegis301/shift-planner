from datetime import date as date_type
from datetime import datetime, time
from decimal import Decimal
from typing import Annotated, Any, Literal, Self

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

PlanningPeriodStatus = Literal["draft", "preliminary", "published"]

PLANNED_DUTY_STATUSES: set[str] = set()

PlanningDayStatusColorPreset = Literal[
    "rose",
    "violet",
    "amber",
    "slate",
    "emerald",
    "sky",
    "cyan",
    "orange",
    "lime",
    "fuchsia",
    "zinc",
    "indigo",
    "teal",
]

PlanningShiftIntentKind = Literal["wish", "no_go"]
PlanningShiftIntentBand = Literal["all", "day", "night"]


class UserShiftGroupBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    is_active: bool = True


class UserCapabilities(BaseModel):
    admin: bool
    planning: bool
    team_member_portal: bool


class OrganizationBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    plan_tier: str


class MembershipSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    membership_id: int
    organization: OrganizationBrief
    role: str
    team_member_id: int | None = None


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    auth_kind: Literal["user"] = "user"
    id: int
    email: EmailStr
    role: str
    locale: str
    organization_id: int
    organization: OrganizationBrief
    team_member_id: int | None = None
    shift_groups: list[UserShiftGroupBrief] = Field(default_factory=list)
    planner_shift_groups: list[UserShiftGroupBrief] = Field(default_factory=list)
    organization_shift_groups: list[UserShiftGroupBrief] = Field(default_factory=list)
    capabilities: UserCapabilities
    memberships: list[MembershipSummary] = Field(default_factory=list)
    organization_timezone: str = "Europe/Berlin"


class AccountSessionRead(BaseModel):
    auth_kind: Literal["account"] = "account"
    email: EmailStr
    locale: str
    memberships: list[MembershipSummary] = Field(default_factory=list)


AuthLoginResponse = Annotated[UserRead | AccountSessionRead, Field(discriminator="auth_kind")]
AuthMeResponse = Annotated[UserRead | AccountSessionRead, Field(discriminator="auth_kind")]


class ActiveOrganizationInput(BaseModel):
    organization_slug: str = Field(min_length=1, max_length=64)


class LoginInput(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=256)


class TokenIssueInput(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=256)
    device_name: str = Field(min_length=1, max_length=128)
    platform: Literal["ios", "android", "web", "other"]


class TokenRefreshInput(BaseModel):
    refresh_token: str = Field(min_length=1, max_length=512)


class TokenPairRead(BaseModel):
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    session: Annotated[UserRead | AccountSessionRead, Field(discriminator="auth_kind")]


class UserReadWithAccessToken(UserRead):
    access_token: str | None = None


class DeviceSessionRead(BaseModel):
    id: int
    name: str
    platform: Literal["ios", "android", "web", "other"]
    created_at: datetime
    last_used_at: datetime
    expires_at: datetime
    revoked_at: datetime | None = None
    current: bool


class RegisterAccountInput(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=256)
    password_confirm: str = Field(min_length=8, max_length=256)
    locale: str = Field(default="de", pattern=r"^(de|en)$")

    @model_validator(mode="after")
    def register_passwords_match(self) -> Self:
        if self.password != self.password_confirm:
            raise ValueError("passwords_do_not_match")
        return self


class OnboardingCreateOrganizationInput(BaseModel):
    organization_name: str = Field(min_length=1, max_length=255)
    organization_slug: str = Field(min_length=3, max_length=64)


class CreateOrganizationMembershipInput(BaseModel):
    organization_name: str = Field(min_length=1, max_length=255)
    organization_slug: str = Field(min_length=3, max_length=64)


class OnboardingJoinOrganizationInput(BaseModel):
    organization_slug: str = Field(min_length=1, max_length=64)
    first_name: str = Field(min_length=1, max_length=255)
    last_name: str = Field(min_length=1, max_length=255)
    message: str | None = Field(default=None, max_length=2000)


class JoinRequestResubmitInput(BaseModel):
    first_name: str = Field(min_length=1, max_length=255)
    last_name: str = Field(min_length=1, max_length=255)
    message: str | None = Field(default=None, max_length=2000)


class AddOrganizationMembershipInput(BaseModel):
    organization_slug: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=256)
    first_name: str = Field(min_length=1, max_length=255)
    last_name: str = Field(min_length=1, max_length=255)
    message: str | None = Field(default=None, max_length=2000)


class DeleteAccountInput(BaseModel):
    password: str = Field(min_length=1, max_length=256)


class AdminResetUserPasswordInput(BaseModel):
    password: str = Field(min_length=8, max_length=256)
    password_confirm: str = Field(min_length=8, max_length=256)

    @model_validator(mode="after")
    def passwords_match(self) -> Self:
        if self.password != self.password_confirm:
            raise ValueError("passwords_do_not_match")
        return self


class ChangePasswordInput(BaseModel):
    current_password: str = Field(min_length=1, max_length=256)
    password: str = Field(min_length=8, max_length=256)
    password_confirm: str = Field(min_length=8, max_length=256)

    @model_validator(mode="after")
    def passwords_match(self) -> Self:
        if self.password != self.password_confirm:
            raise ValueError("passwords_do_not_match")
        return self


class OrganizationLookupResponse(BaseModel):
    slug: str
    name: str


class RegisterCreateOrganizationInput(BaseModel):
    organization_name: str = Field(min_length=1, max_length=255)
    organization_slug: str = Field(min_length=3, max_length=64)
    email: EmailStr
    password: str = Field(min_length=8, max_length=256)
    password_confirm: str = Field(min_length=8, max_length=256)
    locale: str = Field(default="de", pattern=r"^(de|en)$")

    @model_validator(mode="after")
    def register_passwords_match(self) -> Self:
        if self.password != self.password_confirm:
            raise ValueError("passwords_do_not_match")
        return self


class RegisterJoinOrganizationInput(BaseModel):
    organization_slug: str = Field(min_length=1, max_length=64)
    email: EmailStr
    password: str = Field(min_length=8, max_length=256)
    password_confirm: str = Field(min_length=8, max_length=256)
    first_name: str = Field(min_length=1, max_length=255)
    last_name: str = Field(min_length=1, max_length=255)
    message: str | None = Field(default=None, max_length=2000)
    locale: str = Field(default="de", pattern=r"^(de|en)$")

    @model_validator(mode="after")
    def register_passwords_match(self) -> Self:
        if self.password != self.password_confirm:
            raise ValueError("passwords_do_not_match")
        return self


class OrganizationUpdateInput(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    organization_slug: str | None = Field(default=None, min_length=3, max_length=64)
    timezone: str | None = Field(default=None, min_length=1, max_length=64)


class OrganizationReadForAdmin(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    plan_tier: str
    timezone: str = "Europe/Berlin"


class OrganizationUserRead(BaseModel):
    id: int
    email: EmailStr
    role: str
    locale: str
    is_active: bool
    linked_team_member_id: int | None
    linked_team_member_label: str | None


OrganizationUserAssignableRole = Literal["admin", "planner", "team_member"]


class OrganizationUserRolePatch(BaseModel):
    role: OrganizationUserAssignableRole


StaffDirectoryLinkStatus = Literal[
    "team_member_only",
    "login_only",
    "login_unlinked",
    "linked_ok",
    "linked_wrong_user",
    "linked_foreign_user",
]


class OrganizationStaffDirectoryRow(BaseModel):
    email: str
    team_member_id: int | None
    team_member_label: str | None
    team_member_is_active: bool | None
    user_id: int | None
    user_role: str | None
    user_is_active: bool | None
    linked_user_id: int | None
    linked_user_role: str | None
    linked_user_is_active: bool | None
    link_status: StaffDirectoryLinkStatus


class JoinRequestRead(BaseModel):
    id: int
    organization_id: int
    requester_user_id: int
    requester_email: str
    first_name: str
    last_name: str
    message: str | None
    status: str
    resolution: str | None
    resolved_team_member_id: int | None
    created_at: datetime


OrganizationInviteRole = Literal["planner", "team_member"]


class OrganizationInviteCreate(BaseModel):
    invitee_email: EmailStr
    role: OrganizationInviteRole = "team_member"
    message: str | None = None
    prepare_team_member_profile: bool = False
    first_name: str | None = None
    last_name: str | None = None
    employment_percentage: int = Field(default=100, ge=1, le=100)
    notes: str | None = None
    shift_group_ids: list[int] = Field(default_factory=list)
    planner_shift_group_ids: list[int] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_role_payload(self) -> Self:
        if self.role == "planner" and not self.planner_shift_group_ids:
            raise ValueError("planner_shift_group_ids is required for planner invites")
        if self.role == "team_member" and self.prepare_team_member_profile:
            if not (self.first_name or "").strip() or not (self.last_name or "").strip():
                raise ValueError("first_name and last_name are required when preparing a team member profile")
            if not self.shift_group_ids:
                raise ValueError("shift_group_ids is required when preparing a team member profile")
        return self


class OrganizationInviteAcceptInput(BaseModel):
    first_name: str | None = Field(default=None, max_length=255)
    last_name: str | None = Field(default=None, max_length=255)
    employment_percentage: int | None = Field(default=None, ge=1, le=100)
    shift_group_ids: list[int] | None = None
    notes: str | None = None


class OrganizationMembershipInviteRead(BaseModel):
    id: int
    organization_id: int
    invitee_email: str
    role: str
    status: str
    message: str | None
    first_name: str | None
    last_name: str | None
    employment_percentage: int | None
    shift_group_ids: list[int]
    planner_shift_group_ids: list[int]
    has_precreated_team_member: bool
    created_at: datetime


class ShiftGroupInviteOption(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    is_active: bool = True


class OrganizationMembershipInvitePendingRead(BaseModel):
    id: int
    organization: OrganizationBrief
    role: str
    message: str | None
    first_name: str | None
    last_name: str | None
    needs_profile_on_accept: bool
    has_precreated_team_member: bool
    accept_shift_groups: list[ShiftGroupInviteOption] = Field(default_factory=list)
    created_at: datetime


class DeleteOrganizationInput(BaseModel):
    confirm_organization_name: str = Field(min_length=1, max_length=255)


class ApproveJoinCreateTeamMemberInput(BaseModel):
    first_name: str = Field(min_length=1, max_length=255)
    last_name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    employment_percentage: int = Field(default=100, ge=1, le=100)
    notes: str | None = None
    shift_group_ids: list[int] = Field(default_factory=list)


class ApproveJoinLinkTeamMemberBody(BaseModel):
    team_member_id: int


def _normalize_optional_nickname(value: object) -> object:
    if value is None:
        return None
    if not isinstance(value, str):
        return value
    text = value.strip()
    return text if text else None


class ShiftGroupMembershipRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    team_member_id: int
    shift_group_id: int
    start_date: date_type
    end_date: date_type | None = None


class TeamMemberCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=255)
    last_name: str = Field(min_length=1, max_length=255)
    nickname: str | None = Field(default=None, max_length=64)
    email: EmailStr
    employment_percentage: int = Field(default=100, ge=1, le=100)
    notes: str | None = None
    planning_preferences: str | None = None
    shift_group_ids: list[int] = Field(default_factory=list)
    user_id: int | None = None

    @field_validator("nickname", mode="before")
    @classmethod
    def _nickname_create(cls, value: object) -> object:
        return _normalize_optional_nickname(value)


class TeamMemberUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=255)
    last_name: str | None = Field(default=None, min_length=1, max_length=255)
    nickname: str | None = Field(default=None, max_length=64)
    email: EmailStr | None = None
    employment_percentage: int | None = Field(default=None, ge=1, le=100)
    notes: str | None = None
    planning_preferences: str | None = None
    is_active: bool | None = None
    user_id: int | None = None

    @model_validator(mode="before")
    @classmethod
    def _reject_shift_group_ids(cls, data: object) -> object:
        if isinstance(data, dict) and "shift_group_ids" in data:
            raise ValueError(
                "shift_group_ids is not accepted on a team member update; "
                "edit membership with PUT /api/v1/shift-groups/{id}/memberships"
            )
        return data

    @field_validator("nickname", mode="before")
    @classmethod
    def _nickname_update(cls, value: object) -> object:
        return _normalize_optional_nickname(value)


class TeamMemberSelfUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=255)
    last_name: str | None = Field(default=None, min_length=1, max_length=255)
    nickname: str | None = Field(default=None, max_length=64)
    email: EmailStr | None = None
    notes: str | None = None
    planning_preferences: str | None = None

    @field_validator("nickname", mode="before")
    @classmethod
    def _nickname_self(cls, value: object) -> object:
        return _normalize_optional_nickname(value)


class TeamMemberRead(TeamMemberCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    created_at: datetime
    shift_group_memberships: list[ShiftGroupMembershipRead] = Field(default_factory=list)


ShiftTemplateCategoryCode = Literal["bereitschaftsdienst", "rufdienst", "spaetdienst", "other"]
CreditMode = Literal["duration", "factor", "none"]
AbsenceKind = Literal["vacation", "sick", "other", "none"]
ContractWeekday = Literal["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


class RegularWeekPatternDay(BaseModel):
    weekday: ContractWeekday
    start: time
    end: time


class ContractCategoryRule(BaseModel):
    category: ShiftTemplateCategoryCode
    counts_toward_contract: bool = True
    credit_mode: CreditMode
    credit_factor: Decimal | None = None
    holiday_credit_bonus: Decimal = Field(default=Decimal("0"), ge=0, le=100)
    statutory_factor: Decimal = Field(ge=0, le=1)
    call_outs_count_as_work: bool = False

    @model_validator(mode="after")
    def validate_credit_factor(self) -> Self:
        if self.credit_mode == "factor":
            if self.credit_factor is None:
                raise ValueError("credit_factor is required when credit_mode is factor")
            if self.credit_factor < 0 or self.credit_factor > 1:
                raise ValueError("credit_factor must be between 0 and 1")
        elif self.credit_factor is not None:
            raise ValueError("credit_factor is only allowed when credit_mode is factor")
        return self


class ContractStatusMapping(BaseModel):
    code: str = Field(min_length=1, max_length=64)
    absence_kind: AbsenceKind
    consumes_vacation: bool = False
    counts_as_work_day: bool = False


class ContractGroupCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    display_order: int = 0
    is_active: bool = True
    weekly_hours_at_100: Decimal = Field(ge=0, le=168)
    vacation_days_at_100: Decimal = Field(ge=0, le=366)
    regular_week_pattern: list[RegularWeekPatternDay] = Field(default_factory=list)
    category_rules: list[ContractCategoryRule] = Field(default_factory=list)
    status_mappings: list[ContractStatusMapping] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_nested_collections(self) -> Self:
        categories = [rule.category for rule in self.category_rules]
        if len(categories) != len(set(categories)):
            raise ValueError("category_rules must not repeat a category")
        codes = [row.code for row in self.status_mappings]
        if len(codes) != len(set(codes)):
            raise ValueError("status_mappings must not repeat a code")
        return self


class ContractGroupUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    display_order: int | None = None
    is_active: bool | None = None
    weekly_hours_at_100: Decimal | None = Field(default=None, ge=0, le=168)
    vacation_days_at_100: Decimal | None = Field(default=None, ge=0, le=366)
    regular_week_pattern: list[RegularWeekPatternDay] | None = None
    category_rules: list[ContractCategoryRule] | None = None
    status_mappings: list[ContractStatusMapping] | None = None

    @model_validator(mode="after")
    def validate_nested_collections(self) -> Self:
        if self.category_rules is not None:
            categories = [rule.category for rule in self.category_rules]
            if len(categories) != len(set(categories)):
                raise ValueError("category_rules must not repeat a category")
        if self.status_mappings is not None:
            codes = [row.code for row in self.status_mappings]
            if len(codes) != len(set(codes)):
                raise ValueError("status_mappings must not repeat a code")
        return self


class ContractGroupRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    display_order: int
    is_active: bool
    weekly_hours_at_100: Decimal
    vacation_days_at_100: Decimal
    regular_week_pattern: list[RegularWeekPatternDay]
    category_rules: list[ContractCategoryRule]
    status_mappings: list[ContractStatusMapping]
    created_at: datetime


class EmploymentPeriodWrite(BaseModel):
    contract_group_id: int
    employment_percentage: int = Field(ge=1, le=100)
    start_date: date_type
    end_date: date_type | None = None

    @model_validator(mode="after")
    def validate_range(self) -> Self:
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self


class EmploymentPeriodRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    team_member_id: int
    contract_group_id: int
    employment_percentage: int
    start_date: date_type
    end_date: date_type | None = None


class EmploymentPeriodsReplace(BaseModel):
    periods: list[EmploymentPeriodWrite]


class TimeAccountOpeningUpsert(BaseModel):
    as_of_date: date_type
    overtime_minutes: int = 0
    vacation_days_remaining: Decimal = Field(default=Decimal("0"))
    sick_days_used_ytd: Decimal = Field(default=Decimal("0"))
    fairness_balances: dict[str, float] = Field(default_factory=dict)


class TimeAccountOpeningRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    team_member_id: int
    as_of_date: date_type
    overtime_minutes: int
    vacation_days_remaining: Decimal
    sick_days_used_ytd: Decimal
    fairness_balances: dict[str, float] = Field(default_factory=dict)


WorkTimeConsentType = Literal["opt_out"]


class WorkTimeConsentCreate(BaseModel):
    consent_type: WorkTimeConsentType = "opt_out"
    tier: str = Field(min_length=1, max_length=64)
    valid_from: date_type
    signed_document_reference: str | None = Field(default=None, max_length=255)
    notice_period_months: int = Field(default=6, ge=1, le=24)


class WorkTimeConsentRevoke(BaseModel):
    revoked_at: date_type | None = None
    notice_period_months: int | None = Field(default=None, ge=1, le=24)


class WorkTimeConsentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    team_member_id: int
    consent_type: WorkTimeConsentType
    tier: str
    valid_from: date_type
    signed_document_reference: str | None = None
    recorded_by_user_id: int | None = None
    revoked_at: date_type | None = None
    notice_period_months: int
    effective_until: date_type | None = None
    created_at: datetime


class WorkTimeConsentPlanFinding(BaseModel):
    planning_plan_version_id: int
    planning_period_id: int
    year: int
    month: int
    shift_group_id: int
    warning_codes: list[str] = Field(default_factory=list)


class WorkTimeConsentRevokeRead(BaseModel):
    consent: WorkTimeConsentRead
    affected_plans: list[WorkTimeConsentPlanFinding] = Field(default_factory=list)


TimeEntryKind = Literal["work", "absence", "call_out", "in_duty_activity"]
TimeEntrySource = Literal["roster", "day_status", "manual", "duty_activity"]
DutyActivityKind = Literal["call_out", "in_duty_activity"]
DutyUtilizationBandCode = Literal["stufe_i", "stufe_ii", "full_work"]


class TimeEntryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    team_member_id: int
    entry_date: date_type
    kind: TimeEntryKind
    source: TimeEntrySource
    all_day: bool
    started_at: datetime | None = None
    ended_at: datetime | None = None
    duration_minutes: int
    statutory_minutes: int = 0
    credited_minutes: int = 0
    counts_toward_contract: bool
    consumes_vacation: bool
    shift_template_category: str | None = None
    planning_day_status_code: str | None = None
    roster_slot_id: int | None = None
    shift_group_id: int | None = None
    comment: str | None = None
    reason: dict[str, Any] | None = None
    derived_snapshot: dict[str, Any] | None = None
    corrected_fields: list[str] = Field(default_factory=list)


class TimeEntryCreate(BaseModel):
    team_member_id: int
    entry_date: date_type
    kind: TimeEntryKind
    all_day: bool = False
    started_at: datetime | None = None
    ended_at: datetime | None = None
    duration_minutes: int = Field(default=0, ge=0)
    statutory_minutes: int = Field(default=0, ge=0)
    credited_minutes: int = Field(default=0, ge=0)
    counts_toward_contract: bool = True
    consumes_vacation: bool = False
    shift_template_category: str | None = None
    planning_day_status_code: str | None = None
    comment: str | None = None


class TimeEntryUpdate(BaseModel):
    kind: TimeEntryKind | None = None
    all_day: bool | None = None
    started_at: datetime | None = None
    ended_at: datetime | None = None
    duration_minutes: int | None = Field(default=None, ge=0)
    statutory_minutes: int | None = Field(default=None, ge=0)
    credited_minutes: int | None = Field(default=None, ge=0)
    counts_toward_contract: bool | None = None
    consumes_vacation: bool | None = None
    shift_template_category: str | None = None
    planning_day_status_code: str | None = None
    comment: str | None = None


class DutyActivityReason(BaseModel):
    model_config = ConfigDict(extra="allow")

    code: str | None = Field(default=None, max_length=64)
    note: str | None = Field(default=None, max_length=2000)


DutyActivityViewerRole = Literal["admin", "planner"]


class DutyActivityAccessPolicy(BaseModel):
    individual_read_roles: list[DutyActivityViewerRole] = Field(default_factory=list)
    retention_months: int = Field(default=24, ge=1, le=120)
    purpose_statement: str = ""
    small_group_threshold: int = Field(default=5, ge=2, le=100)

    @field_validator("individual_read_roles", mode="before")
    @classmethod
    def _unique_roles(cls, value: object) -> object:
        if not value:
            return []
        if isinstance(value, list):
            seen: list[str] = []
            for item in value:
                if item in {"admin", "planner"} and item not in seen:
                    seen.append(item)
            return seen
        return value


class DutyActivityAccessPolicyUpdate(BaseModel):
    individual_read_roles: list[DutyActivityViewerRole] | None = None
    retention_months: int | None = Field(default=None, ge=1, le=120)
    purpose_statement: str | None = None
    small_group_threshold: int | None = Field(default=None, ge=2, le=100)


class DutyActivityPurposeRead(BaseModel):
    purpose_statement: str
    acknowledged: bool
    acknowledged_at: datetime | None = None


class DutyActivityCreate(BaseModel):
    roster_slot_id: int = Field(ge=1)
    kind: DutyActivityKind
    started_at: datetime
    ended_at: datetime | None = None
    reason: DutyActivityReason | None = None
    team_member_id: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def validate_interval(self) -> Self:
        if self.ended_at is not None and self.ended_at <= self.started_at:
            raise ValueError("ended_at must be after started_at")
        return self


class DutyActivityUpdate(BaseModel):
    ended_at: datetime | None = None
    reason: DutyActivityReason | None = None


class DutyUtilizationCoverage(BaseModel):
    recorded_duty_count: int
    duty_count: int
    coverage_ratio: Decimal


class DutyUtilizationSlotRead(BaseModel):
    roster_slot_id: int
    shift_template_id: int | None = None
    slot_date: date_type
    duty_minutes: int
    worked_minutes: int
    utilization_ratio: Decimal
    utilization_percent: Decimal
    band: DutyUtilizationBandCode | None = None
    exceeds_on_call_threshold: bool
    has_activity_record: bool


class DutyUtilizationAggregateRead(BaseModel):
    shift_template_id: int | None = None
    worked_minutes: int
    duty_minutes: int
    utilization_ratio: Decimal
    utilization_percent: Decimal
    band: DutyUtilizationBandCode | None = None
    exceeds_on_call_threshold: bool
    coverage: DutyUtilizationCoverage


class DutyUtilizationPeriodRead(DutyUtilizationAggregateRead):
    planning_period_id: int
    templates: list[DutyUtilizationAggregateRead] = Field(default_factory=list)
    slots: list[DutyUtilizationSlotRead] = Field(default_factory=list)


class TimeEntryDeriveRequest(BaseModel):
    start_date: date_type
    end_date: date_type
    member_ids: list[int] | None = None


class TimeEntryReconciliationItem(BaseModel):
    id: int
    team_member_id: int
    entry_date: date_type
    source: TimeEntrySource
    derived: dict[str, Any] | None = None
    effective: TimeEntryRead
    corrected_fields: list[str] = Field(default_factory=list)
    diverges: bool


class HoursLedgerTotals(BaseModel):
    contract_target_minutes: int
    statutory_minutes: int
    credited_minutes: int
    credited_minutes_toward_contract: int
    absence_count: int
    vacation_days_consumed: Decimal
    opening_overtime_minutes: int
    running_overtime_minutes: int
    vacation_days_remaining: Decimal | None = None


class HoursLedgerRead(BaseModel):
    team_member_id: int
    start_date: date_type
    end_date: date_type
    opening: TimeAccountOpeningRead | None = None
    totals: HoursLedgerTotals
    entries: list[TimeEntryRead]
    reconciliation: list[TimeEntryReconciliationItem] = Field(default_factory=list)


class ShiftGroupCreate(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=255)
    display_order: int = 0
    is_active: bool = True


class ShiftGroupUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=50)
    name: str | None = Field(default=None, min_length=1, max_length=255)
    display_order: int | None = None
    is_active: bool | None = None


class ShiftGroupRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    display_order: int
    is_active: bool
    created_at: datetime
    team_member_ids: list[int] = Field(default_factory=list)
    team_member_memberships: list[ShiftGroupMembershipRead] = Field(default_factory=list)
    shift_template_ids: list[int] = Field(default_factory=list)


class ShiftGroupTeamMemberIdsPut(BaseModel):
    team_member_ids: list[int] = Field(default_factory=list)


class ShiftGroupMembershipWrite(BaseModel):
    team_member_id: int = Field(ge=1)
    start_date: date_type
    end_date: date_type | None = None

    @model_validator(mode="after")
    def _validate_range(self) -> Self:
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self


class ShiftGroupMembershipsPut(BaseModel):
    memberships: list[ShiftGroupMembershipWrite] = Field(default_factory=list)


class ShiftGroupTemplateIdsPut(BaseModel):
    shift_template_ids: list[int] = Field(default_factory=list)


DayClass = Literal["any", "weekday", "weekend", "holiday"]
ShiftTemplateCategory = Literal["bereitschaftsdienst", "rufdienst", "spaetdienst", "other"]
ConstraintSeverity = Literal["info", "warning", "error"]
WorkTimeCallOutHandling = Literal["interrupt", "restart", "ignore"]
WorkTimeDutyPeriod = Literal["week", "month", "quarter", "year"]


class WorkTimeRuleMaxDailyWorkingTime(BaseModel):
    type: Literal["max_daily_working_time"] = "max_daily_working_time"
    severity: ConstraintSeverity = "error"
    source_note: str = ""
    base_hours: Decimal = Field(gt=0, le=24)
    extended_hours: Decimal = Field(gt=0, le=24)
    extension_requires_duty_hours: Decimal = Field(ge=0, le=24)


class WorkTimeRuleMinRestPeriod(BaseModel):
    type: Literal["min_rest_period"] = "min_rest_period"
    severity: ConstraintSeverity = "error"
    source_note: str = ""
    hours: Decimal = Field(gt=0, le=48)
    reducible_to_hours: Decimal | None = Field(default=None, gt=0, le=48)
    compensation_window_days: int = Field(ge=1, le=365)
    call_out_handling: WorkTimeCallOutHandling = "interrupt"


class WorkTimeRuleRestAfterLongDuty(BaseModel):
    type: Literal["rest_after_long_duty"] = "rest_after_long_duty"
    severity: ConstraintSeverity = "error"
    source_note: str = ""
    trigger_hours: Decimal = Field(gt=0, le=48)
    mandatory_rest_hours: Decimal = Field(gt=0, le=48)


class WorkTimeRuleWeeklyAverageCap(BaseModel):
    type: Literal["weekly_average_cap"] = "weekly_average_cap"
    severity: ConstraintSeverity = "warning"
    source_note: str = ""
    hours: Decimal = Field(gt=0, le=168)
    reference_period_months: int = Field(ge=1, le=24)
    rolling: bool = True


class WorkTimeRuleOptOutWeeklyCap(BaseModel):
    type: Literal["opt_out_weekly_cap"] = "opt_out_weekly_cap"
    severity: ConstraintSeverity = "warning"
    source_note: str = ""
    hours_by_tier: dict[str, Decimal]
    reference_period_months: int = Field(ge=1, le=24)

    @model_validator(mode="after")
    def validate_tiers(self) -> Self:
        if not self.hours_by_tier:
            raise ValueError("hours_by_tier must not be empty")
        return self


class WorkTimeRuleMaxConsecutiveWorkDays(BaseModel):
    type: Literal["max_consecutive_work_days"] = "max_consecutive_work_days"
    severity: ConstraintSeverity = "warning"
    source_note: str = ""
    days: int = Field(ge=1, le=31)


class WorkTimeRuleMaxDutiesPerPeriod(BaseModel):
    type: Literal["max_duties_per_period"] = "max_duties_per_period"
    severity: ConstraintSeverity = "warning"
    source_note: str = ""
    count: int = Field(ge=1, le=366)
    period: WorkTimeDutyPeriod
    additional_allowance_per_quarter: int = Field(default=0, ge=0, le=31)
    categories: list[ShiftTemplateCategory] = Field(
        default_factory=lambda: ["bereitschaftsdienst"],
        min_length=1,
    )


class WorkTimeRuleDocumentationRequirement(BaseModel):
    type: Literal["documentation_requirement"] = "documentation_requirement"
    severity: ConstraintSeverity = "info"
    source_note: str = ""
    threshold_hours: Decimal = Field(ge=0, le=24)
    retention_months: int = Field(ge=1, le=120)


class WorkTimeRuleDutyUtilizationBands(BaseModel):
    type: Literal["duty_utilization_bands"] = "duty_utilization_bands"
    severity: ConstraintSeverity = "info"
    source_note: str = ""
    stufe_i_max_percent: Decimal = Field(ge=0, le=100)
    on_call_max_percent: Decimal = Field(ge=0, le=100)

    @model_validator(mode="after")
    def validate_band_order(self) -> Self:
        if self.on_call_max_percent < self.stufe_i_max_percent:
            raise ValueError("on_call_max_percent must be on or after stufe_i_max_percent")
        return self


WorkTimeRule = Annotated[
    WorkTimeRuleMaxDailyWorkingTime
    | WorkTimeRuleMinRestPeriod
    | WorkTimeRuleRestAfterLongDuty
    | WorkTimeRuleWeeklyAverageCap
    | WorkTimeRuleOptOutWeeklyCap
    | WorkTimeRuleMaxConsecutiveWorkDays
    | WorkTimeRuleMaxDutiesPerPeriod
    | WorkTimeRuleDocumentationRequirement
    | WorkTimeRuleDutyUtilizationBands,
    Field(discriminator="type"),
]


class WorkTimeRuleSetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    rules: list[WorkTimeRule] = Field(default_factory=list)
    is_active: bool | None = None


class WorkTimeRuleSetUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    rules: list[WorkTimeRule] | None = None
    is_active: bool | None = None


class WorkTimeRuleSetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    name: str
    version: int
    is_active: bool
    rules: list[WorkTimeRule]
    created_at: datetime
    updated_at: datetime


class WorkTimePresetContractGroup(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    weekly_hours_at_100: Decimal = Field(ge=0, le=168)
    vacation_days_at_100: Decimal = Field(ge=0, le=366)
    category_rules: list[ContractCategoryRule] = Field(default_factory=list)


class WorkTimeRuleSetPresetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    values_confirmed: bool
    rules: list[WorkTimeRule]
    contract_groups: list[WorkTimePresetContractGroup]
    created_at: datetime
    updated_at: datetime


class WorkTimeRuleSetAdoptRequest(BaseModel):
    is_active: bool | None = None


class WorkTimeRuleSetAdoptRead(BaseModel):
    rule_set: WorkTimeRuleSetRead
    contract_groups: list[ContractGroupRead]


_PROPERTY_REQUIREMENT_MAX_ITEMS = 32
_PROPERTY_REQUIREMENT_MAX_DEPTH = 8
_PROPERTY_REQUIREMENT_MAX_NODES = 64


class TeamMemberPropertyRequirementAtom(BaseModel):
    model_config = ConfigDict(extra="ignore")

    kind: Literal["atom"] = "atom"
    property_definition_id: int = Field(ge=1)
    op: str = Field(min_length=1, max_length=32)
    value: Any


class TeamMemberPropertyRequirementAll(BaseModel):
    model_config = ConfigDict(extra="ignore")

    kind: Literal["all"] = "all"
    items: list["TeamMemberPropertyRequirementExpr"] = Field(
        min_length=1, max_length=_PROPERTY_REQUIREMENT_MAX_ITEMS
    )


class TeamMemberPropertyRequirementAny(BaseModel):
    model_config = ConfigDict(extra="ignore")

    kind: Literal["any"] = "any"
    items: list["TeamMemberPropertyRequirementExpr"] = Field(
        min_length=1, max_length=_PROPERTY_REQUIREMENT_MAX_ITEMS
    )


TeamMemberPropertyRequirementExpr = Annotated[
    TeamMemberPropertyRequirementAll | TeamMemberPropertyRequirementAny | TeamMemberPropertyRequirementAtom,
    Field(discriminator="kind"),
]

TeamMemberPropertyRequirementAll.model_rebuild()
TeamMemberPropertyRequirementAny.model_rebuild()

ShiftConstraintType = Literal[
    "no_additional_same_day",
    "min_rest_hours",
    "no_cross_day_into_unavailable_day",
    "unavailable_overlap_policy",
    "max_assignments_per_month",
    "requires_coupled_shift",
    "team_member_property_requirement",
]

UnavailableOverlapPolicyMode = Literal["inherit", "allow", "warn", "block"]


class ShiftConstraint(BaseModel):
    type: ShiftConstraintType
    severity: ConstraintSeverity = "warning"
    min_rest_hours: int | None = Field(default=None, ge=1, le=48)
    max_assignments_per_month: int | None = Field(default=None, ge=1, le=31)
    paired_shift_variant_id: int | None = Field(default=None, ge=1)
    partner_day_offset: int = Field(default=1, ge=-7, le=7)
    unavailable_overlap_mode: UnavailableOverlapPolicyMode | None = None
    property_requirement: TeamMemberPropertyRequirementExpr | None = None

    @model_validator(mode="before")
    @classmethod
    def migrate_legacy_enforcement(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        next_data = dict(data)
        if "severity" in next_data:
            next_data.pop("enforcement", None)
            return next_data
        enforcement = next_data.pop("enforcement", None)
        if enforcement == "block":
            next_data["severity"] = "error"
        elif enforcement == "warning":
            next_data["severity"] = "warning"
        return next_data

    @model_validator(mode="after")
    def validate_min_rest_hours(self) -> Self:
        if self.type == "min_rest_hours":
            if self.min_rest_hours is None:
                raise ValueError("min_rest_hours is required for min_rest_hours constraints")
            self.max_assignments_per_month = None
            self.paired_shift_variant_id = None
            self.partner_day_offset = 1
            self.property_requirement = None
            return self
        if self.type == "max_assignments_per_month":
            if self.max_assignments_per_month is None:
                raise ValueError("max_assignments_per_month is required for max_assignments_per_month constraints")
            self.min_rest_hours = None
            self.paired_shift_variant_id = None
            self.partner_day_offset = 1
            self.property_requirement = None
            return self
        if self.type == "requires_coupled_shift":
            if self.paired_shift_variant_id is None:
                raise ValueError("paired_shift_variant_id is required for requires_coupled_shift constraints")
            self.min_rest_hours = None
            self.max_assignments_per_month = None
            self.property_requirement = None
            return self
        if self.type == "team_member_property_requirement":
            if self.property_requirement is None:
                raise ValueError("property_requirement is required for team_member_property_requirement constraints")
            self.min_rest_hours = None
            self.max_assignments_per_month = None
            self.paired_shift_variant_id = None
            self.partner_day_offset = 1
            self.unavailable_overlap_mode = None
            return self
        if self.type == "unavailable_overlap_policy":
            if self.unavailable_overlap_mode is None:
                raise ValueError("unavailable_overlap_mode is required for unavailable_overlap_policy constraints")
            self.min_rest_hours = None
            self.max_assignments_per_month = None
            self.paired_shift_variant_id = None
            self.partner_day_offset = 1
            self.property_requirement = None
            return self
        if self.type == "no_cross_day_into_unavailable_day":
            self.min_rest_hours = None
            self.max_assignments_per_month = None
            self.paired_shift_variant_id = None
            self.partner_day_offset = 1
            self.unavailable_overlap_mode = None
            self.property_requirement = None
            return self
        self.min_rest_hours = None
        self.max_assignments_per_month = None
        self.paired_shift_variant_id = None
        self.partner_day_offset = 1
        self.unavailable_overlap_mode = None
        self.property_requirement = None
        return self


PatternWeekday = Literal["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
ALL_PATTERN_WEEKDAYS: tuple[PatternWeekday, ...] = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
MemberPatternRuleType = Literal[
    "avoid_time_window",
    "allowed_calendar_week_parity",
    "iso_week_cycle",
    "recurring_weekday_status",
]
MemberPatternHardType = Literal["allowed_calendar_week_parity", "iso_week_cycle"]
TimeWindowAnchor = Literal["slot_start_day", "any_overlap_day"]


class AvoidTimeWindowBand(BaseModel):
    weekdays: list[PatternWeekday] = Field(min_length=1)
    window_start: time
    window_end: time
    match_mode: Literal["overlap"] = "overlap"
    anchor: TimeWindowAnchor = "any_overlap_day"


class AvoidTimeWindowMemberPatternRule(BaseModel):
    model_config = ConfigDict(extra="ignore")

    type: Literal["avoid_time_window"] = "avoid_time_window"
    match_mode: Literal["overlap"] = "overlap"
    windows: list[AvoidTimeWindowBand] = Field(min_length=1, max_length=32)

    @model_validator(mode="before")
    @classmethod
    def _legacy_flat_window_to_windows(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        if data.get("type") != "avoid_time_window":
            return data
        if data.get("windows"):
            return data
        weekdays = data.get("weekdays")
        window_start = data.get("window_start")
        window_end = data.get("window_end")
        if weekdays and window_start is not None and window_end is not None:
            rest = {k: v for k, v in data.items() if k not in ("weekdays", "window_start", "window_end", "anchor")}
            rest["windows"] = [
                {
                    "weekdays": weekdays,
                    "window_start": window_start,
                    "window_end": window_end,
                    "match_mode": data.get("match_mode", "overlap"),
                    "anchor": data.get("anchor", "any_overlap_day"),
                }
            ]
            return rest
        return data


class AllowedCalendarWeekParityMemberPatternRule(BaseModel):
    type: Literal["allowed_calendar_week_parity"] = "allowed_calendar_week_parity"
    parity: Literal["even", "odd"]
    status: str = "frei"


class IsoWeekCycleMemberPatternRule(BaseModel):
    type: Literal["iso_week_cycle"] = "iso_week_cycle"
    cycle_weeks: int = Field(ge=1, le=52)
    on_weeks: int = Field(ge=0, le=52)
    anchor_iso_year: int = Field(ge=2000, le=2100)
    anchor_iso_week: int = Field(ge=1, le=53)
    off_status: str = "frei"
    wishes_weekdays: list[PatternWeekday] | None = None
    roster_weekdays: list[PatternWeekday] | None = None
    allow_weekend_roster: bool = False

    @model_validator(mode="after")
    def validate_on_weeks(self) -> Self:
        if self.on_weeks > self.cycle_weeks:
            raise ValueError("on_weeks cannot exceed cycle_weeks")
        return self


class RecurringWeekdayStatusMemberPatternRule(BaseModel):
    type: Literal["recurring_weekday_status"] = "recurring_weekday_status"
    weekdays: list[PatternWeekday] = Field(min_length=1)
    status: str


MemberPlanningPatternRule = Annotated[
    AvoidTimeWindowMemberPatternRule
    | AllowedCalendarWeekParityMemberPatternRule
    | IsoWeekCycleMemberPatternRule
    | RecurringWeekdayStatusMemberPatternRule,
    Field(discriminator="type"),
]


class OrganizationMemberPatternPolicy(BaseModel):
    hard_types: list[MemberPatternHardType] = Field(default_factory=list)

    @field_validator("hard_types", mode="before")
    @classmethod
    def _only_parity_hard_types(cls, value: object) -> object:
        if not value:
            return []
        allowed = {"allowed_calendar_week_parity", "iso_week_cycle"}
        if isinstance(value, list):
            return [item for item in value if item in allowed]
        return value


class TeamMemberPlanningPatternUpsertItem(BaseModel):
    label: str = Field(min_length=1, max_length=255)
    is_active: bool = True
    rule: MemberPlanningPatternRule
    severity: ConstraintSeverity = "warning"
    display_order: int = Field(default=0, ge=0, le=10_000)


class TeamMemberPlanningPatternsReplace(BaseModel):
    patterns: list[TeamMemberPlanningPatternUpsertItem] = Field(default_factory=list)


class TeamMemberPlanningPatternRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    team_member_id: int
    label: str
    is_active: bool
    rule: dict[str, Any]
    severity: ConstraintSeverity
    display_order: int
    created_at: datetime
    updated_at: datetime


class OrganizationMemberPatternPolicyRead(BaseModel):
    hard_types: list[MemberPatternHardType] = Field(default_factory=list)

    @field_validator("hard_types", mode="before")
    @classmethod
    def _filter_hard_types_read(cls, value: object) -> object:
        if not value:
            return []
        allowed = {"allowed_calendar_week_parity", "iso_week_cycle"}
        if isinstance(value, list):
            return [item for item in value if item in allowed]
        return value


class OrganizationMemberPatternPolicyUpdate(BaseModel):
    hard_types: list[MemberPatternHardType] = Field(default_factory=list)

    @field_validator("hard_types", mode="before")
    @classmethod
    def _filter_hard_types_update(cls, value: object) -> object:
        if not value:
            return []
        allowed = {"allowed_calendar_week_parity", "iso_week_cycle"}
        if isinstance(value, list):
            return [item for item in value if item in allowed]
        return value


TeamMemberPropertyType = Literal["number", "date", "select", "multi_select", "text"]
_SELECT_PROPERTY_TYPES = frozenset({"select", "multi_select"})


class TeamMemberPropertyDefinitionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    type: TeamMemberPropertyType
    options: list[str] = Field(default_factory=list)
    editable_by_team_member: bool = True
    display_order: int = Field(default=0, ge=0, le=10_000)
    is_active: bool = True

    @field_validator("options", mode="before")
    @classmethod
    def _normalize_options(cls, value: object) -> list[str]:
        if value is None:
            return []
        if not isinstance(value, list):
            raise ValueError("options must be a list")
        return [str(item).strip() for item in value if str(item).strip()]

    @model_validator(mode="after")
    def _validate_options_for_type(self) -> Self:
        if self.type in _SELECT_PROPERTY_TYPES:
            if not self.options:
                raise ValueError("options are required for select and multi_select property types")
        elif self.options:
            raise ValueError("options are only allowed for select and multi_select property types")
        return self


class TeamMemberPropertyDefinitionUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    type: TeamMemberPropertyType | None = None
    options: list[str] | None = None
    editable_by_team_member: bool | None = None
    display_order: int | None = Field(default=None, ge=0, le=10_000)
    is_active: bool | None = None

    @field_validator("options", mode="before")
    @classmethod
    def _normalize_options(cls, value: object) -> object:
        if value is None:
            return None
        if not isinstance(value, list):
            raise ValueError("options must be a list")
        return [str(item).strip() for item in value if str(item).strip()]


class TeamMemberPropertyDefinitionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    name: str
    type: TeamMemberPropertyType
    options: list[str] = Field(default_factory=list)
    editable_by_team_member: bool
    display_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class TeamMemberPropertyMatrixMember(BaseModel):
    id: int
    first_name: str
    last_name: str
    nickname: str | None = None
    is_active: bool


class TeamMemberPropertyMatrixValue(BaseModel):
    team_member_id: int
    property_definition_id: int
    value: Any


class TeamMemberPropertyMatrixRead(BaseModel):
    definitions: list[TeamMemberPropertyDefinitionRead]
    members: list[TeamMemberPropertyMatrixMember]
    values: list[TeamMemberPropertyMatrixValue]


TeamMemberPropertyFilterOperator = Literal[
    "is_empty",
    "is_not_empty",
    "contains",
    "equals",
    "not_equals",
    "contains_any",
    "contains_all",
    "greater_than",
    "greater_or_equal",
    "less_than",
    "less_or_equal",
    "before",
    "on_or_before",
    "after",
    "on_or_after",
]


class TeamMemberPropertyMatrixFilter(BaseModel):
    property_definition_id: int
    operator: TeamMemberPropertyFilterOperator
    value: Any = None


class TeamMemberPropertyMatrixSearch(BaseModel):
    active_members_only: bool = True
    active_definitions_only: bool = True
    filters: list[TeamMemberPropertyMatrixFilter] = Field(default_factory=list, max_length=20)


class OrganizationHolidayCreate(BaseModel):
    holiday_date: date_type
    label: str = Field(min_length=1, max_length=128)


class OrganizationHolidayUpdate(BaseModel):
    holiday_date: date_type | None = None
    label: str | None = Field(default=None, min_length=1, max_length=128)


class OrganizationHolidayRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    holiday_date: date_type
    label: str
    created_at: datetime
    updated_at: datetime


class OrganizationHolidaySkippedGroup(BaseModel):
    planning_period_id: int
    year: int
    month: int
    shift_group_id: int
    shift_group_name: str


class OrganizationHolidayRosterSyncRead(BaseModel):
    """What changing an organization holiday did to existing planning months."""

    planning_period_ids: list[int] = Field(default_factory=list)
    slots_updated: int = 0
    slots_added: int = 0
    slots_removed: int = 0
    assignments_kept: int = 0
    assignments_cleared: int = 0
    skipped_published: list[OrganizationHolidaySkippedGroup] = Field(default_factory=list)


class OrganizationHolidayWriteRead(OrganizationHolidayRead):
    roster_sync: OrganizationHolidayRosterSyncRead


class OrganizationHolidayDeleteRead(BaseModel):
    deleted: bool
    roster_sync: OrganizationHolidayRosterSyncRead


class PlanningDayStatusDefinitionCreate(BaseModel):
    code: str = Field(min_length=1, max_length=32)
    label: str = Field(min_length=1, max_length=64)
    color_preset: PlanningDayStatusColorPreset
    blocks_roster_assignment: bool = True
    is_active: bool = True


class PlanningDayStatusDefinitionUpdate(BaseModel):
    label: str | None = Field(default=None, min_length=1, max_length=64)
    color_preset: PlanningDayStatusColorPreset | None = None
    blocks_roster_assignment: bool | None = None
    is_active: bool | None = None


class PlanningDayStatusDefinitionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    code: str
    label: str
    color_preset: PlanningDayStatusColorPreset
    blocks_roster_assignment: bool
    display_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class TeamMemberPropertyValueUpsertItem(BaseModel):
    property_definition_id: int
    value: Any | None = None


class TeamMemberPropertyValuesReplace(BaseModel):
    values: list[TeamMemberPropertyValueUpsertItem] = Field(default_factory=list)


class TeamMemberPropertyValueRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    organization_id: int
    team_member_id: int
    property_definition_id: int
    value: Any | None = None
    name: str
    type: TeamMemberPropertyType
    options: list[str] = Field(default_factory=list)
    editable_by_team_member: bool
    display_order: int
    is_active: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None


def _normalize_weekday_allowlist(value: list[PatternWeekday] | None) -> list[PatternWeekday] | None:
    if not value:
        return None
    seen: set[PatternWeekday] = set()
    unique: list[PatternWeekday] = []
    for code in value:
        if code not in seen:
            seen.add(code)
            unique.append(code)
    return unique or None


class ShiftVariantCreate(BaseModel):
    label: str = Field(min_length=1, max_length=255)
    start_day_class: DayClass = "any"
    end_day_class: DayClass | None = None
    start_weekdays: list[PatternWeekday] | None = None
    end_weekdays: list[PatternWeekday] | None = None
    include_holidays: bool = False
    starts_at: time
    ends_at: time
    end_day_offset: int = Field(default=0, ge=0, le=1)
    required_count: int = Field(default=1, ge=1, le=20)
    constraints: list[ShiftConstraint] = Field(default_factory=list)

    @field_validator("start_weekdays", "end_weekdays", mode="before")
    @classmethod
    def normalize_weekday_allowlists(cls, value: list[PatternWeekday] | None) -> list[PatternWeekday] | None:
        if value is None:
            return None
        if not isinstance(value, list):
            raise ValueError("weekdays must be a list")
        return _normalize_weekday_allowlist(value)


class ShiftVariantUpdate(BaseModel):
    label: str | None = Field(default=None, min_length=1, max_length=255)
    start_day_class: DayClass | None = None
    end_day_class: DayClass | None = None
    start_weekdays: list[PatternWeekday] | None = None
    end_weekdays: list[PatternWeekday] | None = None
    include_holidays: bool | None = None
    starts_at: time | None = None
    ends_at: time | None = None
    end_day_offset: int | None = Field(default=None, ge=0, le=1)
    required_count: int | None = Field(default=None, ge=1, le=20)
    constraints: list[ShiftConstraint] | None = None
    is_active: bool | None = None

    @field_validator("start_weekdays", "end_weekdays", mode="before")
    @classmethod
    def normalize_weekday_allowlists(cls, value: list[PatternWeekday] | None) -> list[PatternWeekday] | None:
        if value is None:
            return None
        if not isinstance(value, list):
            raise ValueError("weekdays must be a list")
        return _normalize_weekday_allowlist(value)


class ShiftVariantRead(ShiftVariantCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    shift_template_id: int
    is_active: bool
    created_at: datetime


class ShiftTemplateCreate(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=255)
    category: ShiftTemplateCategory = "bereitschaftsdienst"
    display_order: int = 0
    constraints: list[ShiftConstraint] = Field(default_factory=list)
    valuation_override: ContractCategoryRule | None = None


class ShiftTemplateUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=50)
    name: str | None = Field(default=None, min_length=1, max_length=255)
    category: ShiftTemplateCategory | None = None
    display_order: int | None = None
    constraints: list[ShiftConstraint] | None = None
    is_active: bool | None = None
    valuation_override: ContractCategoryRule | None = None


class ShiftTemplateRead(ShiftTemplateCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    created_at: datetime
    variants: list[ShiftVariantRead] = Field(default_factory=list)


class GeneratedRosterSlotPreview(BaseModel):
    slot_date: date_type
    label: str
    starts_at: datetime
    ends_at: datetime
    day_class: str
    template_id: int
    template_code: str
    template_name: str
    variant_id: int
    variant_label: str
    category: str
    position: int


class ShiftTemplatePreviewRequest(BaseModel):
    year: int = Field(ge=2020, le=2100)
    month: int = Field(ge=1, le=12)


class PlanningPeriodCreate(BaseModel):
    year: int = Field(ge=2020, le=2100)
    month: int = Field(ge=1, le=12)


class ShiftGroupPlanningStatusRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    shift_group_id: int
    status: PlanningPeriodStatus
    published_at: datetime | None = None
    working_major_version: int | None = None
    working_minor_version: int | None = None
    first_published_at: datetime | None = None


PlanVersionLifecyclePhase = Literal["preliminary", "published"]
PlanVersionTrigger = Literal["status_preliminary", "status_published", "manual_save", "swap_apply"]


class PlanVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    planning_period_id: int
    shift_group_id: int
    major_version: int
    minor_version: int
    lifecycle_phase: PlanVersionLifecyclePhase
    trigger: PlanVersionTrigger
    note: str | None = None
    created_by_user_id: int | None = None
    work_time_rule_set_version_id: int | None = None
    created_at: datetime

    @property
    def label(self) -> str:
        return f"{self.major_version}.{self.minor_version}"


class PlanVersionListRead(BaseModel):
    working_major_version: int | None = None
    working_minor_version: int | None = None
    versions: list[PlanVersionRead] = Field(default_factory=list)


class PlanVersionSaveRequest(BaseModel):
    major_version: int | None = Field(default=None, ge=0)
    minor_version: int | None = Field(default=None, ge=0)
    note: str | None = None


class PlanVersionTransitionRequest(BaseModel):
    major_version: int | None = Field(default=None, ge=0)
    minor_version: int | None = Field(default=None, ge=0)
    note: str | None = None
    is_major_update: bool = False


class PlanningPeriodRead(PlanningPeriodCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: PlanningPeriodStatus
    published_at: datetime | None = None
    created_at: datetime
    shift_group_statuses: list[ShiftGroupPlanningStatusRead] = Field(default_factory=list)


class RosterSlotRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    planning_period_id: int
    shift_template_id: int | None = None
    shift_variant_id: int | None = None
    slot_date: date_type
    position: int
    label: str | None = None
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    day_class: str | None = None
    template_code: str | None = None
    template_name: str | None = None
    variant_label: str | None = None
    category: str | None = None
    source: str
    created_at: datetime
    updated_at: datetime


class RosterSlotAssignmentUpsert(BaseModel):
    roster_slot_id: int
    team_member_id: int
    comment: str | None = None
    manual_override: bool = False


class RosterSlotAssignmentClear(BaseModel):
    roster_slot_id: int


class RosterSlotAssignmentRead(RosterSlotAssignmentUpsert):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    created_at: datetime
    updated_at: datetime
    change_set_id: int | None = None


class PlanningCellBase(BaseModel):
    team_member_id: int
    cell_date: date_type
    status: str = Field(min_length=1, max_length=32)
    comment: str | None = None
    source: str = "manual"


class PlanningCellUpsert(BaseModel):
    team_member_id: int
    cell_date: date_type
    status: str = Field(min_length=1, max_length=32)
    comment: str | None = None
    expected_updated_at: datetime | None = None


class PlanningCellBulkUpsert(BaseModel):
    cells: list[PlanningCellUpsert]


class PlanningCellClearItem(BaseModel):
    team_member_id: int
    cell_date: date_type
    expected_updated_at: datetime | None = None


class PlanningCellClear(BaseModel):
    team_member_id: int | None = None
    cell_date: date_type | None = None
    expected_updated_at: datetime | None = None
    cells: list[PlanningCellClearItem] | None = None


class PlanningCellConflict(BaseModel):
    team_member_id: int
    cell_date: date_type
    outcome: Literal["conflict"] = "conflict"


class PlanningCellRead(PlanningCellBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    planning_period_id: int
    shift_group_id: int
    created_at: datetime
    updated_at: datetime


class PlanningCellBulkResult(BaseModel):
    cells: list[PlanningCellRead]
    conflicts: list[PlanningCellConflict] = Field(default_factory=list)


class MatrixTemplateSlotDay(BaseModel):
    cell_date: date_type
    shift_template_id: int
    shift_group_id: int | None = None
    has_day: bool = False
    has_night: bool = False


class PlanningShiftIntentUpsert(BaseModel):
    team_member_id: int
    cell_date: date_type
    shift_group_id: int
    shift_template_id: int
    band: PlanningShiftIntentBand = "all"
    kind: PlanningShiftIntentKind | None = None


class PlanningShiftIntentBulkUpsert(BaseModel):
    intents: list[PlanningShiftIntentUpsert]


class PlanningShiftIntentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    planning_period_id: int
    team_member_id: int
    cell_date: date_type
    shift_group_id: int
    shift_template_id: int
    band: PlanningShiftIntentBand = "all"
    kind: PlanningShiftIntentKind
    source: str
    created_at: datetime
    updated_at: datetime


class MatrixTeamMember(BaseModel):
    id: int
    first_name: str
    last_name: str
    nickname: str | None = None
    email: EmailStr
    employment_percentage: int
    planning_preferences: str | None = None


class MatrixDay(BaseModel):
    date: date_type
    weekday: str


class PlanningMatrixRead(BaseModel):
    planning_period: PlanningPeriodRead
    shift_group_planning_status: ShiftGroupPlanningStatusRead | None = None
    team_members: list[MatrixTeamMember]
    days: list[MatrixDay]
    cells: list[PlanningCellRead]
    day_status_definitions: list[PlanningDayStatusDefinitionRead] = Field(default_factory=list)
    shift_templates: list[ShiftTemplateRead] = Field(default_factory=list)
    shift_intents: list[PlanningShiftIntentRead] = Field(default_factory=list)
    template_slot_days: list[MatrixTemplateSlotDay] = Field(default_factory=list)


class RosterMatrixRead(BaseModel):
    planning_period: PlanningPeriodRead
    shift_group_planning_status: ShiftGroupPlanningStatusRead | None = None
    team_members: list[MatrixTeamMember]
    days: list[MatrixDay]
    shift_templates: list[ShiftTemplateRead] = Field(default_factory=list)
    slots: list[RosterSlotRead]
    assignments: list[RosterSlotAssignmentRead]
    planning_cells: list[PlanningCellRead]
    day_status_definitions: list[PlanningDayStatusDefinitionRead] = Field(default_factory=list)
    shift_intents: list[PlanningShiftIntentRead] = Field(default_factory=list)


class RosterSlotSyncSummary(BaseModel):
    added_count: int
    removed_count: int
    updated_count: int
    assignments_cleared_count: int


class RosterMatrixSyncRead(BaseModel):
    matrix: RosterMatrixRead
    sync: RosterSlotSyncSummary


class PeriodRosterRefreshMember(BaseModel):
    team_member_id: int
    display_name: str


class PeriodRosterRefreshRemoval(BaseModel):
    team_member_id: int
    display_name: str
    wishes: int
    intents: int
    notes: int
    assignments: int


class PeriodRosterRefreshPreview(BaseModel):
    added: list[PeriodRosterRefreshMember]
    removed: list[PeriodRosterRefreshRemoval]
    requires_confirmation: bool


class PeriodRosterRefreshRequest(BaseModel):
    confirm_removals: bool = False


class PeriodRosterRefreshResult(BaseModel):
    added_count: int
    removed_count: int


class TeamMemberPeriodNoteUpsert(BaseModel):
    team_member_id: int
    summary: str | None = None
    wishes_response_received: bool = False
    planning_preferences: str | None = None
    sync_planning_preferences: bool = False


class TeamMemberPeriodNoteRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    planning_period_id: int
    shift_group_id: int
    team_member_id: int
    summary: str | None = None
    wishes_response_received: bool
    created_at: datetime
    updated_at: datetime


class ValidationWarning(BaseModel):
    code: str
    severity: Literal["info", "warning", "error"] = "warning"
    message: str
    team_member_id: int | None = None
    assignment_id: int | None = None
    request_id: int | None = None
    date: date_type | None = None
    details: dict[str, Any] = Field(default_factory=dict)


SlotCandidateRefusalCode = Literal[
    "not_on_period_roster",
    "not_in_covering_group",
    "no_go",
    "unavailable_day_status",
    "blocking_rule",
]


class SlotCandidateRefusalRead(BaseModel):
    code: SlotCandidateRefusalCode
    rule_code: str | None = None
    message: str | None = None


class SlotCandidateRead(BaseModel):
    team_member_id: int
    display_name: str
    status: Literal["ok", "warning", "blocked", "ineligible"]
    refusal: SlotCandidateRefusalRead | None = None
    findings: list[ValidationWarning] = Field(default_factory=list)
    wish: bool = False
    no_go: bool = False
    day_status: str | None = None
    fairness_deviation: float | None = None
    is_current_assignee: bool = False


class SlotCandidateHistoryRead(BaseModel):
    id: int
    action: str
    actor: str
    created_at: datetime
    team_member_id: int | None = None


class SlotCandidateSwapRead(BaseModel):
    id: int
    kind: str
    status: str
    offered_by_team_member_id: int
    target_team_member_id: int | None = None


class SlotCandidatesRead(BaseModel):
    roster_slot_id: int
    planning_period_id: int
    shift_group_id: int
    slot_date: date_type
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    day_class: str | None = None
    template_name: str | None = None
    variant_label: str | None = None
    category: str | None = None
    candidates: list[SlotCandidateRead]
    assignment_history: list[SlotCandidateHistoryRead] = Field(default_factory=list)
    swap_requests: list[SlotCandidateSwapRead] = Field(default_factory=list)


class ComplianceRestViolation(BaseModel):
    code: str
    severity: str
    date: date_type | None = None
    message: str
    rest_minutes: int | None = None
    compensation_pending: bool = False


class ComplianceMemberReport(BaseModel):
    team_member_id: int
    display_name: str
    statutory_minutes: int
    credited_minutes: int
    weekly_average_minutes: int
    weekly_cap_minutes: int
    weekly_cap_source: Literal["base", "opt_out"]
    weekly_cap_tier: str | None = None
    weekly_cap_consent_id: int | None = None
    consecutive_work_days: int
    consecutive_work_days_limit: int | None = None
    duty_count: int
    duty_count_allowed: int | None = None
    duty_count_period: str | None = None
    documentation_days_above_threshold: int
    documentation_days_recorded: int
    rest_violations: list[ComplianceRestViolation] = Field(default_factory=list)
    findings: list[ValidationWarning] = Field(default_factory=list)


class ComplianceRuleSetRef(BaseModel):
    id: int
    name: str
    version: int


class ComplianceReportRead(BaseModel):
    planning_period_id: int
    year: int
    month: int
    shift_group_id: int | None = None
    generated_at: datetime
    rule_set: ComplianceRuleSetRef | None = None
    members: list[ComplianceMemberReport] = Field(default_factory=list)
    findings: list[ValidationWarning] = Field(default_factory=list)


FairnessMetric = Literal["duty_count", "statutory_minutes"]
FairnessDayFilter = Literal["any", "weekend_holiday"]


class FairnessDimension(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    metric: FairnessMetric
    day_filter: FairnessDayFilter = "any"
    night: bool = False
    category: str | None = None


class FairnessPolicy(BaseModel):
    window_months: int = Field(default=12, ge=1, le=36)
    dimensions: list[FairnessDimension] = Field(default_factory=list)

    @field_validator("dimensions")
    @classmethod
    def _unique_dimension_ids(cls, value: list[FairnessDimension]) -> list[FairnessDimension]:
        seen: set[str] = set()
        for item in value:
            if item.id in seen:
                raise ValueError("dimension ids must be unique")
            seen.add(item.id)
        return value


class FairnessPolicyUpdate(BaseModel):
    window_months: int | None = Field(default=None, ge=1, le=36)
    dimensions: list[FairnessDimension] | None = None


class FairnessDimensionValue(BaseModel):
    dimension_id: str
    actual: float
    expected: float
    deviation_absolute: float
    deviation_normalized: float


class FairnessMemberAccount(BaseModel):
    team_member_id: int
    display_name: str
    dimensions: list[FairnessDimensionValue] = Field(default_factory=list)


class FairnessWindow(BaseModel):
    start_year: int
    start_month: int
    end_year: int
    end_month: int
    months: int


class FairnessAccountsRead(BaseModel):
    planning_period_id: int
    year: int
    month: int
    shift_group_id: int | None = None
    window: FairnessWindow
    dimensions: list[FairnessDimension] = Field(default_factory=list)
    members: list[FairnessMemberAccount] = Field(default_factory=list)


class AuditLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    actor: str
    source: str
    action: str
    entity_type: str
    entity_id: str | None
    details: dict[str, Any]
    created_at: datetime


class ShiftCategoryCount(BaseModel):
    category: str
    count: int


class MonthCategorySeries(BaseModel):
    year: int
    month: int
    categories: list[ShiftCategoryCount]


class ShiftTemplateCount(BaseModel):
    shift_template_id: int
    template_code: str | None = None
    template_name: str | None = None
    count: int


class MonthTemplateSeries(BaseModel):
    year: int
    month: int
    templates: list[ShiftTemplateCount]


class DashboardPeriodCard(BaseModel):
    period_id: int
    year: int
    month: int
    status: str
    slot_count: int
    assigned_count: int
    unassigned_count: int
    validation_errors: int = 0
    validation_warnings: int = 0


class DashboardValidationCodeCount(BaseModel):
    code: str
    count: int
    severity: Literal["warning", "error"]


class DashboardWorkloadRow(BaseModel):
    team_member_id: int
    name: str
    employment_percentage: int
    total: int
    on_call_duty: int
    standby_duty: int
    late_duty: int
    other: int
    weekend_holiday_shifts: int
    conflicts: int


class DashboardStaffSnapshot(BaseModel):
    linked_ok: int = 0
    team_member_only: int = 0
    login_unlinked: int = 0
    linked_wrong_user: int = 0
    linked_foreign_user: int = 0
    login_only: int = 0


class DashboardKpiCounts(BaseModel):
    active_team_members: int
    active_shift_groups: int
    active_shift_templates: int
    pending_join_requests: int


class DashboardPeriodStatusCount(BaseModel):
    status: str
    count: int


class DashboardWishesDayStatusCount(BaseModel):
    status: str
    count: int


class DashboardUpcomingSlot(BaseModel):
    roster_slot_id: int
    slot_date: date_type
    template_code: str | None
    template_name: str | None
    starts_at: datetime | None
    ends_at: datetime | None
    category: str | None = None
    variant_label: str | None = None
    day_class: str | None = None
    period_year: int | None = None
    period_month: int | None = None


class AdminDashboardRead(BaseModel):
    year: int
    shift_group_id: int | None = None
    kpis: DashboardKpiCounts
    staff_snapshot: DashboardStaffSnapshot
    period_status_counts: list[DashboardPeriodStatusCount]
    periods: list[DashboardPeriodCard]
    year_shift_distribution: list[MonthCategorySeries]
    current_period: DashboardPeriodCard | None = None


class PlannerDashboardRead(BaseModel):
    year: int
    shift_group_id: int | None = None
    shift_group_code: str
    shift_group_name: str
    shift_group_member_count: int
    current_period: DashboardPeriodCard | None
    periods: list[DashboardPeriodCard]
    current_month_categories: list[ShiftCategoryCount]
    workload_rows: list[DashboardWorkloadRow]
    unassigned_slots: int
    validation_by_code: list[DashboardValidationCodeCount]
    wishes_response_percent: int
    wishes_responded_count: int
    wishes_total_count: int


class TeamMemberDashboardRead(BaseModel):
    year: int
    shift_group_id: int | None = None
    team_member_id: int
    periods: list[DashboardPeriodCard]
    shifts_by_month: list[MonthTemplateSeries]
    current_period: DashboardPeriodCard | None
    wishes_day_statuses: list[DashboardWishesDayStatusCount]
    my_validation_errors: int
    my_validation_warnings: int
    upcoming_slots: list[DashboardUpcomingSlot]
    past_slots: list[DashboardUpcomingSlot] = []


class SolverObjectiveWeights(BaseModel):
    unfilled: int = Field(default=10000, ge=0)
    duty_count: int = Field(default=250, ge=0)
    fairness: int = Field(default=8, ge=0)
    wish: int = Field(default=25, ge=0)
    avoid_time_window: int = Field(default=15, ge=0)
    warning: int = Field(default=40, ge=0)
    pair_warning: int = Field(default=70, ge=0)


class SolverConfigRead(BaseModel):
    time_budget_ceiling_seconds: int
    default_time_budget_seconds: int
    weights: SolverObjectiveWeights


SolverRunStatus = Literal["queued", "running", "succeeded", "failed", "cancelled"]


class SolverRunCreate(BaseModel):
    shift_group_id: int
    time_budget_seconds: int | None = Field(default=None, ge=1)
    num_search_workers: int | None = Field(default=None, ge=1)
    random_seed: int | None = None
    overwrite_existing: bool = False
    objective_weights: SolverObjectiveWeights | None = None


class SolverRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    planning_period_id: int
    shift_group_id: int
    status: SolverRunStatus
    parameters: dict[str, Any]
    proposed_assignments: list[dict[str, Any]] = Field(default_factory=list)
    objective_breakdown: dict[str, Any] = Field(default_factory=dict)
    unfilled_slots: list[dict[str, Any]] = Field(default_factory=list)
    post_check_findings: list[Any] = Field(default_factory=list)
    rule_set_version_id: int | None = None
    failure_reason: str | None = None
    cancel_requested: bool = False
    created_by_user_id: int | None = None
    queued_at: datetime
    started_at: datetime | None = None
    finished_at: datetime | None = None
    applied_at: datetime | None = None
    duration_ms: int | None = None
    change_set_id: int | None = None
    created_at: datetime
    updated_at: datetime


class SolverRunApplyRead(BaseModel):
    run: SolverRunRead
    assignments: list[RosterSlotAssignmentRead]


ShiftSwapKind = Literal["giveaway", "direct"]
ShiftSwapStatus = Literal[
    "draft",
    "open",
    "claimed",
    "targeted",
    "accepted",
    "approved",
    "applied",
    "withdrawn",
    "rejected",
    "expired",
]


class ShiftSwapRequestCreate(BaseModel):
    planning_period_id: int
    shift_group_id: int
    kind: ShiftSwapKind
    offered_slot_id: int
    target_team_member_id: int | None = None
    counterparty_slot_id: int | None = None
    open_immediately: bool = False


class ShiftSwapRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    planning_period_id: int
    shift_group_id: int
    kind: ShiftSwapKind
    status: ShiftSwapStatus
    offered_by_team_member_id: int
    offered_slot_id: int
    target_team_member_id: int | None = None
    counterparty_slot_id: int | None = None
    warning_findings: list[Any] = Field(default_factory=list)
    eligible_member_ids: list[int] = Field(default_factory=list)
    created_by_user_id: int | None = None
    resolved_by_user_id: int | None = None
    applied_plan_version_id: int | None = None
    created_at: datetime
    updated_at: datetime


class ShiftSwapUnresolvedRead(ShiftSwapRequestRead):
    duty_date: date_type
    days_until_duty: int
    request_age_days: int


class ShiftSwapApplyRead(BaseModel):
    request: ShiftSwapRequestRead
    assignments: list[RosterSlotAssignmentRead]
    plan_version: PlanVersionRead | None = None


class HealthRead(BaseModel):
    status: str


class OkFlagRead(BaseModel):
    ok: bool


class DeletedFlagRead(BaseModel):
    deleted: bool
    change_set_id: int | None = None
    conflicts: list[PlanningCellConflict] = Field(default_factory=list)


class RosterChangeSetItemWrite(BaseModel):
    roster_slot_id: int
    team_member_id: int | None = None
    manual_override: bool = False
    comment: str | None = None


class RosterChangeSetCreate(BaseModel):
    mode: Literal["all_or_nothing", "best_effort"] = "all_or_nothing"
    label: str | None = None
    items: list[RosterChangeSetItemWrite]


class RosterChangeSetItemRead(BaseModel):
    id: int
    roster_slot_id: int
    before_team_member_id: int | None = None
    after_team_member_id: int | None = None
    before_manual_override: bool
    after_manual_override: bool
    before_comment: str | None = None
    after_comment: str | None = None
    outcome: Literal["applied", "refused", "unchanged"]
    findings: list[ValidationWarning] = Field(default_factory=list)
    refusal_code: str | None = None


class RosterChangeSetRead(BaseModel):
    id: int
    organization_id: int
    planning_period_id: int
    shift_group_id: int | None = None
    created_by_user_id: int | None = None
    actor: str
    source: str
    mode: Literal["all_or_nothing", "best_effort"]
    status: Literal["applied", "refused", "partially_applied", "reverted"]
    reverts_change_set_id: int | None = None
    label: str | None = None
    created_at: datetime
    items: list[RosterChangeSetItemRead]


class SolverRunApplyRequest(BaseModel):
    mode: Literal["all_or_nothing", "best_effort"] = "best_effort"


class SuggestedPlanVersionRead(BaseModel):
    major_version: int
    minor_version: int
    label: str


class MemberDutyRead(BaseModel):
    roster_slot_id: int
    slot_date: date_type
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    template_code: str | None = None
    template_name: str | None = None
    variant_label: str | None = None
    category: str | None = None
    shift_group_id: int | None = None
    shift_group_name: str | None = None
    plan_status: str | None = None
    planning_period_id: int
    open_swap_request_id: int | None = None
    can_offer: bool
    can_offer_reason: str | None = None
    can_record_duty_activity: bool
    duty_activity_running: bool


class MemberSwapActionRead(BaseModel):
    id: int
    kind: str
    status: str
    shift_group_id: int
    planning_period_id: int
    offered_slot_id: int
    allowed_actions: list[str]
    disabled_reasons: dict[str, str]


class MemberDraftWishesRead(BaseModel):
    planning_period_id: int
    year: int
    month: int
    shift_group_id: int
    wishes_deadline: date_type | None = None


class MemberHomeRead(BaseModel):
    duties: list[MemberDutyRead]
    swap_actions: list[MemberSwapActionRead]
    draft_wishes: MemberDraftWishesRead | None = None


class MemberSwapListItemRead(MemberSwapActionRead):
    offered_by_team_member_id: int
    target_team_member_id: int | None = None
    counterparty_slot_id: int | None = None


class MemberWishesRead(BaseModel):
    planning_period_id: int
    shift_group_id: int
    editable: bool
    read_only_reason: str | None = None
    day_status_definitions: list[PlanningDayStatusDefinitionRead]
    shift_templates: list[ShiftTemplateRead]
    cells: list[PlanningCellRead]
    intents: list[PlanningShiftIntentRead]
    note: TeamMemberPeriodNoteRead | None = None
    matrix: PlanningMatrixRead


class MemberCalendarTokenRead(BaseModel):
    calendar_token: str


class NotificationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    recipient_user_id: int
    event_type: str
    category: str
    subject_type: str
    subject_id: int
    actor_user_id: int | None = None
    payload: dict
    created_at: datetime
    read_at: datetime | None = None
    dismissed_at: datetime | None = None
    expires_at: datetime


class NotificationListRead(BaseModel):
    items: list[NotificationRead]
    unread_count: int


class UnreadNotificationCountRead(BaseModel):
    unread_count: int


class NotificationReadAllResult(BaseModel):
    marked_count: int


class NotificationPreferenceRead(BaseModel):
    category: str
    in_app_enabled: bool
    email_enabled: bool
    delivery_mode: str
    can_disable_in_app: bool
    can_disable_email: bool


class NotificationPreferenceItemUpdate(BaseModel):
    category: str
    in_app_enabled: bool
    email_enabled: bool
    delivery_mode: str


class NotificationPreferencesUpdateRequest(BaseModel):
    preferences: list[NotificationPreferenceItemUpdate]


class NotificationDeliveryHealthRead(BaseModel):
    pending: int
    sending: int
    delivered: int
    failed: int
    suppressed: int
    not_configured: int
    total: int
    failure_rate: float


class SwapExpirySweepResultRead(BaseModel):
    warned: int
    expired: int
    purged: int
