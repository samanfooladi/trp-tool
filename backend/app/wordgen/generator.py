# -*- coding: utf-8 -*-
"""Server-side Word (.docx) generation — Persian, RTL, red-highlighted Findings.

Replaces the old "export JSON then run an .exe" flow: the backend now produces
the finished TRP/VTR report and the BRP (Findings only) directly, so evaluators
only ever download/upload Word files.
"""
import io
from datetime import datetime

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

RED = RGBColor(0xEE, 0x00, 0x00)
FONT = "Tahoma"

STATUS_TEXT = {
    "pass": "قبول",
    "fail": "عدم انطباق (Finding)",
    "na": "مصداق ندارد",
    "pending": "نیاز به بررسی",
}
ITEM_TEXT = {
    "pass": "قبول",
    "fail": "عدم انطباق",
    "na": "مصداق ندارد",
    "pending": "بررسی نشده",
}


def _set_par_rtl(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    bidi = pPr.makeelement(qn("w:bidi"), {})
    pPr.append(bidi)


def _add_par(doc, text="", *, bold=False, size=11, color=None, highlight=False,
             align="right", style=None):
    p = doc.add_paragraph(style=style)
    p.alignment = {
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
    }.get(align, WD_ALIGN_PARAGRAPH.RIGHT)
    _set_par_rtl(p)
    if text:
        run = p.add_run(text)
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.bold = bold
        # mark run as RTL
        rpr = run._r.get_or_add_rPr()
        rpr.append(rpr.makeelement(qn("w:rtl"), {}))
        if color is not None:
            run.font.color.rgb = color
        if highlight:
            run.font.highlight_color = WD_COLOR_INDEX.RED
    return p


def _cell_text(cell, text, *, bold=False, color=None, highlight=False, align="right"):
    cell.paragraphs[0].text = ""
    p = cell.paragraphs[0]
    p.alignment = {
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
    }.get(align, WD_ALIGN_PARAGRAPH.RIGHT)
    _set_par_rtl(p)
    run = p.add_run(text)
    run.font.name = FONT
    run.font.size = Pt(10)
    run.font.bold = bold
    rpr = run._r.get_or_add_rPr()
    rpr.append(rpr.makeelement(qn("w:rtl"), {}))
    if color is not None:
        run.font.color.rgb = color
    if highlight:
        run.font.highlight_color = WD_COLOR_INDEX.RED


def _new_doc():
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = FONT
    style.font.size = Pt(11)
    # default the section to RTL
    sectPr = doc.sections[0]._sectPr
    bidi = sectPr.makeelement(qn("w:bidi"), {})
    sectPr.append(bidi)
    return doc


def _title_block(doc, fw_label, meta):
    _add_par(doc, fw_label, bold=True, size=18, align="center")
    _add_par(doc, "")
    info = [
        ("نام سامانه / محصول", meta.get("system_name", "")),
        ("نام شرکت", meta.get("company_name", "")),
        ("نام ارزیاب", meta.get("evaluator_name", "")),
        ("تاریخ", meta.get("date", datetime.now().strftime("%Y-%m-%d"))),
    ]
    t = doc.add_table(rows=0, cols=2)
    t.style = "Table Grid"
    t.alignment = 2  # right
    for label, value in info:
        row = t.add_row().cells
        _cell_text(row[0], value or "—")
        _cell_text(row[1], label, bold=True)
    _add_par(doc, "")


def _summary_table(doc, catalog, results):
    _add_par(doc, "خلاصه نتایج ارزیابی", bold=True, size=14)
    t = doc.add_table(rows=1, cols=3)
    t.style = "Table Grid"
    hdr = t.rows[0].cells
    _cell_text(hdr[0], "نتیجه", bold=True, align="center")
    _cell_text(hdr[1], "عنوان الزام", bold=True, align="center")
    _cell_text(hdr[2], "کد", bold=True, align="center")
    for req in catalog:
        r = results.get(req["code"], {})
        st = r.get("status", "pending")
        cells = t.add_row().cells
        is_fail = st == "fail"
        _cell_text(cells[0], STATUS_TEXT.get(st, ""), bold=is_fail,
                   color=RED if is_fail else None, align="center")
        _cell_text(cells[1], req["name"])
        _cell_text(cells[2], req["code"], align="center")
    _add_par(doc, "")


def _requirement_section(doc, req, r):
    st = r.get("status", "pending")
    is_fail = st == "fail"
    _add_par(doc, f"{req['code']} — {req['name']}", bold=True, size=13)
    _add_par(doc, f"نتیجه: {STATUS_TEXT.get(st, '')}", bold=True,
             color=RED if is_fail else None, highlight=is_fail)

    items = r.get("items", {})
    catalog_items = {it["index"]: it["name"] for it in req.get("items", [])}
    if catalog_items:
        for idx in sorted(catalog_items):
            it = items.get(idx, {})
            ist = it.get("status", "pending")
            ifail = ist == "fail"
            _add_par(doc, f"• {catalog_items[idx]}  —  {ITEM_TEXT.get(ist, '')}",
                     bold=ifail, highlight=ifail, color=RED if ifail else None)
            desc = (it.get("description") or "").strip()
            if desc:
                for line in desc.splitlines():
                    if line.strip():
                        _add_par(doc, line.strip(), highlight=ifail)

    desc = (r.get("description") or "").strip()
    if desc:
        for line in desc.splitlines():
            if line.strip():
                _add_par(doc, line.strip(), highlight=is_fail)
    _add_par(doc, "")


def build_report(fw_label, meta, catalog, results) -> bytes:
    """Full TRP/VTR report: title, summary table, then per-requirement detail."""
    doc = _new_doc()
    _title_block(doc, fw_label, meta)
    _summary_table(doc, catalog, results)
    _add_par(doc, "تشریح ارزیابی الزامات", bold=True, size=14)
    _add_par(doc, "")
    for req in catalog:
        _requirement_section(doc, req, results.get(req["code"], {}))
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def build_brp(meta, catalog, results) -> bytes:
    """BRP: only the Findings (failed requirements / bands), highlighted red."""
    doc = _new_doc()
    _add_par(doc, "گزارش موارد عدم انطباق (BRP)", bold=True, size=18, align="center")
    _add_par(doc, "")
    _title_block_min = [
        ("نام سامانه", meta.get("system_name", "")),
        ("نام شرکت", meta.get("company_name", "")),
        ("تاریخ", meta.get("date", datetime.now().strftime("%Y-%m-%d"))),
    ]
    for label, value in _title_block_min:
        _add_par(doc, f"{label}: {value or '—'}")
    _add_par(doc, "")

    rows = []
    for req in catalog:
        r = results.get(req["code"], {})
        cat_items = {it["index"]: it["name"] for it in req.get("items", [])}
        items = r.get("items", {})
        finding_bands = [
            (cat_items[i], items.get(i, {}).get("description", ""))
            for i in sorted(cat_items)
            if items.get(i, {}).get("status") == "fail"
        ]
        if r.get("status") == "fail" or finding_bands:
            rows.append((req, r, finding_bands))

    if not rows:
        _add_par(doc, "موردی برای عدم انطباق ثبت نشده است.")
    else:
        n = 0
        for req, r, bands in rows:
            n += 1
            _add_par(doc, f"{n}. {req['code']} — {req['name']}", bold=True, size=12,
                     color=RED)
            if bands:
                for name, desc in bands:
                    _add_par(doc, f"• {name}", bold=True, highlight=True)
                    if (desc or "").strip():
                        _add_par(doc, desc.strip(), highlight=True)
            ov = (r.get("description") or "").strip()
            if ov:
                _add_par(doc, ov, highlight=True)
            _add_par(doc, "")

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
