// Connects Report a problem, Track my report and the staff page to the reports test system (a Supabase project).
// The key below is a publishable key, made to sit in a web page: on its own it can only send a report,
// add its photo, and look a report up by its reference number. Reading the reports needs a staff sign-in.
// The database rules that enforce this are in supabase/migrations/.
window.TSW = (() => {
  const URL = "https://guqtzsguojmpqfllbvgy.supabase.co";
  const KEY = "sb_publishable_Dw_zl6lxi0IHP25TUIocAQ_wxFSlkjY";
  const KINDS = {electricity:"Electricity", streetlight:"Streetlight", road:"Pothole or road", water:"Water or sewer",
    refuse:"Refuse", account:"Account query", other:"Something else"};
  const STEPS = [["logged","Logged"],["assigned","Assigned"],["in_progress","In progress"],["resolved","Resolved"]];

  // One request, given up after 25 seconds. A failed one throws an Error whose message can be shown to the person,
  // with .hint naming the field it is about (phone, location, kind, town, photo, limit) when the server says so.
  async function call(path, opts = {}, token) {
    const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 25000);
    const headers = {apikey: KEY, ...(opts.headers || {})};
    if (token) headers.Authorization = "Bearer " + token;
    let res;
    try { res = await fetch(URL + path, {...opts, headers, signal: ctl.signal}); }
    catch (e) { throw Object.assign(new Error("No connection. Check your signal and try again."), {offline: true}); }
    finally { clearTimeout(timer); }
    const text = await res.text();
    let body = null; try { body = text ? JSON.parse(text) : null; } catch (e) {}
    if (!res.ok) {
      const msg = body && (body.message || body.msg || body.error_description) || "Something went wrong. Try again.";
      throw Object.assign(new Error(msg), {status: res.status, hint: body && body.hint, code: body && (body.code || body.error_code)});
    }
    return body;
  }
  const rpc = (name, args, token) => call("/rest/v1/rpc/" + name,
    {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(args)}, token);

  const uuid = () => crypto.randomUUID ? crypto.randomUUID() :
    "10000000-1000-4000-8000-100000000000".replace(/[018]/g, c => (c ^ crypto.getRandomValues(new Uint8Array(1))[0] & 15 >> c / 4).toString(16));

  // Photos are redrawn as a JPEG no wider or taller than 1600 pixels before they are sent. That keeps them small on
  // a slow connection, and drops the hidden details a phone stores in a photo, such as where it was taken.
  async function shrink(file) {
    try {
      const bmp = await createImageBitmap(file, {imageOrientation: "from-image"});
      const s = Math.min(1, 1600 / Math.max(bmp.width, bmp.height));
      const c = document.createElement("canvas");
      c.width = Math.round(bmp.width * s); c.height = Math.round(bmp.height * s);
      c.getContext("2d").drawImage(bmp, 0, 0, c.width, c.height);
      const blob = await new Promise(r => c.toBlob(r, "image/jpeg", 0.82));
      if (blob) return {blob, ext: "jpg", type: "image/jpeg"};
    } catch (e) {}
    const ext = {"image/jpeg":"jpg","image/png":"png","image/webp":"webp","image/heic":"heic","image/heif":"heif"}[file.type];
    if (ext && file.size <= 5242880) return {blob: file, ext, type: file.type};
    return null;
  }
  async function uploadPhoto(file) {
    const p = await shrink(file);
    if (!p) throw new Error("photo");
    const path = uuid() + "/photo." + p.ext;
    await call("/storage/v1/object/report-photos/" + path,
      {method: "POST", headers: {"Content-Type": p.type, "x-upsert": "false", "cache-control": "3600"}, body: p.blob});
    return path;
  }

  // Sends a report. If the photo will not upload, the report still goes, without it, and photoFailed says so.
  async function send(r) {
    let path = null, photoFailed = false;
    if (r.photo) { try { path = await uploadPhoto(r.photo); } catch (e) { if (e.offline) throw e; photoFailed = true; } }
    const args = {p_kind: r.kind, p_town: r.town, p_location: r.location, p_phone: r.phone,
      p_name: r.name || null, p_details: r.details || null, p_photo_path: path};
    let out;
    try { out = await rpc("submit_report", args); }
    catch (e) {
      if (e.hint !== "photo") throw e;
      out = await rpc("submit_report", {...args, p_photo_path: null}); photoFailed = true;
    }
    return {...out, photoFailed};
  }
  const track = ref => rpc("track_report", {p_ref: ref});

  const when = iso => new Date(iso).toLocaleString("en-ZA", {day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit"});

  return {URL, KEY, KINDS, STEPS, call, rpc, send, track, when};
})();
