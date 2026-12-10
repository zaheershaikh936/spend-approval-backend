from __future__ import annotations
from typing import List
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from src.auth.dependencies import get_current_user
from src.core.database import get_db
from src.notifications.models import Notification
from src.users.models import User

router = APIRouter(tags=["notifications"])


class NotificationOut(BaseModel):
    id: str
    type: str
    message: str
    request_id: str
    read: bool
    created_at: str

    model_config = {"from_attributes": True}


@router.get("/notifications", response_model=List[NotificationOut])
def list_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[NotificationOut]:
    items = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(50)
        .all()
    )
    return [
        NotificationOut(
            id=n.id,
            type=n.type,
            message=n.message,
            request_id=n.request_id,
            read=n.read,
            created_at=n.created_at.isoformat(),
        )
        for n in items
    ]


@router.patch("/notifications/{notification_id}/read", status_code=200)
def mark_read(
    notification_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    n = db.get(Notification, notification_id)
    if n and n.user_id == current_user.id:
        n.read = True
        db.commit()
    return {"ok": True}


@router.patch("/notifications/read-all", status_code=200)
def mark_all_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    db.query(Notification).filter(
        Notification.user_id == current_user.id,
        Notification.read == False,  # noqa: E712
    ).update({"read": True})
    db.commit()
    return {"ok": True}
