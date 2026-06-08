# -*- coding: utf-8 -*-
"""Pydantic request/response models + server-side validation."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, field_validator

from .models import (
    FRAMEWORKS, RESULT_STATUSES, ROLES, SYSTEM_STATUSES, WORKFLOW_STATUSES,
)


# ── auth / users ────────────────────────────────────────────────────────────
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    full_name: str
    username: str


class UserCreate(BaseModel):
    username: str
    password: str
    full_name: str = ""
    email: EmailStr | str = ""
    role: str = "assessor"

    @field_validator("username")
    @classmethod
    def _username(cls, v):
        v = (v or "").strip()
        if len(v) < 3:
            raise ValueError("نام کاربری باید حداقل ۳ کاراکتر باشد")
        return v

    @field_validator("password")
    @classmethod
    def _password(cls, v):
        if len(v or "") < 8:
            raise ValueError("کلمه عبور باید حداقل ۸ کاراکتر باشد")
        return v

    @field_validator("role")
    @classmethod
    def _role(cls, v):
        if v not in ROLES:
            raise ValueError(f"نقش نامعتبر است. مقادیر مجاز: {', '.join(ROLES)}")
        return v


class UserUpdate(BaseModel):
    full_name: str | None = None
    email: EmailStr | str | None = None
    role: str | None = None
    is_active: bool | None = None
    password: str | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    full_name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime


# ── company / system ────────────────────────────────────────────────────────
class CompanyCreate(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def _name(cls, v):
        if not (v or "").strip():
            raise ValueError("نام شرکت الزامی است")
        return v.strip()


class CompanyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    created_at: datetime


class SystemCreate(BaseModel):
    name: str
    company_id: int
    owner_id: int | None = None

    @field_validator("name")
    @classmethod
    def _name(cls, v):
        if not (v or "").strip():
            raise ValueError("نام سامانه الزامی است")
        return v.strip()


class SystemUpdate(BaseModel):
    name: str | None = None
    status: str | None = None
    owner_id: int | None = None

    @field_validator("status")
    @classmethod
    def _status(cls, v):
        if v is not None and v not in SYSTEM_STATUSES:
            raise ValueError("وضعیت سامانه نامعتبر است")
        return v


class SystemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    company_id: int
    status: str
    owner_id: int | None
    created_at: datetime


# ── assessment / results ────────────────────────────────────────────────────
class AssessmentCreate(BaseModel):
    system_id: int
    framework: str

    @field_validator("framework")
    @classmethod
    def _fw(cls, v):
        if v not in FRAMEWORKS:
            raise ValueError("چارچوب نامعتبر است (trp یا vtr)")
        return v


class AssessmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    system_id: int
    framework: str
    workflow_status: str
    created_at: datetime
    updated_at: datetime


class WorkflowTransition(BaseModel):
    target: str

    @field_validator("target")
    @classmethod
    def _t(cls, v):
        if v not in WORKFLOW_STATUSES:
            raise ValueError("وضعیت گردش‌کار نامعتبر است")
        return v


class ItemResultIn(BaseModel):
    status: str | None = None
    description: str | None = None

    @field_validator("status")
    @classmethod
    def _st(cls, v):
        if v is not None and v not in RESULT_STATUSES:
            raise ValueError("وضعیت نامعتبر است")
        return v


class RequirementResultIn(BaseModel):
    status: str | None = None
    description: str | None = None

    @field_validator("status")
    @classmethod
    def _st(cls, v):
        if v is not None and v not in RESULT_STATUSES:
            raise ValueError("وضعیت نامعتبر است")
        return v


# ── documents ───────────────────────────────────────────────────────────────
class DocumentMeta(BaseModel):
    title: str | None = None
    doc_type: str | None = None
    body_text: str | None = None
