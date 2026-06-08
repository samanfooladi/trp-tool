# -*- coding: utf-8 -*-
"""Static framework catalogs (TRP / VTR) — requirements, bands, guidance."""
from fastapi import APIRouter, Depends, HTTPException

from ..data.frameworks import (
    default_text, get_catalog, get_categories, list_frameworks,
)
from ..deps import get_current_user
from ..models import FRAMEWORKS

router = APIRouter(prefix="/api/catalog", tags=["catalog"])


@router.get("/frameworks")
def frameworks(_=Depends(get_current_user)):
    return list_frameworks()


@router.get("/{framework}")
def catalog(framework: str, _=Depends(get_current_user)):
    if framework not in FRAMEWORKS:
        raise HTTPException(status_code=404, detail="چارچوب یافت نشد")
    return {
        "framework": framework,
        "categories": get_categories(framework),
        "requirements": get_catalog(framework),
    }


@router.get("/{framework}/default-text")
def default_text_for(framework: str, status: str, _=Depends(get_current_user)):
    """Editable default assessment text suggested for a clause status."""
    return {"text": default_text(status)}
