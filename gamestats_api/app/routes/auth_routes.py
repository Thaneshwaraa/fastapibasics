from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.dependencies.common import get_db
from app.models.user import RefreshToken, User
from app.schemas.auth import Credentials, RefreshRequest, TokenResponse
from app.utilis.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Auth"])


def _issue_tokens(db: Session, username: str) -> TokenResponse:
    refresh, jti, expires = create_refresh_token(username)
    db.add(RefreshToken(jti=jti, username=username, expires_at=expires))
    db.commit()
    return TokenResponse(access_token=create_access_token(username), refresh_token=refresh)


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(data: Credentials, db: Session = Depends(get_db)):
    db.add(User(username=data.username, password_hash=hash_password(data.password)))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Username already taken")
    return _issue_tokens(db, data.username)


@router.post("/login", response_model=TokenResponse)
def login(data: Credentials, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid username or password")
    return _issue_tokens(db, user.username)


@router.post("/refresh", response_model=TokenResponse)
def refresh(data: RefreshRequest, db: Session = Depends(get_db)):
    payload = decode_token(data.refresh_token, "refresh")
    stored = db.get(RefreshToken, payload["jti"]) if payload else None
    if not stored or stored.revoked:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid refresh token")
    stored.revoked = True  # rotate: each refresh token is single-use
    return _issue_tokens(db, stored.username)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(data: RefreshRequest, db: Session = Depends(get_db)):
    payload = decode_token(data.refresh_token, "refresh")
    stored = db.get(RefreshToken, payload["jti"]) if payload else None
    if stored:
        stored.revoked = True
        db.commit()
