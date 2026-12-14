// Browser tests for Report a problem and Track my report.
// The reports test system is faked: every request to it is answered here, so nothing is sent anywhere.
// Run: node --test tests/*.test.mjs  (needs Playwright)
import {test, before, after} from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import {readFile} from "node:fs/promises";
import {extname, join, normalize} from "node:path";
import {fileURLToPath} from "node:url";
import {createRequire} from "node:module";
// Loaded with require so a Playwright installed for the whole machine is found too.
const {chromium} = createRequire(import.meta.url)("playwright");

const ROOT = fileURLToPath(new URL("..", import.meta.url));
const TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".png": "image/png", ".jpg": "image/jpeg", ".woff2": "font/woff2", ".svg": "image/svg+xml"};
const PNG = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAACgAAAAoCAIAAAADnC86AAAAMElEQVR4nO3NQQkAAAgEsItjRCMayxKCn8H+y3S9iFgsFovFYrFYLBaLxWKxWHxnAWGqynkYKHwWAAAAAElFTkSuQmCC", "base64");
let server, base, browser;

before(async () => {
  server = http.createServer(async (req, res) => {
    const path = normalize(decodeURIComponent(new URL(req.url, "http://x").pathname)).replace(/^\/+/, "") || "index.html";
    try { const body = await readFile(join(ROOT, path)); res.writeHead(200, {"Content-Type": TYPES[extname(path)] || "application/octet-stream"}); res.end(body); }
    catch { res.writeHead(404); res.end(); }
  });
  await new Promise(r => server.listen(0, "127.0.0.1", r));
  base = `http://127.0.0.1:${server.address().port}/`;
  browser = await chromium.launch();
});
after(async () => { await browser?.close(); server?.close(); });

// A fake reports system. `calls` records what the page sent.
function fake(page, opts = {}) {
  const calls = [];
  const json = (route, body, status = 200) => route.fulfill({status, contentType: "application/json", body: body === undefined ? "" : JSON.stringify(body)});
  page.route("https://guqtzsguojmpqfllbvgy.supabase.co/**", async route => {
    const req = route.request(), url = new URL(req.url()), p = url.pathname, h = req.headers();
    const call = {method: req.method(), path: p, search: url.search, apikey: h.apikey, auth: h.authorization, type: h["content-type"]};
    try { call.body = req.postDataJSON(); } catch { call.body = null; }
    calls.push(call);
    if (opts.offline) return route.abort("internetdisconnected");
    if (p === "/rest/v1/rpc/submit_report") {
      if (opts.submitError) return json(route, opts.submitError, 400);
      return json(route, {ref: "TSW-2026-00007", created_at: "2026-12-14T10:00:00Z"});
    }
    if (p.startsWith("/storage/v1/object/report-photos/")) return opts.photoFails ? json(route, {message: "nope"}, 500) : json(route, {Key: "report-photos/x"});
    if (p === "/rest/v1/rpc/track_report") return json(route, (opts.track || {})[call.body.p_ref] ?? null);
    return json(route, {message: "unexpected"}, 404);
  });
  return calls;
}
async function open(path, opts, viewport = {width: 1280, height: 900}) {
  const page = await browser.newPage({viewport});
  const errors = []; page.on("pageerror", e => errors.push(e.message));
  const calls = fake(page, opts);
  await page.goto(base + path);
  return {page, calls, errors};
}
async function fillReport(page) {
  await page.locator(".rp-kind", {hasText: "Streetlight"}).click();
  await page.selectOption("#w", "Ottosdal");
  await page.fill("#loc", "12 Church Street");
  await page.fill("#ph", "082 123 4567");
  await page.fill("#nm", "Lerato");
  await page.fill("#msg", "Off for a week");
}

test("a report is sent with its photo, and the reference number is shown and tracked", async () => {
  const {page, calls, errors} = await open("report.html", {track: {"TSW-2026-00007": {ref: "TSW-2026-00007", kind: "streetlight", town: "Ottosdal", status: "logged",
    created_at: "2026-12-14T10:00:00Z", updated_at: "2026-12-14T10:00:00Z", updates: [{status: "logged", note: null, at: "2026-12-14T10:00:00Z"}]}}});
  await page.click(".rp-btn");
  assert.equal(await page.isVisible("#e-kind"), true, "asks for the problem");
  assert.equal(calls.length, 0, "nothing sent while the form is incomplete");
  await fillReport(page);
  await page.setInputFiles("#pic", {name: "pothole.png", mimeType: "image/png", buffer: PNG});
  await page.click(".rp-btn");
  await page.waitForSelector("#rp-done:not([hidden])");
  const up = calls.find(c => c.path.startsWith("/storage/"));
  assert.match(up.path, /^\/storage\/v1\/object\/report-photos\/[0-9a-f-]{36}\/photo\.jpg$/);
  assert.equal(up.type, "image/jpeg", "the photo is redrawn as a JPEG");
  const sent = calls.find(c => c.path === "/rest/v1/rpc/submit_report");
  assert.deepEqual({...sent.body, p_photo_path: "x"}, {p_kind: "streetlight", p_town: "Ottosdal", p_location: "12 Church Street", p_phone: "082 123 4567",
    p_name: "Lerato", p_details: "Off for a week", p_photo_path: "x"});
  assert.equal(sent.body.p_photo_path, up.path.replace("/storage/v1/object/report-photos/", ""));
  for (const c of calls) { assert.equal(c.apikey, "sb_publishable_Dw_zl6lxi0IHP25TUIocAQ_wxFSlkjY"); assert.equal(c.auth, undefined); }
  assert.equal(await page.textContent("#rp-ref"), "TSW-2026-00007");
  assert.equal(await page.textContent("#rp-phone"), "082 *** **67");
  assert.equal(await page.isVisible("#rp-photonote"), false);
  await page.click("#rp-track");
  await page.waitForSelector(".trk");
  assert.match(await page.textContent(".trk h3"), /TSW-2026-00007: Streetlight/);
  assert.equal(await page.locator(".timeline li.done").count(), 1);
  assert.equal(await page.getAttribute(".timeline li.now", "aria-current"), "step");
  assert.deepEqual(errors, []);
  await page.close();
});

test("if the photo will not upload, the report still goes without it", async () => {
  const {page, calls} = await open("report.html", {photoFails: true});
  await fillReport(page);
  await page.setInputFiles("#pic", {name: "p.png", mimeType: "image/png", buffer: PNG});
  await page.click(".rp-btn");
  await page.waitForSelector("#rp-done:not([hidden])");
  assert.equal(calls.find(c => c.path === "/rest/v1/rpc/submit_report").body.p_photo_path, null);
  assert.equal(await page.isVisible("#rp-photonote"), true);
  await page.close();
});

test("the server's objection is shown at the field it is about", async () => {
  const {page} = await open("report.html", {submitError: {code: "22023", message: "Say where the problem is", hint: "location"}});
  await fillReport(page);
  await page.click(".rp-btn");
  await page.waitForSelector("#e-loc:not([hidden])");
  assert.equal(await page.textContent("#e-loc"), "Say where the problem is");
  assert.equal(await page.evaluate(() => document.activeElement.id), "loc");
  assert.equal(await page.isVisible("#rp-done"), false);
  assert.equal(await page.textContent(".rp-btn"), "Send report");
  await page.close();
});

test("with no connection the resident is told, and can try again", async () => {
  const {page} = await open("report.html", {offline: true});
  await fillReport(page);
  await page.click(".rp-btn");
  await page.waitForSelector("#e-send:not([hidden])");
  assert.match(await page.textContent("#e-send"), /No connection.*053 948 0900/);
  assert.equal(await page.isEnabled(".rp-btn"), true);
  await page.close();
});

test("tracking: an unknown number, and staff notes shown as plain text", async () => {
  const note = '<img src=x onerror="window.hit=1">The team is on site';
  const {page, errors} = await open("report.html#track", {track: {"TSW-2026-00003": {ref: "TSW-2026-00003", kind: "road", town: "Sanieshof", status: "in_progress",
    created_at: "2026-12-10T08:00:00Z", updated_at: "2026-12-12T08:00:00Z", updates: [
      {status: "logged", note: null, at: "2026-12-10T08:00:00Z"}, {status: "assigned", note: "Roads team", at: "2026-12-11T08:00:00Z"},
      {status: "in_progress", note, at: "2026-12-12T08:00:00Z"}]}}});
  await page.fill("#ref", "TSW-2026-99999"); await page.click("#trackform button");
  await page.waitForSelector(".trk");
  assert.equal(await page.textContent(".trk h3"), "No report with that number");
  await page.fill("#ref", " tsw-2026-00003 "); await page.click("#trackform button");
  await page.waitForSelector(".trk-notes");
  assert.equal(await page.locator(".timeline li.done").count(), 3);
  assert.equal(await page.locator(".trk-notes li").count(), 2);
  assert.equal(await page.textContent(".trk-notes li:first-child span"), note, "newest note first, as text");
  assert.equal(await page.evaluate(() => window.hit), undefined);
  assert.deepEqual(errors, []);
  await page.close();
});
