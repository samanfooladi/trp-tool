# -*- coding: utf-8 -*-
"""Secure file storage for uploads (evidence images + .docx documents)."""
import os
import uuid

from fastapi import HTTPException, UploadFile

from .config import settings

IMAGE_TYPES = {
    "image/png": ".png", "image/jpeg": ".jpg", "image/gif": ".gif",
    "image/webp": ".webp", "image/bmp": ".bmp",
}
DOCX_TYPES = {
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    # some browsers send octet-stream for .docx
    "application/octet-stream": ".docx",
}


def _ensure_dir() -> str:
    os.makedirs(settings.upload_dir, exist_ok=True)
    return settings.upload_dir


def _read_limited(upload: UploadFile) -> bytes:
    data = upload.file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(status_code=413,
                            detail=f"حجم فایل بیش از {settings.max_upload_mb} مگابایت است")
    if not data:
        raise HTTPException(status_code=400, detail="فایل خالی است")
    return data


def save_image(upload: UploadFile) -> dict:
    ext = IMAGE_TYPES.get((upload.content_type or "").lower())
    if not ext:
        raise HTTPException(status_code=415, detail="فقط فایل تصویری مجاز است")
    data = _read_limited(upload)
    stored = f"{uuid.uuid4().hex}{ext}"
    with open(os.path.join(_ensure_dir(), stored), "wb") as fh:
        fh.write(data)
    return {"stored_name": stored, "original_name": upload.filename or stored,
            "content_type": upload.content_type, "size": len(data)}


def save_docx(upload: UploadFile) -> dict:
    name = (upload.filename or "").lower()
    if not name.endswith(".docx") and upload.content_type not in DOCX_TYPES:
        raise HTTPException(status_code=415, detail="فقط فایل Word (.docx) مجاز است")
    data = _read_limited(upload)
    # docx files are zip archives — verify the magic bytes
    if data[:2] != b"PK":
        raise HTTPException(status_code=415, detail="فایل Word معتبر نیست")
    stored = f"{uuid.uuid4().hex}.docx"
    with open(os.path.join(_ensure_dir(), stored), "wb") as fh:
        fh.write(data)
    return {"stored_name": stored, "original_name": upload.filename or stored,
            "content_type": "application/vnd.openxmlformats-officedocument."
                            "wordprocessingml.document", "size": len(data)}


def path_for(stored_name: str) -> str:
    # guard against traversal — only a bare filename is ever accepted
    safe = os.path.basename(stored_name)
    return os.path.join(settings.upload_dir, safe)


def delete(stored_name: str):
    try:
        os.remove(path_for(stored_name))
    except OSError:
        pass
