from __future__ import annotations
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.auth.dependencies import get_current_user
from src.core.database import get_db
from src.users.models import User
from src.templates.models import RequestTemplate
from src.templates.schemas import TemplateCreate, TemplateOut

router = APIRouter(prefix="/templates", tags=["templates"])


@router.get("", response_model=List[TemplateOut])
def list_templates(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[TemplateOut]:
    templates = (
        db.query(RequestTemplate)
        .filter(RequestTemplate.user_id == current_user.id)
        .order_by(RequestTemplate.created_at.desc())
        .all()
    )
    return [TemplateOut(
        id=t.id, name=t.name, description=t.description,
        business_reason=t.business_reason, amount=float(t.amount),
        currency=t.currency, category_id=t.category_id,
        project_id=t.project_id, trip_id=t.trip_id,
    ) for t in templates]


@router.post("", response_model=TemplateOut, status_code=201)
def create_template(
    body: TemplateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TemplateOut:
    template = RequestTemplate(
        user_id=current_user.id,
        name=body.name,
        description=body.description,
        business_reason=body.business_reason,
        amount=body.amount,
        currency=body.currency,
        category_id=body.category_id,
        project_id=body.project_id or None,
        trip_id=body.trip_id or None,
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    return TemplateOut(
        id=template.id, name=template.name, description=template.description,
        business_reason=template.business_reason, amount=float(template.amount),
        currency=template.currency, category_id=template.category_id,
        project_id=template.project_id, trip_id=template.trip_id,
    )


@router.delete("/{template_id}", status_code=204)
def delete_template(
    template_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    template = db.query(RequestTemplate).filter(
        RequestTemplate.id == template_id,
        RequestTemplate.user_id == current_user.id,
    ).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    db.delete(template)
    db.commit()
