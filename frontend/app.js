// ═══════════════════════════════════════════════════════════════════════
//  app.js — SPA for the TRP/VTR document-management MVP (API-driven)
// ═══════════════════════════════════════════════════════════════════════
const SCFG = {
  pass:    { label: "قبول",        color: "#22c55e", bg: "#052e16", icon: "✓" },
  fail:    { label: "Finding",     color: "#ef4444", bg: "#450a0a", icon: "✕" },
  na:      { label: "مصداق ندارد", color: "#8b5cf6", bg: "#1e0a3a", icon: "◌" },
  pending: { label: "بررسی‌نشده",  color: "#f59e0b", bg: "#431407", icon: "⚠" },
};
const SYS_STATUS = { in_evaluation: "در حال ارزیابی", in_review: "در حال بررسی", completed: "اتمام" };
const ROLE_FA = { admin: "مدیر سامانه", assessor: "کارشناس بررسی", reviewer: "تأییدکننده", qa_lead: "مسئول کیفیت" };
const WF = [["draft", "ثبت"], ["review", "بررسی"], ["correction", "اصلاح"], ["approved", "تأیید"], ["finalized", "نهایی"]];
const WRITE_ROLES = ["admin", "assessor", "qa_lead", "reviewer"];

let S = { view: "dashboard", company: null, assess: null, filterStatus: "all", filterCat: "all", search: "", selected: null };

function canWrite() { return WRITE_ROLES.includes(API.user().role); }
const root = () => document.getElementById("root");
const esc = s => (s || "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

let toastTimer;
function toast(msg) {
  const el = document.getElementById("toast-el");
  el.textContent = msg; el.style.display = "block";
  clearTimeout(toastTimer); toastTimer = setTimeout(() => el.style.display = "none", 3000);
}

// ─── boot / auth ───────────────────────────────────────────────────────────
async function boot() {
  if (!API.token()) return showLogin();
  try {
    const me = await API.get("/api/auth/me");
    API.setUser(me);
    showApp();
  } catch { showLogin(); }
}
function showLogin() {
  document.getElementById("login-wrap").style.display = "flex";
  document.getElementById("app").style.display = "none";
  document.getElementById("login-pass").addEventListener("keydown", e => { if (e.key === "Enter") doLogin(); });
}
async function doLogin() {
  const u = document.getElementById("login-user").value.trim();
  const p = document.getElementById("login-pass").value;
  const err = document.getElementById("login-err");
  err.textContent = "";
  try {
    const data = await API.login(u, p);
    API.setToken(data.access_token);
    API.setUser({ username: data.username, full_name: data.full_name, role: data.role });
    location.reload();
  } catch (e) { err.textContent = e.message; }
}
function logout() { API.clear(); location.reload(); }

function showApp() {
  document.getElementById("login-wrap").style.display = "none";
  document.getElementById("app").style.display = "block";
  const u = API.user();
  document.getElementById("hdr-user").textContent = `${u.full_name || u.username} · ${ROLE_FA[u.role] || u.role}`;
  if (u.role === "admin") document.getElementById("nav-users").style.display = "";
  go("dashboard");
}

function go(view, arg) {
  S.view = view;
  ["dash", "systems", "users"].forEach(n => document.getElementById("nav-" + n).classList.remove("active"));
  if (view === "dashboard") document.getElementById("nav-dash").classList.add("active");
  if (view === "systems") document.getElementById("nav-systems").classList.add("active");
  if (view === "users") document.getElementById("nav-users").classList.add("active");
  document.getElementById("hdr-sub").textContent =
    { dashboard: "شرکت‌ها", systems: "سامانه‌ها", users: "مدیریت کاربران", system: "جزئیات سامانه", assess: "ارزیابی" }[view] || "";
  if (view === "dashboard") renderDashboard();
  else if (view === "systems") renderSystems();
  else if (view === "users") renderUsers();
  else if (view === "system") renderSystem(arg);
  else if (view === "system_company") renderCompanySystems(arg);
  else if (view === "assess") openAssessment(arg.systemId, arg.framework);
}

// ─── dashboard: companies ────────────────────────────────────────────────
async function renderDashboard() {
  const companies = await API.get("/api/companies");
  const add = canWrite()
    ? `<button class="btn btn-primary btn-sm" onclick="createCompany()">+ شرکت جدید</button>` : "";
  root().innerHTML = `<div class="view">
    <div class="toolbar"><h2>شرکت‌ها</h2>${add}</div>
    <div class="grid-cards">${companies.map(c => `
      <div class="entity-card" onclick="go('system_company', ${c.id})">
        <div class="ec-title">🏢 ${esc(c.name)}</div>
        <div class="ec-meta">شناسه: ${c.id}</div>
      </div>`).join("") || `<div class="muted">شرکتی ثبت نشده است.</div>`}</div></div>`;
}

async function createCompany() {
  const name = prompt("نام شرکت:");
  if (!name) return;
  try { await API.post("/api/companies", { name }); toast("شرکت ایجاد شد ✓"); renderDashboard(); }
  catch (e) { toast(e.message); }
}

async function renderCompanySystems(companyId) {
  S.company = companyId;
  const systems = await API.get(`/api/companies/${companyId}/systems`);
  const companies = await API.get("/api/companies");
  const c = companies.find(x => x.id === companyId) || {};
  const add = canWrite() ? `<button class="btn btn-primary btn-sm" onclick="createSystem(${companyId})">+ سامانه جدید</button>` : "";
  S.view = "system";
  root().innerHTML = `<div class="view">
    <div class="crumbs"><a onclick="go('dashboard')">شرکت‌ها</a> › <span>${esc(c.name || "")}</span></div>
    <div class="toolbar"><h2>سامانه‌های ${esc(c.name || "")}</h2>${add}</div>
    <div class="grid-cards">${systems.map(s => `
      <div class="entity-card" onclick="go('system', ${s.id})">
        <div class="ec-title">🗂 ${esc(s.name)}</div>
        <div class="ec-meta"><span class="badge ${s.status}">${SYS_STATUS[s.status]}</span></div>
      </div>`).join("") || `<div class="muted">سامانه‌ای ثبت نشده است.</div>`}</div></div>`;
}

async function createSystem(companyId) {
  const name = prompt("نام سامانه / محصول:");
  if (!name) return;
  try { await API.post("/api/systems", { name, company_id: companyId }); toast("سامانه ایجاد شد ✓"); renderCompanySystems(companyId); }
  catch (e) { toast(e.message); }
}

// ─── all systems ───────────────────────────────────────────────────────────
async function renderSystems() {
  const systems = await API.get("/api/systems");
  const companies = await API.get("/api/companies");
  const cmap = Object.fromEntries(companies.map(c => [c.id, c.name]));
  root().innerHTML = `<div class="view">
    <div class="toolbar"><h2>همه سامانه‌ها</h2>
      <input class="sidebar-search" style="max-width:240px" placeholder="🔍 جستجو..." oninput="filterSysTable(this.value)"/></div>
    <table class="data-table" id="sys-table"><thead><tr>
      <th>نام سامانه</th><th>شرکت</th><th>وضعیت</th><th></th></tr></thead><tbody>
      ${systems.map(s => `<tr data-name="${esc(s.name)}">
        <td>${esc(s.name)}</td><td>${esc(cmap[s.company_id] || "")}</td>
        <td><span class="badge ${s.status}">${SYS_STATUS[s.status]}</span></td>
        <td><button class="nav-link" onclick="go('system', ${s.id})">باز کردن ›</button></td></tr>`).join("")}
    </tbody></table></div>`;
}
function filterSysTable(q) {
  q = q.toLowerCase();
  document.querySelectorAll("#sys-table tbody tr").forEach(tr =>
    tr.style.display = tr.dataset.name.toLowerCase().includes(q) ? "" : "none");
}

// ─── single system: frameworks + documents + status ───────────────────────
async function renderSystem(systemId) {
  const s = await API.get(`/api/systems/${systemId}`);
  const docs = await API.get(`/api/systems/${systemId}/documents`);
  const u = API.user();
  const statusSel = canWrite() ? `
    <select class="select" style="max-width:200px" onchange="changeSysStatus(${s.id}, this.value)">
      ${Object.entries(SYS_STATUS).map(([k, v]) => `<option value="${k}" ${k === s.status ? "selected" : ""}>${v}</option>`).join("")}
    </select>` : `<span class="badge ${s.status}">${SYS_STATUS[s.status]}</span>`;
  const docRows = docs.map(d => `
    <tr><td>${esc(d.title)}</td><td>${esc(d.doc_type)}</td>
      <td>${d.has_file ? `<button class="nav-link" onclick="dlDoc(${d.id},'${esc(d.original_name)}')">⬇ دانلود</button>` : "—"}
          ${u.role === "qa_lead" || u.role === "admin" ? `<button class="nav-link" onclick="editDocText(${d.id})">✎ ویرایش متن</button>` : ""}</td></tr>`).join("")
    || `<tr><td colspan="3" class="muted">سندی بارگذاری نشده است.</td></tr>`;
  const uploadBtn = canWrite() ? `<button class="btn btn-ghost btn-sm" onclick="uploadDoc(${s.id})">⬆ بارگذاری سند Word</button>` : "";
  root().innerHTML = `<div class="view">
    <div class="crumbs"><a onclick="go('dashboard')">شرکت‌ها</a> › <a onclick="renderCompanySystems(${s.company_id})">سامانه‌ها</a> › <span>${esc(s.name)}</span></div>
    <div class="toolbar"><h2>🗂 ${esc(s.name)}</h2>${statusSel}</div>
    <h3 style="font-size:.85rem;margin:1rem 0 .5rem">ارزیابی‌ها</h3>
    <div class="grid-cards">
      <div class="entity-card" onclick="go('assess', {systemId:${s.id}, framework:'trp'})">
        <div class="ec-title">📋 سند TRP</div><div class="ec-meta">گزارش بررسی فنی الزامات امنیتی (۸۲ الزام)</div></div>
      <div class="entity-card" onclick="go('assess', {systemId:${s.id}, framework:'vtr'})">
        <div class="ec-title">🛠 سند VTR</div><div class="ec-meta">گزارش آزمون آسیب‌پذیری (OWASP)</div></div>
    </div>
    <div class="toolbar" style="margin-top:1.5rem"><h2 style="font-size:.9rem">اسناد سامانه (Word)</h2>${uploadBtn}</div>
    <table class="data-table"><thead><tr><th>عنوان</th><th>نوع</th><th></th></tr></thead><tbody>${docRows}</tbody></table>
  </div>`;
}
async function changeSysStatus(id, status) {
  try { await API.patch(`/api/systems/${id}`, { status }); toast("وضعیت به‌روزرسانی شد ✓"); }
  catch (e) { toast(e.message); }
}
function dlDoc(id, name) { API.download(`/api/systems/documents/${id}/download`, name).catch(e => toast(e.message)); }
function uploadDoc(systemId) {
  const inp = document.createElement("input");
  inp.type = "file"; inp.accept = ".docx";
  inp.onchange = async e => {
    const f = e.target.files[0]; if (!f) return;
    const title = prompt("عنوان سند:", f.name.replace(/\.docx$/i, "")) || f.name;
    const doc_type = prompt("نوع سند (st / brp / supporting):", "supporting") || "supporting";
    try { await API.upload(`/api/systems/${systemId}/documents`, f, { title, doc_type }); toast("سند بارگذاری شد ✓"); renderSystem(systemId); }
    catch (err) { toast(err.message); }
  };
  inp.click();
}
async function editDocText(docId) {
  const docs = root();
  const body = prompt("متن سند (قابل ویرایش توسط مسئول کیفیت):");
  if (body === null) return;
  try { await API.patch(`/api/systems/documents/${docId}`, { body_text: body }); toast("متن سند ذخیره شد ✓"); }
  catch (e) { toast(e.message); }
}

// ─── assessment workspace ──────────────────────────────────────────────────
async function openAssessment(systemId, framework) {
  const a = await API.post("/api/assessments", { system_id: systemId, framework });
  S.assess = await API.get(`/api/assessments/${a.id}`);
  S.selected = null; S.filterStatus = "all"; S.filterCat = "all"; S.search = "";
  renderAssessment();
}

function reqStatus(code) { return (S.assess.results[code] || {}).status || "pending"; }
function cats() { return [...new Set(S.assess.requirements.map(r => r.cat))]; }
function filteredReqs() {
  const q = S.search.toLowerCase();
  return S.assess.requirements.filter(r => {
    const mq = !q || r.code.toLowerCase().includes(q) || r.name.includes(q);
    const mc = S.filterCat === "all" || r.cat === S.filterCat;
    const ms = S.filterStatus === "all" || reqStatus(r.code) === S.filterStatus;
    return mq && mc && ms;
  });
}

function renderAssessment() {
  const A = S.assess;
  const sys = A.system;
  const stats = { pass: 0, fail: 0, na: 0, pending: 0 };
  A.requirements.forEach(r => stats[reqStatus(r.code)]++);
  const done = stats.pass + stats.fail + stats.na;
  const pct = Math.round(done / A.requirements.length * 100);
  document.getElementById("hdr-sub").textContent = `${sys.name} · ${A.framework.toUpperCase()} · ${pct}٪`;
  const locked = A.workflow_status === "finalized";

  const wfHtml = WF.map(([k, v]) => `<span class="wf-step ${A.workflow_status === k ? "active" : ""}">${v}</span>`).join("›");
  const nextBtns = wfButtons();

  root().innerHTML = `
  <div class="toolbar" style="padding:.7rem 1.2rem;margin:0;border-bottom:1px solid var(--border);background:var(--surface)">
    <div class="crumbs" style="margin:0"><a onclick="renderCompanySystems(${sys.company_id})">سامانه‌ها</a> › <a onclick="go('system', ${sys.id})">${esc(sys.name)}</a> › <span>${A.framework.toUpperCase()}</span></div>
    <div class="wf-steps" style="flex:1;justify-content:center">${wfHtml}</div>
    <div style="display:flex;gap:6px">
      ${nextBtns}
      <button class="btn btn-ghost btn-sm" onclick="dlReport('report')">📦 دانلود Word</button>
      <button class="btn btn-primary btn-sm" onclick="dlReport('brp')">⚠ دانلود BRP</button>
    </div>
  </div>
  <div class="layout">
    <aside class="sidebar">
      <div class="sidebar-header">
        <input class="sidebar-search" placeholder="🔍 جستجو..." value="${esc(S.search)}" oninput="S.search=this.value;renderReqList()"/>
        <div class="filter-row" id="status-filters" style="margin-top:6px"></div>
        <div class="progress-bar"><div class="progress-fill" style="width:${pct}%"></div></div>
        <div class="header-stats" style="margin-top:6px;display:flex;gap:5px;flex-wrap:wrap">
          ${Object.entries(SCFG).map(([k, c]) => `<span class="stat-chip" style="color:${c.color};border:1px solid ${c.color}55;padding:1px 6px;border-radius:6px;font-size:.6rem">${c.icon} ${stats[k]}</span>`).join("")}
        </div>
      </div>
      <div class="req-list" id="req-list"></div>
    </aside>
    <main class="main" id="main-area" style="overflow:auto;padding:1rem">
      <div class="empty-state"><div class="empty-icon">🔍</div><div class="empty-title">یک الزام انتخاب کنید</div>
        <div class="empty-desc">از لیست، الزامی را برای ارزیابی انتخاب کنید</div></div>
    </main>
    <aside class="hint-col" id="hint-col">
      <div class="hint-card"><div class="hint-card-empty" id="hint-empty">
        <span class="hint-card-empty-icon">💡</span><span class="hint-card-empty-title">راهنمای بند</span>
        <span class="hint-card-empty-sub">روی هر بند کلیک کنید تا راهنمای آن نمایش یابد</span></div></div>
    </aside>
  </div>`;

  const sf = document.getElementById("status-filters");
  sf.innerHTML = [["all", "همه"], ["pending", "بررسی‌نشده"], ["pass", "قبول"], ["fail", "Finding"], ["na", "N/A"]]
    .map(([v, l]) => `<button class="filter-btn ${S.filterStatus === v ? "active" : ""}" onclick="S.filterStatus='${v}';renderAssessment()">${l}</button>`).join("");
  renderReqList();
  if (S.selected) renderReqDetail(S.selected);
  S._locked = locked;
}

function wfButtons() {
  const map = { draft: [["review", "ارسال برای بررسی"]], review: [["approved", "تأیید"], ["correction", "نیاز به اصلاح"]], correction: [["review", "ارسال مجدد"]], approved: [["finalized", "نهایی‌سازی"]] };
  const opts = map[S.assess.workflow_status] || [];
  return opts.map(([t, l]) => `<button class="btn btn-ghost btn-sm" onclick="transition('${t}')">${l}</button>`).join("");
}
async function transition(target) {
  try {
    await API.post(`/api/assessments/${S.assess.id}/transition`, { target });
    S.assess = await API.get(`/api/assessments/${S.assess.id}`);
    toast("وضعیت گردش‌کار تغییر کرد ✓"); renderAssessment();
  } catch (e) { toast(e.message); }
}
function dlReport(kind) {
  const path = `/api/assessments/${S.assess.id}/${kind}`;
  API.download(path, `${kind}.docx`).then(() => toast("فایل Word دانلود شد ✓")).catch(e => toast(e.message));
}

function renderReqList() {
  const grouped = {};
  filteredReqs().forEach(r => { (grouped[r.cat] = grouped[r.cat] || []).push(r); });
  let html = "";
  for (const [cat, reqs] of Object.entries(grouped)) {
    html += `<div class="cat-label">${esc(cat)}</div>`;
    reqs.forEach(r => {
      const st = reqStatus(r.code), c = SCFG[st];
      const res = S.assess.results[r.code] || { items: {} };
      const total = r.items.length;
      const dn = total ? Object.values(res.items || {}).filter(i => i.status && i.status !== "pending").length : (st !== "pending" ? 1 : 0);
      html += `<div class="req-item ${S.selected === r.code ? "active" : ""}" onclick="selectReq('${r.code}')">
        <div class="dot" style="background:${c.color}"></div>
        <div style="flex:1;min-width:0"><div class="req-code">${r.code}</div><div class="req-name">${esc(r.name)}</div></div>
        ${total ? `<div class="item-prog">${dn}/${total}</div>` : ""}</div>`;
    });
  }
  document.getElementById("req-list").innerHTML = html || `<div class="muted" style="padding:1rem;text-align:center">موردی یافت نشد</div>`;
}

function selectReq(code) { S.selected = code; renderReqList(); renderReqDetail(code); clearHint(); }

function renderReqDetail(code) {
  const req = S.assess.requirements.find(r => r.code === code);
  const res = S.assess.results[code] || { status: "pending", description: "", items: {} };
  const locked = S.assess.workflow_status === "finalized";
  const dis = locked ? "disabled" : "";
  const hasBands = req.items.length > 0;
  const st = res.status || "pending", sc = SCFG[st];

  let body = "";
  if (hasBands) {
    body += `<div class="bands-list">` + req.items.map(it => {
      const idata = (res.items || {})[it.index] || { status: "pending", description: "", evidences: [] };
      const ist = idata.status || "pending";
      const evs = (idata.evidences || []).map(e => `<span class="badge role" style="cursor:pointer" onclick="viewEvidence(${e.id},'${esc(e.name)}')">🖼 ${esc(e.name)}</span>`).join(" ");
      const stBtns = ["pass", "fail", "na"].map(k => {
        const c = SCFG[k], active = ist === k;
        return `<button class="item-status-btn" ${dis} style="border-color:${active ? c.color : "var(--border2)"};background:${active ? c.bg : "transparent"};color:${active ? c.color : "var(--text2)"}" onclick="setItem('${code}',${it.index},'${k}')">${c.icon} ${c.label}</button>`;
      }).join("");
      return `<div class="band-card" onclick="showHint('${esc(it.name)}', ${JSON.stringify(it.hint || "").replace(/"/g, "&quot;")})">
        <div class="band-header"><div class="band-num">${it.index + 1}</div>
          <div class="band-title">${esc(it.name)}</div>
          <div class="band-status-wrap" onclick="event.stopPropagation()">${stBtns}</div></div>
        <div class="band-body" onclick="event.stopPropagation()">
          <textarea class="band-textarea" rows="2" ${dis} placeholder="توضیحات این بند..." onchange="setItemDesc('${code}',${it.index},this.value)">${esc(idata.description)}</textarea>
          <div class="band-evidence-row">${evs}
            ${locked ? "" : `<button class="band-upload" onclick="uploadEvidence('${code}',${it.index})"><span>+</span><span>تصویر</span></button>`}</div>
        </div></div>`;
    }).join("") + `</div>`;
  } else {
    const stBtns = ["pass", "fail", "na"].map(k => {
      const c = SCFG[k], active = st === k;
      return `<button class="status-btn" ${dis} style="border-color:${active ? c.color : "var(--border2)"};background:${active ? c.bg : "transparent"};color:${active ? c.color : "var(--text2)"}" onclick="setReqStatus('${code}','${k}')">${c.icon} ${c.label}</button>`;
    }).join("");
    body += `<div><div class="field-label">وضعیت ارزیابی</div><div class="status-btns">${stBtns}</div></div>`;
  }

  // overall / evaluator description with default-text helper
  const defBtn = locked ? "" : `<button class="default-text-btn" onclick="applyDefault('${code}')">درج متن پیش‌فرض بر اساس وضعیت</button>`;
  body += `<div style="margin-top:1rem"><div class="field-label">توضیحات ارزیاب ${defBtn}</div>
    <textarea class="field-textarea" id="req-desc" rows="4" ${dis} placeholder="نتیجه‌گیری، یافته‌ها..." onchange="setReqDesc('${code}',this.value)">${esc(res.description)}</textarea></div>`;

  const badge = hasBands ? `<span class="auto-status-badge" style="color:${sc.color};border:1px solid ${sc.color}55;padding:2px 8px;border-radius:6px;font-size:.65rem">${sc.icon} ${sc.label} (خودکار)</span>` : "";
  document.getElementById("main-area").innerHTML = `
    <div class="card"><div class="card-header"><div style="flex:1">
      <div style="display:flex;gap:8px;align-items:center;margin-bottom:4px"><div class="card-code">${req.code}</div>${badge}</div>
      <div class="card-name">${esc(req.name)}</div><div class="card-cat">${esc(req.cat)}</div></div></div>
      <div class="card-body">${body}</div></div>`;
}

// ─── result mutations ──────────────────────────────────────────────────────
function _ensureRes(code) {
  if (!S.assess.results[code]) S.assess.results[code] = { status: "pending", description: "", items: {} };
  if (!S.assess.results[code].items) S.assess.results[code].items = {};
  return S.assess.results[code];
}
async function setItem(code, index, status) {
  try {
    const r = await API.put(`/api/assessments/${S.assess.id}/requirements/${code}/items/${index}`, { status });
    const res = _ensureRes(code);
    res.items[index] = { ...(res.items[index] || {}), status: r.item_status };
    res.status = r.requirement_status;
    renderReqList(); renderReqDetail(code);
  } catch (e) { toast(e.message); }
}
async function setItemDesc(code, index, val) {
  try {
    await API.put(`/api/assessments/${S.assess.id}/requirements/${code}/items/${index}`, { description: val });
    const res = _ensureRes(code); res.items[index] = { ...(res.items[index] || {}), description: val };
  } catch (e) { toast(e.message); }
}
async function setReqStatus(code, status) {
  try {
    const r = await API.put(`/api/assessments/${S.assess.id}/requirements/${code}`, { status });
    _ensureRes(code).status = r.status; renderReqList(); renderReqDetail(code);
  } catch (e) { toast(e.message); }
}
async function setReqDesc(code, val) {
  try { await API.put(`/api/assessments/${S.assess.id}/requirements/${code}`, { description: val }); _ensureRes(code).description = val; }
  catch (e) { toast(e.message); }
}
async function applyDefault(code) {
  const st = reqStatus(code);
  if (st === "pending") return toast("ابتدا وضعیت را مشخص کنید");
  try {
    const { text } = await API.get(`/api/catalog/${S.assess.framework}/default-text?status=${st}`);
    const ta = document.getElementById("req-desc");
    ta.value = text; setReqDesc(code, text);
  } catch (e) { toast(e.message); }
}
function uploadEvidence(code, index) {
  const inp = document.createElement("input");
  inp.type = "file"; inp.accept = "image/*";
  inp.onchange = async e => {
    const f = e.target.files[0]; if (!f) return;
    try {
      const ev = await API.upload(`/api/assessments/${S.assess.id}/requirements/${code}/evidence?index=${index}`, f);
      const res = _ensureRes(code); res.items[index] = res.items[index] || {};
      res.items[index].evidences = [...(res.items[index].evidences || []), { id: ev.id, name: ev.name }];
      toast("شاهد بارگذاری شد ✓"); renderReqDetail(code);
    } catch (err) { toast(err.message); }
  };
  inp.click();
}
function viewEvidence(id, name) { API.download(`/api/assessments/evidence/${id}`, name).catch(e => toast(e.message)); }

// ─── hint panel ────────────────────────────────────────────────────────────
function showHint(name, hint) {
  const col = document.getElementById("hint-col");
  if (!hint) { col.querySelector(".hint-card").innerHTML = `<div class="hint-card-empty"><span class="hint-card-empty-icon">📋</span><span class="hint-card-empty-title">${esc(name)}</span><span class="hint-card-empty-sub">راهنمایی برای این بند ثبت نشده است</span></div>`; return; }
  col.querySelector(".hint-card").innerHTML = `<div class="hint-card-body" style="display:flex">
    <div class="hint-card-top"><span class="hint-card-icon">💡</span><span class="hint-card-label">راهنمای ارزیابی</span></div>
    <div class="hint-card-band">${esc(name)}</div><div class="hint-card-text">${esc(hint)}</div></div>`;
}
function clearHint() {
  const c = document.getElementById("hint-col");
  if (c) c.querySelector(".hint-card").innerHTML = `<div class="hint-card-empty"><span class="hint-card-empty-icon">💡</span><span class="hint-card-empty-title">راهنمای بند</span><span class="hint-card-empty-sub">روی هر بند کلیک کنید</span></div>`;
}

// ─── admin: users ──────────────────────────────────────────────────────────
async function renderUsers() {
  const users = await API.get("/api/users");
  root().innerHTML = `<div class="view">
    <div class="toolbar"><h2>کاربران</h2><button class="btn btn-primary btn-sm" onclick="createUser()">+ کاربر جدید</button></div>
    <table class="data-table"><thead><tr><th>نام کاربری</th><th>نام</th><th>نقش</th><th>وضعیت</th><th></th></tr></thead><tbody>
    ${users.map(u => `<tr><td>${esc(u.username)}</td><td>${esc(u.full_name)}</td>
      <td><span class="badge role">${ROLE_FA[u.role] || u.role}</span></td>
      <td>${u.is_active ? "فعال" : "غیرفعال"}</td>
      <td><button class="nav-link" onclick="toggleUser(${u.id}, ${!u.is_active})">${u.is_active ? "غیرفعال‌سازی" : "فعال‌سازی"}</button></td></tr>`).join("")}
    </tbody></table></div>`;
}
async function createUser() {
  const username = prompt("نام کاربری (حداقل ۳ کاراکتر):"); if (!username) return;
  const full_name = prompt("نام و نام خانوادگی:") || "";
  const role = prompt("نقش (admin / assessor / reviewer / qa_lead):", "assessor") || "assessor";
  const password = prompt("کلمه عبور (حداقل ۸ کاراکتر):"); if (!password) return;
  try { await API.post("/api/users", { username, full_name, role, password }); toast("کاربر ایجاد شد ✓"); renderUsers(); }
  catch (e) { toast(e.message); }
}
async function toggleUser(id, active) {
  try { await API.patch(`/api/users/${id}`, { is_active: active }); renderUsers(); } catch (e) { toast(e.message); }
}

boot();
