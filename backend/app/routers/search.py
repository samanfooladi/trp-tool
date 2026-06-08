# -*- coding: utf-8 -*-
"""Simple cross-entity search: companies, systems, and requirement catalog."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..data.frameworks import get_catalog
from ..database import get_db
from ..deps import get_current_user
from ..models import Company, FRAMEWORKS, System, User

router = APIRouter(prefix="/api/search", tags=["search"])


@router.get("")
def search(
    q: str,
    db: Session = Depends(get_db), _: User = Depends(get_current_user),
):
    q = (q or "").strip()
    if not q:
        return {"companies": [], "systems": [], "requirements": []}
    like = f"%{q}%"
    companies = db.query(Company).filter(Company.name.like(like)).limit(20).all()
    systems = db.query(System).filter(System.name.like(like)).limit(20).all()

    ql = q.lower()
    reqs = []
    for fw in FRAMEWORKS:
        for r in get_catalog(fw):
            if ql in r["code"].lower() or ql in r["name"].lower():
                reqs.append({"framework": fw, "code": r["code"], "name": r["name"]})
            if len(reqs) >= 30:
                break
    return {
        "companies": [{"id": c.id, "name": c.name} for c in companies],
        "systems": [{"id": s.id, "name": s.name, "company_id": s.company_id,
                     "status": s.status} for s in systems],
        "requirements": reqs,
    }
