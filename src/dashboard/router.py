from __future__ import annotations
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from src.auth.dependencies import get_current_user
from src.core.database import get_db
from src.dashboard.schemas import DashboardOut
from src.dashboard.service import get_dashboard
from src.users.models import User

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard", response_model=DashboardOut)
def dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DashboardOut:
    data = get_dashboard(db, current_user)
    return DashboardOut(**data)
