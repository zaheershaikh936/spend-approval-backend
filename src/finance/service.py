from __future__ import annotations
from datetime import datetime, timezone
from typing import List
from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload
from src.requests.models import SpendRequest
from src.notifications.service import notify_paid


def get_finance_requests(db: Session) -> List[SpendRequest]:
    return (
        db.query(SpendRequest)
        .options(
            joinedload(SpendRequest.requester),
            joinedload(SpendRequest.category),
            joinedload(SpendRequest.project),
            joinedload(SpendRequest.trip),
            joinedload(SpendRequest.approved_by),
        )
        .filter(SpendRequest.status.in_(["approved", "paid"]))
        .order_by(SpendRequest.approved_at.desc())
        .all()
    )


def mark_paid(db: Session, request_id: str) -> SpendRequest:
    req = db.get(SpendRequest, request_id)
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    if req.status == "paid":
        return req
    if req.status != "approved":
        raise HTTPException(status_code=409, detail="Only approved requests can be marked as paid")
    req.status = "paid"
    req.paid_at = datetime.now(timezone.utc)
    notify_paid(db, req)
    db.commit()
    db.refresh(req)
    return req
