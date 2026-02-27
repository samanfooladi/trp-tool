#!/usr/bin/env python3
"""
fill_trp_template.py  —  نسخه نهایی اصلاح‌شده
================================================
داده JSON از trp-tool.js را گرفته و داخل قالب Word جایگذاری می‌کند.

استفاده:
    python fill_trp_template.py data.json output.docx
    python fill_trp_template.py data.json output.docx --template TRP_Report_Final.docx

نیازمندی:
    pip install lxml
"""

import sys, os, re, json, base64, zipfile, shutil, argparse, tempfile
from pathlib import Path
from lxml import etree

W   = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
WP  = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
A   = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
PIC = '{http://schemas.openxmlformats.org/drawingml/2006/picture}'
R   = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'

STATUS_TEXT = {
    'pass':    'قبول',
    'fail':    'عدم انطباق',
    'na':      'مصداق ندارد',
    'pending': 'نیاز به بررسی',
}
ITEM_TEXT = {
    'pass':    'قبول',
    'fail':    'عدم انطباق',
    'na':      'مصداق ندارد',
    'pending': 'بررسی نشده',
}

# ─────────────────────────────────────────────────────────────────
# نرمال‌سازی کدهای الزام: حذف فاصله‌های اضافی
# مثال: "FDP_ ACC.1.1" → "FDP_ACC.1.1"
# ─────────────────────────────────────────────────────────────────
def normalize_code(raw: str) -> str:
    return re.sub(r'\s+', '', raw).strip()

# ─────────────────────────────────────────────────────────────────
# استخراج کد الزام از متن (با پشتیبانی از فاصله و /Rev)
# ─────────────────────────────────────────────────────────────────
REQ_CODE_RE = re.compile(
    r'(F[A-Z]{2}_[A-Z_/ ]+\.\d+(?:\.\d+)?(?:\(\d+\))?(?:/Rev)?)',
    re.UNICODE
)

def extract_code(text: str):
    """کد الزام را از متن استخراج و نرمال می‌کند."""
    m = REQ_CODE_RE.search(text)
    if m:
        return normalize_code(m.group(1))
    return None

# ─────────────────────────────────────────────────────────────────
# توابع ساخت XML
# ─────────────────────────────────────────────────────────────────
def get_text(el):
    return ''.join(t.text or '' for t in el.iter(f'{W}t'))

def make_paragraph(text, red=False, bold=False, center=False, highlight=False):
    p = etree.Element(f'{W}p')
    pPr = etree.SubElement(p, f'{W}pPr')
    etree.SubElement(pPr, f'{W}bidi')
    sp = etree.SubElement(pPr, f'{W}spacing')
    sp.set(f'{W}before', '120'); sp.set(f'{W}after', '120')
    if center:
        jc = etree.SubElement(pPr, f'{W}jc')
        jc.set(f'{W}val', 'center')
    pRpr = etree.SubElement(pPr, f'{W}rPr')
    if red:
        c = etree.SubElement(pRpr, f'{W}color'); c.set(f'{W}val', 'EE0000')
        s = etree.SubElement(pRpr, f'{W}sz'); s.set(f'{W}val', '28')
        sc = etree.SubElement(pRpr, f'{W}szCs'); sc.set(f'{W}val', '28')
    if highlight:
        h = etree.SubElement(pRpr, f'{W}highlight'); h.set(f'{W}val', 'red')
    etree.SubElement(pRpr, f'{W}rtl')
    if not text:
        return p
    r = etree.SubElement(p, f'{W}r')
    rPr = etree.SubElement(r, f'{W}rPr')
    if bold:
        etree.SubElement(rPr, f'{W}b'); etree.SubElement(rPr, f'{W}bCs')
    if red:
        fn = etree.SubElement(rPr, f'{W}rFonts')
        fn.set(f'{W}ascii', 'Calibri'); fn.set(f'{W}hAnsi', 'Calibri')
        c = etree.SubElement(rPr, f'{W}color'); c.set(f'{W}val', 'EE0000')
        s = etree.SubElement(rPr, f'{W}sz'); s.set(f'{W}val', '28')
        sc = etree.SubElement(rPr, f'{W}szCs'); sc.set(f'{W}val', '28')
    if highlight:
        h = etree.SubElement(rPr, f'{W}highlight'); h.set(f'{W}val', 'red')
    etree.SubElement(rPr, f'{W}rtl')
    t = etree.SubElement(r, f'{W}t')
    t.text = text
    if text and (text[0] == ' ' or text[-1] == ' '):
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    return p
def make_image_paragraph(rel_id, cx, cy, img_id):
    p = etree.Element(f'{W}p')
    pPr = etree.SubElement(p, f'{W}pPr')
    etree.SubElement(pPr, f'{W}bidi')
    jc = etree.SubElement(pPr, f'{W}jc'); jc.set(f'{W}val', 'center')
    r = etree.SubElement(p, f'{W}r')
    drawing = etree.SubElement(r, f'{W}drawing')
    inline = etree.SubElement(drawing, f'{WP}inline')
    for k, v in [('distT','0'),('distB','0'),('distL','0'),('distR','0')]:
        inline.set(k, v)
    ext = etree.SubElement(inline, f'{WP}extent')
    ext.set('cx', str(cx)); ext.set('cy', str(cy))
    etree.SubElement(inline, f'{WP}effectExtent', attrib={'l':'0','t':'0','r':'0','b':'0'})
    docPr = etree.SubElement(inline, f'{WP}docPr')
    docPr.set('id', str(img_id)); docPr.set('name', f'PoC_{img_id}')
    cNvGFPr = etree.SubElement(inline, f'{WP}cNvGraphicFramePr')
    gfl = etree.SubElement(cNvGFPr, f'{A}graphicFrameLocks')
    gfl.set('noChangeAspect', '1')
    graphic = etree.SubElement(inline, f'{A}graphic')
    gd = etree.SubElement(graphic, f'{A}graphicData')
    gd.set('uri', 'http://schemas.openxmlformats.org/drawingml/2006/picture')
    pic = etree.SubElement(gd, f'{PIC}pic')
    nvPicPr = etree.SubElement(pic, f'{PIC}nvPicPr')
    cNvPr = etree.SubElement(nvPicPr, f'{PIC}cNvPr')
    cNvPr.set('id', str(img_id)); cNvPr.set('name', f'PoC_{img_id}')
    etree.SubElement(nvPicPr, f'{PIC}cNvPicPr')
    blipFill = etree.SubElement(pic, f'{PIC}blipFill')
    blip = etree.SubElement(blipFill, f'{A}blip')
    blip.set(f'{R}embed', rel_id)
    stretch = etree.SubElement(blipFill, f'{A}stretch')
    etree.SubElement(stretch, f'{A}fillRect')
    spPr = etree.SubElement(pic, f'{PIC}spPr')
    xfrm = etree.SubElement(spPr, f'{A}xfrm')
    off = etree.SubElement(xfrm, f'{A}off'); off.set('x','0'); off.set('y','0')
    ext2 = etree.SubElement(xfrm, f'{A}ext')
    ext2.set('cx', str(cx)); ext2.set('cy', str(cy))
    pg = etree.SubElement(spPr, f'{A}prstGeom'); pg.set('prst', 'rect')
    etree.SubElement(pg, f'{A}avLst')
    return p

def register_image(tmp_dir, data_uri, counters):
    m = re.match(r'data:image/(\w+);base64,(.+)', data_uri, re.DOTALL)
    if not m:
        return None
    ext = m.group(1).lower().replace('jpeg', 'jpg')
    img_bytes = base64.b64decode(m.group(2))
    counters['img'] += 1
    fname = f'poc_{counters["img"]}.{ext}'
    media_dir = Path(tmp_dir) / 'word' / 'media'
    media_dir.mkdir(exist_ok=True)
    (media_dir / fname).write_bytes(img_bytes)
    rels_path = Path(tmp_dir) / 'word' / '_rels' / 'document.xml.rels'
    rels_txt = rels_path.read_text(encoding='utf-8')
    max_id = max((int(x) for x in re.findall(r'Id="rId(\d+)"', rels_txt)), default=20)
    rid = f'rId{max_id+1}'
    new_rel = (f'<Relationship Id="{rid}" '
               f'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
               f'Target="media/{fname}"/>')
    rels_txt = rels_txt.replace('</Relationships>', f'  {new_rel}\n</Relationships>')
    rels_path.write_text(rels_txt, encoding='utf-8')
    mime_map = {'png':'image/png','jpg':'image/jpeg','gif':'image/gif','bmp':'image/bmp','webp':'image/webp'}
    ct_path = Path(tmp_dir) / '[Content_Types].xml'
    ct_txt = ct_path.read_text(encoding='utf-8')
    if f'Extension="{ext}"' not in ct_txt:
        mime = mime_map.get(ext, f'image/{ext}')
        ct_txt = ct_txt.replace('</Types>', f'  <Default Extension="{ext}" ContentType="{mime}"/>\n</Types>')
        ct_path.write_text(ct_txt, encoding='utf-8')
    return rid

def make_bullet_paragraph(text, bold=False, highlight=False, red=False):
    """bullet RTL — کپی دقیق ساختار قالب"""
    p = etree.Element(f'{W}p')
    pPr = etree.SubElement(p, f'{W}pPr')
    pStyle = etree.SubElement(pPr, f'{W}pStyle')
    pStyle.set(f'{W}val', 'ListParagraph')
    numPr = etree.SubElement(pPr, f'{W}numPr')
    ilvl = etree.SubElement(numPr, f'{W}ilvl'); ilvl.set(f'{W}val', '0')
    numId = etree.SubElement(numPr, f'{W}numId'); numId.set(f'{W}val', '48')
    etree.SubElement(pPr, f'{W}bidi')
    jc = etree.SubElement(pPr, f'{W}jc'); jc.set(f'{W}val', 'both')
    pRpr = etree.SubElement(pPr, f'{W}rPr')
    if highlight:
        h = etree.SubElement(pRpr, f'{W}highlight'); h.set(f'{W}val', 'red')
    etree.SubElement(pRpr, f'{W}rtl')
    r = etree.SubElement(p, f'{W}r')
    rPr = etree.SubElement(r, f'{W}rPr')
    fn = etree.SubElement(rPr, f'{W}rFonts'); fn.set(f'{W}hint', 'cs')
    if bold: etree.SubElement(rPr, f'{W}b'); etree.SubElement(rPr, f'{W}bCs')
    if highlight:
        h = etree.SubElement(rPr, f'{W}highlight'); h.set(f'{W}val', 'red')
    etree.SubElement(rPr, f'{W}rtl')
    t = etree.SubElement(r, f'{W}t'); t.text = text
    if text and (text[0] == ' ' or text[-1] == ' '):
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    return p

def add_evidences_for_item(tc, evidences, rel_id_map, counters):
    """PoC یک بند را بلافاصله زیر توضیح همان بند اضافه می‌کند."""
    for ev in evidences:
        uri = ev.get('data', ''); ev_name = ev.get('name', 'تصویر')
        if not uri: continue
        rid = rel_id_map.get(uri)
        if not rid: continue
        counters['draw'] += 1
        tc.append(make_image_paragraph(rid, 4680000, 3240000, counters['draw']))
        tc.append(make_paragraph(''))

def shade_cell(tc, color_hex):
    """پس‌زمینه سلول را با رنگ مشخص پر می‌کند."""
    tcPr = tc.find(f'{W}tcPr')
    if tcPr is None:
        tcPr = etree.Element(f'{W}tcPr')
        tc.insert(0, tcPr)
    shd = tcPr.find(f'{W}shd')
    if shd is not None:
        tcPr.remove(shd)
    shd = etree.SubElement(tcPr, f'{W}shd')
    shd.set(f'{W}val', 'clear')
    shd.set(f'{W}color', 'auto')
    shd.set(f'{W}fill', color_hex)

def clear_cell(tc):
    for p in tc.findall(f'{W}p'):
        tc.remove(p)

def fill_result_cell(tc, req):
    clear_cell(tc)
    status  = req.get('status', 'pending')
    text    = STATUS_TEXT.get(status, 'نیاز به بررسی')
    is_fail = (status == 'fail')
    tc.append(make_paragraph(text, bold=is_fail, highlight=is_fail))

def fill_description_cell(tc, req, rel_id_map, counters):
    clear_cell(tc)
    status  = req.get('status', 'pending')
    is_fail = (status == 'fail')
    items   = req.get('items', {})
    # ─── بندها: bullet + توضیح + PoC همان بند ───────────────────
    if items:
        for idx_str, item in sorted(items.items(), key=lambda x: int(x[0])):
            st   = item.get('status', 'pending')
            lbl  = ITEM_TEXT.get(st, 'بررسی نشده')
            nm   = item.get('name', f'بند {int(idx_str)+1}')
            desc = item.get('description', '').strip()
            ifl  = (st == 'fail')
            tc.append(make_bullet_paragraph(nm, bold=False, highlight=ifl))
            if desc:
                tc.append(make_paragraph(desc, highlight=ifl))
            add_evidences_for_item(tc, item.get('evidences', []), rel_id_map, counters)
        tc.append(make_paragraph(''))

    # ─── توضیحات کلی ارزیاب ─────────────────────────────────────
    desc = req.get('description', '').strip()
    if desc:
        for line in desc.splitlines():
            if line.strip():
                tc.append(make_paragraph(line.strip(), highlight=is_fail))
        tc.append(make_paragraph(''))

    # ─── متن AI ─────────────────────────────────────────────────
    ai = req.get('aiText', '').strip()
    if ai:
        for line in ai.splitlines():
            if line.strip():
                tc.append(make_paragraph(line.strip(), highlight=is_fail))
        tc.append(make_paragraph(''))

    # ─── PoC کلی (الزام‌های بدون بند) ───────────────────────────
    add_evidences_for_item(tc, req.get('evidences', []), rel_id_map, counters)

    if not items and not desc and not ai and not req.get('evidences'):
        tc.append(make_paragraph('ارزیابی ثبت نشده است.'))

# ─────────────────────────────────────────────────────────────────
# پر کردن جدول خلاصه (3 ستون: ردیف | عنوان | نتیجه)
# ─────────────────────────────────────────────────────────────────
def fill_summary_table(body, reqs_data):
    """جدول خلاصه 3 ستونه را پیدا کرده و ستون آخر را پر می‌کند."""
    for tbl in body.findall(f'.//{W}tbl'):
        tbl_text = get_text(tbl)
        # جدول خلاصه باید 'نتیجه آزمون' و کد FAU داشته باشد
        if 'نتیجه آزمون' not in tbl_text or 'FAU_GEN' not in tbl_text:
            continue
        for row in tbl.findall(f'{W}tr'):
            row_text = get_text(row)
            code = extract_code(row_text)
            if not code or code not in reqs_data:
                continue
            status  = reqs_data[code].get('status', 'pending')
            text    = STATUS_TEXT.get(status, 'نیاز به بررسی')
            is_fail = (status == 'fail')
            cells = row.findall(f'{W}tc')
            if len(cells) >= 2:
                clear_cell(cells[-1])
                cells[-1].append(make_paragraph(text, red=is_fail, bold=is_fail, center=True))
        print('✅  جدول خلاصه پر شد.')
        return
    print('⚠️  جدول خلاصه یافت نشد.')

# ─────────────────────────────────────────────────────────────────
# پیدا کردن جدول الزام — از Heading یا از محتوای جدول
# ─────────────────────────────────────────────────────────────────
def find_req_table(all_elems, heading_idx):
    """جدول الزام بعد از Heading را پیدا می‌کند."""
    for j in range(heading_idx + 1, min(heading_idx + 8, len(all_elems))):
        if all_elems[j].tag == f'{W}tbl':
            return all_elems[j]
    return None

def get_table_code(tbl):
    """کد الزام را از سطر اول جدول می‌خواند (قابل اعتمادتر از Heading)."""
    rows = tbl.findall(f'{W}tr')
    if not rows:
        return None
    return extract_code(get_text(rows[0]))

# ─────────────────────────────────────────────────────────────────
# پردازش اصلی
# ─────────────────────────────────────────────────────────────────
def process(template_path, json_data, output_path):
    # ─── نرمال‌سازی کلیدهای JSON ───
    raw_reqs = json_data.get('requirements', {})
    reqs_data = {normalize_code(k): v for k, v in raw_reqs.items()}

    print(f'📂  قالب: {template_path}')
    print(f'📊  الزامات در JSON: {len(reqs_data)}')

    tmp = tempfile.mkdtemp(prefix='trp_')
    try:
        with zipfile.ZipFile(template_path, 'r') as zf:
            zf.extractall(tmp)

        doc_path = Path(tmp) / 'word' / 'document.xml'
        tree = etree.parse(str(doc_path))
        body = tree.getroot().find(f'{W}body')
        counters = {'img': 0, 'draw': 0}

        # ─── ثبت تصاویر ─────────────────────────────────────────
        print('🖼   ثبت تصاویر PoC...')
        rel_id_map = {}
        for req in reqs_data.values():
            all_ev = list(req.get('evidences', []))
            for item in req.get('items', {}).values():
                all_ev.extend(item.get('evidences', []))
            for ev in all_ev:
                uri = ev.get('data', '')
                if uri and uri not in rel_id_map:
                    rid = register_image(tmp, uri, counters)
                    if rid:
                        rel_id_map[uri] = rid
        print(f'   {counters["img"]} تصویر ثبت شد.')

        # ─── جدول خلاصه ─────────────────────────────────────────
        print('📋  جدول خلاصه...')
        fill_summary_table(body, reqs_data)

        # ─── جداول الزامات ──────────────────────────────────────
        print('📝  جداول الزامات...')
        all_elems = list(body)
        filled = 0
        not_found = []

        for i, el in enumerate(all_elems):
            if el.tag != f'{W}tbl':
                continue

            # کد الزام را از سطر اول جدول بخوان (دقیق‌تر از Heading)
            code = get_table_code(el)
            if not code or code not in reqs_data:
                continue

            req  = reqs_data[code]
            rows = el.findall(f'{W}tr')

            # ساختار جدول: row0=عنوان, row1=نتیجه, row2=هدف, row3=تشریح
            if len(rows) > 1:
                cells = rows[1].findall(f'{W}tc')
                if len(cells) >= 2:
                    fill_result_cell(cells[-1], req)
            if len(rows) > 3:
                cells = rows[3].findall(f'{W}tc')
                if len(cells) >= 2:
                    fill_description_cell(cells[-1], req, rel_id_map, counters)
            filled += 1

        print(f'✅  {filled} جدول الزام پر شد.')

        # گزارش الزامات پیدانشده
        found_codes = set()
        for el in all_elems:
            if el.tag == f'{W}tbl':
                c = get_table_code(el)
                if c:
                    found_codes.add(c)
        missing = [c for c in reqs_data if c not in found_codes]
        if missing:
            print(f'⚠️  {len(missing)} الزام در قالب یافت نشد:')
            for c in missing[:10]:
                print(f'   - {c}')
            if len(missing) > 10:
                print(f'   ... و {len(missing)-10} مورد دیگر')

        # ─── ذخیره ─────────────────────────────────────────────
        tree.write(str(doc_path), xml_declaration=True, encoding='UTF-8', standalone=True)
        print(f'💾  ذخیره: {output_path}')
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zout:
            for fp in Path(tmp).rglob('*'):
                if fp.is_file():
                    zout.write(str(fp), str(fp.relative_to(tmp)))
        print(f'🎉  فایل آماده: {output_path}')

    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description='پر کردن قالب Word گزارش TRP')
    ap.add_argument('input_json', help='مسیر فایل JSON خروجی از trp-tool')
    ap.add_argument('output_docx', help='مسیر فایل Word خروجی')
    ap.add_argument('--template', default='TRP_Report_Final.docx',
                    help='مسیر فایل قالب Word (پیش‌فرض: TRP_Report_Final.docx)')
    args = ap.parse_args()

    if not os.path.exists(args.input_json):
        sys.exit(f'❌ فایل JSON یافت نشد: {args.input_json}')
    if not os.path.exists(args.template):
        sys.exit(f'❌ فایل قالب یافت نشد: {args.template}')

    data = json.loads(Path(args.input_json).read_text(encoding='utf-8'))
    process(args.template, data, args.output_docx)


if __name__ == '__main__':
    main()
