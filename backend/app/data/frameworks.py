# -*- coding: utf-8 -*-
"""Framework catalogs (TRP, VTR) + auto-generated editable default text.

A "catalog" is the static list of requirements for a framework, each with its
bands (sub-items) and per-band guidance. Assessment results are stored in the DB
and merged against this catalog at read time.
"""
from . import trp_requirements as _trp
from . import vtr_requirements as _vtr

_FW = {
    "trp": {
        "label": "TRP — گزارش بررسی فنی الزامات امنیتی",
        "requirements": _trp.REQUIREMENTS,
        "items": _trp.REQ_ITEMS,
        "hints": _trp.REQ_HINTS,
    },
    "vtr": {
        "label": "VTR — گزارش آزمون آسیب‌پذیری",
        "requirements": _vtr.REQUIREMENTS,
        "items": _vtr.REQ_ITEMS,
        "hints": _vtr.REQ_HINTS,
    },
}


def list_frameworks() -> list[dict]:
    return [{"key": k, "label": v["label"], "count": len(v["requirements"])}
            for k, v in _FW.items()]


def get_catalog(framework: str) -> list[dict]:
    """Return the requirement catalog for a framework, bands+hints inlined."""
    fw = _FW.get(framework)
    if not fw:
        return []
    out = []
    for req in fw["requirements"]:
        code = req["code"]
        bands = fw["items"].get(code, [])
        hints = fw["hints"].get(code, [])
        out.append({
            "id": req["id"],
            "code": code,
            "name": req["name"],
            "cat": req["cat"],
            "items": [
                {"index": i, "name": name,
                 "hint": (hints[i] if i < len(hints) and hints[i] else None)}
                for i, name in enumerate(bands)
            ],
        })
    return out


def get_categories(framework: str) -> list[str]:
    fw = _FW.get(framework)
    if not fw:
        return []
    seen = []
    for req in fw["requirements"]:
        if req["cat"] not in seen:
            seen.append(req["cat"])
    return seen


# ── editable "default" assessment text, suggested per clause status ──────────
_DEFAULTS = {
    "pass": "بند فوق بررسی گردید و مطابق با الزامات استاندارد، مورد تأیید قرار گرفت.",
    "fail": "بند فوق بررسی گردید و یافته (Finding) زیر مشاهده شد که نیازمند اصلاح است:\n- ",
    "na": "این بند برای سامانه مورد ارزیابی مصداق ندارد (N/A).",
    "pending": "",
}


def default_text(status: str, req_name: str = "") -> str:
    return _DEFAULTS.get(status, "")
