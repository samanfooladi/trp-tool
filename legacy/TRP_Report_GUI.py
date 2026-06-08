#!/usr/bin/env python3
"""
TRP_Report_GUI.py
=================
فایل JSON ارزیابی را گرفته و گزارش Word تولید می‌کند.
بدون نیاز به دانش فنی.

ساخت EXE روی Windows:
    pip install pyinstaller lxml
    pyinstaller --onefile --windowed --name "TRP_Report" TRP_Report_GUI.py
"""

import sys, os, re, json, base64, zipfile, shutil, tempfile, threading
from pathlib import Path
from tkinter import *
from tkinter import filedialog, messagebox, ttk
from lxml import etree

W   = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
WP  = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
A   = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
PIC = '{http://schemas.openxmlformats.org/drawingml/2006/picture}'
R   = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'

STATUS_TEXT = {'pass':'قبول','fail':'عدم انطباق','na':'مصداق ندارد','pending':'نیاز به بررسی'}
ITEM_TEXT   = {'pass':'قبول','fail':'عدم انطباق','na':'مصداق ندارد','pending':'بررسی نشده'}

def normalize_code(raw):
    return re.sub(r'\s+', '', raw).strip()

REQ_CODE_RE = re.compile(r'(F[A-Z]{2}_[A-Z_/ ]+\.\d+(?:\.\d+)?(?:\(\d+\))?(?:/Rev)?)', re.UNICODE)

def extract_code(text):
    m = REQ_CODE_RE.search(text)
    return normalize_code(m.group(1)) if m else None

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
    p=etree.Element(f'{W}p')
    pPr=etree.SubElement(p,f'{W}pPr'); etree.SubElement(pPr,f'{W}bidi')
    jc=etree.SubElement(pPr,f'{W}jc'); jc.set(f'{W}val','center')
    r=etree.SubElement(p,f'{W}r')
    drawing=etree.SubElement(r,f'{W}drawing')
    inline=etree.SubElement(drawing,f'{WP}inline')
    for k,v in [('distT','0'),('distB','0'),('distL','0'),('distR','0')]: inline.set(k,v)
    ext=etree.SubElement(inline,f'{WP}extent'); ext.set('cx',str(cx)); ext.set('cy',str(cy))
    etree.SubElement(inline,f'{WP}effectExtent',attrib={'l':'0','t':'0','r':'0','b':'0'})
    docPr=etree.SubElement(inline,f'{WP}docPr'); docPr.set('id',str(img_id)); docPr.set('name',f'PoC_{img_id}')
    cNvGFPr=etree.SubElement(inline,f'{WP}cNvGraphicFramePr')
    gfl=etree.SubElement(cNvGFPr,f'{A}graphicFrameLocks'); gfl.set('noChangeAspect','1')
    graphic=etree.SubElement(inline,f'{A}graphic')
    gd=etree.SubElement(graphic,f'{A}graphicData')
    gd.set('uri','http://schemas.openxmlformats.org/drawingml/2006/picture')
    pic=etree.SubElement(gd,f'{PIC}pic')
    nvPicPr=etree.SubElement(pic,f'{PIC}nvPicPr')
    cNvPr=etree.SubElement(nvPicPr,f'{PIC}cNvPr'); cNvPr.set('id',str(img_id)); cNvPr.set('name',f'PoC_{img_id}')
    etree.SubElement(nvPicPr,f'{PIC}cNvPicPr')
    blipFill=etree.SubElement(pic,f'{PIC}blipFill')
    blip=etree.SubElement(blipFill,f'{A}blip'); blip.set(f'{R}embed',rel_id)
    stretch=etree.SubElement(blipFill,f'{A}stretch'); etree.SubElement(stretch,f'{A}fillRect')
    spPr=etree.SubElement(pic,f'{PIC}spPr')
    xfrm=etree.SubElement(spPr,f'{A}xfrm')
    off=etree.SubElement(xfrm,f'{A}off'); off.set('x','0'); off.set('y','0')
    ext2=etree.SubElement(xfrm,f'{A}ext'); ext2.set('cx',str(cx)); ext2.set('cy',str(cy))
    pg=etree.SubElement(spPr,f'{A}prstGeom'); pg.set('prst','rect'); etree.SubElement(pg,f'{A}avLst')
    return p

def register_image(tmp_dir, data_uri, counters):
    m=re.match(r'data:image/(\w+);base64,(.+)',data_uri,re.DOTALL)
    if not m: return None
    ext=m.group(1).lower().replace('jpeg','jpg')
    img_bytes=base64.b64decode(m.group(2))
    counters['img']+=1
    fname=f'poc_{counters["img"]}.{ext}'
    media_dir=Path(tmp_dir)/'word'/'media'; media_dir.mkdir(exist_ok=True)
    (media_dir/fname).write_bytes(img_bytes)
    rels_path=Path(tmp_dir)/'word'/'_rels'/'document.xml.rels'
    rels_txt=rels_path.read_text(encoding='utf-8')
    max_id=max((int(x) for x in re.findall(r'Id="rId(\d+)"',rels_txt)),default=20)
    rid=f'rId{max_id+1}'
    new_rel=(f'<Relationship Id="{rid}" '
             f'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
             f'Target="media/{fname}"/>')
    rels_txt=rels_txt.replace('</Relationships>',f'  {new_rel}\n</Relationships>')
    rels_path.write_text(rels_txt,encoding='utf-8')
    mime_map={'png':'image/png','jpg':'image/jpeg','gif':'image/gif','bmp':'image/bmp','webp':'image/webp'}
    ct_path=Path(tmp_dir)/'[Content_Types].xml'
    ct_txt=ct_path.read_text(encoding='utf-8')
    if f'Extension="{ext}"' not in ct_txt:
        mime=mime_map.get(ext,f'image/{ext}')
        ct_txt=ct_txt.replace('</Types>',f'  <Default Extension="{ext}" ContentType="{mime}"/>\n</Types>')
        ct_path.write_text(ct_txt,encoding='utf-8')
    return rid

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
    for p in tc.findall(f'{W}p'): tc.remove(p)

def fill_result_cell(tc, req):
    clear_cell(tc)
    status=req.get('status','pending')
    is_fail=(status=='fail')
    tc.append(make_paragraph(STATUS_TEXT.get(status,'نیاز به بررسی'),bold=is_fail,highlight=is_fail))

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
    """تصاویر PoC یک بند را زیر توضیحات همان بند اضافه می‌کند."""
    for ev in evidences:
        uri = ev.get('data',''); ev_name = ev.get('name','تصویر')
        if not uri: continue
        rid = rel_id_map.get(uri)
        if not rid: continue
        counters['draw'] += 1
        tc.append(make_image_paragraph(rid, 4680000, 3240000, counters['draw']))
        tc.append(make_paragraph(''))

def fill_description_cell(tc, req, rel_id_map, counters):
    clear_cell(tc)
    status  = req.get('status','pending'); is_fail = (status=='fail')
    items   = req.get('items',{})
    # ─── بندها: bullet + توضیح + PoC همان بند ───────────────────
    if items:
        for idx_str, item in sorted(items.items(), key=lambda x: int(x[0])):
            st   = item.get('status','pending'); lbl = ITEM_TEXT.get(st,'بررسی نشده')
            nm   = item.get('name', f'بند {int(idx_str)+1}')
            desc = item.get('description','').strip()
            ifl  = (st == 'fail')
            # bullet: فقط نام بند
            tc.append(make_bullet_paragraph(nm, bold=False, highlight=ifl))
            # توضیح زیر bullet
            if desc:
                tc.append(make_paragraph(desc, highlight=ifl))
            # PoC این بند (بلافاصله زیر توضیح همین بند)
            add_evidences_for_item(tc, item.get('evidences',[]), rel_id_map, counters)
        tc.append(make_paragraph(''))

    # ─── توضیحات کلی ارزیاب ─────────────────────────────────────
    desc = req.get('description','').strip()
    if desc:
        for line in desc.splitlines():
            if line.strip(): tc.append(make_paragraph(line.strip(), highlight=is_fail))
        tc.append(make_paragraph(''))

    # ─── متن AI ─────────────────────────────────────────────────
    ai = req.get('aiText','').strip()
    if ai:
        for line in ai.splitlines():
            if line.strip(): tc.append(make_paragraph(line.strip(), highlight=is_fail))
        tc.append(make_paragraph(''))

    # ─── PoC کلی (الزام‌هایی بدون بند) ──────────────────────────
    add_evidences_for_item(tc, req.get('evidences',[]), rel_id_map, counters)

    if not items and not desc and not ai and not req.get('evidences'):
        tc.append(make_paragraph('ارزیابی ثبت نشده است.'))

def fill_summary_table(body, reqs_data):
    for tbl in body.findall(f'.//{W}tbl'):
        if 'نتیجه آزمون' not in get_text(tbl) or 'FAU_GEN' not in get_text(tbl): continue
        for row in tbl.findall(f'{W}tr'):
            code=extract_code(get_text(row))
            if not code or code not in reqs_data: continue
            status=reqs_data[code].get('status','pending'); is_fail=(status=='fail')
            cells=row.findall(f'{W}tc')
            if len(cells)>=2:
                clear_cell(cells[-1])
                cells[-1].append(make_paragraph(STATUS_TEXT.get(status,'نیاز به بررسی'),bold=is_fail,highlight=is_fail))
        return

def process(template_path, json_data, output_path, log_fn=print):
    reqs_data={normalize_code(k):v for k,v in json_data.get('requirements',{}).items()}
    log_fn(f'الزامات: {len(reqs_data)}')
    tmp=tempfile.mkdtemp(prefix='trp_')
    try:
        with zipfile.ZipFile(template_path,'r') as zf: zf.extractall(tmp)
        doc_path=Path(tmp)/'word'/'document.xml'
        tree=etree.parse(str(doc_path))
        body=tree.getroot().find(f'{W}body')
        counters={'img':0,'draw':0}
        log_fn('ثبت تصاویر...')
        rel_id_map={}
        for req in reqs_data.values():
            all_ev=list(req.get('evidences',[]))
            for item in req.get('items',{}).values(): all_ev.extend(item.get('evidences',[]))
            for ev in all_ev:
                uri=ev.get('data','')
                if uri and uri not in rel_id_map:
                    rid=register_image(tmp,uri,counters)
                    if rid: rel_id_map[uri]=rid
        log_fn(f'{counters["img"]} تصویر ثبت شد.')
        log_fn('جدول خلاصه...')
        fill_summary_table(body,reqs_data)
        log_fn('جداول الزامات...')
        filled=0
        for el in list(body):
            if el.tag!=f'{W}tbl': continue
            rows=el.findall(f'{W}tr')
            code=extract_code(get_text(rows[0])) if rows else None
            if not code or code not in reqs_data: continue
            req=reqs_data[code]
            if len(rows)>1:
                cells=rows[1].findall(f'{W}tc')
                if len(cells)>=2: fill_result_cell(cells[-1],req)
            if len(rows)>3:
                cells=rows[3].findall(f'{W}tc')
                if len(cells)>=2: fill_description_cell(cells[-1],req,rel_id_map,counters)
            filled+=1
        log_fn(f'{filled} الزام پر شد.')
        tree.write(str(doc_path),xml_declaration=True,encoding='UTF-8',standalone=True)
        with zipfile.ZipFile(output_path,'w',zipfile.ZIP_DEFLATED) as zout:
            for fp in Path(tmp).rglob('*'):
                if fp.is_file(): zout.write(str(fp),str(fp.relative_to(tmp)))
        log_fn('✅ فایل Word آماده شد!')
        return True
    except Exception as e:
        log_fn(f'❌ خطا: {e}')
        return False
    finally:
        shutil.rmtree(tmp,ignore_errors=True)


# ══════════════════════════════════════════════
#  رابط گرافیکی
# ══════════════════════════════════════════════
class App:
    BG    = '#1e1e2e'
    FG    = '#cdd6f4'
    ENT   = '#313244'
    BLUE  = '#89b4fa'
    GREEN = '#a6e3a1'
    GRAY  = '#6c7086'
    FONT  = ('Tahoma', 10)
    FONTB = ('Tahoma', 10, 'bold')

    def __init__(self, root):
        self.root = root
        root.title('ابزار گزارش TRP')
        root.geometry('540x500')
        root.resizable(False, False)
        root.configure(bg=self.BG)

        base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        self.json_path     = StringVar()
        self.output_path   = StringVar()
        self.template_path = StringVar(value=os.path.join(base, 'TRP_Report_Final.docx'))

        self._ui()

    def _lbl(self, parent, text, size=10, bold=False, color=None):
        f = ('Tahoma', size, 'bold') if bold else ('Tahoma', size)
        return Label(parent, text=text, font=f, bg=self.BG,
                     fg=color or self.FG, anchor='e')

    def _entry_row(self, parent, var, cmd):
        f = Frame(parent, bg=self.BG)
        f.pack(fill=X, pady=3)
        Entry(f, textvariable=var, font=self.FONT,
              bg=self.ENT, fg=self.FG, insertbackground=self.FG,
              relief=FLAT, bd=6).pack(side=LEFT, fill=X, expand=True)
        Button(f, text='انتخاب', font=self.FONT, bg=self.BLUE,
               fg=self.BG, relief=FLAT, cursor='hand2',
               padx=10, command=cmd).pack(side=LEFT, padx=(6, 0))

    def _ui(self):
        # عنوان
        Label(self.root, text='🛡  ابزار گزارش TRP', font=('Tahoma',14,'bold'),
              bg=self.BG, fg=self.BLUE).pack(pady=(22, 2))
        Label(self.root, text='فایل JSON ارزیابی را انتخاب کنید و گزارش Word بگیرید',
              font=('Tahoma', 9), bg=self.BG, fg=self.GRAY).pack(pady=(0, 18))

        # JSON
        f1 = Frame(self.root, bg=self.BG)
        f1.pack(fill=X, padx=24, pady=4)
        self._lbl(f1, 'فایل JSON ارزیابی:', bold=True).pack(fill=X)
        self._entry_row(f1, self.json_path, self._pick_json)

        # خروجی
        f2 = Frame(self.root, bg=self.BG)
        f2.pack(fill=X, padx=24, pady=4)
        self._lbl(f2, 'مسیر ذخیره گزارش Word:', bold=True).pack(fill=X)
        self._entry_row(f2, self.output_path, self._pick_output)

        # قالب (کم‌رنگ)
        f3 = Frame(self.root, bg=self.BG)
        f3.pack(fill=X, padx=24, pady=2)
        self._lbl(f3, 'قالب Word (معمولاً نیازی به تغییر نیست):', size=8,
                  color=self.GRAY).pack(fill=X)
        fr = Frame(f3, bg=self.BG)
        fr.pack(fill=X, pady=2)
        Entry(fr, textvariable=self.template_path, font=('Tahoma',8),
              bg=self.ENT, fg=self.GRAY, insertbackground=self.FG,
              relief=FLAT, bd=4).pack(side=LEFT, fill=X, expand=True)
        Button(fr, text='...', font=('Tahoma',8), bg=self.ENT,
               fg=self.GRAY, relief=FLAT, cursor='hand2',
               padx=6, command=self._pick_template).pack(side=LEFT, padx=(4,0))

        # دکمه اصلی
        self.btn = Button(self.root, text='⚙  ساخت گزارش Word',
                          font=self.FONTB, bg=self.GREEN, fg=self.BG,
                          relief=FLAT, cursor='hand2', pady=11,
                          command=self._run)
        self.btn.pack(fill=X, padx=24, pady=(20, 6))

        # progress
        style = ttk.Style()
        style.theme_use('default')
        style.configure('TProgressbar', troughcolor=self.ENT,
                        background=self.BLUE, thickness=6)
        self.prog = ttk.Progressbar(self.root, mode='indeterminate',
                                    length=492, style='TProgressbar')
        self.prog.pack(padx=24, pady=2)

        # لاگ
        self.log = Text(self.root, height=6, font=('Consolas',9),
                        bg='#181825', fg='#a6adc8', relief=FLAT,
                        bd=8, state=DISABLED, wrap=WORD)
        self.log.pack(fill=X, padx=24, pady=(6, 18))

    # ─── انتخاب فایل ────────────────────────────────────────────
    def _pick_json(self):
        p = filedialog.askopenfilename(
            title='فایل JSON ارزیابی',
            filetypes=[('JSON', '*.json'), ('همه', '*.*')])
        if p:
            self.json_path.set(p)
            self.output_path.set(os.path.splitext(p)[0] + '_report.docx')

    def _pick_output(self):
        p = filedialog.asksaveasfilename(
            title='ذخیره گزارش Word',
            defaultextension='.docx',
            filetypes=[('Word', '*.docx'), ('همه', '*.*')])
        if p: self.output_path.set(p)

    def _pick_template(self):
        p = filedialog.askopenfilename(
            title='قالب Word',
            filetypes=[('Word', '*.docx'), ('همه', '*.*')])
        if p: self.template_path.set(p)

    # ─── لاگ ────────────────────────────────────────────────────
    def _write_log(self, msg):
        self.log.config(state=NORMAL)
        self.log.insert(END, msg + '\n')
        self.log.see(END)
        self.log.config(state=DISABLED)
        self.root.update_idletasks()

    def _clear_log(self):
        self.log.config(state=NORMAL)
        self.log.delete('1.0', END)
        self.log.config(state=DISABLED)

    # ─── اجرا ───────────────────────────────────────────────────
    def _run(self):
        jp = self.json_path.get().strip()
        op = self.output_path.get().strip()
        tp = self.template_path.get().strip()

        if not jp:
            messagebox.showwarning('', 'لطفاً فایل JSON را انتخاب کنید.'); return
        if not op:
            messagebox.showwarning('', 'لطفاً مسیر ذخیره را مشخص کنید.'); return
        if not os.path.exists(jp):
            messagebox.showerror('خطا', f'فایل JSON یافت نشد:\n{jp}'); return
        if not os.path.exists(tp):
            messagebox.showerror('خطا',
                f'قالب Word یافت نشد:\n{tp}\n\n'
                'مطمئن شوید TRP_Report_Final.docx کنار برنامه است.'); return

        self._clear_log()
        self.btn.config(state=DISABLED, text='⏳ در حال پردازش...')
        self.prog.start(10)

        def worker():
            try:
                data = json.loads(Path(jp).read_text(encoding='utf-8'))
                ok = process(tp, data, op, log_fn=self._write_log)
            except Exception as e:
                self._write_log(f'❌ {e}')
                ok = False
            self.prog.stop()
            self.btn.config(state=NORMAL, text='⚙  ساخت گزارش Word')
            if ok:
                if messagebox.askyesno('✅ موفق',
                        f'گزارش آماده شد!\n\n{op}\n\nباز شود؟'):
                    os.startfile(op)
            else:
                messagebox.showerror('خطا', 'مشکلی پیش آمد. لاگ را بررسی کنید.')

        threading.Thread(target=worker, daemon=True).start()


def main():
    root = Tk()
    try: root.tk.call('tk', 'scaling', 1.3)
    except: pass
    App(root)
    root.mainloop()

if __name__ == '__main__':
    main()
