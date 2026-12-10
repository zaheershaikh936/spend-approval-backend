from __future__ import annotations
from decimal import Decimal
from datetime import datetime, timezone, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session
from src.auth.dependencies import get_current_user, require_role
from src.core.database import get_db
from src.requests.schemas import RequestIdOut, UserRequestOut
from src.requests.service import create_request, list_my_requests
from src.requests.models import SpendRequest
from src.users.models import User

SLA_HOURS = 24

router = APIRouter(tags=["requests"])


def _serialize(req) -> UserRequestOut:
    return UserRequestOut(
        id=req.id,
        description=req.description,
        amount=float(req.amount),
        currency=req.currency,
        category=req.category.name,
        status=req.status,
        submitted_at=req.submitted_at,
        rejection_reason=req.rejection_reason,
        project=req.project.name if req.project else None,
        trip=req.trip.name if req.trip else None,
    )


@router.post("/requests", response_model=RequestIdOut, status_code=201)
def submit_request(
    description: str = Form(...),
    business_reason: str = Form(...),
    amount: Decimal = Form(...),
    currency: str = Form(...),
    category_id: str = Form(...),
    project_id: Optional[str] = Form(None),
    trip_id: Optional[str] = Form(None),
    quote: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RequestIdOut:
    req = create_request(
        db, current_user, description, business_reason,
        amount, currency, category_id, project_id, trip_id,
    )
    return RequestIdOut(id=req.id)


@router.get("/requests", response_model=List[UserRequestOut])
def get_my_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[UserRequestOut]:
    return [_serialize(r) for r in list_my_requests(db, current_user.id)]


@router.get("/requests/overdue", tags=["sla"])
def overdue_requests(
    db: Session = Depends(get_db),
    _: User = Depends(require_role("manager", "nadia", "finance")),
) -> dict:
    threshold = datetime.now(timezone.utc) - timedelta(hours=SLA_HOURS)
    overdue = (
        db.query(SpendRequest)
        .filter(SpendRequest.status == "pending", SpendRequest.submitted_at < threshold)
        .all()
    )
    now = datetime.now(timezone.utc)
    return {
        "overdue_count": len(overdue),
        "sla_hours": SLA_HOURS,
        "requests": [
            {
                "id": r.id,
                "description": r.description,
                "requester_name": r.requester.name,
                "amount": float(r.amount),
                "currency": r.currency,
                "submitted_at": r.submitted_at.isoformat(),
                "hours_overdue": int((now - r.submitted_at).total_seconds() / 3600),
            }
            for r in overdue
        ],
    }
