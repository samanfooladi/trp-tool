# -*- coding: utf-8 -*-
"""Word report generation: full TRP/VTR report (download-only) + BRP (Findings)."""
from datetime import datetime
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from ..data.frameworks import _FW
from ..database import get_db
from ..deps import get_current_user, log_action
from ..models import Assessment, Company, System, User
from ..wordgen import build_brp, build_report, fill_trp, template_available
from ._service import assemble_results

router = APIRouter(prefix="/api/assessments", tags=["reports"])

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _meta(db: Session, a: Assessment, user: User) -> dict:
    system = db.get(System, a.system_id)
    company = db.get(Company, system.company_id) if system else None
    return {
        "system_name": system.name if system else "",
        "company_name": company.name if company else "",
        "evaluator_name": user.full_name or user.username,
        "date": datetime.now().strftime("%Y-%m-%d"),
    }


def _docx_response(content: bytes, filename: str) -> Response:
    # RFC 5987 filename* so Persian names survive
    disp = f"attachment; filename*=UTF-8''{quote(filename)}"
    return Response(content=content, media_type=DOCX_MIME,
                    headers={"Content-Disposition": disp})


@router.get("/{assessment_id}/report")
def download_report(
    assessment_id: int, plain: bool = False,
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
):
    a = db.get(Assessment, assessment_id)
    if not a:
        raise HTTPException(status_code=404, detail="ارزیابی یافت نشد")
    catalog, results = assemble_results(db, a)
    meta = _meta(db, a, user)
    # TRP uses the organisation's official template; ?plain=true forces the
    # generated layout. Any template error falls back to the generator.
    if a.framework == "trp" and not plain and template_available():
        try:
            content = fill_trp(meta, catalog, results)
        except Exception:
            content = build_report(_FW[a.framework]["label"], meta, catalog, results)
    else:
        content = build_report(_FW[a.framework]["label"], meta, catalog, results)
    log_action(db, user, "download_report", "assessment", a.id, detail=a.framework)
    fname = f"{a.framework.upper()}_{meta['system_name'] or 'report'}.docx"
    return _docx_response(content, fname)


@router.get("/{assessment_id}/brp")
def download_brp(
    assessment_id: int,
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
):
    a = db.get(Assessment, assessment_id)
    if not a:
        raise HTTPException(status_code=404, detail="ارزیابی یافت نشد")
    catalog, results = assemble_results(db, a)
    meta = _meta(db, a, user)
    content = build_brp(meta, catalog, results)
    log_action(db, user, "download_brp", "assessment", a.id, detail=a.framework)
    fname = f"BRP_{meta['system_name'] or 'report'}.docx"
    return _docx_response(content, fname)
