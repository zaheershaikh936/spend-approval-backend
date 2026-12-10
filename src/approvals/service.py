from __future__ import annotations
from datetime import datetime, timezone
from typing import List
from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload
from src.requests.models import SpendRequest
from src.users.models import User
from src.notifications.service import notify_approved, notify_rejected


def get_inbox(db: Session, approver: User) -> List[SpendRequest]:
    return (
        db.query(SpendRequest)
        .options(
            joinedload(SpendRequest.requester),
            joinedload(SpendRequest.category),
            joinedload(SpendRequest.project),
            joinedload(SpendRequest.trip),
        )
        .filter(SpendRequest.status == "pending")
        .order_by(SpendRequest.submitted_at.asc())
        .all()
    )


def approve(db: Session, request_id: str, approver: User) -> None:
    req = db.get(SpendRequest, request_id)
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    if req.status != "pending":
        raise HTTPException(status_code=409, detail="Request is not pending")
    req.status = "approved"
    req.approved_at = datetime.now(timezone.utc)
    req.approved_by_id = approver.id
    notify_approved(db, req)
    db.commit()


def reject(db: Session, request_id: str, approver: User, reason: str) -> None:
    if not reason or len(reason.strip()) < 5:
        raise HTTPException(status_code=422, detail="Rejection reason is required")
    req = db.get(SpendRequest, request_id)
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    if req.status != "pending":
        raise HTTPException(status_code=409, detail="Request is not pending")
    req.status = "rejected"
    req.rejection_reason = reason.strip()
    notify_rejected(db, req, reason.strip())
    db.commit()
