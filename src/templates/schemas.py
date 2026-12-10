from __future__ import annotations
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel


class TemplateCreate(BaseModel):
    name: str
    description: str
    business_reason: str
    amount: Decimal
    currency: str
    category_id: str
    project_id: Optional[str] = None
    trip_id: Optional[str] = None


class TemplateOut(BaseModel):
    id: str
    name: str
    description: str
    business_reason: str
    amount: float
    currency: str
    category_id: str
    project_id: Optional[str]
    trip_id: Optional[str]

    class Config:
        from_attributes = True
