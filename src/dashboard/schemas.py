from __future__ import annotations
from datetime import datetime
from typing import List
from pydantic import BaseModel


class StatsSummary(BaseModel):
    pending_count: int
    approved_this_month: int
    total_spend_this_month: float
    currency: str


class SpendingRow(BaseModel):
    name: str
    amount: float
    currency: str
    count: int


class SpendingBreakdown(BaseModel):
    by_category: List[SpendingRow]
    by_project: List[SpendingRow]
    by_trip: List[SpendingRow]


class PendingRequestOut(BaseModel):
    id: str
    requester_name: str
    description: str
    amount: float
    currency: str
    category: str
    submitted_at: datetime
    status: str


class DashboardOut(BaseModel):
    stats: StatsSummary
    spending: SpendingBreakdown
    pending_requests: List[PendingRequestOut]
