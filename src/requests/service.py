from __future__ import annotations
from decimal import Decimal
from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from src.requests.models import SpendRequest
from src.users.models import User
from src.notifications.service import notify


def create_request(
    db: Session,
    requester: User,
    description: str,
    business_reason: str,
    amount: Decimal,
    currency: str,
    category_id: str,
    project_id: Optional[str],
    trip_id: Optional[str],
) -> SpendRequest:
    req = SpendRequest(
        requester_id=requester.id,
        description=description,
        business_reason=business_reason,
        amount=amount,
        currency=currency,
        category_id=category_id,
        project_id=project_id or None,
        trip_id=trip_id or None,
        status="pending",
    )
    db.add(req)
    db.flush()  # get req.id before commit so notifications can reference it

    approvers = (
        db.query(User)
        .filter(User.role.in_(["manager", "nadia"]), User.is_active == True)  # noqa: E712
        .all()
    )
    for approver in approvers:
        notify(
            db, approver.id, "submitted",
            f'{requester.name} submitted a new request: "{description}"',
            req.id,
        )

    db.commit()
    db.refresh(req)
    return req


def list_my_requests(db: Session, requester_id: str) -> List[SpendRequest]:
    return (
        db.query(SpendRequest)
        .options(
            joinedload(SpendRequest.category),
            joinedload(SpendRequest.project),
            joinedload(SpendRequest.trip),
        )
        .filter(SpendRequest.requester_id == requester_id)
        .order_by(SpendRequest.submitted_at.desc())
        .all()
    )
