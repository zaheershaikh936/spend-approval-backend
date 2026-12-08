from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.core.security import create_token, verify_password
from src.users.models import User


def authenticate(db: Session, email: str, password: str) -> str:
    user = db.query(User).filter(User.email == email, User.is_active == True).first()  # noqa: E712
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    return create_token(user.id, user.email, user.role)
