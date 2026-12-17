import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.models import (
    OrganizationHoliday,
    OrganizationJoinRequest,
    ShiftSwapRequest,
    TimeEntry,
)
from app.models.base import Base
from app.scripts.seed_docs import (
    DOCS_HOLIDAY_DATE,
    DOCS_HOLIDAY_LABEL,
    DOCS_SECONDARY_ORG_SLUG,
    main,
    seed_docs,
)
from app.services.duty_activity import DUTY_ACTIVITY_KINDS
from app.services.organizations import create_organization_record, get_organization_by_slug
from app.services.shift_swaps import SWAP_STATUS_ACCEPTED, SWAP_STATUS_OPEN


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


def test_main_refuses_without_password(monkeypatch):
    monkeypatch.delenv("E2E_SEED_PASSWORD", raising=False)
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2


def test_seed_docs_creates_overlay_and_is_idempotent(db, monkeypatch):
    default = create_organization_record(db, name="Default", slug="default")
    db.commit()
    monkeypatch.setattr(settings, "default_organization_id", default.id)

    first = seed_docs(db, password="test-docs-password")
    second = seed_docs(db, password="test-docs-password")

    assert second == first

    holidays = list(
        db.scalars(
            select(OrganizationHoliday).where(
                OrganizationHoliday.organization_id == first.base.organization_id,
                OrganizationHoliday.holiday_date == DOCS_HOLIDAY_DATE,
            )
        )
    )
    assert len(holidays) == 1
    assert holidays[0].label == DOCS_HOLIDAY_LABEL

    join_requests = list(
        db.scalars(
            select(OrganizationJoinRequest).where(
                OrganizationJoinRequest.organization_id == first.base.organization_id,
                OrganizationJoinRequest.status == "pending",
            )
        )
    )
    assert len(join_requests) == 1

    episodes = list(
        db.scalars(
            select(TimeEntry).where(
                TimeEntry.organization_id == first.base.organization_id,
                TimeEntry.team_member_id == first.base.linked_team_member_id,
                TimeEntry.kind.in_(DUTY_ACTIVITY_KINDS),
            )
        )
    )
    assert len(episodes) == 1

    swaps = list(
        db.scalars(
            select(ShiftSwapRequest).where(
                ShiftSwapRequest.organization_id == first.base.organization_id,
                ShiftSwapRequest.planning_period_id == first.history_period_id,
            )
        )
    )
    statuses = {row.status for row in swaps}
    assert SWAP_STATUS_OPEN in statuses
    assert SWAP_STATUS_ACCEPTED in statuses
    assert len(swaps) == 2

    secondary = get_organization_by_slug(db, DOCS_SECONDARY_ORG_SLUG)
    assert secondary is not None
    assert secondary.id == first.secondary_organization_id


def test_seed_docs_refuses_secondary_org_matching_default_organization(db, monkeypatch):
    from app.services.solver_fixture import SolverFixtureSafetyError

    default = create_organization_record(db, name="Default", slug=DOCS_SECONDARY_ORG_SLUG)
    db.commit()
    monkeypatch.setattr(settings, "default_organization_id", default.id)

    with pytest.raises(SolverFixtureSafetyError):
        seed_docs(db, password="test-docs-password")
