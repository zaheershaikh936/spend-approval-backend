from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class InboxRequestOut(BaseModel):
    id: str
    requester_name: str
    description: str
    amount: float
    currency: str
    category: str
    project: Optional[str] = None
    trip: Optional[str] = None
    submitted_at: datetime
    approval_step: str


class RejectBody(BaseModel):
    reason: str
