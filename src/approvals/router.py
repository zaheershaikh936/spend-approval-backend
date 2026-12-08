from __future__ import annotations
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from src.auth.dependencies import require_role
from src.core.database import get_db
from src.approvals.schemas import InboxRequestOut, RejectBody
from src.approvals.service import approve, get_inbox, reject
from src.users.models import User

router = APIRouter(tags=["approvals"])

APPROVER_ROLES = ("manager", "nadia", "finance")


def _serialize(req) -> InboxRequestOut:
    return InboxRequestOut(
        id=req.id,
        requester_name=req.requester.name,
        description=req.description,
        amount=float(req.amount),
        currency=req.currency,
        category=req.category.name,
        project=req.project.name if req.project else None,
        trip=req.trip.name if req.trip else None,
        submitted_at=req.submitted_at,
        approval_step="Manager approval",
    )


@router.get("/inbox", response_model=List[InboxRequestOut])
def inbox(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*APPROVER_ROLES)),
) -> List[InboxRequestOut]:
    return [_serialize(r) for r in get_inbox(db, current_user)]


@router.post("/requests/{request_id}/approve", status_code=200)
def approve_request(
    request_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*APPROVER_ROLES)),
) -> dict:
    approve(db, request_id, current_user)
    return {"status": "approved"}


@router.post("/requests/{request_id}/reject", status_code=200)
def reject_request(
    request_id: str,
    body: RejectBody,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(*APPROVER_ROLES)),
) -> dict:
    reject(db, request_id, current_user, body.reason)
    return {"status": "rejected"}
