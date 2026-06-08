# -*- coding: utf-8 -*-
"""Fill the official TRP Word template (TRP_Report_Final.docx) server-side.

Ports the proven lxml table-filling logic from the legacy ``fill_trp_template.py``
so the TRP report keeps the organisation's exact layout. Matches each requirement
table by the requirement code in its first row, then fills the result cell and the
description cell (per-band bullets + overall text). Findings are highlighted red.

VTR and the BRP have no such template, so they use the python-docx generator.
"""
import os
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

TEMPLATE = os.path.join(os.path.dirname(__file__), "templates", "trp_template.docx")

STATUS_TEXT = {"pass": "قبول", "fail": "عدم انطباق", "na": "مصداق ندارد",
               "pending": "نیاز به بررسی"}
ITEM_TEXT = {"pass": "قبول", "fail": "عدم انطباق", "na": "مصداق ندارد",
             "pending": "بررسی نشده"}

REQ_CODE_RE = re.compile(
    r"(F[A-Z]{2}_[A-Z_/ ]+\.\d+(?:\.\d+)?(?:\(\d+\))?(?:/Rev)?)", re.UNICODE
)


def template_available() -> bool:
    return os.path.isfile(TEMPLATE)


def _normalize(raw: str) -> str:
    return re.sub(r"\s+", "", raw or "").strip()


def _extract_code(text: str):
    m = REQ_CODE_RE.search(text or "")
    return _normalize(m.group(1)) if m else None


def _get_text(el) -> str:
    return "".join(t.text or "" for t in el.iter(f"{W}t"))


def _make_paragraph(text, *, red=False, bold=False, center=False, highlight=False):
    p = etree.Element(f"{W}p")
    pPr = etree.SubElement(p, f"{W}pPr")
    etree.SubElement(pPr, f"{W}bidi")
    sp = etree.SubElement(pPr, f"{W}spacing")
    sp.set(f"{W}before", "120"); sp.set(f"{W}after", "120")
    if center:
        etree.SubElement(pPr, f"{W}jc").set(f"{W}val", "center")
    pRpr = etree.SubElement(pPr, f"{W}rPr")
    if highlight:
        etree.SubElement(pRpr, f"{W}highlight").set(f"{W}val", "red")
    etree.SubElement(pRpr, f"{W}rtl")
    if not text:
        return p
    r = etree.SubElement(p, f"{W}r")
    rPr = etree.SubElement(r, f"{W}rPr")
    if bold:
        etree.SubElement(rPr, f"{W}b"); etree.SubElement(rPr, f"{W}bCs")
    if red:
        c = etree.SubElement(rPr, f"{W}color"); c.set(f"{W}val", "EE0000")
    if highlight:
        etree.SubElement(rPr, f"{W}highlight").set(f"{W}val", "red")
    etree.SubElement(rPr, f"{W}rtl")
    t = etree.SubElement(r, f"{W}t"); t.text = text
    if text[0] == " " or text[-1] == " ":
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return p


def _make_bullet(text, *, highlight=False):
    p = etree.Element(f"{W}p")
    pPr = etree.SubElement(p, f"{W}pPr")
    etree.SubElement(pPr, f"{W}pStyle").set(f"{W}val", "ListParagraph")
    numPr = etree.SubElement(pPr, f"{W}numPr")
    etree.SubElement(numPr, f"{W}ilvl").set(f"{W}val", "0")
    etree.SubElement(numPr, f"{W}numId").set(f"{W}val", "48")
    etree.SubElement(pPr, f"{W}bidi")
    etree.SubElement(pPr, f"{W}jc").set(f"{W}val", "both")
    pRpr = etree.SubElement(pPr, f"{W}rPr")
    if highlight:
        etree.SubElement(pRpr, f"{W}highlight").set(f"{W}val", "red")
    etree.SubElement(pRpr, f"{W}rtl")
    r = etree.SubElement(p, f"{W}r")
    rPr = etree.SubElement(r, f"{W}rPr")
    etree.SubElement(rPr, f"{W}rFonts").set(f"{W}hint", "cs")
    if highlight:
        etree.SubElement(rPr, f"{W}highlight").set(f"{W}val", "red")
    etree.SubElement(rPr, f"{W}rtl")
    t = etree.SubElement(r, f"{W}t"); t.text = text
    return p


def _clear_cell(tc):
    for p in tc.findall(f"{W}p"):
        tc.remove(p)


def _fill_result_cell(tc, status):
    _clear_cell(tc)
    is_fail = status == "fail"
    tc.append(_make_paragraph(STATUS_TEXT.get(status, "نیاز به بررسی"),
                              bold=is_fail, highlight=is_fail))


def _fill_description_cell(tc, req):
    _clear_cell(tc)
    is_fail = req.get("status") == "fail"
    items = req.get("items", {})
    if items:
        for idx in sorted(items, key=lambda x: int(x)):
            it = items[idx]
            ifl = it.get("status") == "fail"
            _ = ITEM_TEXT.get(it.get("status", "pending"), "بررسی نشده")
            tc.append(_make_bullet(f"{it.get('name', '')} — {_}", highlight=ifl))
            desc = (it.get("description") or "").strip()
            if desc:
                for line in desc.splitlines():
                    if line.strip():
                        tc.append(_make_paragraph(line.strip(), highlight=ifl))
        tc.append(_make_paragraph(""))
    desc = (req.get("description") or "").strip()
    if desc:
        for line in desc.splitlines():
            if line.strip():
                tc.append(_make_paragraph(line.strip(), highlight=is_fail))
    if not items and not desc:
        tc.append(_make_paragraph("ارزیابی ثبت نشده است."))


def _fill_summary_table(body, reqs_data):
    for tbl in body.findall(f".//{W}tbl"):
        ttext = _get_text(tbl)
        if "نتیجه آزمون" not in ttext or "FAU_GEN" not in ttext:
            continue
        for row in tbl.findall(f"{W}tr"):
            code = _extract_code(_get_text(row))
            if not code or code not in reqs_data:
                continue
            status = reqs_data[code].get("status", "pending")
            cells = row.findall(f"{W}tc")
            if len(cells) >= 2:
                _clear_cell(cells[-1])
                cells[-1].append(_make_paragraph(
                    STATUS_TEXT.get(status, "نیاز به بررسی"),
                    red=(status == "fail"), bold=(status == "fail"), center=True))
        return


def _table_code(tbl):
    rows = tbl.findall(f"{W}tr")
    return _extract_code(_get_text(rows[0])) if rows else None


def _build_reqs_data(catalog, results) -> dict:
    """Shape catalog+results into the code-keyed dict the filler expects."""
    out = {}
    for req in catalog:
        code = _normalize(req["code"])
        r = results.get(req["code"], {})
        names = {it["index"]: it["name"] for it in req.get("items", [])}
        items = {}
        for idx, name in names.items():
            ir = (r.get("items") or {}).get(idx, {})
            items[str(idx)] = {"name": name,
                               "status": ir.get("status", "pending"),
                               "description": ir.get("description", "")}
        out[code] = {"status": r.get("status", "pending"),
                     "description": r.get("description", ""), "items": items}
    return out


def fill_trp(meta, catalog, results) -> bytes:
    """Return the official-template TRP report as .docx bytes."""
    reqs_data = _build_reqs_data(catalog, results)
    tmp = tempfile.mkdtemp(prefix="trp_tpl_")
    try:
        with zipfile.ZipFile(TEMPLATE, "r") as zf:
            zf.extractall(tmp)
        doc_path = Path(tmp) / "word" / "document.xml"
        tree = etree.parse(str(doc_path))
        body = tree.getroot().find(f"{W}body")

        _fill_summary_table(body, reqs_data)
        for el in list(body):
            if el.tag != f"{W}tbl":
                continue
            code = _table_code(el)
            if not code or code not in reqs_data:
                continue
            rows = el.findall(f"{W}tr")
            # template layout: row0=title, row1=result, row2=objective, row3=detail
            if len(rows) > 1:
                cells = rows[1].findall(f"{W}tc")
                if len(cells) >= 2:
                    _fill_result_cell(cells[-1], reqs_data[code]["status"])
            if len(rows) > 3:
                cells = rows[3].findall(f"{W}tc")
                if len(cells) >= 2:
                    _fill_description_cell(cells[-1], reqs_data[code])

        tree.write(str(doc_path), xml_declaration=True, encoding="UTF-8",
                   standalone=True)
        out_path = Path(tmp) / "_out.docx"
        with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
            for fp in Path(tmp).rglob("*"):
                if fp.is_file() and fp.name != "_out.docx":
                    zout.write(str(fp), str(fp.relative_to(tmp)))
        return out_path.read_bytes()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
