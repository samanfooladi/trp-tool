# -*- coding: utf-8 -*-
"""FastAPI application entrypoint."""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import settings
from .database import Base, engine
from .routers import (
    assessments, auth, catalog, companies, documents, evidence, reports,
    results, search, systems, users,
)

app = FastAPI(title="سامانه مدیریت مستندات TRP/VTR", version="1.0.0-mvp")

origins = ["*"] if settings.cors_origins.strip() == "*" else [
    o.strip() for o in settings.cors_origins.split(",") if o.strip()
]
app.add_middleware(
    CORSMiddleware, allow_origins=origins, allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

for r in (auth, users, companies, systems, catalog, assessments, results,
          evidence, documents, reports, search):
    app.include_router(r.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "trp-vtr", "version": app.version}


@app.on_event("startup")
def _startup():
    # MVP uses create_all (no Alembic yet). Safe to run repeatedly.
    Base.metadata.create_all(bind=engine)
    os.makedirs(settings.upload_dir, exist_ok=True)


# Serve the SPA frontend (kept last so /api/* routes win).
_frontend = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "frontend")
_frontend = os.path.abspath(_frontend)
if os.path.isdir(_frontend):
    app.mount("/", StaticFiles(directory=_frontend, html=True), name="frontend")
