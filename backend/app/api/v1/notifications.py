from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_current_user
from app.db.session import get_db
from app.models import User
from app.schemas import (
    NotificationDeliveryHealthRead,
    NotificationListRead,
    NotificationPreferenceRead,
    NotificationPreferencesUpdateRequest,
    NotificationRead,
    NotificationReadAllResult,
    UnreadNotificationCountRead,
)
from app.services.notifications import (
    NotificationNotFoundError,
    NotificationPreferenceError,
    dismiss_notification,
    get_delivery_health,
    get_unread_notification_count,
    list_user_notification_preferences,
    list_user_notifications,
    mark_all_notifications_read,
    mark_notification_read,
    update_user_notification_preferences,
)

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=NotificationListRead)
def get_notifications(
    unread_only: bool = Query(default=False),
    include_dismissed: bool = Query(default=False),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> NotificationListRead:
    rows = list_user_notifications(
        db,
        user_id=user.id,
        organization_id=user.organization_id,
        unread_only=unread_only,
        include_dismissed=include_dismissed,
        limit=limit,
        offset=offset,
    )
    unread_count = get_unread_notification_count(
        db,
        user_id=user.id,
        organization_id=user.organization_id,
    )
    return NotificationListRead(
        items=[NotificationRead.model_validate(row) for row in rows],
        unread_count=unread_count,
    )


@router.get("/unread-count", response_model=UnreadNotificationCountRead)
def get_unread_count(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> UnreadNotificationCountRead:
    return UnreadNotificationCountRead(
        unread_count=get_unread_notification_count(
            db,
            user_id=user.id,
            organization_id=user.organization_id,
        )
    )


@router.post("/read-all", response_model=NotificationReadAllResult)
def post_read_all_notifications(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> NotificationReadAllResult:
    marked = mark_all_notifications_read(
        db,
        user_id=user.id,
        organization_id=user.organization_id,
    )
    return NotificationReadAllResult(marked_count=marked)


@router.post("/{notification_id}/read", response_model=NotificationRead)
def post_read_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> NotificationRead:
    try:
        row = mark_notification_read(
            db,
            user_id=user.id,
            organization_id=user.organization_id,
            notification_id=notification_id,
        )
    except NotificationNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return NotificationRead.model_validate(row)


@router.post("/{notification_id}/dismiss", response_model=NotificationRead)
def post_dismiss_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> NotificationRead:
    try:
        row = dismiss_notification(
            db,
            user_id=user.id,
            organization_id=user.organization_id,
            notification_id=notification_id,
        )
    except NotificationNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return NotificationRead.model_validate(row)


@router.get("/preferences", response_model=list[NotificationPreferenceRead])
def get_notification_preferences(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[NotificationPreferenceRead]:
    prefs = list_user_notification_preferences(db, user.id)
    return [NotificationPreferenceRead(**pref.__dict__) for pref in prefs]


@router.put("/preferences", response_model=list[NotificationPreferenceRead])
def put_notification_preferences(
    body: NotificationPreferencesUpdateRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[NotificationPreferenceRead]:
    try:
        prefs = update_user_notification_preferences(
            db,
            user.id,
            [item.model_dump() for item in body.preferences],
        )
    except NotificationPreferenceError as exc:
        raise HTTPException(status_code=422, detail={"code": exc.code, "message": exc.message}) from exc
    return [NotificationPreferenceRead(**pref.__dict__) for pref in prefs]


@router.get("/delivery-health", response_model=NotificationDeliveryHealthRead)
def get_notification_delivery_health(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_admin),
) -> NotificationDeliveryHealthRead:
    health = get_delivery_health(db, organization_id=user.organization_id)
    return NotificationDeliveryHealthRead(**health)
