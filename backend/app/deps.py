# -*- coding: utf-8 -*-
"""Shared FastAPI dependencies: auth, current user, RBAC guards, audit logging."""
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .database import get_db
from .models import AuditLog, User
from .security import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User:
    cred_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="اعتبارسنجی ناموفق بود",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_token(token)
    if not payload or not payload.get("sub"):
        raise cred_exc
    user = db.query(User).filter(User.username == payload["sub"]).first()
    if not user or not user.is_active:
        raise cred_exc
    return user


def require_roles(*roles: str):
    """Guard a route to specific roles (admin always allowed)."""
    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role != "admin" and user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="برای این عملیات دسترسی ندارید",
            )
        return user
    return checker


def log_action(
    db: Session, user: User | None, action: str,
    entity_type: str = "", entity_id="", detail: str = "", request: Request | None = None,
):
    """Append a row to the audit log (best-effort; never blocks the request)."""
    ip = ""
    if request and request.client:
        ip = request.client.host
    db.add(AuditLog(
        user_id=user.id if user else None,
        username=user.username if user else "",
        action=action, entity_type=entity_type, entity_id=str(entity_id),
        detail=detail, ip=ip,
    ))
    db.commit()
