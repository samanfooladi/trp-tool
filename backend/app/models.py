# -*- coding: utf-8 -*-
"""ORM models — the relational schema that replaces the old localStorage blob.

Hierarchy: Company -> System (سامانه) -> Assessment (TRP|VTR) -> RequirementResult
-> ItemResult, with Evidence (images/PoC) and Document (.docx attachments) hanging
off the system, plus Users and an append-only AuditLog.
"""
from datetime import datetime

from sqlalchemy import (
    DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base

# ── value vocabularies (kept as plain strings to avoid DB-enum migrations) ──
ROLES = ("admin", "assessor", "reviewer", "qa_lead")
SYSTEM_STATUSES = ("in_evaluation", "in_review", "completed")
WORKFLOW_STATUSES = ("draft", "review", "correction", "approved", "finalized")
RESULT_STATUSES = ("pending", "pass", "fail", "na")
FRAMEWORKS = ("trp", "vtr")


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(160), default="")
    email: Mapped[str] = mapped_column(String(160), default="")
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="assessor")
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Company(Base):
    __tablename__ = "companies"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), index=True)
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    systems: Mapped[list["System"]] = relationship(
        back_populates="company", cascade="all, delete-orphan"
    )


class System(Base):
    """سامانه — the product/system under evaluation for a company."""
    __tablename__ = "systems"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), index=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"))
    status: Mapped[str] = mapped_column(String(20), default="in_evaluation")
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))  # مسئول ارزیابی
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    company: Mapped["Company"] = relationship(back_populates="systems")
    assessments: Mapped[list["Assessment"]] = relationship(
        back_populates="system", cascade="all, delete-orphan"
    )
    documents: Mapped[list["Document"]] = relationship(
        back_populates="system", cascade="all, delete-orphan"
    )


class Assessment(Base):
    __tablename__ = "assessments"
    __table_args__ = (UniqueConstraint("system_id", "framework", name="uq_system_framework"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    system_id: Mapped[int] = mapped_column(ForeignKey("systems.id"))
    framework: Mapped[str] = mapped_column(String(8))  # trp | vtr
    workflow_status: Mapped[str] = mapped_column(String(20), default="draft")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
    system: Mapped["System"] = relationship(back_populates="assessments")
    results: Mapped[list["RequirementResult"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan"
    )


class RequirementResult(Base):
    __tablename__ = "requirement_results"
    __table_args__ = (
        UniqueConstraint("assessment_id", "req_code", name="uq_assessment_req"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    assessment_id: Mapped[int] = mapped_column(ForeignKey("assessments.id"))
    req_code: Mapped[str] = mapped_column(String(64), index=True)
    status: Mapped[str] = mapped_column(String(12), default="pending")
    description: Mapped[str] = mapped_column(Text, default="")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
    assessment: Mapped["Assessment"] = relationship(back_populates="results")
    items: Mapped[list["ItemResult"]] = relationship(
        back_populates="requirement", cascade="all, delete-orphan"
    )
    evidences: Mapped[list["Evidence"]] = relationship(
        back_populates="requirement", cascade="all, delete-orphan",
        primaryjoin="and_(Evidence.requirement_id==RequirementResult.id, "
                    "Evidence.item_id==None)",
    )


class ItemResult(Base):
    __tablename__ = "item_results"
    __table_args__ = (
        UniqueConstraint("requirement_id", "item_index", name="uq_req_item"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    requirement_id: Mapped[int] = mapped_column(ForeignKey("requirement_results.id"))
    item_index: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(12), default="pending")
    description: Mapped[str] = mapped_column(Text, default="")
    requirement: Mapped["RequirementResult"] = relationship(back_populates="items")
    evidences: Mapped[list["Evidence"]] = relationship(
        back_populates="item", cascade="all, delete-orphan",
        primaryjoin="Evidence.item_id==ItemResult.id",
    )


class Evidence(Base):
    """PoC images attached to a requirement (overall) or a single band/item."""
    __tablename__ = "evidences"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    requirement_id: Mapped[int | None] = mapped_column(ForeignKey("requirement_results.id"))
    item_id: Mapped[int | None] = mapped_column(ForeignKey("item_results.id"))
    original_name: Mapped[str] = mapped_column(String(255), default="")
    stored_name: Mapped[str] = mapped_column(String(255))
    content_type: Mapped[str] = mapped_column(String(100), default="")
    size: Mapped[int] = mapped_column(Integer, default=0)
    uploaded_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    requirement: Mapped["RequirementResult"] = relationship(
        back_populates="evidences", foreign_keys=[requirement_id]
    )
    item: Mapped["ItemResult"] = relationship(
        back_populates="evidences", foreign_keys=[item_id]
    )


class Document(Base):
    """.docx attachments for a system (ST, BRP, supporting docs).

    `body_text` lets a QA Lead edit the document's textual content in-app.
    """
    __tablename__ = "documents"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    system_id: Mapped[int] = mapped_column(ForeignKey("systems.id"))
    doc_type: Mapped[str] = mapped_column(String(20), default="supporting")
    title: Mapped[str] = mapped_column(String(200), default="")
    original_name: Mapped[str] = mapped_column(String(255), default="")
    stored_name: Mapped[str | None] = mapped_column(String(255))
    content_type: Mapped[str] = mapped_column(String(100), default="")
    size: Mapped[int] = mapped_column(Integer, default=0)
    body_text: Mapped[str] = mapped_column(Text, default="")
    uploaded_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
    system: Mapped["System"] = relationship(back_populates="documents")


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    username: Mapped[str] = mapped_column(String(64), default="")
    action: Mapped[str] = mapped_column(String(64))
    entity_type: Mapped[str] = mapped_column(String(40), default="")
    entity_id: Mapped[str] = mapped_column(String(40), default="")
    detail: Mapped[str] = mapped_column(Text, default="")
    ip: Mapped[str] = mapped_column(String(64), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
