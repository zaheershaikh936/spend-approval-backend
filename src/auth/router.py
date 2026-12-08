from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from src.core.database import get_db
from src.auth.schemas import LoginRequest, TokenResponse
from src.auth.service import authenticate

router = APIRouter(tags=["auth"])


@router.post("/auth/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    token = authenticate(db, body.email, body.password)
    return TokenResponse(token=token)
