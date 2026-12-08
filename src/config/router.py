from __future__ import annotations
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from src.auth.dependencies import get_current_user
from src.core.database import get_db
from src.requests.models import Category, Project, Trip
from src.config.schemas import CategoryOut, ProjectOut, RequestConfigOut, TripOut
from src.users.models import User

router = APIRouter(tags=["config"])

SUPPORTED_CURRENCIES = ["USD", "EUR", "GBP", "AED", "INR", "SAR"]


@router.get("/config/request-form", response_model=RequestConfigOut)
def get_request_config(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> RequestConfigOut:
    categories = db.query(Category).filter(Category.is_active == True).all()  # noqa: E712
    projects = db.query(Project).filter(Project.is_active == True).all()  # noqa: E712
    trips = db.query(Trip).filter(Trip.is_active == True).all()  # noqa: E712
    return RequestConfigOut(
        categories=[
            CategoryOut(id=c.id, name=c.name, requires_project=c.requires_project, requires_trip=c.requires_trip)
            for c in categories
        ],
        projects=[ProjectOut(id=p.id, name=p.name) for p in projects],
        trips=[TripOut(id=t.id, name=t.name, destination=t.destination) for t in trips],
        currencies=SUPPORTED_CURRENCIES,
    )
