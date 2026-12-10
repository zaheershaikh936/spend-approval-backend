from __future__ import annotations
from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel


class RecurringCreate(BaseModel):
    description: str
    business_reason: str
    amount: Decimal
    currency: str
    category_id: str
    project_id: Optional[str] = None
    trip_id: Optional[str] = None
    frequency: str  # "monthly" | "quarterly"


class RecurringPatch(BaseModel):
    active: Optional[bool] = None


class RecurringOut(BaseModel):
    id: str
    description: str
    business_reason: str
    amount: float
    currency: str
    category_id: str
    category_name: str
    project_id: Optional[str]
    trip_id: Optional[str]
    frequency: str
    next_run_at: datetime
    last_run_at: Optional[datetime]
    active: bool
    created_at: datetime

    class Config:
        from_attributes = True
