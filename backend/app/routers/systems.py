# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user, log_action, require_roles
from ..models import Company, System, User
from ..schemas import SystemCreate, SystemOut, SystemUpdate

router = APIRouter(prefix="/api/systems", tags=["systems"])

WRITE = require_roles("assessor", "qa_lead")


@router.get("", response_model=list[SystemOut])
def list_systems(
    q: str | None = None, status: str | None = None,
    db: Session = Depends(get_db), _: User = Depends(get_current_user),
):
    query = db.query(System)
    if q:
        query = query.filter(System.name.like(f"%{q}%"))
    if status:
        query = query.filter(System.status == status)
    return query.order_by(System.created_at.desc()).all()


@router.post("", response_model=SystemOut, status_code=201)
def create_system(
    payload: SystemCreate, request: Request,
    db: Session = Depends(get_db), user: User = Depends(WRITE),
):
    if not db.get(Company, payload.company_id):
        raise HTTPException(status_code=404, detail="شرکت یافت نشد")
    s = System(
        name=payload.name, company_id=payload.company_id,
        owner_id=payload.owner_id or user.id, created_by_id=user.id,
    )
    db.add(s)
    db.commit()
    db.refresh(s)
    log_action(db, user, "create_system", "system", s.id, request=request)
    return s


@router.get("/{system_id}", response_model=SystemOut)
def get_system(
    system_id: int,
    db: Session = Depends(get_db), _: User = Depends(get_current_user),
):
    s = db.get(System, system_id)
    if not s:
        raise HTTPException(status_code=404, detail="سامانه یافت نشد")
    return s


@router.patch("/{system_id}", response_model=SystemOut)
def update_system(
    system_id: int, payload: SystemUpdate, request: Request,
    db: Session = Depends(get_db), user: User = Depends(WRITE),
):
    s = db.get(System, system_id)
    if not s:
        raise HTTPException(status_code=404, detail="سامانه یافت نشد")
    if payload.name is not None:
        s.name = payload.name
    if payload.status is not None:
        s.status = payload.status
    if payload.owner_id is not None:
        s.owner_id = payload.owner_id
    db.commit()
    db.refresh(s)
    log_action(db, user, "update_system", "system", s.id, request=request)
    return s
