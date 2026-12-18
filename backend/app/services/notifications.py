from __future__ import annotations

import smtplib
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from email.message import EmailMessage
from typing import Protocol
from zoneinfo import ZoneInfo

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import (
    Account,
    Notification,
    NotificationDelivery,
    TeamMember,
    User,
    UserNotificationPreference,
    UserShiftGroup,
)
from app.services.org_time import organization_timezone

NOTIFICATION_CATEGORY_MARKETPLACE = "marketplace"
NOTIFICATION_CATEGORY_DIRECT_PROPOSAL = "direct_proposal"
NOTIFICATION_CATEGORY_PARTICIPANT_UPDATE = "participant_update"
NOTIFICATION_CATEGORY_APPROVAL_REQUEST = "approval_request"
NOTIFICATION_CATEGORY_EXPIRY_WARNING = "expiry_warning"

NOTIFICATION_CATEGORIES: tuple[str, ...] = (
    NOTIFICATION_CATEGORY_MARKETPLACE,
    NOTIFICATION_CATEGORY_DIRECT_PROPOSAL,
    NOTIFICATION_CATEGORY_PARTICIPANT_UPDATE,
    NOTIFICATION_CATEGORY_APPROVAL_REQUEST,
    NOTIFICATION_CATEGORY_EXPIRY_WARNING,
)

EVENT_SWAP_GIVEAWAY_OPENED = "swap.giveaway_opened"
EVENT_SWAP_TARGETED = "swap.targeted"
EVENT_SWAP_CLAIMED = "swap.claimed"
EVENT_SWAP_ACCEPTED = "swap.accepted"
EVENT_SWAP_APPROVAL_REQUESTED = "swap.approval_requested"
EVENT_SWAP_WITHDRAWN = "swap.withdrawn"
EVENT_SWAP_REJECTED = "swap.rejected"
EVENT_SWAP_APPROVED = "swap.approved"
EVENT_SWAP_APPLIED = "swap.applied"
EVENT_SWAP_EXPIRY_WARNING = "swap.expiry_warning"
EVENT_SWAP_EXPIRED = "swap.expired"

DELIVERY_CHANNEL_EMAIL = "email"

DELIVERY_MODE_IMMEDIATE = "immediate"
DELIVERY_MODE_DIGEST = "digest"
DELIVERY_MODES = frozenset({DELIVERY_MODE_IMMEDIATE, DELIVERY_MODE_DIGEST})

DELIVERY_STATUS_PENDING = "pending"
DELIVERY_STATUS_SENDING = "sending"
DELIVERY_STATUS_DELIVERED = "delivered"
DELIVERY_STATUS_FAILED = "failed"
DELIVERY_STATUS_SUPPRESSED = "suppressed"
DELIVERY_STATUS_NOT_CONFIGURED = "not_configured"

MAX_DELIVERY_ATTEMPTS = 5
DIGEST_LOCAL_HOUR = 7


@dataclass(frozen=True)
class CategoryDefault:
    category: str
    in_app_enabled: bool
    email_enabled: bool
    delivery_mode: str
    can_disable_in_app: bool
    can_disable_email: bool = True


CATEGORY_DEFAULTS: dict[str, CategoryDefault] = {
    NOTIFICATION_CATEGORY_MARKETPLACE: CategoryDefault(
        category=NOTIFICATION_CATEGORY_MARKETPLACE,
        in_app_enabled=True,
        email_enabled=False,
        delivery_mode=DELIVERY_MODE_DIGEST,
        can_disable_in_app=True,
    ),
    NOTIFICATION_CATEGORY_DIRECT_PROPOSAL: CategoryDefault(
        category=NOTIFICATION_CATEGORY_DIRECT_PROPOSAL,
        in_app_enabled=True,
        email_enabled=True,
        delivery_mode=DELIVERY_MODE_IMMEDIATE,
        can_disable_in_app=False,
    ),
    NOTIFICATION_CATEGORY_PARTICIPANT_UPDATE: CategoryDefault(
        category=NOTIFICATION_CATEGORY_PARTICIPANT_UPDATE,
        in_app_enabled=True,
        email_enabled=True,
        delivery_mode=DELIVERY_MODE_IMMEDIATE,
        can_disable_in_app=False,
    ),
    NOTIFICATION_CATEGORY_APPROVAL_REQUEST: CategoryDefault(
        category=NOTIFICATION_CATEGORY_APPROVAL_REQUEST,
        in_app_enabled=True,
        email_enabled=True,
        delivery_mode=DELIVERY_MODE_IMMEDIATE,
        can_disable_in_app=False,
    ),
    NOTIFICATION_CATEGORY_EXPIRY_WARNING: CategoryDefault(
        category=NOTIFICATION_CATEGORY_EXPIRY_WARNING,
        in_app_enabled=True,
        email_enabled=True,
        delivery_mode=DELIVERY_MODE_IMMEDIATE,
        can_disable_in_app=False,
    ),
}


@dataclass(frozen=True)
class ResolvedPreference:
    category: str
    in_app_enabled: bool
    email_enabled: bool
    delivery_mode: str
    can_disable_in_app: bool
    can_disable_email: bool


class NotificationNotFoundError(Exception):
    pass


class NotificationPreferenceError(Exception):
    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(message)


class EmailSendResult(Protocol):
    status: str
    provider_message_id: str | None
    error_code: str | None


@dataclass(frozen=True)
class DeliveryOutcome:
    status: str
    provider_message_id: str | None = None
    error_code: str | None = None


class EmailSender(Protocol):
    def send(
        self,
        *,
        to_email: str,
        subject: str,
        body: str,
    ) -> DeliveryOutcome: ...


class SmtpEmailSender:
    def send(
        self,
        *,
        to_email: str,
        subject: str,
        body: str,
    ) -> DeliveryOutcome:
        if not settings.smtp_host or not settings.smtp_from_email:
            return DeliveryOutcome(status=DELIVERY_STATUS_NOT_CONFIGURED)

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = settings.smtp_from_email
        msg["To"] = to_email
        msg.set_content(body)

        try:
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as server:
                if settings.smtp_use_tls:
                    server.starttls()
                if settings.smtp_username and settings.smtp_password:
                    server.login(settings.smtp_username, settings.smtp_password)
                server.send_message(msg)
            return DeliveryOutcome(status=DELIVERY_STATUS_DELIVERED)
        except Exception as exc:
            return DeliveryOutcome(
                status=DELIVERY_STATUS_FAILED,
                error_code=type(exc).__name__[:64],
            )


def _utc_now() -> datetime:
    return datetime.now(UTC)


def resolve_user_preferences(db: Session, user_id: int) -> dict[str, ResolvedPreference]:
    rows = db.scalars(
        select(UserNotificationPreference).where(UserNotificationPreference.user_id == user_id)
    ).all()
    by_cat = {row.category: row for row in rows}
    resolved: dict[str, ResolvedPreference] = {}
    for cat in NOTIFICATION_CATEGORIES:
        default = CATEGORY_DEFAULTS[cat]
        row = by_cat.get(cat)
        if row is None:
            resolved[cat] = ResolvedPreference(
                category=cat,
                in_app_enabled=default.in_app_enabled,
                email_enabled=default.email_enabled,
                delivery_mode=default.delivery_mode,
                can_disable_in_app=default.can_disable_in_app,
                can_disable_email=default.can_disable_email,
            )
        else:
            in_app = True if not default.can_disable_in_app else bool(row.in_app_enabled)
            mode = row.delivery_mode if row.delivery_mode in DELIVERY_MODES else default.delivery_mode
            resolved[cat] = ResolvedPreference(
                category=cat,
                in_app_enabled=in_app,
                email_enabled=bool(row.email_enabled),
                delivery_mode=mode,
                can_disable_in_app=default.can_disable_in_app,
                can_disable_email=default.can_disable_email,
            )
    return resolved


def list_user_notification_preferences(db: Session, user_id: int) -> list[ResolvedPreference]:
    resolved = resolve_user_preferences(db, user_id)
    return [resolved[cat] for cat in NOTIFICATION_CATEGORIES]


def update_user_notification_preferences(
    db: Session,
    user_id: int,
    updates: list[dict[str, object]],
) -> list[ResolvedPreference]:
    existing = {
        row.category: row
        for row in db.scalars(
            select(UserNotificationPreference).where(UserNotificationPreference.user_id == user_id)
        ).all()
    }
    now = _utc_now()
    for item in updates:
        category = str(item["category"])
        if category not in CATEGORY_DEFAULTS:
            raise NotificationPreferenceError(
                "NOTIFICATION_INVALID_CATEGORY",
                f"Unknown notification category: {category}",
            )
        default = CATEGORY_DEFAULTS[category]
        in_app_enabled = bool(item["in_app_enabled"])
        email_enabled = bool(item["email_enabled"])
        delivery_mode = str(item["delivery_mode"])
        if delivery_mode not in DELIVERY_MODES:
            raise NotificationPreferenceError(
                "NOTIFICATION_INVALID_DELIVERY_MODE",
                f"Invalid delivery mode: {delivery_mode}",
            )
        if not default.can_disable_in_app and not in_app_enabled:
            raise NotificationPreferenceError(
                "NOTIFICATION_IN_APP_REQUIRED",
                f"In-app notifications cannot be disabled for category '{category}'.",
            )
        row = existing.get(category)
        if row is None:
            row = UserNotificationPreference(
                user_id=user_id,
                category=category,
                in_app_enabled=in_app_enabled,
                email_enabled=email_enabled,
                delivery_mode=delivery_mode,
                created_at=now,
                updated_at=now,
            )
            db.add(row)
            existing[category] = row
        else:
            row.in_app_enabled = in_app_enabled
            row.email_enabled = email_enabled
            row.delivery_mode = delivery_mode
            row.updated_at = now
    db.commit()
    return list_user_notification_preferences(db, user_id)


def scoped_planner_user_ids(
    db: Session,
    *,
    organization_id: int,
    shift_group_id: int,
) -> list[int]:
    admin_ids = db.scalars(
        select(User.id).where(
            User.organization_id == organization_id,
            User.role == "admin",
        )
    ).all()
    planner_ids = db.scalars(
        select(User.id)
        .join(UserShiftGroup, UserShiftGroup.user_id == User.id)
        .where(
            User.organization_id == organization_id,
            User.role == "planner",
            UserShiftGroup.shift_group_id == shift_group_id,
        )
    ).all()
    return sorted({*admin_ids, *planner_ids})


def linked_user_ids_for_team_members(
    db: Session,
    *,
    organization_id: int,
    team_member_ids: list[int],
) -> list[int]:
    unique_ids = sorted({tm_id for tm_id in team_member_ids if tm_id is not None})
    if not unique_ids:
        return []
    rows = db.scalars(
        select(TeamMember.user_id).where(
            TeamMember.organization_id == organization_id,
            TeamMember.id.in_(unique_ids),
            TeamMember.user_id.is_not(None),
        )
    ).all()
    return sorted({uid for uid in rows if uid is not None})


def _next_digest_utc(now_utc: datetime, tz_name: str) -> tuple[datetime, str]:
    zone = ZoneInfo(tz_name)
    local_now = now_utc.astimezone(zone)
    target_date = local_now.date()
    candidate = datetime.combine(target_date, time(hour=DIGEST_LOCAL_HOUR), tzinfo=zone)
    if candidate <= local_now:
        target_date = target_date + timedelta(days=1)
        candidate = datetime.combine(target_date, time(hour=DIGEST_LOCAL_HOUR), tzinfo=zone)
    return candidate.astimezone(UTC), target_date.isoformat()


def emit_notifications(
    db: Session,
    *,
    organization_id: int,
    recipient_user_ids: list[int],
    event_type: str,
    category: str,
    subject_type: str,
    subject_id: int,
    actor_user_id: int | None,
    payload: dict,
    dedupe_key: str,
    duty_date: date | None = None,
    exclude_actor: bool = True,
    now: datetime | None = None,
) -> list[Notification]:
    unique_recipients = sorted(
        {
            uid
            for uid in recipient_user_ids
            if uid is not None and (not exclude_actor or uid != actor_user_id)
        }
    )
    if not unique_recipients:
        return []

    ts = now or _utc_now()
    tz_name = organization_timezone(db, organization_id)
    org_today = ts.astimezone(ZoneInfo(tz_name)).date()
    expires_at = ts + timedelta(days=settings.notification_retention_days)

    existing_recipients = set(
        db.scalars(
            select(Notification.recipient_user_id).where(
                Notification.organization_id == organization_id,
                Notification.recipient_user_id.in_(unique_recipients),
                Notification.dedupe_key == dedupe_key,
            )
        ).all()
    )
    for pending_obj in db.new:
        if (
            isinstance(pending_obj, Notification)
            and pending_obj.organization_id == organization_id
            and pending_obj.dedupe_key == dedupe_key
        ):
            existing_recipients.add(pending_obj.recipient_user_id)

    created: list[Notification] = []
    for recipient_id in unique_recipients:
        if recipient_id in existing_recipients:
            continue
        prefs = resolve_user_preferences(db, recipient_id)
        pref = prefs[category]
        if not pref.in_app_enabled and not pref.email_enabled:
            continue

        notification = Notification(
            organization_id=organization_id,
            recipient_user_id=recipient_id,
            event_type=event_type,
            category=category,
            subject_type=subject_type,
            subject_id=subject_id,
            actor_user_id=actor_user_id,
            payload=payload,
            created_at=ts,
            read_at=None if pref.in_app_enabled else ts,
            dismissed_at=None if pref.in_app_enabled else ts,
            expires_at=expires_at,
            dedupe_key=dedupe_key,
        )
        db.add(notification)

        is_urgent_marketplace = (
            category == NOTIFICATION_CATEGORY_MARKETPLACE
            and duty_date is not None
            and (duty_date - org_today).days <= settings.swap_marketplace_urgent_days
        )
        if not pref.email_enabled:
            delivery = NotificationDelivery(
                notification=notification,
                channel=DELIVERY_CHANNEL_EMAIL,
                mode=pref.delivery_mode,
                status=DELIVERY_STATUS_SUPPRESSED,
                deliver_after=ts,
                created_at=ts,
                updated_at=ts,
            )
        elif pref.delivery_mode == DELIVERY_MODE_DIGEST and not is_urgent_marketplace:
            deliver_after, digest_day = _next_digest_utc(ts, tz_name)
            delivery = NotificationDelivery(
                notification=notification,
                channel=DELIVERY_CHANNEL_EMAIL,
                mode=DELIVERY_MODE_DIGEST,
                status=DELIVERY_STATUS_PENDING,
                deliver_after=deliver_after,
                digest_key=f"{recipient_id}:{digest_day}",
                created_at=ts,
                updated_at=ts,
            )
        else:
            delivery = NotificationDelivery(
                notification=notification,
                channel=DELIVERY_CHANNEL_EMAIL,
                mode=DELIVERY_MODE_IMMEDIATE,
                status=DELIVERY_STATUS_PENDING,
                deliver_after=ts,
                created_at=ts,
                updated_at=ts,
            )
        db.add(delivery)
        created.append(notification)
    return created


def list_user_notifications(
    db: Session,
    *,
    user_id: int,
    organization_id: int,
    unread_only: bool = False,
    include_dismissed: bool = False,
    limit: int = 50,
    offset: int = 0,
) -> list[Notification]:
    stmt = select(Notification).where(
        Notification.organization_id == organization_id,
        Notification.recipient_user_id == user_id,
    )
    if not include_dismissed:
        stmt = stmt.where(Notification.dismissed_at.is_(None))
    if unread_only:
        stmt = stmt.where(Notification.read_at.is_(None))
    stmt = stmt.order_by(Notification.created_at.desc(), Notification.id.desc()).limit(limit).offset(offset)
    return list(db.scalars(stmt).all())


def get_unread_notification_count(
    db: Session,
    *,
    user_id: int,
    organization_id: int,
) -> int:
    count = db.scalar(
        select(func.count(Notification.id)).where(
            Notification.organization_id == organization_id,
            Notification.recipient_user_id == user_id,
            Notification.dismissed_at.is_(None),
            Notification.read_at.is_(None),
        )
    )
    return int(count or 0)


def mark_notification_read(
    db: Session,
    *,
    user_id: int,
    organization_id: int,
    notification_id: int,
) -> Notification:
    row = db.scalar(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.organization_id == organization_id,
            Notification.recipient_user_id == user_id,
        )
    )
    if row is None:
        raise NotificationNotFoundError("Notification not found")
    if row.read_at is None:
        row.read_at = _utc_now()
        db.commit()
        db.refresh(row)
    return row


def mark_all_notifications_read(
    db: Session,
    *,
    user_id: int,
    organization_id: int,
) -> int:
    now = _utc_now()
    rows = db.scalars(
        select(Notification).where(
            Notification.organization_id == organization_id,
            Notification.recipient_user_id == user_id,
            Notification.dismissed_at.is_(None),
            Notification.read_at.is_(None),
        )
    ).all()
    for row in rows:
        row.read_at = now
    db.commit()
    return len(rows)


def dismiss_notification(
    db: Session,
    *,
    user_id: int,
    organization_id: int,
    notification_id: int,
) -> Notification:
    row = db.scalar(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.organization_id == organization_id,
            Notification.recipient_user_id == user_id,
        )
    )
    if row is None:
        raise NotificationNotFoundError("Notification not found")
    now = _utc_now()
    if row.dismissed_at is None:
        row.dismissed_at = now
    if row.read_at is None:
        row.read_at = now
    db.commit()
    db.refresh(row)
    return row


def get_delivery_health(db: Session, *, organization_id: int) -> dict[str, int | float]:
    rows = db.execute(
        select(NotificationDelivery.status, func.count(NotificationDelivery.id))
        .join(Notification, Notification.id == NotificationDelivery.notification_id)
        .where(Notification.organization_id == organization_id)
        .group_by(NotificationDelivery.status)
    ).all()
    counts: dict[str, int] = {
        DELIVERY_STATUS_PENDING: 0,
        DELIVERY_STATUS_SENDING: 0,
        DELIVERY_STATUS_DELIVERED: 0,
        DELIVERY_STATUS_FAILED: 0,
        DELIVERY_STATUS_SUPPRESSED: 0,
        DELIVERY_STATUS_NOT_CONFIGURED: 0,
    }
    for status, cnt in rows:
        if status in counts:
            counts[status] = int(cnt)
    total = sum(counts.values())
    attempted = counts[DELIVERY_STATUS_DELIVERED] + counts[DELIVERY_STATUS_FAILED]
    failure_rate = round(counts[DELIVERY_STATUS_FAILED] / attempted, 4) if attempted > 0 else 0.0
    return {
        **counts,
        "total": total,
        "failure_rate": failure_rate,
    }


def _render_email(notification: Notification, locale: str) -> tuple[str, str]:
    payload = notification.payload or {}
    duty_date = payload.get("duty_date", "")
    shift_label = payload.get("shift_label", "")
    is_de = (locale or "de").lower().startswith("de")

    if is_de:
        subjects = {
            EVENT_SWAP_GIVEAWAY_OPENED: f"Diensttausch verfügbar: {shift_label} am {duty_date}",
            EVENT_SWAP_TARGETED: f"Direkte Tauschanfrage: {shift_label} am {duty_date}",
            EVENT_SWAP_CLAIMED: f"Dienst übernommen: {shift_label} am {duty_date}",
            EVENT_SWAP_ACCEPTED: f"Tauschanfrage angenommen: {shift_label} am {duty_date}",
            EVENT_SWAP_APPROVAL_REQUESTED: f"Genehmigung erforderlich: {shift_label} am {duty_date}",
            EVENT_SWAP_WITHDRAWN: f"Tauschanfrage zurückgezogen: {shift_label} am {duty_date}",
            EVENT_SWAP_REJECTED: f"Tauschanfrage abgelehnt: {shift_label} am {duty_date}",
            EVENT_SWAP_APPROVED: f"Tauschanfrage genehmigt: {shift_label} am {duty_date}",
            EVENT_SWAP_APPLIED: f"Diensttausch im Plan übernommen: {shift_label} am {duty_date}",
            EVENT_SWAP_EXPIRY_WARNING: f"Tauschanfrage läuft bald ab: {shift_label} am {duty_date}",
            EVENT_SWAP_EXPIRED: f"Tauschanfrage abgelaufen: {shift_label} am {duty_date}",
        }
        subject = subjects.get(notification.event_type, f"Diensttausch-Update: {shift_label} am {duty_date}")
        body = (
            f"{subject}\n\n"
            f"Bitte öffnen Sie Shift Planner, um die Details einzusehen."
        )
        return subject, body

    subjects = {
        EVENT_SWAP_GIVEAWAY_OPENED: f"Shift giveaway available: {shift_label} on {duty_date}",
        EVENT_SWAP_TARGETED: f"Direct swap proposal: {shift_label} on {duty_date}",
        EVENT_SWAP_CLAIMED: f"Shift giveaway claimed: {shift_label} on {duty_date}",
        EVENT_SWAP_ACCEPTED: f"Swap proposal accepted: {shift_label} on {duty_date}",
        EVENT_SWAP_APPROVAL_REQUESTED: f"Swap approval requested: {shift_label} on {duty_date}",
        EVENT_SWAP_WITHDRAWN: f"Swap request withdrawn: {shift_label} on {duty_date}",
        EVENT_SWAP_REJECTED: f"Swap request rejected: {shift_label} on {duty_date}",
        EVENT_SWAP_APPROVED: f"Swap request approved: {shift_label} on {duty_date}",
        EVENT_SWAP_APPLIED: f"Shift swap applied to roster: {shift_label} on {duty_date}",
        EVENT_SWAP_EXPIRY_WARNING: f"Swap request expiring soon: {shift_label} on {duty_date}",
        EVENT_SWAP_EXPIRED: f"Swap request expired: {shift_label} on {duty_date}",
    }
    subject = subjects.get(notification.event_type, f"Shift swap update: {shift_label} on {duty_date}")
    body = f"{subject}\n\nPlease open Shift Planner to view the details."
    return subject, body


def process_due_deliveries(
    db: Session,
    *,
    worker_id: str = "notification-worker",
    batch_size: int = 50,
    sender: EmailSender | None = None,
    now: datetime | None = None,
) -> int:
    ts = now or _utc_now()
    email_sender = sender or SmtpEmailSender()

    stmt = (
        select(NotificationDelivery)
        .where(
            NotificationDelivery.status == DELIVERY_STATUS_PENDING,
            NotificationDelivery.deliver_after <= ts,
        )
        .order_by(NotificationDelivery.deliver_after.asc(), NotificationDelivery.id.asc())
        .limit(batch_size)
    )
    if db.bind is not None and db.bind.dialect.name == "postgresql":
        stmt = stmt.with_for_update(skip_locked=True)

    deliveries = list(db.scalars(stmt).all())
    if not deliveries:
        return 0

    for delivery in deliveries:
        delivery.status = DELIVERY_STATUS_SENDING
        delivery.claimed_at = ts
        delivery.claimed_by = worker_id
        delivery.attempt_count += 1
        delivery.last_attempt_at = ts
        delivery.updated_at = ts

        notification = db.get(Notification, delivery.notification_id)
        if notification is None:
            delivery.status = DELIVERY_STATUS_FAILED
            delivery.last_error_code = "notification_missing"
            continue

        user = db.get(User, notification.recipient_user_id)
        account = db.get(Account, user.account_id) if user is not None else None
        if user is None or account is None or not account.email:
            delivery.status = DELIVERY_STATUS_FAILED
            delivery.last_error_code = "recipient_missing"
            continue

        locale = user.locale or account.locale or "de"
        subject, body = _render_email(notification, locale)
        outcome = email_sender.send(to_email=account.email, subject=subject, body=body)

        if outcome.status == DELIVERY_STATUS_DELIVERED:
            delivery.status = DELIVERY_STATUS_DELIVERED
            delivery.delivered_at = ts
            delivery.provider_message_id = outcome.provider_message_id
            delivery.last_error_code = None
        elif outcome.status == DELIVERY_STATUS_NOT_CONFIGURED:
            delivery.status = DELIVERY_STATUS_NOT_CONFIGURED
            delivery.last_error_code = None
        else:
            delivery.last_error_code = outcome.error_code or "send_failed"
            if delivery.attempt_count >= MAX_DELIVERY_ATTEMPTS:
                delivery.status = DELIVERY_STATUS_FAILED
            else:
                backoff_minutes = 2 ** delivery.attempt_count
                delivery.status = DELIVERY_STATUS_PENDING
                delivery.deliver_after = ts + timedelta(minutes=backoff_minutes)
        delivery.updated_at = ts

    db.commit()
    return len(deliveries)


def purge_expired_notifications(db: Session, *, now: datetime | None = None) -> int:
    ts = now or _utc_now()
    result = db.execute(delete(Notification).where(Notification.expires_at <= ts))
    db.commit()
    return int(result.rowcount or 0)
