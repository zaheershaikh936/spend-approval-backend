from __future__ import annotations
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from src.auth.dependencies import require_role
from src.core.database import get_db
from src.finance.schemas import FinanceRequestOut
from src.finance.service import get_finance_requests, mark_paid
from src.users.models import User

router = APIRouter(tags=["finance"])


def _serialize(req) -> FinanceRequestOut:
    return FinanceRequestOut(
        id=req.id,
        requester_name=req.requester.name,
        description=req.description,
        amount=float(req.amount),
        currency=req.currency,
        category=req.category.name,
        project=req.project.name if req.project else None,
        trip=req.trip.name if req.trip else None,
        approved_at=req.approved_at,
        paid_at=req.paid_at,
        status=req.status,
        approved_by=req.approved_by.name if req.approved_by else "System",
    )


@router.get("/finance/requests", response_model=List[FinanceRequestOut])
def list_finance_requests(
    db: Session = Depends(get_db),
    _: User = Depends(require_role("finance")),
) -> List[FinanceRequestOut]:
    return [_serialize(r) for r in get_finance_requests(db)]


@router.post("/requests/{request_id}/pay", status_code=200)
def pay_request(
    request_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("finance")),
) -> dict:
    mark_paid(db, request_id)
    return {"status": "paid"}
