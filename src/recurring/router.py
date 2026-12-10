from __future__ import annotations
from datetime import datetime, timezone, timedelta
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session, joinedload
from src.auth.dependencies import get_current_user
from src.core.database import get_db
from src.core.config import settings
from src.users.models import User
from src.requests.models import SpendRequest
from src.recurring.models import RecurringRequest
from src.recurring.schemas import RecurringCreate, RecurringPatch, RecurringOut
from src.notifications.service import notify

router = APIRouter(prefix="/requests/recurring", tags=["recurring"])


def _next_run(frequency: str) -> datetime:
    now = datetime.now(timezone.utc)
    if frequency == "quarterly":
        return now + timedelta(days=90)
    return now + timedelta(days=30)  # monthly default


def _serialize(r: RecurringRequest) -> RecurringOut:
    return RecurringOut(
        id=r.id, description=r.description, business_reason=r.business_reason,
        amount=float(r.amount), currency=r.currency, category_id=r.category_id,
        category_name=r.category.name if r.category else "",
        project_id=r.project_id, trip_id=r.trip_id, frequency=r.frequency,
        next_run_at=r.next_run_at, last_run_at=r.last_run_at,
        active=r.active, created_at=r.created_at,
    )


def _create_spend_request(db: Session, recurring: RecurringRequest) -> SpendRequest:
    """Create an actual SpendRequest from a recurring definition."""
    req = SpendRequest(
        requester_id=recurring.user_id,
        description=recurring.description,
        business_reason=recurring.business_reason,
        amount=recurring.amount,
        currency=recurring.currency,
        category_id=recurring.category_id,
        project_id=recurring.project_id,
        trip_id=recurring.trip_id,
        status="pending",
    )
    db.add(req)
    db.flush()
    # notify approvers
    approvers = (
        db.query(User)
        .filter(User.role.in_(["manager", "nadia"]), User.is_active == True)  # noqa: E712
        .all()
    )
    for approver in approvers:
        notify(db, approver.id, "submitted",
               f'{recurring.user.name} submitted a recurring request: "{recurring.description}"',
               req.id)
    return req


@router.get("", response_model=List[RecurringOut])
def list_recurring(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[RecurringOut]:
    items = (
        db.query(RecurringRequest)
        .options(joinedload(RecurringRequest.user))
        .filter(RecurringRequest.user_id == current_user.id)
        .order_by(RecurringRequest.created_at.desc())
        .all()
    )
    return [_serialize(r) for r in items]


@router.post("", response_model=RecurringOut, status_code=201)
def create_recurring(
    body: RecurringCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RecurringOut:
    if body.frequency not in ("monthly", "quarterly"):
        raise HTTPException(status_code=422, detail="frequency must be 'monthly' or 'quarterly'")

    recurring = RecurringRequest(
        user_id=current_user.id,
        description=body.description,
        business_reason=body.business_reason,
        amount=body.amount,
        currency=body.currency,
        category_id=body.category_id,
        project_id=body.project_id or None,
        trip_id=body.trip_id or None,
        frequency=body.frequency,
        next_run_at=_next_run(body.frequency),
    )
    db.add(recurring)
    db.flush()

    # Eagerly load user for notification message
    db.refresh(recurring)
    db.refresh(recurring, attribute_names=["user"])

    # Create the first request immediately
    first_req = _create_spend_request(db, recurring)
    recurring.last_run_at = datetime.now(timezone.utc)
    _ = first_req  # committed below

    db.commit()
    db.refresh(recurring)
    return _serialize(recurring)


@router.patch("/{recurring_id}", response_model=RecurringOut)
def patch_recurring(
    recurring_id: str,
    body: RecurringPatch,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RecurringOut:
    recurring = db.query(RecurringRequest).filter(
        RecurringRequest.id == recurring_id,
        RecurringRequest.user_id == current_user.id,
    ).first()
    if not recurring:
        raise HTTPException(status_code=404, detail="Recurring request not found")
    if body.active is not None:
        recurring.active = body.active
    db.commit()
    db.refresh(recurring)
    return _serialize(recurring)


@router.delete("/{recurring_id}", status_code=204)
def delete_recurring(
    recurring_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    recurring = db.query(RecurringRequest).filter(
        RecurringRequest.id == recurring_id,
        RecurringRequest.user_id == current_user.id,
    ).first()
    if not recurring:
        raise HTTPException(status_code=404, detail="Recurring request not found")
    db.delete(recurring)
    db.commit()


# ── Cron endpoint ──────────────────────────────────────────────────────────────

internal_router = APIRouter(prefix="/internal/recurring", tags=["internal"])


@internal_router.post("/run")
def run_recurring(
    x_cron_secret: str = Header(default=""),
    db: Session = Depends(get_db),
) -> dict:
    """Called by Vercel Cron daily. Creates SpendRequests for all due recurring items."""
    if x_cron_secret != getattr(settings, "CRON_SECRET", ""):
        raise HTTPException(status_code=401, detail="Unauthorized")

    now = datetime.now(timezone.utc)
    due = (
        db.query(RecurringRequest)
        .options(joinedload(RecurringRequest.user))
        .filter(RecurringRequest.active == True, RecurringRequest.next_run_at <= now)  # noqa: E712
        .all()
    )

    created = 0
    for r in due:
        _create_spend_request(db, r)
        r.last_run_at = now
        r.next_run_at = _next_run(r.frequency)
        created += 1

    db.commit()
    return {"processed": created}
