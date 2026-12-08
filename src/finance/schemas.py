from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class FinanceRequestOut(BaseModel):
    id: str
    requester_name: str
    description: str
    amount: float
    currency: str
    category: str
    project: Optional[str] = None
    trip: Optional[str] = None
    approved_at: datetime
    paid_at: Optional[datetime] = None
    status: str
    approved_by: str
