# -*- coding: utf-8 -*-
"""Per-clause assessment results (overall requirement + individual bands)."""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from ..data.frameworks import _FW
from ..database import get_db
from ..deps import log_action, require_roles
from ..models import Assessment, ItemResult, User
from ..schemas import ItemResultIn, RequirementResultIn
from ._service import get_or_create_req, recompute_overall

router = APIRouter(prefix="/api/assessments", tags=["results"])

WRITE = require_roles("assessor", "qa_lead", "reviewer")


def _load(db: Session, assessment_id: int) -> Assessment:
    a = db.get(Assessment, assessment_id)
    if not a:
        raise HTTPException(status_code=404, detail="ارزیابی یافت نشد")
    if a.workflow_status == "finalized":
        raise HTTPException(status_code=409, detail="ارزیابی نهایی شده و قابل ویرایش نیست")
    return a


def _band_count(framework: str, code: str) -> int:
    return len(_FW[framework]["items"].get(code, []))


@router.put("/{assessment_id}/requirements/{code}")
def set_requirement(
    assessment_id: int, code: str, payload: RequirementResultIn, request: Request,
    db: Session = Depends(get_db), user: User = Depends(WRITE),
):
    a = _load(db, assessment_id)
    if code not in _FW[a.framework]["items"]:
        raise HTTPException(status_code=404, detail="کد الزام در این چارچوب یافت نشد")
    rr = get_or_create_req(db, a, code)
    has_bands = _band_count(a.framework, code) > 0
    if payload.description is not None:
        rr.description = payload.description
    if payload.status is not None and not has_bands:
        rr.status = payload.status  # only band-less requirements take a manual status
    db.commit()
    log_action(db, user, "set_requirement", "assessment", a.id, detail=code,
               request=request)
    return {"code": code, "status": rr.status, "description": rr.description}


@router.put("/{assessment_id}/requirements/{code}/items/{index}")
def set_item(
    assessment_id: int, code: str, index: int, payload: ItemResultIn, request: Request,
    db: Session = Depends(get_db), user: User = Depends(WRITE),
):
    a = _load(db, assessment_id)
    bands = _band_count(a.framework, code)
    if index < 0 or index >= bands:
        raise HTTPException(status_code=404, detail="بند موردنظر یافت نشد")
    rr = get_or_create_req(db, a, code)
    it = (
        db.query(ItemResult)
        .filter_by(requirement_id=rr.id, item_index=index)
        .first()
    )
    if not it:
        it = ItemResult(requirement_id=rr.id, item_index=index)
        db.add(it)
        db.flush()
    if payload.status is not None:
        it.status = payload.status
    if payload.description is not None:
        it.description = payload.description
    db.flush()
    db.refresh(rr)
    recompute_overall(rr, bands)
    db.commit()
    log_action(db, user, "set_item", "assessment", a.id,
               detail=f"{code}#{index}", request=request)
    return {"code": code, "index": index, "item_status": it.status,
            "requirement_status": rr.status}
