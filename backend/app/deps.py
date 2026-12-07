"""Các 'dependency' dùng chung cho router: lấy CSDL, lấy người dùng đang đăng nhập."""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .database import get_db
from .models import User
from .security import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)

DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    db: DbSession,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> User:
    loi_401 = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Bạn chưa đăng nhập hoặc phiên đăng nhập đã hết hạn",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise loi_401
    user_id = decode_access_token(credentials.credentials)
    if user_id is None:
        raise loi_401
    user = db.get(User, user_id)
    if user is None:
        raise loi_401
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
