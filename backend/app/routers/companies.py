# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user, log_action, require_roles
from ..models import Company, System, User
from ..schemas import CompanyCreate, CompanyOut, SystemOut

router = APIRouter(prefix="/api/companies", tags=["companies"])

WRITE = require_roles("assessor", "qa_lead")


@router.get("", response_model=list[CompanyOut])
def list_companies(
    q: str | None = None,
    db: Session = Depends(get_db), _: User = Depends(get_current_user),
):
    query = db.query(Company)
    if q:
        query = query.filter(Company.name.like(f"%{q}%"))
    return query.order_by(Company.name).all()


@router.post("", response_model=CompanyOut, status_code=201)
def create_company(
    payload: CompanyCreate, request: Request,
    db: Session = Depends(get_db), user: User = Depends(WRITE),
):
    if db.query(Company).filter(Company.name == payload.name).first():
        raise HTTPException(status_code=409, detail="شرکتی با این نام وجود دارد")
    c = Company(name=payload.name, created_by_id=user.id)
    db.add(c)
    db.commit()
    db.refresh(c)
    log_action(db, user, "create_company", "company", c.id, request=request)
    return c


@router.get("/{company_id}/systems", response_model=list[SystemOut])
def company_systems(
    company_id: int,
    db: Session = Depends(get_db), _: User = Depends(get_current_user),
):
    if not db.get(Company, company_id):
        raise HTTPException(status_code=404, detail="شرکت یافت نشد")
    return (
        db.query(System).filter(System.company_id == company_id)
        .order_by(System.created_at.desc()).all()
    )
