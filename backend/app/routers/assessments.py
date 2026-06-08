# -*- coding: utf-8 -*-
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from ..database import get_db
from ..data.frameworks import _FW
from ..deps import get_current_user, log_action, require_roles
from ..models import Assessment, System, User
from ..schemas import AssessmentCreate, AssessmentOut, WorkflowTransition
from ._service import assemble_results

router = APIRouter(prefix="/api/assessments", tags=["assessments"])

WRITE = require_roles("assessor", "qa_lead")

# workflow: ثبت → بررسی → اصلاح → تأیید → نهایی‌سازی
TRANSITIONS = {
    ("draft", "review"): ("assessor", "qa_lead"),
    ("review", "correction"): ("reviewer", "qa_lead"),
    ("review", "approved"): ("reviewer", "qa_lead"),
    ("correction", "review"): ("assessor", "qa_lead"),
    ("approved", "finalized"): ("qa_lead",),
    ("approved", "review"): ("reviewer", "qa_lead"),
}


@router.post("", response_model=AssessmentOut, status_code=201)
def get_or_create_assessment(
    payload: AssessmentCreate, request: Request,
    db: Session = Depends(get_db), user: User = Depends(WRITE),
):
    if not db.get(System, payload.system_id):
        raise HTTPException(status_code=404, detail="سامانه یافت نشد")
    a = (
        db.query(Assessment)
        .filter_by(system_id=payload.system_id, framework=payload.framework)
        .first()
    )
    if not a:
        a = Assessment(system_id=payload.system_id, framework=payload.framework)
        db.add(a)
        db.commit()
        db.refresh(a)
        log_action(db, user, "create_assessment", "assessment", a.id,
                   detail=payload.framework, request=request)
    return a


@router.get("/{assessment_id}")
def get_assessment(
    assessment_id: int,
    db: Session = Depends(get_db), _: User = Depends(get_current_user),
):
    a = db.get(Assessment, assessment_id)
    if not a:
        raise HTTPException(status_code=404, detail="ارزیابی یافت نشد")
    catalog, results = assemble_results(db, a)
    system = db.get(System, a.system_id)
    return {
        "id": a.id,
        "framework": a.framework,
        "framework_label": _FW[a.framework]["label"],
        "workflow_status": a.workflow_status,
        "system": {"id": system.id, "name": system.name,
                   "company_id": system.company_id, "status": system.status},
        "requirements": catalog,
        "results": results,
    }


@router.post("/{assessment_id}/transition", response_model=AssessmentOut)
def transition(
    assessment_id: int, payload: WorkflowTransition, request: Request,
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
):
    a = db.get(Assessment, assessment_id)
    if not a:
        raise HTTPException(status_code=404, detail="ارزیابی یافت نشد")
    key = (a.workflow_status, payload.target)
    if key not in TRANSITIONS:
        raise HTTPException(
            status_code=422,
            detail=f"گذار از «{a.workflow_status}» به «{payload.target}» مجاز نیست",
        )
    allowed = TRANSITIONS[key]
    if user.role != "admin" and user.role not in allowed:
        raise HTTPException(status_code=403, detail="برای این گذار دسترسی ندارید")
    a.workflow_status = payload.target
    # keep the parent system status loosely in sync
    system = db.get(System, a.system_id)
    if payload.target == "review":
        system.status = "in_review"
    elif payload.target == "finalized":
        system.status = "completed"
    db.commit()
    db.refresh(a)
    log_action(db, user, "workflow", "assessment", a.id,
               detail=f"{key[0]}→{key[1]}", request=request)
    return a
