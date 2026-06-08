# -*- coding: utf-8 -*-
"""User administration — admin only (admin creates users; no self-registration)."""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import log_action, require_roles
from ..models import User
from ..schemas import UserCreate, UserOut, UserUpdate
from ..security import hash_password

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), _=Depends(require_roles("admin"))):
    return db.query(User).order_by(User.id).all()


@router.post("", response_model=UserOut, status_code=201)
def create_user(
    payload: UserCreate, request: Request,
    db: Session = Depends(get_db), admin: User = Depends(require_roles("admin")),
):
    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(status_code=409, detail="این نام کاربری قبلاً ثبت شده است")
    user = User(
        username=payload.username,
        full_name=payload.full_name,
        email=str(payload.email or ""),
        role=payload.role,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    log_action(db, admin, "create_user", "user", user.id,
               detail=f"role={user.role}", request=request)
    return user


@router.patch("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int, payload: UserUpdate, request: Request,
    db: Session = Depends(get_db), admin: User = Depends(require_roles("admin")),
):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="کاربر یافت نشد")
    if payload.full_name is not None:
        user.full_name = payload.full_name
    if payload.email is not None:
        user.email = str(payload.email)
    if payload.role is not None:
        from ..models import ROLES
        if payload.role not in ROLES:
            raise HTTPException(status_code=422, detail="نقش نامعتبر است")
        user.role = payload.role
    if payload.is_active is not None:
        user.is_active = payload.is_active
    if payload.password:
        if len(payload.password) < 8:
            raise HTTPException(status_code=422, detail="کلمه عبور حداقل ۸ کاراکتر")
        user.password_hash = hash_password(payload.password)
    db.commit()
    db.refresh(user)
    log_action(db, admin, "update_user", "user", user.id, request=request)
    return user
