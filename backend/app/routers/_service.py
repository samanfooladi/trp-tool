# -*- coding: utf-8 -*-
"""Helpers shared by assessment/result/report routers."""
from sqlalchemy.orm import Session

from ..data.frameworks import get_catalog
from ..models import Assessment, ItemResult, RequirementResult


def get_or_create_req(db: Session, assessment: Assessment, code: str) -> RequirementResult:
    rr = (
        db.query(RequirementResult)
        .filter_by(assessment_id=assessment.id, req_code=code)
        .first()
    )
    if not rr:
        rr = RequirementResult(assessment_id=assessment.id, req_code=code)
        db.add(rr)
        db.flush()
    return rr


def recompute_overall(rr: RequirementResult, band_count: int):
    """Mirror the legacy auto-status: derive a requirement's status from its bands."""
    if band_count == 0:
        return  # status is set manually for band-less requirements
    statuses = {}
    for it in rr.items:
        statuses[it.item_index] = it.status
    vals = [statuses.get(i, "pending") for i in range(band_count)]
    if all(v == "pending" for v in vals):
        rr.status = "pending"
    elif all(v == "pass" for v in vals):
        rr.status = "pass"
    elif all(v == "na" for v in vals):
        rr.status = "na"
    elif any(v == "fail" for v in vals):
        rr.status = "fail"
    else:
        rr.status = "pending"


def assemble_results(db: Session, assessment: Assessment) -> tuple[list, dict]:
    """Return (catalog, results_map) for an assessment.

    results_map[code] = {status, description, items:{idx:{status,description,evidences}}}
    """
    catalog = get_catalog(assessment.framework)
    band_counts = {r["code"]: len(r["items"]) for r in catalog}

    results: dict[str, dict] = {}
    rrs = (
        db.query(RequirementResult)
        .filter_by(assessment_id=assessment.id)
        .all()
    )
    for rr in rrs:
        items = {}
        for it in rr.items:
            items[it.item_index] = {
                "status": it.status,
                "description": it.description,
                "evidences": [
                    {"id": e.id, "name": e.original_name} for e in it.evidences
                ],
            }
        results[rr.req_code] = {
            "status": rr.status,
            "description": rr.description,
            "items": items,
            "evidences": [
                {"id": e.id, "name": e.original_name} for e in rr.evidences
            ],
        }
    # ensure every catalog code has an entry
    for code in band_counts:
        results.setdefault(code, {"status": "pending", "description": "",
                                  "items": {}, "evidences": []})
    return catalog, results
