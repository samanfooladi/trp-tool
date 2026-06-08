# -*- coding: utf-8 -*-
"""Evidence (PoC) image upload — attached to a requirement or one of its bands."""
from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..data.frameworks import _FW
from ..database import get_db
from ..deps import get_current_user, log_action, require_roles
from ..models import Assessment, Evidence, ItemResult, User
from .. import storage
from ._service import get_or_create_req

router = APIRouter(prefix="/api/assessments", tags=["evidence"])

WRITE = require_roles("assessor", "qa_lead", "reviewer")


@router.post("/{assessment_id}/requirements/{code}/evidence")
def upload_evidence(
    assessment_id: int, code: str, request: Request,
    file: UploadFile, index: int | None = None,
    db: Session = Depends(get_db), user: User = Depends(WRITE),
):
    a = db.get(Assessment, assessment_id)
    if not a:
        raise HTTPException(status_code=404, detail="ارزیابی یافت نشد")
    if a.workflow_status == "finalized":
        raise HTTPException(status_code=409, detail="ارزیابی نهایی شده است")
    if code not in _FW[a.framework]["items"]:
        raise HTTPException(status_code=404, detail="کد الزام یافت نشد")
    rr = get_or_create_req(db, a, code)
    item_id = None
    if index is not None:
        it = db.query(ItemResult).filter_by(requirement_id=rr.id, item_index=index).first()
        if not it:
            it = ItemResult(requirement_id=rr.id, item_index=index)
            db.add(it)
            db.flush()
        item_id = it.id
    meta = storage.save_image(file)
    ev = Evidence(
        requirement_id=None if item_id else rr.id, item_id=item_id,
        uploaded_by_id=user.id, **meta,
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)
    log_action(db, user, "upload_evidence", "assessment", a.id, detail=code,
               request=request)
    return {"id": ev.id, "name": ev.original_name}


@router.get("/evidence/{evidence_id}")
def get_evidence(
    evidence_id: int,
    db: Session = Depends(get_db), _: User = Depends(get_current_user),
):
    ev = db.get(Evidence, evidence_id)
    if not ev:
        raise HTTPException(status_code=404, detail="شاهد یافت نشد")
    return FileResponse(storage.path_for(ev.stored_name),
                        media_type=ev.content_type, filename=ev.original_name)


@router.delete("/evidence/{evidence_id}", status_code=204)
def delete_evidence(
    evidence_id: int, request: Request,
    db: Session = Depends(get_db), user: User = Depends(WRITE),
):
    ev = db.get(Evidence, evidence_id)
    if not ev:
        raise HTTPException(status_code=404, detail="شاهد یافت نشد")
    storage.delete(ev.stored_name)
    db.delete(ev)
    db.commit()
    log_action(db, user, "delete_evidence", "evidence", evidence_id, request=request)
