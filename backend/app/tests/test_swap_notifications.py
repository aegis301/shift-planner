import contextlib
import os
import sqlite3
import tempfile
from datetime import UTC, date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from app.api.deps import get_db
from app.core.security import hash_password
from app.main import app
from app.models import (
    Account,
    AuditLog,
    Notification,
    NotificationDelivery,
    Organization,
    RosterSlot,
    ShiftGroup,
    ShiftSwapRequest,
    TeamMember,
    TeamMemberShiftGroup,
    User,
    UserShiftGroup,
)
from app.models.base import Base
from app.services.notifications import (
    DELIVERY_MODE_DIGEST,
    DELIVERY_MODE_IMMEDIATE,
    DELIVERY_STATUS_DELIVERED,
    DELIVERY_STATUS_FAILED,
    DELIVERY_STATUS_NOT_CONFIGURED,
    DELIVERY_STATUS_PENDING,
    EVENT_SWAP_ACCEPTED,
    EVENT_SWAP_APPLIED,
    EVENT_SWAP_APPROVAL_REQUESTED,
    EVENT_SWAP_APPROVED,
    EVENT_SWAP_CLAIMED,
    EVENT_SWAP_EXPIRED,
    EVENT_SWAP_EXPIRY_WARNING,
    EVENT_SWAP_GIVEAWAY_OPENED,
    EVENT_SWAP_REJECTED,
    EVENT_SWAP_TARGETED,
    EVENT_SWAP_WITHDRAWN,
    MAX_DELIVERY_ATTEMPTS,
    NOTIFICATION_CATEGORY_MARKETPLACE,
    DeliveryOutcome,
    process_due_deliveries,
    purge_expired_notifications,
)
from app.services.shift_swaps import (
    expire_due_shift_swaps,
    warn_due_shift_swaps,
)


def _seed_membership(db, email: str, password: str, org_id: int, role: str) -> User:
    acc = Account(email=email.lower(), hashed_password=hash_password(password))
    db.add(acc)
    db.flush()
    user = User(account_id=acc.id, organization_id=org_id, role=role, locale="en")
    db.add(user)
    db.flush()
    return user


def _add_linked_member(db, user: User, *, first_name: str, email: str, shift_group_id: int | None) -> TeamMember:
    member = TeamMember(
        organization_id=user.organization_id,
        first_name=first_name,
        last_name="Member",
        email=email,
        user_id=user.id,
        is_active=True,
    )
    db.add(member)
    db.flush()
    if shift_group_id is not None:
        db.add(
            TeamMemberShiftGroup(
                team_member_id=member.id,
                shift_group_id=shift_group_id,
                start_date=date(2000, 1, 1),
            )
        )
    return member


@pytest.fixture()
def notif_env():
    descriptor, database_path = tempfile.mkstemp(suffix=".sqlite")
    os.close(descriptor)

    def connect() -> sqlite3.Connection:
        connection = sqlite3.connect(database_path, check_same_thread=False, timeout=30)
        connection.execute("PRAGMA busy_timeout = 30000")
        connection.execute("PRAGMA journal_mode = WAL")
        return connection

    engine = create_engine("sqlite://", creator=connect, poolclass=NullPool)

    @event.listens_for(engine, "connect")
    def _reserve_write_lock(dbapi_connection, _connection_record) -> None:
        dbapi_connection.isolation_level = "IMMEDIATE"

    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    Base.metadata.create_all(engine)

    with testing_session() as db:
        org = Organization(id=1, name="Notif Clinic", slug="notif-clinic", timezone="Europe/Berlin")
        db.add(org)
        db.flush()

        group = ShiftGroup(organization_id=org.id, name="ICU", code="ICU", is_active=True)
        db.add(group)
        db.flush()

        admin = _seed_membership(db, "admin@example.com", "secret123", org.id, "admin")
        planner = _seed_membership(db, "planner@example.com", "secret123", org.id, "planner")
        db.add(UserShiftGroup(user_id=planner.id, shift_group_id=group.id))
        alice_u = _seed_membership(db, "alice@example.com", "secret123", org.id, "team_member")
        bob_u = _seed_membership(db, "bob@example.com", "secret123", org.id, "team_member")
        carol_u = _seed_membership(db, "carol@example.com", "secret123", org.id, "team_member")

        alice = _add_linked_member(db, alice_u, first_name="Alice", email="alice@example.com", shift_group_id=group.id)
        bob = _add_linked_member(db, bob_u, first_name="Bob", email="bob@example.com", shift_group_id=group.id)
        carol = _add_linked_member(db, carol_u, first_name="Carol", email="carol@example.com", shift_group_id=group.id)
        db.commit()

        ids = {
            "org_id": org.id,
            "group_id": group.id,
            "admin_user_id": admin.id,
            "planner_user_id": planner.id,
            "alice_user_id": alice_u.id,
            "bob_user_id": bob_u.id,
            "carol_user_id": carol_u.id,
            "alice_id": alice.id,
            "bob_id": bob.id,
            "carol_id": carol.id,
        }

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    def _login(email: str) -> TestClient:
        c = TestClient(app)
        res = c.post("/api/v1/auth/login", json={"email": email, "password": "secret123"})
        assert res.status_code == 200, res.text
        return c

    admin_client = _login("admin@example.com")
    tpl = admin_client.post(
        "/api/v1/shift-templates",
        json={
            "code": "ND",
            "name": "Night Duty",
            "category": "bereitschaftsdienst",
        },
    )
    assert tpl.status_code == 200, tpl.text
    tpl_id = tpl.json()["id"]

    variant = admin_client.post(
        f"/api/v1/shift-templates/{tpl_id}/variants",
        json={
            "label": "Standard",
            "start_day_class": "any",
            "starts_at": "08:00:00",
            "ends_at": "16:00:00",
            "required_count": 1,
        },
    )
    assert variant.status_code == 200, variant.text

    link = admin_client.put(
        f"/api/v1/shift-groups/{ids['group_id']}/shift-templates",
        json={"shift_template_ids": [tpl_id]},
    )
    assert link.status_code == 200, link.text

    period = admin_client.post("/api/v1/planning-periods", json={"year": 2030, "month": 6})
    assert period.status_code == 200, period.text
    period_id = period.json()["id"]
    ids["period_id"] = period_id

    gen = admin_client.post(f"/api/v1/planning-periods/{period_id}/regenerate-roster")
    assert gen.status_code == 200, gen.text

    prelim = admin_client.post(
        f"/api/v1/planning-periods/{period_id}/preliminary",
        params={"shift_group_id": ids["group_id"]},
    )
    assert prelim.status_code == 200, prelim.text

    with testing_session() as db:
        slots = list(
            db.scalars(
                select(RosterSlot)
                .where(RosterSlot.planning_period_id == period_id)
                .order_by(RosterSlot.slot_date.asc())
            ).all()
        )
        ids["slot_day_10"] = slots[9].id
        ids["slot_day_15"] = slots[14].id

    assign = admin_client.put(
        "/api/v1/roster-matrix/assignments",
        json={"roster_slot_id": ids["slot_day_10"], "team_member_id": ids["alice_id"]},
    )
    assert assign.status_code == 200, assign.text

    assign2 = admin_client.put(
        "/api/v1/roster-matrix/assignments",
        json={"roster_slot_id": ids["slot_day_15"], "team_member_id": ids["bob_id"]},
    )
    assert assign2.status_code == 200, assign2.text

    yield {
        "session": testing_session,
        "ids": ids,
        "login": _login,
        "admin": admin_client,
    }

    app.dependency_overrides.clear()
    engine.dispose()
    with contextlib.suppress(OSError):
        os.unlink(database_path)


def test_giveaway_lifecycle_emits_notifications_to_all_blind_spots(notif_env):
    ids = notif_env["ids"]
    testing_session = notif_env["session"]
    alice = notif_env["login"]("alice@example.com")
    bob = notif_env["login"]("bob@example.com")
    planner = notif_env["login"]("planner@example.com")

    created = alice.post(
        "/api/v1/shift-swaps",
        json={
            "planning_period_id": ids["period_id"],
            "kind": "giveaway",
            "offered_slot_id": ids["slot_day_10"],
            "shift_group_id": ids["group_id"],
            "open_immediately": False,
        },
    )
    assert created.status_code == 200, created.text
    swap_id = created.json()["id"]

    with testing_session() as db:
        assert db.scalars(select(Notification)).all() == []

    opened = alice.post(f"/api/v1/shift-swaps/{swap_id}/open")
    assert opened.status_code == 200, opened.text

    with testing_session() as db:
        rows = db.scalars(select(Notification).where(Notification.event_type == EVENT_SWAP_GIVEAWAY_OPENED)).all()
        recipients = {r.recipient_user_id for r in rows}
        assert recipients == {ids["bob_user_id"], ids["carol_user_id"]}
        assert ids["alice_user_id"] not in recipients

    claimed = bob.post(f"/api/v1/shift-swaps/{swap_id}/claim")
    assert claimed.status_code == 200, claimed.text

    with testing_session() as db:
        claimed_rows = db.scalars(select(Notification).where(Notification.event_type == EVENT_SWAP_CLAIMED)).all()
        assert {r.recipient_user_id for r in claimed_rows} == {ids["alice_user_id"]}

        approval_rows = db.scalars(
            select(Notification).where(Notification.event_type == EVENT_SWAP_APPROVAL_REQUESTED)
        ).all()
        assert {r.recipient_user_id for r in approval_rows} == {ids["admin_user_id"], ids["planner_user_id"]}

    approved = planner.post(f"/api/v1/shift-swaps/{swap_id}/approve")
    assert approved.status_code == 200, approved.text

    with testing_session() as db:
        approved_rows = db.scalars(select(Notification).where(Notification.event_type == EVENT_SWAP_APPROVED)).all()
        assert {r.recipient_user_id for r in approved_rows} == {ids["alice_user_id"], ids["bob_user_id"]}

    applied = planner.post(f"/api/v1/shift-swaps/{swap_id}/apply")
    assert applied.status_code == 200, applied.text

    with testing_session() as db:
        applied_rows = db.scalars(select(Notification).where(Notification.event_type == EVENT_SWAP_APPLIED)).all()
        assert {r.recipient_user_id for r in applied_rows} == {ids["alice_user_id"], ids["bob_user_id"]}


def test_direct_proposal_targeted_accepted_and_rejected_notifications(notif_env):
    ids = notif_env["ids"]
    testing_session = notif_env["session"]
    alice = notif_env["login"]("alice@example.com")
    bob = notif_env["login"]("bob@example.com")

    created = alice.post(
        "/api/v1/shift-swaps",
        json={
            "planning_period_id": ids["period_id"],
            "kind": "direct",
            "offered_slot_id": ids["slot_day_10"],
            "shift_group_id": ids["group_id"],
            "target_team_member_id": ids["bob_id"],
            "counterparty_slot_id": ids["slot_day_15"],
            "open_immediately": True,
        },
    )
    assert created.status_code == 200, created.text
    swap_id = created.json()["id"]

    with testing_session() as db:
        targeted = db.scalars(select(Notification).where(Notification.event_type == EVENT_SWAP_TARGETED)).all()
        assert {r.recipient_user_id for r in targeted} == {ids["bob_user_id"]}

    accepted = bob.post(f"/api/v1/shift-swaps/{swap_id}/accept")
    assert accepted.status_code == 200, accepted.text

    with testing_session() as db:
        acc_rows = db.scalars(select(Notification).where(Notification.event_type == EVENT_SWAP_ACCEPTED)).all()
        assert {r.recipient_user_id for r in acc_rows} == {ids["alice_user_id"]}
        req_rows = db.scalars(
            select(Notification).where(Notification.event_type == EVENT_SWAP_APPROVAL_REQUESTED)
        ).all()
        assert {r.recipient_user_id for r in req_rows} == {ids["admin_user_id"], ids["planner_user_id"]}

    planner = notif_env["login"]("planner@example.com")
    rejected = planner.post(f"/api/v1/shift-swaps/{swap_id}/reject")
    assert rejected.status_code == 200, rejected.text

    with testing_session() as db:
        rej_rows = db.scalars(select(Notification).where(Notification.event_type == EVENT_SWAP_REJECTED)).all()
        assert {r.recipient_user_id for r in rej_rows} == {ids["alice_user_id"], ids["bob_user_id"]}


def test_rejected_transitions_emit_no_notifications(notif_env):
    ids = notif_env["ids"]
    testing_session = notif_env["session"]
    alice = notif_env["login"]("alice@example.com")
    bob = notif_env["login"]("bob@example.com")

    created = alice.post(
        "/api/v1/shift-swaps",
        json={
            "planning_period_id": ids["period_id"],
            "kind": "giveaway",
            "offered_slot_id": ids["slot_day_10"],
            "shift_group_id": ids["group_id"],
            "open_immediately": False,
        },
    )
    assert created.status_code == 200
    swap_id = created.json()["id"]

    res_forbidden = bob.post(f"/api/v1/shift-swaps/{swap_id}/open")
    assert res_forbidden.status_code == 403

    res_invalid = bob.post(f"/api/v1/shift-swaps/{swap_id}/claim")
    assert res_invalid.status_code == 409

    with testing_session() as db:
        assert db.scalars(select(Notification)).all() == []


def test_withdraw_notifies_counterparty_and_planners_when_awaiting_approval(notif_env):
    ids = notif_env["ids"]
    testing_session = notif_env["session"]
    alice = notif_env["login"]("alice@example.com")
    bob = notif_env["login"]("bob@example.com")

    created = alice.post(
        "/api/v1/shift-swaps",
        json={
            "planning_period_id": ids["period_id"],
            "kind": "giveaway",
            "offered_slot_id": ids["slot_day_10"],
            "shift_group_id": ids["group_id"],
            "open_immediately": True,
        },
    )
    swap_id = created.json()["id"]
    assert bob.post(f"/api/v1/shift-swaps/{swap_id}/claim").status_code == 200

    withdrawn = alice.post(f"/api/v1/shift-swaps/{swap_id}/withdraw")
    assert withdrawn.status_code == 200

    with testing_session() as db:
        w_rows = db.scalars(select(Notification).where(Notification.event_type == EVENT_SWAP_WITHDRAWN)).all()
        assert {r.recipient_user_id for r in w_rows} == {
            ids["bob_user_id"],
            ids["admin_user_id"],
            ids["planner_user_id"],
        }


def test_preferences_defaults_enforcement_and_delivery_modes(notif_env):
    ids = notif_env["ids"]
    testing_session = notif_env["session"]
    alice = notif_env["login"]("alice@example.com")
    bob = notif_env["login"]("bob@example.com")

    prefs_res = bob.get("/api/v1/notifications/preferences")
    assert prefs_res.status_code == 200
    prefs = {p["category"]: p for p in prefs_res.json()}
    assert prefs[NOTIFICATION_CATEGORY_MARKETPLACE]["in_app_enabled"] is True
    assert prefs[NOTIFICATION_CATEGORY_MARKETPLACE]["email_enabled"] is False
    assert prefs[NOTIFICATION_CATEGORY_MARKETPLACE]["delivery_mode"] == DELIVERY_MODE_DIGEST
    assert prefs[NOTIFICATION_CATEGORY_MARKETPLACE]["can_disable_in_app"] is True
    assert prefs["direct_proposal"]["can_disable_in_app"] is False

    bad_res = bob.put(
        "/api/v1/notifications/preferences",
        json={
            "preferences": [
                {
                    "category": "direct_proposal",
                    "in_app_enabled": False,
                    "email_enabled": True,
                    "delivery_mode": DELIVERY_MODE_IMMEDIATE,
                }
            ]
        },
    )
    assert bad_res.status_code == 422

    ok_res = bob.put(
        "/api/v1/notifications/preferences",
        json={
            "preferences": [
                {
                    "category": NOTIFICATION_CATEGORY_MARKETPLACE,
                    "in_app_enabled": False,
                    "email_enabled": False,
                    "delivery_mode": DELIVERY_MODE_DIGEST,
                },
                {
                    "category": "direct_proposal",
                    "in_app_enabled": True,
                    "email_enabled": False,
                    "delivery_mode": DELIVERY_MODE_IMMEDIATE,
                },
            ]
        },
    )
    assert ok_res.status_code == 200

    created = alice.post(
        "/api/v1/shift-swaps",
        json={
            "planning_period_id": ids["period_id"],
            "kind": "giveaway",
            "offered_slot_id": ids["slot_day_10"],
            "shift_group_id": ids["group_id"],
            "open_immediately": True,
        },
    )
    assert created.status_code == 200

    with testing_session() as db:
        bob_notifs = db.scalars(
            select(Notification).where(Notification.recipient_user_id == ids["bob_user_id"])
        ).all()
        assert bob_notifs == []


def test_recipient_private_inbox_and_aggregate_delivery_health(notif_env):
    ids = notif_env["ids"]
    alice = notif_env["login"]("alice@example.com")
    bob = notif_env["login"]("bob@example.com")
    admin = notif_env["admin"]

    created = alice.post(
        "/api/v1/shift-swaps",
        json={
            "planning_period_id": ids["period_id"],
            "kind": "direct",
            "offered_slot_id": ids["slot_day_10"],
            "shift_group_id": ids["group_id"],
            "target_team_member_id": ids["bob_id"],
            "counterparty_slot_id": ids["slot_day_15"],
            "open_immediately": True,
        },
    )
    assert created.status_code == 200

    bob_list = bob.get("/api/v1/notifications")
    assert bob_list.status_code == 200
    assert bob_list.json()["unread_count"] == 1
    notif_id = bob_list.json()["items"][0]["id"]

    assert alice.post(f"/api/v1/notifications/{notif_id}/read").status_code == 404
    assert alice.post(f"/api/v1/notifications/{notif_id}/dismiss").status_code == 404
    assert admin.post(f"/api/v1/notifications/{notif_id}/read").status_code == 404

    read_res = bob.post(f"/api/v1/notifications/{notif_id}/read")
    assert read_res.status_code == 200
    assert bob.get("/api/v1/notifications/unread-count").json()["unread_count"] == 0

    dismiss_res = bob.post(f"/api/v1/notifications/{notif_id}/dismiss")
    assert dismiss_res.status_code == 200
    assert bob.get("/api/v1/notifications").json()["items"] == []

    assert bob.get("/api/v1/notifications/delivery-health").status_code == 403
    health_res = admin.get("/api/v1/notifications/delivery-health")
    assert health_res.status_code == 200
    body = health_res.json()
    assert body["total"] >= 1
    assert set(body.keys()) == {
        "pending",
        "sending",
        "delivered",
        "failed",
        "suppressed",
        "not_configured",
        "total",
        "failure_rate",
    }


def test_delivery_processing_not_configured_delivered_and_retry_failure(notif_env):
    ids = notif_env["ids"]
    testing_session = notif_env["session"]
    alice = notif_env["login"]("alice@example.com")

    created = alice.post(
        "/api/v1/shift-swaps",
        json={
            "planning_period_id": ids["period_id"],
            "kind": "direct",
            "offered_slot_id": ids["slot_day_10"],
            "shift_group_id": ids["group_id"],
            "target_team_member_id": ids["bob_id"],
            "counterparty_slot_id": ids["slot_day_15"],
            "open_immediately": True,
        },
    )
    assert created.status_code == 200

    with testing_session() as db:
        processed = process_due_deliveries(db)
        assert processed == 1
        d = db.scalars(select(NotificationDelivery)).one()
        assert d.status == DELIVERY_STATUS_NOT_CONFIGURED

        d.status = DELIVERY_STATUS_PENDING
        d.attempt_count = 0
        db.commit()

    class _OkSender:
        def send(self, *, to_email: str, subject: str, body: str) -> DeliveryOutcome:
            return DeliveryOutcome(status=DELIVERY_STATUS_DELIVERED, provider_message_id="msg-123")

    with testing_session() as db:
        assert process_due_deliveries(db, sender=_OkSender()) == 1
        d = db.scalars(select(NotificationDelivery)).one()
        assert d.status == DELIVERY_STATUS_DELIVERED
        assert d.provider_message_id == "msg-123"

        d.status = DELIVERY_STATUS_PENDING
        d.attempt_count = MAX_DELIVERY_ATTEMPTS - 1
        d.deliver_after = datetime.now(UTC) - timedelta(minutes=1)
        db.commit()

    class _FailSender:
        def send(self, *, to_email: str, subject: str, body: str) -> DeliveryOutcome:
            return DeliveryOutcome(status=DELIVERY_STATUS_FAILED, error_code="smtp_timeout")

    with testing_session() as db:
        assert process_due_deliveries(db, sender=_FailSender()) == 1
        d = db.scalars(select(NotificationDelivery)).one()
        assert d.status == DELIVERY_STATUS_FAILED
        assert d.last_error_code == "smtp_timeout"


def test_scheduled_warn_and_eager_expire_sweeps_and_retention_purge(notif_env):
    ids = notif_env["ids"]
    testing_session = notif_env["session"]
    alice = notif_env["login"]("alice@example.com")
    bob = notif_env["login"]("bob@example.com")
    planner = notif_env["login"]("planner@example.com")

    created = alice.post(
        "/api/v1/shift-swaps",
        json={
            "planning_period_id": ids["period_id"],
            "kind": "giveaway",
            "offered_slot_id": ids["slot_day_10"],
            "shift_group_id": ids["group_id"],
            "open_immediately": True,
        },
    )
    swap_id = created.json()["id"]
    assert bob.post(f"/api/v1/shift-swaps/{swap_id}/claim").status_code == 200
    assert planner.post(f"/api/v1/shift-swaps/{swap_id}/approve").status_code == 200

    warn_time = datetime(2030, 6, 8, 10, 0, tzinfo=UTC)
    with testing_session() as db:
        warned = warn_due_shift_swaps(db, organization_id=ids["org_id"], now=warn_time)
        assert warned == 4
        assert warn_due_shift_swaps(db, organization_id=ids["org_id"], now=warn_time) == 0

        warn_rows = db.scalars(
            select(Notification).where(Notification.event_type == EVENT_SWAP_EXPIRY_WARNING)
        ).all()
        assert {r.recipient_user_id for r in warn_rows} == {
            ids["alice_user_id"],
            ids["bob_user_id"],
            ids["admin_user_id"],
            ids["planner_user_id"],
        }

    expire_time = datetime(2030, 6, 11, 10, 0, tzinfo=UTC)
    with testing_session() as db:
        expired = expire_due_shift_swaps(db, organization_id=ids["org_id"], now=expire_time)
        assert expired == 1
        row = db.get(ShiftSwapRequest, swap_id)
        assert row is not None and row.status == "expired"
        audits = db.scalars(
            select(AuditLog).where(AuditLog.entity_type == "shift_swap_request", AuditLog.action == "expire")
        ).all()
        assert len(audits) == 1
        exp_rows = db.scalars(select(Notification).where(Notification.event_type == EVENT_SWAP_EXPIRED)).all()
        assert {r.recipient_user_id for r in exp_rows} == {
            ids["alice_user_id"],
            ids["bob_user_id"],
            ids["admin_user_id"],
            ids["planner_user_id"],
        }

        purged = purge_expired_notifications(db, now=expire_time + timedelta(days=95))
        assert purged > 0
        assert db.scalars(select(Notification)).all() == []
