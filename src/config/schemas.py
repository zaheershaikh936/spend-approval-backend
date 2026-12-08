from __future__ import annotations
from typing import List, Optional
from pydantic import BaseModel


class CategoryOut(BaseModel):
    id: str
    name: str
    requires_project: bool
    requires_trip: bool


class ProjectOut(BaseModel):
    id: str
    name: str


class TripOut(BaseModel):
    id: str
    name: str
    destination: Optional[str] = None


class RequestConfigOut(BaseModel):
    categories: List[CategoryOut]
    projects: List[ProjectOut]
    trips: List[TripOut]
    currencies: List[str]
