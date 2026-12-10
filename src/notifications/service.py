from __future__ import annotations
from sqlalchemy.orm import Session
from src.notifications.models import Notification
from src.requests.models import SpendRequest


def notify(db: Session, user_id: str, type: str, message: str, request_id: str) -> None:
    db.add(Notification(user_id=user_id, type=type, message=message, request_id=request_id))


def notify_approved(db: Session, req: SpendRequest) -> None:
    notify(db, req.requester_id, "approved",
           f'Your request "{req.description}" was approved.', req.id)


def notify_rejected(db: Session, req: SpendRequest, reason: str) -> None:
    notify(db, req.requester_id, "rejected",
           f'Your request "{req.description}" was rejected: {reason}', req.id)


def notify_paid(db: Session, req: SpendRequest) -> None:
    notify(db, req.requester_id, "paid",
           f'Your request "{req.description}" has been paid.', req.id)


def notify_submitted(db: Session, req: SpendRequest, approver_ids: list[str]) -> None:
    for uid in approver_ids:
        notify(db, uid, "submitted",
               f'{req.requester.name} submitted a new request: "{req.description}"', req.id)
