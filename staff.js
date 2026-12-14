// The staff page (staff.html): sign in, see reported problems, move them on and leave a note for the resident.
// The sign-in is kept in this browser tab only (sessionStorage), so closing the tab signs the person out.
// What a signed-in person may read or change is decided by the database rules in supabase/migrations/.
{
const $ = id => document.getElementById(id);
const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
const STORE = "tsw-staff";
const STATUS = Object.fromEntries(TSW.STEPS);
let session = null, me = null, staffNames = {}, reports = [], openId = null, filter = "open";

// ---------- signing in ----------
function save(s) { session = s; if (s) sessionStorage.setItem(STORE, JSON.stringify(s)); else sessionStorage.removeItem(STORE); }
function fromAuth(d) { return {token: d.access_token, refresh: d.refresh_token, expires: d.expires_at || Math.floor(Date.now() / 1000) + (d.expires_in || 3600), uid: d.user && d.user.id}; }
async function refresh() {
  const d = await TSW.call("/auth/v1/token?grant_type=refresh_token",
    {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({refresh_token: session.refresh})});
  save({...fromAuth(d), uid: session.uid});
}
// Every staff request goes through here: it renews the sign-in when it is about to run out, and once more if refused.
async function api(path, opts = {}) {
  if (!session) throw new Error("Signed out");
  try {
    if (session.expires - 60 < Date.now() / 1000) await refresh();
    return await TSW.call(path, opts, session.token);
  } catch (e) {
    if (e.status === 401 || e.code === "PGRST303" || e.code === "refresh_token_not_found") {
      try { await refresh(); return await TSW.call(path, opts, session.token); }
      catch (e2) { showSignin("You were signed out. Sign in again."); throw e2; }
    }
    throw e;
  }
}
const rpc = (name, args) => api("/rest/v1/rpc/" + name, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(args)});

function showSignin(message) {
  save(null); me = null; reports = []; openId = null;
  $("desk").hidden = true; $("signin").hidden = false;
  const e = $("e-login"); e.textContent = message || ""; e.hidden = !message;
}
async function start() {
  const rows = await api("/rest/v1/staff?select=user_id,full_name,role");
  staffNames = Object.fromEntries(rows.map(r => [r.user_id, r.full_name]));
  me = rows.find(r => r.user_id === session.uid);
  if (!me) {
    try { await TSW.call("/auth/v1/logout", {method: "POST"}, session.token); } catch (e) {}
    showSignin("This account is not on the staff list. Ask the website administrator to add you.");
    return;
  }
  $("who").textContent = me.full_name + " · " + me.role;
  $("signin").hidden = true; $("desk").hidden = false;
  await load();
}
$("loginform").addEventListener("submit", async e => {
  e.preventDefault();
  const b = e.target.querySelector("button"), err = $("e-login");
  err.hidden = true; b.disabled = true; b.textContent = "Signing in…";
  try {
    const d = await TSW.call("/auth/v1/token?grant_type=password",
      {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({email: $("em").value.trim(), password: $("pw").value})});
    save(fromAuth(d)); $("pw").value = "";
    await start();
  } catch (x) {
    err.textContent = x.status === 400 ? "Wrong email or password." : x.message; err.hidden = false;
  } finally { b.disabled = false; b.textContent = "Sign in"; }
});
$("signout").addEventListener("click", async () => {
  try { await TSW.call("/auth/v1/logout", {method: "POST"}, session.token); } catch (e) {}
  showSignin(); $("em").focus();
});

// ---------- the list ----------
async function load() {
  $("st-msg").textContent = "Loading reports…";
  try {
    reports = await api("/rest/v1/reports?select=id,ref,kind,town,location,phone,name,details,photo_path,status,created_at,updated_at&order=created_at.desc&limit=500");
    $("st-msg").textContent = "";
    draw();
    if (openId && reports.some(r => r.id === openId)) await openReport(openId, false);
  } catch (x) { $("st-msg").textContent = "Could not load the reports: " + x.message; }
}
const phoneOut = p => p.startsWith("+27") ? "0" + p.slice(3) : p;
const phoneShow = p => { const d = phoneOut(p); return d.slice(0, 3) + " " + d.slice(3, 6) + " " + d.slice(6); };
function shown() {
  const q = $("q").value.trim().toLowerCase(), k = $("fk").value, t = $("ft").value;
  return reports.filter(r =>
    (filter === "all" || (filter === "open" ? r.status !== "resolved" : r.status === filter)) &&
    (!k || r.kind === k) && (!t || r.town === t) &&
    (!q || [r.ref, r.location, r.name || "", phoneOut(r.phone), r.details || ""].some(v => v.toLowerCase().includes(q.replace(/\s/g, "")) || v.toLowerCase().includes(q))));
}
function draw() {
  const count = s => reports.filter(r => s === "all" ? true : s === "open" ? r.status !== "resolved" : r.status === s).length;
  document.querySelectorAll("[data-f]").forEach(b => {
    b.setAttribute("aria-pressed", b.dataset.f === filter);
    b.querySelector("span").textContent = count(b.dataset.f);
  });
  const rows = shown(), body = $("rows");
  body.replaceChildren();
  rows.forEach(r => {
    const tr = el("tr"); if (r.id === openId) tr.className = "on";
    const open = el("button", "st-ref", r.ref); open.type = "button"; open.addEventListener("click", () => openReport(r.id, true));
    const c1 = el("td"); c1.append(open);
    const c2 = el("td", null, TSW.when(r.created_at)); c2.dataset.l = "Received";
    const c3 = el("td", null, TSW.KINDS[r.kind] || r.kind); c3.dataset.l = "Problem";
    const c4 = el("td", null, r.location + ", " + r.town); c4.dataset.l = "Where";
    const c5 = el("td"); c5.append(el("span", "st-badge s-" + r.status, STATUS[r.status]));
    tr.append(c1, c2, c3, c4, c5); body.append(tr);
  });
  $("st-empty").hidden = rows.length > 0;
  $("st-empty").textContent = reports.length ? "No reports match these filters." : "No reports yet. They appear here as soon as residents send them.";
}
document.querySelectorAll("[data-f]").forEach(b => b.addEventListener("click", () => { filter = b.dataset.f; draw(); }));
["q", "fk", "ft"].forEach(id => $(id).addEventListener("input", draw));
$("reload").addEventListener("click", load);
document.addEventListener("visibilitychange", () => { if (!document.hidden && me) load(); });

// ---------- one report ----------
async function openReport(id, scroll) {
  openId = id; draw();
  const r = reports.find(x => x.id === id), d = $("detail");
  d.hidden = false; d.replaceChildren(el("p", "fine", "Loading…"));
  let updates = [], photo = null;
  try {
    updates = await api("/rest/v1/report_updates?select=status,note,created_at,created_by&report_id=eq." + id + "&order=created_at.asc,id.asc");
    if (r.photo_path) {
      const s = await api("/storage/v1/object/sign/report-photos/" + r.photo_path,
        {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({expiresIn: 900})});
      photo = TSW.URL + "/storage/v1" + (s.signedURL || s.signedUrl);
    }
  } catch (x) { d.replaceChildren(el("p", "rp-err", "Could not open this report: " + x.message)); return; }
  if (openId !== id) return;

  const back = el("button", "st-back", "Back to the list"); back.type = "button";
  back.addEventListener("click", () => { d.hidden = true; openId = null; draw(); $("rows").querySelector("button")?.focus(); });
  const h = el("h2", null, r.ref); h.tabIndex = -1;
  const sub = el("p", "st-sub"); sub.append(el("span", "st-badge s-" + r.status, STATUS[r.status]), document.createTextNode(" " + (TSW.KINDS[r.kind] || r.kind)));

  const dl = el("dl", "st-facts");
  const add = (k, v) => { dl.append(el("dt", null, k)); const dd = el("dd"); typeof v === "string" ? dd.textContent = v : dd.append(v); dl.append(dd); };
  add("Received", TSW.when(r.created_at));
  add("Where", r.location + ", " + r.town);
  const tel = el("a", null, phoneShow(r.phone)); tel.href = "tel:" + phoneOut(r.phone); add("Phone", tel);
  add("Name", r.name || "Not given");
  add("What is wrong", r.details || "Nothing added");
  if (photo) {
    const a = el("a", "st-photo"); a.href = photo; a.target = "_blank"; a.rel = "noopener";
    const img = el("img"); img.src = photo; img.alt = "Photo sent with " + r.ref; a.append(img, el("span", null, "Open full size"));
    add("Photo", a);
  }

  const hist = el("ol", "st-hist");
  updates.slice().reverse().forEach(u => {
    const li = el("li"); li.append(el("b", null, STATUS[u.status]), el("small", null, TSW.when(u.created_at) + " · " + (u.created_by ? staffNames[u.created_by] || "Staff" : "Resident sent the report")));
    if (u.note) li.append(el("p", null, u.note));
    hist.append(li);
  });

  const form = el("form", "f st-upd");
  const lab1 = el("label", null, "Status"); lab1.htmlFor = "us";
  const sel = el("select"); sel.id = "us";
  TSW.STEPS.forEach(([k, l]) => { const o = el("option", null, l); o.value = k; o.selected = k === r.status; sel.append(o); });
  const lab2 = el("label", null, "Note for the resident (optional)"); lab2.htmlFor = "un";
  const hint = el("p", "rp-hint", "Shown on Track my report. Don't add names or phone numbers."); hint.id = "un-h";
  const ta = el("textarea"); ta.id = "un"; ta.maxLength = 500; ta.setAttribute("aria-describedby", "un-h");
  const msg = el("p", "st-saved"); msg.setAttribute("role", "status");
  const btn = el("button", "btn", "Save"); btn.type = "submit";
  form.append(lab1, sel, lab2, hint, ta, btn, msg);
  form.addEventListener("submit", async e => {
    e.preventDefault();
    if (sel.value === r.status && !ta.value.trim()) { msg.textContent = "Choose a new status or write a note."; return; }
    btn.disabled = true; btn.textContent = "Saving…"; msg.textContent = "";
    try {
      await rpc("set_report_status", {p_report_id: id, p_status: sel.value, p_note: ta.value.trim() || null});
      await load(); $("detail").querySelector(".st-saved").textContent = "Saved. The resident sees it on Track my report.";
    } catch (x) { msg.textContent = "Not saved: " + x.message; btn.disabled = false; btn.textContent = "Save"; }
  });

  d.replaceChildren(back, h, sub, dl, el("h3", null, "Update this report"), form, el("h3", null, "History"), hist);
  if (scroll) { h.focus({preventScroll: true}); if (innerWidth < 1000) scrollTo({top: Math.max(0, d.getBoundingClientRect().top + scrollY - 20)}); }
}

// ---------- start ----------
try { session = JSON.parse(sessionStorage.getItem(STORE)); } catch (e) {}
if (session && session.token) start().catch(() => showSignin("Sign in again.")); else showSignin();
}
