// ─── API client (token-based) ─────────────────────────────────────────────
const API = {
  base: "",
  token() { return localStorage.getItem("trp_token") || ""; },
  setToken(t) { localStorage.setItem("trp_token", t); },
  setUser(u) { localStorage.setItem("trp_user", JSON.stringify(u)); },
  user() { try { return JSON.parse(localStorage.getItem("trp_user") || "{}"); } catch { return {}; } },
  clear() { localStorage.removeItem("trp_token"); localStorage.removeItem("trp_user"); },

  async _req(method, path, { json, form, raw } = {}) {
    const headers = {};
    const tok = this.token();
    if (tok) headers["Authorization"] = "Bearer " + tok;
    let body;
    if (json !== undefined) { headers["Content-Type"] = "application/json"; body = JSON.stringify(json); }
    else if (form) { body = form; }                       // FormData / URLSearchParams
    const res = await fetch(this.base + path, { method, headers, body });
    if (res.status === 401) { API.clear(); location.reload(); throw new Error("unauthorized"); }
    if (raw) return res;
    let data = null;
    const ct = res.headers.get("content-type") || "";
    if (ct.includes("application/json")) data = await res.json();
    if (!res.ok) {
      const msg = (data && data.detail) ? (Array.isArray(data.detail) ? data.detail.map(d => d.msg).join("، ") : data.detail) : `خطا (${res.status})`;
      throw new Error(msg);
    }
    return data;
  },
  get(p) { return this._req("GET", p); },
  post(p, json) { return this._req("POST", p, { json }); },
  put(p, json) { return this._req("PUT", p, { json }); },
  patch(p, json) { return this._req("PATCH", p, { json }); },
  del(p) { return this._req("DELETE", p, { raw: true }); },

  async login(username, password) {
    const form = new URLSearchParams({ username, password });
    const res = await fetch(this.base + "/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: form,
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "ورود ناموفق بود");
    return data;
  },

  async upload(path, file, fields = {}) {
    const fd = new FormData();
    fd.append("file", file);
    Object.entries(fields).forEach(([k, v]) => fd.append(k, v));
    return this._req("POST", path, { form: fd });
  },

  // authenticated file download → triggers browser save
  async download(path, fallbackName) {
    const res = await this._req("GET", path, { raw: true });
    if (!res.ok) throw new Error("دانلود ناموفق بود");
    const blob = await res.blob();
    let name = fallbackName;
    const cd = res.headers.get("content-disposition") || "";
    const m = cd.match(/filename\*=UTF-8''([^;]+)/);
    if (m) name = decodeURIComponent(m[1]);
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = name; a.click();
    URL.revokeObjectURL(url);
  },
};
