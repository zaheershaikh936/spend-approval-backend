from __future__ import annotations
from datetime import datetime, timezone
from collections import defaultdict
from typing import Any, Dict, List
from sqlalchemy.orm import Session, joinedload
from src.requests.models import SpendRequest
from src.users.models import User


def _month_start() -> datetime:
    now = datetime.now(timezone.utc)
    # Naive UTC so SQLite comparisons work (SQLite strips tzinfo on read)
    return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0, tzinfo=None)


def get_dashboard(db: Session, viewer: User) -> Dict[str, Any]:
    month_start = _month_start()
    base_q = db.query(SpendRequest).options(
        joinedload(SpendRequest.requester),
        joinedload(SpendRequest.category),
        joinedload(SpendRequest.project),
        joinedload(SpendRequest.trip),
    )
    if viewer.role == "employee":
        base_q = base_q.filter(SpendRequest.requester_id == viewer.id)

    all_requests = base_q.all()
    pending = [r for r in all_requests if r.status == "pending"]
    this_month = [
        r for r in all_requests
        if r.status in ("approved", "paid")
        and r.approved_at
        and r.approved_at >= month_start
    ]

    cat_totals: Dict = defaultdict(lambda: {"amount": 0.0, "count": 0, "currency": "USD"})
    proj_totals: Dict = defaultdict(lambda: {"amount": 0.0, "count": 0, "currency": "USD"})
    trip_totals: Dict = defaultdict(lambda: {"amount": 0.0, "count": 0, "currency": "USD"})

    for r in this_month:
        cat_totals[r.category.name]["amount"] += float(r.amount)
        cat_totals[r.category.name]["count"] += 1
        cat_totals[r.category.name]["currency"] = r.currency
        if r.project:
            proj_totals[r.project.name]["amount"] += float(r.amount)
            proj_totals[r.project.name]["count"] += 1
            proj_totals[r.project.name]["currency"] = r.currency
        if r.trip:
            trip_totals[r.trip.name]["amount"] += float(r.amount)
            trip_totals[r.trip.name]["count"] += 1
            trip_totals[r.trip.name]["currency"] = r.currency

    total_spend = sum(float(r.amount) for r in this_month)
    default_currency = this_month[0].currency if this_month else "USD"

    pending_out: List[Dict] = [
        {
            "id": r.id,
            "requester_name": r.requester.name,
            "description": r.description,
            "amount": float(r.amount),
            "currency": r.currency,
            "category": r.category.name,
            "submitted_at": r.submitted_at,
            "status": r.status,
        }
        for r in sorted(pending, key=lambda x: x.submitted_at)[:10]
    ]

    return {
        "stats": {
            "pending_count": len(pending),
            "approved_this_month": len(this_month),
            "total_spend_this_month": total_spend,
            "currency": default_currency,
        },
        "spending": {
            "by_category": [{"name": k, **v} for k, v in cat_totals.items()],
            "by_project": [{"name": k, **v} for k, v in proj_totals.items()],
            "by_trip": [{"name": k, **v} for k, v in trip_totals.items()],
        },
        "pending_requests": pending_out,
    }
