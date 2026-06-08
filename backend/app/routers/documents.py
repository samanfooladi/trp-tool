# -*- coding: utf-8 -*-
"""System documents (ST / BRP / supporting) — .docx upload & download.

QA Lead (and admin) can also edit a document's textual body in-app.
"""
from fastapi import APIRouter, Depends, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user, log_action, require_roles
from ..models import Document, System, User
from ..schemas import DocumentMeta
from .. import storage

router = APIRouter(prefix="/api/systems", tags=["documents"])

UPLOAD = require_roles("assessor", "qa_lead")
EDIT = require_roles("qa_lead")  # QA Lead edits document text


def _doc_out(d: Document) -> dict:
    return {
        "id": d.id, "system_id": d.system_id, "doc_type": d.doc_type,
        "title": d.title, "original_name": d.original_name,
        "has_file": bool(d.stored_name), "size": d.size,
        "body_text": d.body_text, "created_at": d.created_at,
    }


@router.get("/{system_id}/documents")
def list_documents(
    system_id: int,
    db: Session = Depends(get_db), _: User = Depends(get_current_user),
):
    if not db.get(System, system_id):
        raise HTTPException(status_code=404, detail="سامانه یافت نشد")
    docs = db.query(Document).filter_by(system_id=system_id).order_by(Document.id).all()
    return [_doc_out(d) for d in docs]


@router.post("/{system_id}/documents", status_code=201)
def upload_document(
    system_id: int, request: Request,
    file: UploadFile, title: str = Form(""), doc_type: str = Form("supporting"),
    db: Session = Depends(get_db), user: User = Depends(UPLOAD),
):
    if not db.get(System, system_id):
        raise HTTPException(status_code=404, detail="سامانه یافت نشد")
    meta = storage.save_docx(file)
    d = Document(
        system_id=system_id, doc_type=doc_type,
        title=title or meta["original_name"], uploaded_by_id=user.id, **meta,
    )
    db.add(d)
    db.commit()
    db.refresh(d)
    log_action(db, user, "upload_document", "system", system_id,
               detail=doc_type, request=request)
    return _doc_out(d)


@router.get("/documents/{doc_id}/download")
def download_document(
    doc_id: int,
    db: Session = Depends(get_db), _: User = Depends(get_current_user),
):
    d = db.get(Document, doc_id)
    if not d or not d.stored_name:
        raise HTTPException(status_code=404, detail="فایل سندی یافت نشد")
    name = d.original_name or f"document_{doc_id}.docx"
    return FileResponse(storage.path_for(d.stored_name), media_type=d.content_type,
                        filename=name)


@router.patch("/documents/{doc_id}")
def edit_document(
    doc_id: int, payload: DocumentMeta, request: Request,
    db: Session = Depends(get_db), user: User = Depends(EDIT),
):
    d = db.get(Document, doc_id)
    if not d:
        raise HTTPException(status_code=404, detail="سند یافت نشد")
    if payload.title is not None:
        d.title = payload.title
    if payload.doc_type is not None:
        d.doc_type = payload.doc_type
    if payload.body_text is not None:
        d.body_text = payload.body_text
    db.commit()
    db.refresh(d)
    log_action(db, user, "edit_document", "document", doc_id, request=request)
    return _doc_out(d)


@router.delete("/documents/{doc_id}", status_code=204)
def delete_document(
    doc_id: int, request: Request,
    db: Session = Depends(get_db), user: User = Depends(UPLOAD),
):
    d = db.get(Document, doc_id)
    if not d:
        raise HTTPException(status_code=404, detail="سند یافت نشد")
    if d.stored_name:
        storage.delete(d.stored_name)
    db.delete(d)
    db.commit()
    log_action(db, user, "delete_document", "document", doc_id, request=request)
