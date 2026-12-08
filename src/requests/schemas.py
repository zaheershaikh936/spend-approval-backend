from __future__ import annotations
from decimal import Decimal
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class RequestCreateForm(BaseModel):
    description: str
    business_reason: str
    amount: Decimal
    currency: str
    category_id: str
    project_id: Optional[str] = None
    trip_id: Optional[str] = None


class RequestIdOut(BaseModel):
    id: str


class UserRequestOut(BaseModel):
    id: str
    description: str
    amount: float
    currency: str
    category: str
    status: str
    submitted_at: datetime
    rejection_reason: Optional[str] = None
    project: Optional[str] = None
    trip: Optional[str] = None
