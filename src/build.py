# Builds every page from one shared header and footer. Run: python3 src/build.py
import hashlib, json, re
from pathlib import Path
from urllib.parse import quote as _q, unquote as _unq
from html import escape as _h
ROOT = Path(__file__).resolve().parent.parent
# Pages link the stylesheet and scripts with a short fingerprint of each file (styles.css?v=...). When a file
# changes, so does its link, and browsers fetch the new copy at once instead of a copy they saved earlier.
ASSET_V = {n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest()[:10] for n in ("styles.css","docs.js","services.js")}
def versioned(html):
    for n, v in ASSET_V.items():
        html = html.replace(f'href="{n}"', f'href="{n}?v={v}"').replace(f'src="{n}"', f'src="{n}?v={v}"')
    return html

NAV = [("index.html","Home"),("services.html","Services"),("report.html","Report"),("documents.html","Documents"),("supply-chain.html","Supply Chain"),("council.html","Council"),("directorates.html","Directorates"),("vacancies.html","Vacancies"),
       ("news.html","News"),("contact.html","Contact")]
# The Documents menu item drops down to every document category (read from docs.js so it never goes stale).
_DOCS_JS = (Path(__file__).resolve().parent.parent / "docs.js").read_text()
_counts = {}
for _c in re.findall(r'c:"([^"]+)"', _DOCS_JS): _counts[_c] = _counts.get(_c, 0) + 1
DOC_CATS = sorted(_counts)
_enc = lambda c: c.replace("&","%26").replace(" ","%20")
DROPDOWNS = {
 "documents.html": ("dd-docs",
   [("documents.html","All documents","",' data-cat=""',False)] +
   [("documents.html?cat="+_enc(c), c.replace("&","&amp;"), "", f' data-cat="{c.replace("&","&amp;")}"', c=="Tenders") for c in DOC_CATS if c!="Vacancies"]),
 "services.html": ("dd-services", [
   ("services.html#report","Report a problem","Power, streetlights, potholes, refuse, leaks",' data-anchor="report"',False,"megaphone"),
   ("services.html#pay","Accounts &amp; payments","Tariffs, billing, indigent support, clearance",' data-anchor="pay"',False,"card"),
   ("services.html#property","Property &amp; land","Valuation rolls, objections, building plans",' data-anchor="property"',False,"home"),
   ("services.html#business","Business &amp; work","Tenders, suppliers, vacancies, SMME support",' data-anchor="business"',False,"case"),
   ("services.html#community","Community","Refuse days, cemeteries, libraries, halls",' data-anchor="community"',False,"people"),
   ("services.html#council-g","Council &amp; participation","Councillors, IDP, notices by SMS or email",' data-anchor="council-g"',False,"civic"),
   ("services.html","All services","Search or browse every service",' data-anchor=""',True,"search")]),
 "report.html": ("dd-report", [
   ("report.html#report","Report a problem","Power, streetlights, potholes, leaks, refuse",' data-hash="report"',False,"megaphone"),
   ("report.html#track","Track my report","Follow progress with your SMS reference",' data-hash="track"',False,"track")]),
 "contact.html": ("dd-contact", [
   ("contact.html#visit","Visit us","Head office address, phone and hours",' data-hash="visit"',False),
   ("contact.html#questions","Common questions","Quick answers before you call",' data-hash="questions"',False),
   ("contact.html#subscribe","Get notices","Outages and meetings by SMS or email",' data-hash="subscribe"',False)]),
 "directorates.html": ("dd-dirs", [
   ("directorates.html#mm","Municipal Manager's office","Planning, performance, economic development",' data-hash="mm"',False),
   ("directorates.html#corporate","Corporate Services","Administration, human resources, records",' data-hash="corporate"',False),
   ("directorates.html#community","Community Services","Refuse, parks, cemeteries, libraries, traffic",' data-hash="community"',False),
   ("directorates.html#finance","Finance","Accounts, rates, budget, supply chain",' data-hash="finance"',False),
   ("directorates.html#technical","Technical Services","Roads, electricity, building control, projects",' data-hash="technical"',False),
   ("directorates.html#council-offices","Offices of Council","Mayor, Speaker and MPAC support staff",' data-hash="council-offices"',True)]),
 "supply-chain.html": ("dd-scm", [(f"supply-chain.html#{k}",l,"",f' data-hash="{k}"',k=="register") for k,l in
   [("tenders","Open tenders"),("tender-results","Tender results"),("quotations","Open quotations"),("quotation-results","Quotation results"),("register","Supplier registration"),("plan","Procurement plan"),("policies","SCM policies")]]),
 "council.html": ("dd-council", [
   ("council.html#leadership","Leadership","Mayor, Speaker and office-bearers",' data-hash="leadership"',False),
   ("council.html#wards","Wards","The 15 wards and their councillors",' data-hash="wards"',False),
   ("council.html#year","The year in Council","Budget, IDP and when to have your say",' data-hash="year"',False)]),
}

# Flat solid glyphs (24x24, currentColor). Cut-outs use fill-rule evenodd so they work on any background.
STROKE = '<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{}</g>'
PYLON = STROKE.format('<path d="M6.5 22 10.5 3h3l4 19"/><path d="M4 7.5h16M5.5 11.5h13"/><path d="M8.3 13.5 17.1 20M15.7 13.5 6.9 20"/><path d="M4.5 7.5V10M19.5 7.5V10M6 11.5v2M18 11.5v2"/>')
TAP = '<path d="M4 3h6a1 1 0 0 1 0 2H8v1h.5A1.5 1.5 0 0 1 10 7.5V8h5a4.5 4.5 0 0 1 4.5 4.5v1a.8.8 0 0 1-.8.8h-2.4a.8.8 0 0 1-.8-.8v-1A1.3 1.3 0 0 0 14.2 11H10v9.5h1.5a1 1 0 0 1 0 2h-8a1 1 0 0 1 0-2H5v-13A1.5 1.5 0 0 1 6.5 6H6V5H4a1 1 0 0 1 0-2zM17.5 15.8s-2 2.4-2 3.7a2 2 0 0 0 4 0c0-1.3-2-3.7-2-3.7z"/>'
CIVIC = '<path d="M12 1.8 21.8 7.6a.6.6 0 0 1-.3 1.1h-19a.6.6 0 0 1-.3-1.1zM3 9.6h18v2H3zM4.4 12.6h2.2v6.2H4.4zM8.8 12.6H11v6.2H8.8zM13 12.6h2.2v6.2H13zM17.4 12.6h2.2v6.2h-2.2zM2.6 19.6h18.8v1.4H2.6zM1.6 21.6h20.8V23H1.6z"/>'
ICON = {
 "camera":'<path d="M9 3 7.2 5H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-3.2L15 3H9zm3 15a5 5 0 1 1 0-10 5 5 0 0 1 0 10zm0-2a3 3 0 1 0 0-6 3 3 0 0 0 0 6z"/>',
 "flame":'<path d="M12 2c1 4 6 6.5 6 12.5a6 6 0 0 1-12 0c0-3 1.6-5 3-6.3.2 1.8 1 3 2.2 3.5C10.6 9 11 5 12 2zM12 13c.8 1.3 2.5 2.2 2.5 3.8a2.5 2.5 0 0 1-5 0c0-1.6 1.7-2.5 2.5-3.8z"/>',
 "shield":'<path d="M12 2l8 3v6c0 5-3.4 9.3-8 11-4.6-1.7-8-6-8-11V5zM12 4.2v15.6c3.4-1.5 6-5 6-8.8V6.4z"/>',
 "ambulance":'<path d="M2 7a1 1 0 0 1 1-1h11v9H2zM15 9h3.5l3.5 4v2h-7zM7 7.5h2v2h2v2H9v2H7v-2H5v-2h2zM16.2 10h1.8l2 2.5h-3.8zM4 17.5a2 2 0 1 0 4 0a2 2 0 1 0-4 0zM15 17.5a2 2 0 1 0 4 0a2 2 0 1 0-4 0z"/>',
 "bolt": PYLON,
 "card":'<path d="M4 4.5h16a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-11a2 2 0 0 1 2-2zM2 8.3h20v2.6H2zM5 14.6h5.5v1.8H5z"/>',
 "heart":'<path d="M12 12.8S6.6 9.6 6.6 6.1A2.9 2.9 0 0 1 12 4.6a2.9 2.9 0 0 1 5.4 1.5c0 3.5-5.4 6.7-5.4 6.7z"/><path d="M1.5 15h3.3l3.5-1.3a2.6 2.6 0 0 1 1.9 0l3.9 1.6a1.3 1.3 0 0 1-.9 2.5L10 17l-.4 1.1 3.6 1.1a2 2 0 0 0 1.8-.3l5.1-3.6a1.4 1.4 0 0 1 1.8 2.1l-5.5 5a3 3 0 0 1-2.8.7l-8.2-2.2H1.5z"/>',
 "home":'<path d="M12 2.3l10 8.1a.8.8 0 0 1-.5 1.4H20v9.2a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-9.2H2.5a.8.8 0 0 1-.5-1.4zM10 14.5h4V22h-4z"/>',
 "doc":'<path d="M6 2h8.5L20 7.5V21a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1zM14 2v6h6zM8 12h8v1.7H8zM8 16h5.5v1.7H8z"/>',
 "case":'<path d="M9 2.8h6a1.6 1.6 0 0 1 1.6 1.6V6h-2.2V5H9.6v1H7.4V4.4A1.6 1.6 0 0 1 9 2.8z"/><path d="M3.6 6.6h16.8A1.6 1.6 0 0 1 22 8.2v10.9a1.6 1.6 0 0 1-1.6 1.6H3.6A1.6 1.6 0 0 1 2 19.1V8.2a1.6 1.6 0 0 1 1.6-1.6zM2 12.4h20v1.5H2z"/>',
 "lamp": STROKE.format('<path d="M6.5 22V7a4 4 0 0 1 4-4h4"/><path d="M3.5 22h6"/>') + '<path d="M13.4 2h7.4a.7.7 0 0 1 .6 1l-2 4.4h-4.6l-2-4.4a.7.7 0 0 1 .6-1zM17.1 9l1.2 2.6h-2.4z"/>',
 "road":'<path d="M8.6 2h6.8l6.1 20h-19zM11.3 4h1.4v3.2h-1.3zM11.1 10.2h1.8v3.6h-1.8zM10.9 16.8h2.2v3.6h-2.2z"/>',
 "drop": TAP,
 "bin":'<path d="M9 1.8h6a1 1 0 0 1 0 2H9a1 1 0 0 1 0-2zM4.3 4.6h15.4a1 1 0 0 1 1 1v1.6a1 1 0 0 1-1 1H4.3a1 1 0 0 1-1-1V5.6a1 1 0 0 1 1-1zM5 9.2h14l-1.1 10.1a2.6 2.6 0 0 0-4 2.4H7.8a1.6 1.6 0 0 1-1.6-1.4zM8 11.6h8v1.7H8z"/><circle cx="16.6" cy="20.4" r="2"/>',
 "chat":'<path d="M12 3c5 0 9 3.4 9 7.6s-4 7.6-9 7.6c-1 0-2-.1-2.9-.4L4 20.4l1.4-4.3C4 14.7 3 12.8 3 10.6 3 6.4 7 3 12 3zM7.2 9.6h2.2v2.2H7.2zM10.9 9.6h2.2v2.2h-2.2zM14.6 9.6h2.2v2.2h-2.2z"/>',
 "search": STROKE.format('<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>'),
 "megaphone":'<path d="M17 3.5v15.8l-7-3.5H6.6L8 21h-3l-1.6-5.4A2.5 2.5 0 0 1 2 13.3V9.6a2.5 2.5 0 0 1 2.5-2.5H10z"/>' + STROKE.format('<path d="M20 8.3a4.2 4.2 0 0 1 0 6.2"/>'),
 "people":'<path d="M9 3.8a3.2 3.2 0 1 1 0 6.4 3.2 3.2 0 0 1 0-6.4zM2.5 20c0-3.6 2.9-6.5 6.5-6.5s6.5 2.9 6.5 6.5v1h-13zM17.2 5.6a2.6 2.6 0 1 1 0 5.2 2.6 2.6 0 0 1 0-5.2zM16.7 13.4c2.7 0 4.8 2.3 4.8 5.2V21h-4.4v-1a8 8 0 0 0-2.3-5.8 4.6 4.6 0 0 1 1.9-.8z"/>',
 "civic": CIVIC,
 "track":'<path d="M9 2h6a1 1 0 0 1 1 1v2.5H8V3a1 1 0 0 1 1-1zM5.5 4H7v3h10V4h1.5A1.5 1.5 0 0 1 20 5.5v15a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 20.5v-15A1.5 1.5 0 0 1 5.5 4zM7.6 13.6l1.4-1.4 2.2 2.2 4.6-4.6 1.4 1.4-6 6z"/>',
 "pin":'<path d="M12 1.8a7.3 7.3 0 0 1 7.3 7.3c0 5.4-7.3 13.1-7.3 13.1S4.7 14.5 4.7 9.1A7.3 7.3 0 0 1 12 1.8zm0 4.3a3 3 0 1 0 0 6 3 3 0 0 0 0-6z"/>',
 "check":'<path d="M9.6 15.6 5.4 11.4 4 12.8l5.6 5.6L20.4 7.6 19 6.2z"/>',
 "phone":'<path d="M7 3h3l1.5 4.5-2 1.5a12 12 0 0 0 5.5 5.5l1.5-2L21 14v3a2 2 0 0 1-2 2A16 16 0 0 1 5 5a2 2 0 0 1 2-2z"/>',
 "chev":'<path d="M8.6 4.6 10 3.2l8.8 8.8-8.8 8.8-1.4-1.4 7.4-7.4z"/>',
 "down":'<path d="M4.6 8.6 3.2 10 12 18.8 20.8 10l-1.4-1.4L12 16z"/>',
 "ext":'<path d="M7 5.5h11.5V17h-2V8.9l-9.8 9.8-1.4-1.4 9.8-9.8H7z"/>',
 "tag":'<path d="M3 3h8.2l9.6 9.6-8.2 8.2L3 11.2zM7.5 5.6a1.9 1.9 0 1 0 0 3.8 1.9 1.9 0 0 0 0-3.8z"/>',
 "coins":'<path d="M12 2.5c4.4 0 8 1.5 8 3.4s-3.6 3.4-8 3.4-8-1.5-8-3.4 3.6-3.4 8-3.4zM4 8.9c1.5 1.3 4.5 2.2 8 2.2s6.5-.9 8-2.2v2.4c0 1.9-3.6 3.4-8 3.4s-8-1.5-8-3.4zM4 14.3c1.5 1.3 4.5 2.2 8 2.2s6.5-.9 8-2.2v2.4c0 1.9-3.6 3.4-8 3.4s-8-1.5-8-3.4z"/>',
 "form":'<path d="M6 2h8.5L20 7.5V21a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1zM14 2v6h6zM8 11h2v2H8zM11.5 11.3H16v1.4h-4.5zM8 15h2v2H8zM11.5 15.3H16v1.4h-4.5z"/>',
 "calendar":'<path d="M7 2h2v2h6V2h2v2h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2zM5 9v11h14V9zM7 11h2.5v2.5H7zM11 11h2.5v2.5H11zM15 11h2.5v2.5H15zM7 15h2.5v2.5H7zM11 15h2.5v2.5H11z"/>',
}
PORTRAIT_SVG = '<svg viewBox="0 0 80 100" aria-hidden="true" focusable="false"><circle cx="40" cy="39" r="17"/><path d="M8 100c0-22 14-35 32-35s32 13 32 35z"/></svg>'
def portrait(name, cls="portrait"):
    alt = f"Portrait of {name} to be added" if name else "Portrait to be added"
    return f'<div class="{cls}" role="img" aria-label="{alt}" title="Photo to come">{PORTRAIT_SVG}</div>'
def svg(n, cls="ic"): return f'<span class="{cls}"><svg viewBox="0 0 24 24" fill="currentColor" fill-rule="evenodd" aria-hidden="true" focusable="false">{ICON[n]}</svg></span>'
def ic(n): return svg(n)

# Home hero photo slider: the designer's sunset photo, sunflower fields and the crater photo. Slides after the
# first load only when they are about to show (saves mobile data).
# object-position: the hero (and the photo band on tablets and phones) is wider than the photos, so the y value
# does the framing.
SLIDES = [  # file stem, caption, object-position
  ("sunset","Wildebeest at sunset","50% 62%"),
  ("sunflowers","Sunflower fields: farming feeds the local economy","50% 50%"),
  ("crater-bush","Tswaing Crater, Gauteng, which shares our name","50% 55%")]

# Photos from a public meeting, supplied by the designer (assets/news). The alt text says what each photo shows
# and names nobody.
MEET_ALT = {
  "meeting-1":"Residents seated in rows in a full hall, with a camera operator filming at the back",
  "meeting-2":"A speaker in a green shirt holds a microphone and notes while a sign language interpreter signs on the right",
  "meeting-3":"A speaker at the head table in front of an orange North West Provincial Legislature banner",
  "meeting-4":"A row of people seated against a face-brick wall, several reading the meeting papers",
  "meeting-5":"People in the audience listening closely",
  "meeting-6":"A speaker in a grey blazer gestures while talking into a microphone",
  "meeting-7":"A speaker in a gold pleated dress at the microphone, with a sign language interpreter alongside",
  "meeting-8":"A person in a navy blazer stands among the seated audience and speaks into a microphone"}
# Every photo the news stories and What's happening cards can use: the meeting photos above plus the older photos
# from the municipality's own site (tswaing.gov.za) that the first version of the design used. Each entry: its files
# (path, pixel width), the alt text, and whether it is a public meeting photo. The wide photos have one large file
# only, because the cards crop them to the middle and a smaller file would come out blurred.
PHOTOS = {**{f"meeting-{i}": ([(f"assets/news/meeting-{i}-800.webp",800),(f"assets/news/meeting-{i}-1600.webp",1600)],
                              MEET_ALT[f"meeting-{i}"], True) for i in range(1,9)},
  "chamber": ([("assets/news/chamber-800.webp",800),("assets/news/chamber-1600.webp",1600)],"Council in session in the Tswaing council chamber",False),
  "council": ([("assets/news/council-800.webp",800)],"Councillors seated in the Tswaing council chamber",False),
  "offices": ([("assets/news/offices-960.webp",960)],"Tswaing municipal offices in Delareyville",False),
  "school": ([("assets/news/school-1600.webp",1600)],"Learners outside the Phumelela School building",False),
  "sunflowers": ([("assets/slides/sunflowers-1600.webp",1600)],"A field of sunflowers",False)}
def photo_img(f, sizes, lazy=True):
    fs, alt, _ = PHOTOS[f]
    ss = f' srcset="{", ".join(f"{u} {w}w" for u,w in fs)}"' if len(fs) > 1 else ""
    return f'<img src="{fs[0][0]}"{ss} sizes="{sizes}" alt="{alt}"{" loading=\"lazy\"" if lazy else ""}>'
def photo_bg(f):
    fs = PHOTOS[f][0]
    return f"background-image:url({fs[0][0]})" + (f";background-image:image-set(url({fs[0][0]}) 1x,url({fs[1][0]}) 2x)" if len(fs) > 1 else "")
# The home page deals these photos out afresh on every load: tsPhotos(n) hands a row n photos that no other row has,
# always at least one meeting photo and one older photo. Its script has to come before both rows in the page.
_POOL = [[k, fs[0][0], fs[1][0] if len(fs) > 1 else "", fs[-1][1], fs[0][1], alt, int(m)] for k,(fs,alt,m) in PHOTOS.items()]
PHOTO_DEAL_JS = ('<script>{const P=%s;window.tsShuffle=a=>{for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a};'
                 'tsShuffle(P);const take=f=>{const i=P.findIndex(f);return i<0?null:P.splice(i,1)[0]};'
                 'window.tsPhotos=n=>{const r=[take(p=>p[6]),take(p=>!p[6])];while(r.length<n)r.push(take(()=>1));return r.slice(0,n)};}</script>'
                 ) % json.dumps(_POOL, ensure_ascii=False)
MEETING_TITLE = "Residents have their say at a public meeting with the North West Provincial Legislature"
MEETING_TEXT = "Residents filled the hall for a public meeting with the North West Provincial Legislature. People spoke from the floor, and speeches were interpreted into sign language."
def _slide(k, s_):
    f, cap, pos = s_
    a = f'srcset="assets/slides/{f}-800.webp 800w, assets/slides/{f}-1600.webp 1600w" src="assets/slides/{f}-1600.webp"'
    if k: a = a.replace('srcset=', 'data-srcset=').replace(' src=', ' data-src=')
    return f'<img class="hs-s{" is-on" if k==0 else ""}" {a} sizes="100vw" alt="" decoding="async" style="object-position:{pos}" data-cap="{cap}">'
HERO_SLIDES = '<div class="hs" id="hs" aria-hidden="true">' + "".join(_slide(k,x) for k,x in enumerate(SLIDES)) + '</div>'
# No buttons or dots (the designer's choice): the photos change on their own every 7 seconds. The caption names
# the photo on tablets and laptops. The slideshow holds still while someone is using the keyboard in the banner,
# stops while the tab is in the background, and never moves for people who turn on "reduce motion".
HERO_CTL = f'<div class="hs-ctl" aria-hidden="true"><p class="hs-cap" id="hs-cap">Photo: {SLIDES[0][1]}</p></div>'
SLIDER_JS = '''<script>{
const box=document.getElementById("hs");if(box){
const S=[...box.querySelectorAll(".hs-s")],cap=document.getElementById("hs-cap"),hero=box.closest(".hero"),still=matchMedia("(prefers-reduced-motion:reduce)");
let i=0,timer=null,busy=false,hold=false;
const prime=k=>{const im=S[k];if(im.dataset.src){im.srcset=im.dataset.srcset;im.src=im.dataset.src;delete im.dataset.src;delete im.dataset.srcset;}return im;};
const ready=im=>im.complete&&im.naturalWidth?Promise.resolve():(im.decode?im.decode().catch(()=>{}):new Promise(r=>{im.onload=im.onerror=r;}));
async function go(k){if(busy)return;k=(k+S.length)%S.length;if(k===i)return;busy=true;const im=prime(k);await ready(im);
  S[i].classList.remove("is-on");im.classList.add("is-on");i=k;cap.textContent="Photo: "+im.dataset.cap;prime((k+1)%S.length);busy=false;}
const stop=()=>{clearInterval(timer);timer=null;},start=()=>{stop();if(S.length>1&&!still.matches&&!hold&&!document.hidden)timer=setInterval(()=>go(i+1),7000);};
hero.addEventListener("focusin",e=>{if(e.target.matches(":focus-visible")){hold=true;stop();}});
hero.addEventListener("focusout",e=>{if(!hero.contains(e.relatedTarget)){hold=false;start();}});
document.addEventListener("visibilitychange",start);still.addEventListener("change",start);
addEventListener("load",()=>prime(1),{once:true});start();}
}</script>'''

MENU_JS = '''<script>{const mb=document.querySelector(".menu-btn"),nv=document.getElementById("nav"),hd=document.querySelector("header.site");
/* phones: the open menu hangs below the sticky header, so it is given the rest of the screen and scrolls on its own */
const fit=()=>{if(nv.classList.contains("open"))nv.style.setProperty("--nav-top",Math.max(0,Math.round(hd.getBoundingClientRect().bottom))+"px");};
/* while the phone menu is open, the page behind it is set inert: Tab, screen readers and taps stay in the header and menu */
const behind=[...document.body.children].filter(el=>el.tagName!=="SCRIPT"&&hd.compareDocumentPosition(el)&Node.DOCUMENT_POSITION_FOLLOWING);
const setNav=o=>{nv.classList.toggle("open",o);mb.setAttribute("aria-expanded",o);behind.forEach(el=>el.inert=o);if(o){nv.scrollTop=0;fit();}};
const closeNav=()=>setNav(false);window.closeNav=closeNav;
mb.addEventListener("click",()=>setNav(!nv.classList.contains("open")));
/* Tab from the Menu button goes back to the first menu link instead of out to the browser */
mb.addEventListener("keydown",e=>{if(e.key==="Tab"&&!e.shiftKey&&nv.classList.contains("open")){const f=nv.querySelector("a,button");if(f){e.preventDefault();f.focus();}}});
/* Escape closes the menu (after any open dropdown), and a tap on the page below a short menu closes it too */
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&!e.ddClosed&&nv.classList.contains("open")){closeNav();mb.focus();}});
document.addEventListener("click",e=>{if(nv.classList.contains("open")&&!hd.contains(e.target))closeNav();});
/* if the screen widens out of the phone layout with the menu open, close it so the page is not left inert */
addEventListener("resize",()=>{if(nv.classList.contains("open")&&!mb.offsetWidth)closeNav();});
addEventListener("scroll",fit,{passive:true});addEventListener("resize",fit);document.querySelectorAll(".lang button").forEach(b=>b.addEventListener("click",()=>document.querySelectorAll(".lang button").forEach(x=>x.setAttribute("aria-pressed",x===b))));
const hov=matchMedia("(hover:hover) and (min-width:1021px)"),dds=[...document.querySelectorAll(".has-dd")];
const setDD=(dd,o)=>{clearTimeout(dd._t);dd.classList.toggle("open",o);dd.querySelector(".dd-btn").setAttribute("aria-expanded",o);if(o)dds.forEach(x=>x!==dd&&setDD(x,false));};
dds.forEach(dd=>{const db=dd.querySelector(".dd-btn");let hT=0;
  db.addEventListener("click",()=>{setDD(dd,Date.now()-hT<700||db.getAttribute("aria-expanded")!=="true");
    if(nv.classList.contains("open")&&dd.classList.contains("open"))requestAnimationFrame(()=>{const n=nv.getBoundingClientRect(),r=dd.getBoundingClientRect();
      if(r.bottom>n.bottom)nv.scrollBy({top:Math.min(r.bottom-n.bottom+8,r.top-n.top),behavior:matchMedia("(prefers-reduced-motion:reduce)").matches?"auto":"smooth"});});});
  dd.addEventListener("mouseenter",()=>{if(hov.matches&&!dd.classList.contains("open")){hT=Date.now();setDD(dd,true);}});
  dd.addEventListener("mouseleave",()=>{if(hov.matches)dd._t=setTimeout(()=>setDD(dd,false),180);});
  dd.addEventListener("keydown",e=>{if(e.key==="Escape"){if(dd.classList.contains("open"))e.ddClosed=true;setDD(dd,false);db.focus();}});
  dd.addEventListener("focusout",e=>{if(!dd.contains(e.relatedTarget))setDD(dd,false);});
  dd.querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>{setDD(dd,false);closeNav();if(a.dataset.hash!==undefined&&a.getAttribute("href").split("#")[0]===(location.pathname.split("/").pop()||"index.html"))scrollTo({top:0});}));});
document.addEventListener("click",e=>dds.forEach(dd=>{if(!dd.contains(e.target))setDD(dd,false);}));
window.closeDD=()=>dds.forEach(dd=>setDD(dd,false));
/* same-page section links (e.g. Council tabs): mark the one showing */
const here=location.pathname.split("/").pop()||"index.html",secLinks=[...document.querySelectorAll(".dd a[data-hash]")].filter(a=>a.getAttribute("href").split("#")[0]===here);
const syncSec=()=>{const h=location.hash.slice(1)||(secLinks[0]&&secLinks[0].dataset.hash);secLinks.forEach(a=>a.dataset.hash===h?a.setAttribute("aria-current","page"):a.removeAttribute("aria-current"));};
if(secLinks.length){syncSec();addEventListener("hashchange",syncSec);document.addEventListener("click",e=>{if(e.target.closest("[role=tab]"))setTimeout(syncSec);});}
}</script>'''
# Glass header and scroll motion (v43).
# The header turns to frosted glass with a shadow once the page passes under it.
# From the first scroll on, blocks that are still below the screen come out of a blur as they arrive, a few at a
# time in reading order. Nothing is hidden before that first scroll, so the whole page is there at load, and nothing
# moves at all with reduced motion (the "mo" class is only set when motion is welcome).
REVEAL = (".hd,.ev-nav,.nw-track,.pop>li,.fx-card,.ev-track,.em-head,.em-main,.em-list,.em-how,.em-not,.feature,"
          ".person,.ward,.pcard,.job,.story,.pstory,.ev-grid>.ev,.fact,.photo-stack,.tbl-wrap,.dir .card,.faq details,.dep")
MOTION_JS = '''<script>{const hd=document.querySelector("header.site");
let tk=0;const stk=()=>{tk=0;hd.classList.toggle("stuck",scrollY>4&&hd.getBoundingClientRect().top<1);};
addEventListener("scroll",()=>{tk=tk||requestAnimationFrame(stk);},{passive:true});stk();
if(document.documentElement.classList.contains("mo")&&"IntersectionObserver" in window){
 const io=new IntersectionObserver(es=>{es.filter(e=>e.isIntersecting).sort((a,b)=>a.boundingClientRect.top-b.boundingClientRect.top||a.boundingClientRect.left-b.boundingClientRect.left)
  .forEach((e,i)=>{const t=e.target;t.style.setProperty("--rd",Math.min(i*60,300)+"ms");t.classList.add("in");io.unobserve(t);
   const end=ev=>{if(ev.target===t){t.classList.remove("rv","in");t.style.removeProperty("--rd");t.removeEventListener("animationend",end);}};t.addEventListener("animationend",end);});},{rootMargin:"0px 0px -8% 0px"});
 const arm=()=>{const vh=innerHeight,seen=new Set();
  document.querySelectorAll("''' + REVEAL + '''").forEach(el=>{let t=el;const p=el.parentElement;
   if(p&&p.scrollWidth>p.clientWidth+2&&getComputedStyle(p).overflowX!=="visible")t=p;
   if(seen.has(t))return;seen.add(t);const r=t.getBoundingClientRect();
   if(!r.height||r.top<vh||getComputedStyle(t).position==="sticky")return;
   t.classList.add("rv");io.observe(t);});};
 addEventListener("scroll",arm,{once:true,passive:true});}
}</script>'''
ESC_JS = 'const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;"}[c]));'
# Tabs: each tab button carries data-hash; the matching #hash opens it.
TABS_JS = '''<script>{
const tabs=[...document.querySelectorAll('[role=tab]')];
window.showTab=t=>{tabs.forEach(x=>{const on=x===t;x.setAttribute("aria-selected",on);x.tabIndex=on?0:-1;document.getElementById(x.getAttribute("aria-controls")).hidden=!on;});};
tabs.forEach((t,i)=>{t.addEventListener("click",()=>{showTab(t);history.replaceState(null,"","#"+t.dataset.hash);});
  t.addEventListener("keydown",e=>{const d=e.key==="ArrowRight"?1:e.key==="ArrowLeft"?-1:0;if(d){const n=tabs[(i+d+tabs.length)%tabs.length];n.focus();n.click();}});});
const fromHash=()=>{const t=tabs.find(x=>"#"+x.dataset.hash===location.hash);if(t)showTab(t);};fromHash();addEventListener("hashchange",fromHash);
}</script>'''

def tablist(items):
    b = "".join(f'<button role="tab" id="t-{h}" data-hash="{h}" aria-controls="p-{h}" aria-selected="{"true" if i==0 else "false"}"{"" if i==0 else " tabindex=\"-1\""}>{l}</button>' for i,(h,l) in enumerate(items))
    return f'<div class="tabs" role="tablist">{b}</div>'
def panel(h, body, first=False):
    return f'<div role="tabpanel" id="p-{h}" aria-labelledby="t-{h}"{"" if first else " hidden"}>{body}</div>'

# Sections: one section shown at a time, picked by #hash from the menu dropdown. No tab bar;
# each section has its own heading and Previous / Next links.
def sections(items):
    out = []
    for i,(h,l,body) in enumerate(items):
        prev = items[i-1] if i else None; nxt = items[i+1] if i+1 < len(items) else None
        pn = (f'<a class="sec-prev" href="#{prev[0]}"><small>Previous</small>{prev[1]}</a>' if prev else '<span></span>') + \
             (f'<a class="sec-next" href="#{nxt[0]}"><small>Next</small>{nxt[1]}</a>' if nxt else '')
        out.append(f'<section class="sec" id="p-{h}" data-sec="{h}" aria-labelledby="h-{h}"{"" if i==0 else " hidden"}><h2 class="sec-h" id="h-{h}" tabindex="-1">{l}</h2>{body}<nav class="sec-pn" aria-label="More in this section">{pn}</nav></section>')
    return "".join(out)
SECTIONS_JS = '''<script>{
const secs=[...document.querySelectorAll(".sec[data-sec]")];
const show=(focus)=>{const h=location.hash.slice(1);const t=secs.find(s=>s.dataset.sec===h)||secs[0];
  secs.forEach(s=>s.hidden=s!==t);
  if(focus&&secs.some(s=>s.dataset.sec===h)){const hd=t.querySelector(".sec-h");hd.focus({preventScroll:true});scrollTo({top:Math.max(0,t.closest(".block").getBoundingClientRect().top+scrollY-90)});}};
show(false);addEventListener("hashchange",()=>show(true));
}</script>'''

def page(fname, title, current, body, scripts=""):
    def item(h,l):
        if h not in DROPDOWNS:
            return f'<li><a href="{h}"{" aria-current=\"page\"" if h==current else ""}>{l}</a></li>'
        did, links = DROPDOWNS[h]
        def li(u, label, extra, attrs, sep, icon=None):
            inner = f'{label} <span class="go" aria-hidden="true">→</span>' if extra == "→" else f'{label}' if extra == "" else f'<span class="dd-t"><b>{label}</b><small>{extra}</small></span>'
            if icon: inner = svg(icon, "dd-ic") + inner
            return f'<li{" class=\"sep\"" if sep else ""}><a href="{u}"{attrs}{" class=\"with-ic\"" if icon else ""}>{inner}</a></li>'
        lis = "".join(li(*x) for x in links)
        cur = ' data-current="true"' if h==current else ""
        return (f'<li class="has-dd"><button type="button" class="dd-btn" aria-expanded="false" aria-controls="{did}"{cur}>{l}'
                f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m6 9 6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></button>'
                f'<ul class="dd" id="{did}">{lis}</ul></li>')
    nav = "".join(item(h,l) for h,l in NAV)
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="Redesign concept for a South African local municipality website, shown to the client for review. Visitors search the whole site, open service guides with requirements and steps, filter public documents, see a daily status strip, report and track faults, and browse council tabs and FAQs. Earthy maroon, orange and green civic design with a landscape silhouette, built for phones.">
<meta name="robots" content="noindex,nofollow">
<meta name="description" content="Official website of Tswaing Local Municipality, North West Province: services, notices, tenders, vacancies, budgets and council information.">
<link rel="icon" href="assets/crest.png">
<script>if(matchMedia("(prefers-reduced-motion: no-preference)").matches)document.documentElement.classList.add("mo")</script>
<link rel="stylesheet" href="styles.css">
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<div class="concept">Design concept for review. This is not the official Tswaing Local Municipality website, and forms here send nothing. Official site: tswaing.gov.za</div>
<div class="utility"><div class="wrap">
  <div class="emerg">
    <a href="tel:0539480900"><span>Switchboard</span> 053 948 0900</a>
    <a href="tel:0539481630"><span>Electricity faults</span> 053 948 1630</a>
    <a href="tel:10177"><span>Ambulance</span> 10177</a>
  </div>
  <div class="lang" role="group" aria-label="Language"><button aria-pressed="true" aria-label="English"><span class="lf">English</span><span class="ls" aria-hidden="true">EN</span></button><button aria-pressed="false" aria-label="Setswana"><span class="lf">Setswana</span><span class="ls" aria-hidden="true">TN</span></button><button aria-pressed="false" aria-label="Afrikaans"><span class="lf">Afrikaans</span><span class="ls" aria-hidden="true">AF</span></button></div>
</div></div>
<header class="site"><div class="wrap">
  <a class="brand" href="index.html"><img src="assets/crest.png" alt="Tswaing Local Municipality crest"><span><b>Tswaing Local Municipality</b><small>Mmasepala wa Tswaing · North West</small></span></a>
  <nav class="main" id="nav" aria-label="Main"><ul>{nav}</ul></nav>
  <form class="hsearch" action="search.html" role="search"><label class="sr" for="hq">Search the website</label><input id="hq" name="q" type="search" placeholder="Search the website"><button type="submit" aria-label="Search">{svg("search","si")}</button></form>
  <a class="search-link{" on" if current=="search.html" else ""}" href="search.html" aria-label="Search the website">{svg("search","si")}</a>
  <button class="menu-btn" aria-expanded="false" aria-controls="nav">Menu</button>
</div></header>
<main id="main">
{body}
</main>
<div class="veld" aria-hidden="true"><img src="assets/veld-1440.jpg" srcset="assets/veld-1440.jpg 1440w, assets/veld-2880.jpg 2880w" sizes="100vw" width="2880" height="360" alt="" loading="lazy" decoding="async"></div>
<footer class="site slim"><div class="wrap">
  <div class="row">
    <div><b style="color:#fff">Tswaing Local Municipality</b><br>Cnr General Delarey &amp; Government St, Delareyville, 2770<br>Tel <a href="tel:0539480900">053 948 0900</a> · Fax 053 948 1500 · Mon–Fri 07:30–16:30</div>
    <ul>
      <li><a href="about.html">About Tswaing</a></li><li><a href="events.html">Events</a></li><li><a href="contact.html#questions">Common questions</a></li><li><a href="documents.html?cat=Budget%20%26%20finance">Budget &amp; finance</a></li>
      <li><a href="documents.html?cat=IDP%20%26%20performance">IDP &amp; reports</a></li><li><a href="#">MFMA s75 documents</a></li><li><a href="#">PAIA manual</a></li>
      <li><a href="http://www.nwpg.gov.za">NW Provincial Government</a></li><li><a href="http://www.salga.org.za/">SALGA</a></li>
      <li><a href="https://www.facebook.com/tswainglocal.municipality">Facebook</a></li>
    </ul>
  </div>
  <div class="legal"><span>© 2026 Tswaing Local Municipality</span><span><a href="#">Privacy</a> · <a href="#">POPIA</a> · <a href="#">Accessibility</a></span></div>
</div></footer>
{MOTION_JS}
{MENU_JS}
{scripts}
</body>
</html>
'''
    (ROOT/fname).write_text(versioned(html))

def head(crumb, h1, lead):
    return f'''<section class="pagehead slim"><div class="wrap">
  <div class="crumbs"><a href="index.html">Home</a> / {crumb}</div><h1>{h1}</h1><p>{lead}</p>
</div></section>'''

DOC = "https://tswaing.gov.za/images/documents/"


# "What's happening" expanding photo cards (idea from nyc.gov)
FX = [("meeting-2","2026/27 budget and new tariffs",
       "Council adopted the final budget. New tariffs for electricity, refuse and rates apply from 1 July.",
       "Everyone with a municipal account","See the tariffs",DOC+"2026/2026-27_Budget.pdf","Posted 2026"),
      ("school","Supple&shy;mentary valuation roll: object in time",  # soft hyphen: the word is wider than a closed card
       "The supplementary valuation roll is open for inspection. If you think your property's value is wrong, you can lodge an objection.",
       "Property owners","How to object","services.html#svc-objection","Posted 2026"),
      ("chamber","Your new Council, 2026–2031",
       "The newly elected Council has held its first meeting. Ward councillors will be listed as results are confirmed.",
       "All residents of the 15 wards","Meet the Council","council.html","Posted 2026"),
      ("meeting-7","Help with your municipal bill",
       "Households with low or no income can register as indigent for free basic electricity, water and a lower bill.",
       "Households that struggle to pay","Check if you qualify","services.html#svc-indigent","Open all year")]
# Shuffle a row's items every time the page loads (the designer's choice for What's happening and Latest news).
# It runs straight after the row's markup, before the first paint, so the row never jumps. The first item is never
# the one that came first on the previous load (remembered in localStorage where the browser allows it). The row is
# scrolled back to the start afterwards: the browser would otherwise follow the old first item to its new place.
# `after` runs before that scroll, because the scroll makes the browser lay the row out and fetch its photos.
def shuffle_js(track, after=""):
    return ('<script>{const t=document.getElementById("%s"),c=[...t.children],k="shuffle-%s";let last=null;'
            'try{last=localStorage.getItem(k)}catch(e){}'
            'for(let i=c.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[c[i],c[j]]=[c[j],c[i]];}'
            'if(c.length>1&&c[0].dataset.id===last){const j=1+Math.floor(Math.random()*(c.length-1));[c[0],c[j]]=[c[j],c[0]];}'
            'try{localStorage.setItem(k,c[0].dataset.id)}catch(e){}'
            'c.forEach(e=>t.appendChild(e));%st.scrollLeft=0;}</script>') % (track, track, after)
def fx_card(k,c):
    img,t,what,who,cta,href,posted=c
    ext=' target="_blank" rel="noopener"' if href.startswith("http") else ""
    return f'''<article class="fx-card{" is-open" if k==0 else ""}" data-id="{k}" data-photo="{img}" style="{photo_bg(img)}">
    <h3><button type="button" aria-expanded="{"true" if k==0 else "false"}" aria-controls="fx-{k}">{t}</button></h3>
    <div class="fx-body" id="fx-{k}"><dl><dt>What's happening?</dt><dd>{what}</dd><dt>Who's it for?</dt><dd>{who}</dd></dl>
      <a class="btn sun" href="{href}"{ext}>{cta}</a></div>
    <p class="fx-posted">{posted}</p></article>'''
HAPPENING = '''<section class="block tight happening" aria-labelledby="fx-h"><div class="wrap">
  <div class="hd"><h2 id="fx-h">What's happening in Tswaing</h2><a href="news.html">All news →</a></div>
  <div class="fx" id="fx-track">''' + "".join(fx_card(k,c) for k,c in enumerate(FX)) + '''</div>''' + shuffle_js("fx-track",
    'c.forEach((e,i)=>{e.classList.toggle("is-open",i===0);e.querySelector("h3 button").setAttribute("aria-expanded",i===0);});'
    'if(window.tsPhotos)tsShuffle(tsPhotos(c.length)).forEach((p,i)=>{const e=c[i];if(!p||!e)return;'
    'e.style.backgroundImage="url("+p[1]+")";if(p[2])e.style.backgroundImage="image-set(url("+p[1]+") 1x,url("+p[2]+") 2x)";e.dataset.photo=p[0];});') + '''
  <div class="ev-nav fx-nav"><button type="button" class="ev-btn" id="fx-prev" aria-label="Previous story">←</button><span id="fx-count" class="sr" aria-live="polite"></span><button type="button" class="ev-btn" id="fx-next" aria-label="Next story">→</button></div>
</div></section>'''
FX_JS = '''<script>{
const fx=document.querySelector(".fx"), cards=[...fx.querySelectorAll(".fx-card")];
const wide=matchMedia("(min-width:761px)"), hover=matchMedia("(hover:hover)");
const open=c=>cards.forEach(x=>{const on=x===c;x.classList.toggle("is-open",on);x.querySelector("button").setAttribute("aria-expanded",on);});
const sync=()=>{ if(!wide.matches) cards.forEach(x=>x.querySelector("button").setAttribute("aria-expanded","true")); else open(fx.querySelector(".is-open")||cards[0]); };
cards.forEach(c=>{
  c.querySelector("button").addEventListener("click",()=>wide.matches&&open(c));
  c.addEventListener("mouseenter",()=>wide.matches&&hover.matches&&open(c));
  c.addEventListener("focusin",()=>wide.matches&&open(c));
});
wide.addEventListener("change",sync); sync();
}</script>'''

# Upcoming events: a row of cards you page through (home), and the full list (events.html).
# Example events for the concept; past ones hide themselves.
EVENTS = [
 ("clean-up","Day of Reconciliation clean&#8209;up","Join your neighbours to clean up the taxi rank and main street. Gloves and bags are provided.","2026-12-16","08:00","12:00","Ottosdal taxi rank","Free"),
 ("reading-club","Holiday reading club","Stories, crafts and a reading challenge for children aged 6 to 12 during the school holidays.","2026-12-17","10:00","12:00","Delareyville Public Library","Free"),
 ("road-safety","Festive season road safety stop","Traffic officers check tyres, lights and licences before the holiday trips home. Free eye tests for drivers.","2026-12-19","09:00","13:00","N14 entrance, Delareyville","Free"),
 ("indigent","Indigent register drive","Apply for free basic services on the spot. Bring your ID, proof of income and your municipal account.","2027-01-14","09:00","15:00","Sanieshof Community Hall","Bring your ID"),
 ("smme","Supplier day: register on the CSD","Supply Chain and LED help small businesses register on the Central Supplier Database and read a bid.","2027-01-20","10:00","14:00","Ottosdal Community Hall","Free"),
 ("council","Ordinary Council meeting","Council considers the mid-year budget and performance assessment. Members of the public may watch from the gallery.","2027-01-28","10:00","13:00","Council Chamber, Delareyville","Open to the public")]
import datetime as _dt
def _when(d,a,b):
    x=_dt.date.fromisoformat(d); return f'{x.strftime("%A")} {x.day} {x.strftime("%B")}, {a} to {b}'
def ev_card(e, page=False):
    k,t,d,date,a,b,place,tag=e
    href = f'events.html#ev-{k}'
    title = f'<h3>{t}</h3>' if page else f'<h3><a href="{href}">{t}{svg("chev","chev")}</a></h3>'
    extra = (f'<button type="button" class="btn ghost ics" data-k="{k}">{svg("calendar","bi")} Add to calendar</button>') if page else ''
    return (f'<article class="ev" id="ev-{k}" data-date="{date}">{title}<p class="ev-d">{d}</p>'
            f'<ul class="ev-m"><li>{svg("calendar","mi")}{_when(date,a,b)}</li><li>{svg("pin","mi")}{place}</li></ul>'
            f'<span class="ev-tag">{tag}</span>{extra}</article>')
EVENTS_HOME = '''<section class="block tight events-row" aria-labelledby="ev-h"><div class="wrap">
  <div class="hd"><h2 id="ev-h">Upcoming events</h2><a href="events.html">View all events →</a></div>
  <div class="ev-track" id="ev-track" tabindex="0" aria-label="Upcoming events, scroll sideways">''' + "".join(ev_card(e) for e in EVENTS) + '''</div>
  <div class="ev-nav"><button type="button" class="ev-btn" id="ev-prev" aria-label="Previous events">←</button><span id="ev-count" class="sr" aria-live="polite"></span><button type="button" class="ev-btn" id="ev-next" aria-label="Next events">→</button></div>
</div></section>'''
EV_HIDE_PAST = '''const evToday=new Intl.DateTimeFormat("en-CA",{timeZone:"Africa/Johannesburg"}).format(new Date());
document.querySelectorAll(".ev[data-date]").forEach(e=>{if(e.dataset.date<evToday)e.remove();});'''
CAROUSEL_JS = '''const carousel=(p,empty)=>{const tr=document.getElementById(p+"-track");if(!tr)return;const cards=()=>[...tr.children],cnt=document.getElementById(p+"-count"),pv=document.getElementById(p+"-prev"),nx=document.getElementById(p+"-next");
const step=()=>{const c=cards();return c.length>1?c[1].offsetLeft-c[0].offsetLeft:tr.clientWidth;},page=()=>step()*Math.max(1,Math.floor((tr.clientWidth+16)/step()));
const upd=()=>{const c=cards(),n=c.length,s=step(),first=Math.round(tr.scrollLeft/s),vis=Math.max(1,Math.floor((tr.clientWidth+16)/s)),last=Math.min(n,first+vis);
  cnt.textContent=n?(last>first+1?`${first+1} – ${last} of ${n}`:`${first+1} of ${n}`):empty;pv.disabled=tr.scrollLeft<4;nx.disabled=tr.scrollLeft+tr.clientWidth>=tr.scrollWidth-4;};
pv.addEventListener("click",()=>tr.scrollBy({left:-page(),behavior:"smooth"}));nx.addEventListener("click",()=>tr.scrollBy({left:page(),behavior:"smooth"}));
tr.addEventListener("scroll",()=>requestAnimationFrame(upd),{passive:true});addEventListener("resize",upd);upd();};'''
EVENTS_JS = '''<script>{''' + EV_HIDE_PAST + CAROUSEL_JS + '''carousel("ev","No upcoming events");carousel("nw","No news");carousel("fx","");}</script>'''

# Latest notices. Notices that ask something of residents go first, each in its own box with the next step;
# the rest follow as a plain list. To put a notice in the top boxes, add it to NOTICE_ACT, keyed by its title
# in docs.js: (icon, heading, what to do, main button, second link). A link of "PDF" opens the notice itself.
# Take it out of NOTICE_ACT when its closing date has passed. With nothing in NOTICE_ACT the section is just the list.
from urllib.parse import quote as _q
NOTICE_ACT = {
 "Public notice: Supplementary Valuation Roll open for inspection": ("home",
   "Supplementary Valuation Roll open for inspection",
   "Check your property's new value. If you disagree with it, lodge an objection before the closing date in the notice.",
   ("How to object","services.html#svc-objection"), ("Read the notice","PDF")),
 "Power interruption notice": ("bolt",
   "Power interruption planned",
   "Electricity will be off in some areas for planned work. The notice lists the areas, the date and the times.",
   ("See the affected areas","PDF"), ("Not listed? Report it","report.html"))}
NOTICES = [dict(t=m.group(1), c=m.group(2), y=m.group(3), f=m.group(4)) for m in re.finditer(r'\{t:"([^"]+)", c:"([^"]+)", y:(\d+), f:"([^"]+)", featured:true', _DOCS_JS)]
def _pdf(n): return "https://tswaing.gov.za" + _q(n["f"])
def _new_tab(n): return f'<span class="sr"> ({n["f"].rsplit(".",1)[-1].upper()}, opens in a new tab)</span>'
def _link(n, label, href, cls):
    if href == "PDF":
        return f'<a class="{cls}" href="{_pdf(n)}" target="_blank" rel="noopener">{label} <span aria-hidden="true">↗</span>{_new_tab(n)}</a>'
    return f'<a class="{cls}" href="{href}">{label}</a>'
def notice_act(n):
    icon, h, what, do, also = NOTICE_ACT[n["t"]]
    return (f'<li class="nt-card">{svg(icon,"nt-ic")}<div class="nt-tx"><h4>{h}</h4><p>{what}</p>'
            f'<div class="nt-btns">{_link(n,*do,"nt-do")}{_link(n,*also,"nt-also")}</div></div></li>')
def notice_row(n):
    return (f'<li><a class="nt-row" href="{_pdf(n)}" target="_blank" rel="noopener"><b>{n["t"]}</b> '
            f'<span class="nt-c">{n["c"].replace("&","&amp;")}</span><span class="nt-go" aria-hidden="true">↗</span>{_new_tab(n)}</a></li>')
_ACT = [n for n in NOTICES if n["t"] in NOTICE_ACT]
_REST = [n for n in NOTICES if n["t"] not in NOTICE_ACT]
NOTICES_HOME = ('<section class="block tight notices-row" aria-labelledby="nt-h"><div class="wrap">\n'
  '  <div class="hd"><h2 id="nt-h">Latest notices</h2><a href="documents.html">View all notices →</a></div>\n  '
  + (('<h3 class="nt-sub">You may need to act on these</h3><ul class="nt-act">' + "".join(notice_act(n) for n in _ACT) + '</ul>\n  '
      '<h3 class="nt-sub">Also published</h3>') if _ACT else '')
  + '<ul class="nt-list">' + "".join(notice_row(n) for n in _REST) + '</ul>\n</div></section>')

# "Today in Tswaing" panel: pick any date to see refuse, office and outage status (public holidays included).
SA_HOLIDAYS = {
 "2026-01-01":"New Year's Day","2026-03-21":"Human Rights Day","2026-04-03":"Good Friday","2026-04-06":"Family Day",
 "2026-04-27":"Freedom Day","2026-05-01":"Workers' Day","2026-06-16":"Youth Day","2026-08-10":"National Women's Day (observed)",
 "2026-09-24":"Heritage Day","2026-12-16":"Day of Reconciliation","2026-12-25":"Christmas Day","2026-12-26":"Day of Goodwill",
 "2027-01-01":"New Year's Day","2027-03-22":"Human Rights Day (observed)","2027-03-26":"Good Friday","2027-03-29":"Family Day",
 "2027-04-27":"Freedom Day","2027-06-16":"Youth Day","2027-08-09":"National Women's Day","2027-09-24":"Heritage Day",
 "2027-12-16":"Day of Reconciliation","2027-12-27":"Day of Goodwill (observed)"}
DAY_JS = '<script>{const HOL=' + json.dumps(SA_HOLIDAYS) + ',POWER_NOTICE="' + DOC + '2026/Power_Interruption_Notice.pdf";' + r'''
const TZ="Africa/Johannesburg",$=id=>document.getElementById(id);
const nowSA=()=>{const p=new Intl.DateTimeFormat("en-CA",{timeZone:TZ,year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",hourCycle:"h23"}).formatToParts(new Date()),g=t=>+p.find(x=>x.type===t).value;return{date:new Date(Date.UTC(g("year"),g("month")-1,g("day"))),mins:g("hour")*60+g("minute")};};
const key=d=>d.toISOString().slice(0,10), addD=(d,n)=>new Date(d.getTime()+n*864e5);
const long=d=>d.toLocaleDateString("en-ZA",{weekday:"long",day:"numeric",month:"long",year:"numeric",timeZone:"UTC"});
const today=nowSA().date;
/* Notices by date. The municipality would maintain these; the power notice is shown on today's date for the demo. */
const NOTICES={electricity:{[key(today)]:["warn","Planned interruption",POWER_NOTICE]}};
/* Seasonal greeting */
const md=(today.getUTCMonth()+1)*100+today.getUTCDate();
if(md>=1201||md<=106){$("hero-h1").textContent="Compliments of the season!";$("hero-lead").textContent="Offices close on public holidays. Pick a date to see what's open, and when refuse is collected.";document.querySelector(".hero").classList.add("festive");}
let sel=today;
const pill=(id,cls,text,href)=>{const li=$(id),p=li.querySelector(".pill-s");p.className="pill-s "+cls;p.innerHTML=href?`<a href="${href}" target="_blank" rel="noopener">${text}</a>`:text;};
function render(){
  const k=key(sel),isToday=k===key(today),dow=sel.getUTCDay(),wkend=dow===0||dow===6,hol=HOL[k];
  $("day-date").textContent=long(sel);
  const note=$("day-note");
  note.hidden=!(hol||!isToday);
  note.innerHTML=(hol?`<b>Public holiday:</b> ${hol}. `:"")+(!isToday?`<button type="button" id="back-today">Back to today</button>`:"");
  if(!isToday)$("back-today").onclick=()=>{sel=today;render();};
  const e=NOTICES.electricity[k]; e?pill("r-elec",e[0],e[1],e[2]):pill("r-elec","ok","No planned work");
  hol?pill("r-refuse","warn","Holiday schedule"):wkend?pill("r-refuse","off","No collection"):pill("r-refuse","ok","On schedule");
  pill("r-water","ok","No notices");
  if(hol||wkend)pill("r-office","off","Closed");
  else if(isToday){const m=nowSA().mins;pill("r-office",m>=450&&m<990?"ok":"off",m<450?"Opens 07:30":m<990?"Open until 16:30":"Closed for today");}
  else pill("r-office","ok","Open 07:30–16:30");
}
/* Calendar popover */
const btn=$("pick-btn"),cal=$("cal"),grid=$("cal-g");let view=new Date(Date.UTC(today.getUTCFullYear(),today.getUTCMonth(),1)),focusKey=key(today);
function drawCal(){
  $("cal-m").textContent=view.toLocaleDateString("en-ZA",{month:"long",year:"numeric",timeZone:"UTC"});
  const first=(view.getUTCDay()+6)%7,days=new Date(Date.UTC(view.getUTCFullYear(),view.getUTCMonth()+1,0)).getUTCDate();
  let h=["Mo","Tu","We","Th","Fr","Sa","Su"].map(d=>`<span class="wd" aria-hidden="true">${d}</span>`).join("")+"<span></span>".repeat(first);
  for(let i=1;i<=days;i++){const d=new Date(Date.UTC(view.getUTCFullYear(),view.getUTCMonth(),i)),k=key(d),hol=HOL[k];
    h+=`<button type="button" data-k="${k}" class="${k===key(today)?"is-today ":""}${hol?"is-hol":""}" aria-pressed="${k===key(sel)}" tabindex="${k===focusKey?0:-1}" aria-label="${long(d)}${hol?", "+hol:""}">${i}</button>`;}
  grid.innerHTML=h;
}
const openCal=o=>{cal.hidden=!o;btn.setAttribute("aria-expanded",o);if(o){focusKey=key(sel);view=new Date(Date.UTC(sel.getUTCFullYear(),sel.getUTCMonth(),1));drawCal();grid.querySelector("[tabindex='0']").focus();}};
btn.addEventListener("click",()=>openCal(cal.hidden));
cal.querySelectorAll(".cal-nav").forEach(b=>b.addEventListener("click",()=>{view=new Date(Date.UTC(view.getUTCFullYear(),view.getUTCMonth()+ +b.dataset.m,1));focusKey=key(view);drawCal();}));
grid.addEventListener("click",e=>{const b=e.target.closest("button[data-k]");if(!b)return;sel=new Date(b.dataset.k+"T00:00:00Z");render();openCal(false);btn.focus();});
grid.addEventListener("keydown",e=>{const m={ArrowLeft:-1,ArrowRight:1,ArrowUp:-7,ArrowDown:7}[e.key];if(!m)return;e.preventDefault();
  const n=addD(new Date(focusKey+"T00:00:00Z"),m);focusKey=key(n);if(n.getUTCMonth()!==view.getUTCMonth()||n.getUTCFullYear()!==view.getUTCFullYear())view=new Date(Date.UTC(n.getUTCFullYear(),n.getUTCMonth(),1));drawCal();grid.querySelector(`[data-k="${focusKey}"]`).focus();});
$("cal-today").addEventListener("click",()=>{sel=today;render();openCal(false);btn.focus();});
cal.addEventListener("keydown",e=>{if(e.key==="Escape"){openCal(false);btn.focus();}});
document.addEventListener("click",e=>{if(!cal.hidden&&!cal.contains(e.target)&&!btn.contains(e.target))openCal(false);});
render();
}</script>'''

# ---------- HOME ----------
# Latest news: one story at a time, photo beside the headline (like nyc.gov's Latest News). The photos listed here
# show without JavaScript; otherwise each load deals new ones (PHOTO_DEAL_JS), and the meeting story always gets a
# meeting photo. The meeting story has no date until the municipality confirms it.
NEWS_SLIDES = [  # photo, category, pill colour, year, headline, link, button, one-line summary (as on the News page)
  ("meeting-3","Community","g","",MEETING_TITLE,"news.html#public-meeting","Read more",
   "People spoke from the floor, and speeches were interpreted into sign language."),
  ("council","Council","o","2026","Newly elected Council holds its inaugural meeting",DOC+"Notice of Inaugural Council Meeting copy.pdf","Read the notice",
   "The first meeting of the newly elected Council has been called."),
  ("offices","Budget","g","2026","2026/27 Budget and tariffs published",DOC+"2026/2026-27_Budget.pdf","Read the budget",
   "The final annual budget and the tariffs for the new financial year are available."),
  ("meeting-5","Property","","2026","Supplementary Valuation Roll open for inspection",DOC+"2026/Public Notice - Supplementary Valuation Roll.pdf","Read the notice",
   "Property owners can inspect the supplementary roll and lodge objections.")]
NEWS_HOME = '''<section class="block news-row" aria-labelledby="nw-h"><div class="wrap">
  <div class="hd"><h2 id="nw-h">Latest news</h2><a href="news.html">See all news →</a></div>
  <div class="nw-track" id="nw-track" tabindex="0" aria-label="Latest news, one story at a time">''' + "".join(
    f'<article class="nw" data-id="{i}" data-photo="{im}"{" data-meet" if t == MEETING_TITLE else ""} aria-roledescription="slide" aria-label="{i+1} of {len(NEWS_SLIDES)}">'
    + photo_img(im,"(max-width:760px) calc(100vw - 40px), 560px") + '<div class="nw-t">'
    + f'<div class="nw-meta"><span class="pill{" "+pc if pc else ""}">{cat}</span>' + (f'<time class="nw-d">{d}</time>' if d else "") + '</div>'
    + f'<h3>{t}</h3><p class="nw-s">{sm}</p>'
    + (f'<a class="btn nw-btn" href="{u.replace(" ","%20")}" target="_blank" rel="noopener">{b}<span class="sr">: {t} (PDF, opens in a new tab)</span></a>'
       if u.startswith("http") else f'<a class="btn nw-btn" href="{u}">{b}<span class="sr">: {t}</span></a>') + '</div></article>'
    for i,(im,cat,pc,d,t,u,b,sm) in enumerate(NEWS_SLIDES)) + '''</div>''' + shuffle_js("nw-track",
    'c.forEach((e,i)=>e.setAttribute("aria-label",(i+1)+" of "+c.length));'
    'if(window.tsPhotos){const r=tsPhotos(c.length),m=c.filter(e=>"meet" in e.dataset),o=c.filter(e=>!("meet" in e.dataset)),'
    'put=(e,p)=>{const g=e&&e.querySelector("img");if(!p||!g)return;if(p[2])g.srcset=p[1]+" "+p[4]+"w, "+p[2]+" "+p[3]+"w";else g.removeAttribute("srcset");'
    'g.src=p[1];g.alt=p[5];e.dataset.photo=p[0];};put(m[0],r[0]);tsShuffle(r.slice(1)).forEach((p,i)=>put(o[i],p));}') + '''
  <div class="ev-nav"><button type="button" class="ev-btn" id="nw-prev" aria-label="Previous story">←</button><span id="nw-count" class="sr" aria-live="polite"></span><button type="button" class="ev-btn" id="nw-next" aria-label="Next story">→</button></div>
</div></section>'''
# Emergency numbers: national lines plus the municipality's own electricity fault line.
EMERGENCY = [  # class, icon, name, what it is for, the short version phones show, tag, number shown, number dialled
  ("k-fire","flame","Fire, rescue or any emergency","Fires, accidents, rescues and anything life-threatening. Call it from any cellphone.","","","112","112"),
  ("k-police","shield","Police (SAPS)","Crimes in progress, break-ins, violence and suspicious activity.","Crime, break-ins and violence","24 hours","10111","10111"),
  ("k-amb","ambulance","Ambulance","Medical emergencies, injuries and anyone who needs urgent care.","Injuries and medical emergencies","24 hours","10177","10177"),
  ("k-elec","bolt","Electricity faults","Power outages, fallen lines and sparking cables, in the areas the municipality supplies.","Outages, fallen or sparking lines","Municipal line","053 948 1630","0539481630")]
EM_FACTS = ["Free","No airtime needed","24 hours"]  # true of 112 from any South African cellphone
EM_STEPS = [("pin","Where you are","Town, street or farm, and a landmark nearby."),
            ("chat","What happened","And whether anyone is still in danger."),
            ("people","Who needs help","How many people, and how badly they are hurt."),
            ("phone","Stay on the line","Until the operator says you can hang up.")]
def _em_row(k,i,t,d,sd,tag,n,tel):
    return (f'<li class="{k}"><span class="em-ic">{svg(i,"em-i")}</span><div class="em-t">'
            f'<div class="em-th"><h3>{t}</h3>{f"<span class=\"em-tag\">{tag}</span>" if tag else ""}</div>'
            f'<p class="em-long">{d}</p><p class="em-short">{sd}</p></div>'
            f'<a class="em-num" href="tel:{tel}" aria-label="Call {t}, {n}">{svg("phone","em-ph")}<span>{n}</span></a></li>')
_k,_i,_t,_d,_sd,_tag,_n,_tel = EMERGENCY[0]
# 112 leads (it works for every emergency, from any cellphone); the whole panel and every row can be tapped to call.
# Below them: what to tell the operator (folded away on phones) and where to go when it is not an emergency.
EMERGENCY_HOME = f'''<section class="block emergency-row" aria-labelledby="em-h"><div class="wrap">
  <div class="em-head"><h2 id="em-h">Emergency numbers</h2><p>Save these in your phone. In a life-threatening emergency, call first and report online later.</p></div>
  <div class="em2">
    <div class="em-main {_k}">
      <span class="em-wm" aria-hidden="true">{svg(_i,"em-wmi")}</span>
      <div class="em-kick"><span class="em-ic">{svg(_i,"em-i")}</span><h3>{_t}</h3></div>
      <p class="em-big">{_n}</p>
      <p class="em-d">{_d}</p>
      <ul class="em-facts">{"".join(f'<li>{svg("check","em-ck")}{f}</li>' for f in EM_FACTS)}</ul>
      <a class="em-go" href="tel:{_tel}" aria-label="Call {_n} for {_t[0].lower()+_t[1:]}">{svg("phone","em-ph")}<span>Call {_n}</span></a>
    </div>
    <ul class="em-list">{"".join(_em_row(*e) for e in EMERGENCY[1:])}</ul>
  </div>
  <details class="em-how" id="em-how" open><summary><h3>When you call, tell them</h3></summary>
    <ol class="em-steps">{"".join(f'<li>{svg(i,"em-si")}<b>{t}</b><span class="em-sd">{d}</span></li>' for i,t,d in EM_STEPS)}</ol>
  </details><script>{{const d=document.getElementById("em-how");if(d&&matchMedia("(max-width:760px)").matches)d.open=false}}</script>
  <div class="em-not">{svg("civic","em-ni")}<div><h3>Not an emergency?</h3>
    <p>Report a streetlight, pothole, leak or other fault online, or call the municipality on <a href="tel:0539480900">053 948 0900</a>, Monday to Friday, 07:30 to 16:30.</p></div>
    <a class="btn em-rep" href="report.html">Report a problem <span aria-hidden="true">→</span></a></div>
</div></section>'''
# Weather: live forecast from Open-Meteo (free, no key) for the three towns. If it can't load, an example forecast is shown and labelled.
WEATHER_HOME = """<section class="weather-row" aria-labelledby="wx-h"><div class="wrap wx-bar">
  <h2 id="wx-h" class="sr">Weather in Tswaing</h2>
  <label class="sr" for="wx-town">Town</label><select id="wx-town"><option value="delareyville">Delareyville</option><option value="ottosdal">Ottosdal</option><option value="sanieshof">Sanieshof</option></select>
  <div class="wx-now" id="wx" aria-live="polite"><span id="wx-icon"></span><span class="wx-temp"><b id="wx-t">–</b>°C</span>
    <span class="wx-txt"><b id="wx-c">Loading…</b><span class="wx-meta">Feels <span id="wx-f">–</span> · Wind <span id="wx-w">–</span> · Humidity <span id="wx-h2">–</span></span></span></div>
  <ol class="wx-days" id="wx-days" aria-label="7-day forecast" tabindex="0"></ol>
  <p class="wx-src"><span id="wx-status"></span> Data: <a href="https://open-meteo.com/">Open-Meteo.com</a></p>
</div></section>"""
WEATHER_JS = r"""<script>{
const TOWNS={delareyville:["Delareyville",-26.687,25.460],ottosdal:["Ottosdal",-26.808,26.000],sanieshof:["Sanieshof",-26.535,25.836]};
const C='fill="#a9b2b7"',S='fill="#e8782c"',R='fill="#3b82b8"',Y='fill="#f2b233"';
const CL='<path '+C+' d="M7 19a5 5 0 0 1-.6-9.96A6.5 6.5 0 0 1 18.8 9.5 4.75 4.75 0 0 1 18 19z"/>',CU='<path '+C+' d="M7 16a5 5 0 0 1-.6-9.96A6.5 6.5 0 0 1 18.8 6.5 4.75 4.75 0 0 1 18 16z"/>';
const SUN='<g '+S+'><circle cx="12" cy="12" r="4.6"/><path d="M11 1h2v3.5h-2zM11 19.5h2V23h-2zM1 11h3.5v2H1zM19.5 11H23v2h-3.5zM4.2 4.2l1.4-1.4 2.5 2.5-1.4 1.4zM16.4 17.8l1.4-1.4 2.5 2.5-1.4 1.4zM16.4 6.2l2.5-2.5 1.4 1.4-2.5 2.5zM3.7 18.9l2.5-2.5 1.4 1.4-2.5 2.5z"/></g>';
const IC={sun:SUN,part:'<g '+S+'><circle cx="8.5" cy="8" r="3.6"/><path d="M7.7 1h1.6v2.4H7.7zM1 7.2h2.4v1.6H1zM2.7 3.2l1.1-1.1 1.8 1.8-1.1 1.1zM12.2 3.9l1.8-1.8 1.1 1.1-1.8 1.8z"/></g><path '+C+' d="M8.5 21a4.3 4.3 0 0 1-.5-8.57A5.6 5.6 0 0 1 18.7 12a4.1 4.1 0 0 1-.7 9z"/>',
 cloud:CL,fog:'<path '+C+' d="M3 8h18v2H3zM5 12h14v2H5zM3 16h18v2H3z"/>',rain:CU+'<path '+R+' d="M8 17.5l-1.2 3.5h1.8l1.2-3.5zM12 17.5l-1.2 3.5h1.8l1.2-3.5zM16 17.5l-1.2 3.5h1.8l1.2-3.5z"/>',
 storm:CU+'<path '+Y+' d="M12.6 14.5h3.4l-2 3h2.6l-5.6 6 1.6-4.4H10z"/>',snow:CU+'<path '+R+' d="M7 18h2v2H7zM11 20h2v2h-2zM15 18h2v2h-2z"/>'};
const W=c=>c===0?["Clear","sun"]:c<=2?["Partly cloudy","part"]:c===3?["Overcast","cloud"]:c<=48?["Fog","fog"]:c<=57?["Drizzle","rain"]:c<=67?["Rain","rain"]:c<=77?["Snow","snow"]:c<=82?["Showers","rain"]:["Thunderstorms","storm"];
const svg=(k,cls)=>'<svg class="'+cls+'" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'+IC[k]+'</svg>';
const $=id=>document.getElementById(id),r=Math.round;
const parse=s=>{const [y,m,d]=s.split("-").map(Number);return new Date(y,m-1,d);};
const dayName=(s,i)=>i===0?"Today":parse(s).toLocaleDateString("en-ZA",{weekday:"short"});
const sample=t=>{const o={delareyville:0,ottosdal:-1,sanieshof:1}[t],now=new Date(),days=[...Array(7)].map((_,i)=>{const d=new Date(now.getFullYear(),now.getMonth(),now.getDate()+i);return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");});
  return {current:{temperature_2m:27+o,apparent_temperature:27+o,relative_humidity_2m:32,wind_speed_10m:14,weather_code:1},daily:{time:days,weather_code:[1,2,95,80,3,0,1],temperature_2m_max:[31,30,28,26,27,29,31].map(x=>x+o),temperature_2m_min:[16,17,17,15,14,15,16].map(x=>x+o),precipitation_probability_max:[5,20,60,45,15,0,5]}};};
const draw=(d,live,t)=>{const c=d.current,[lab,ic]=W(c.weather_code);
  $("wx-icon").innerHTML=svg(ic,"wx-ic");$("wx-t").textContent=r(c.temperature_2m);$("wx-c").textContent=lab;
  $("wx-f").textContent=r(c.apparent_temperature)+"°C";$("wx-w").textContent=r(c.wind_speed_10m)+" km/h";$("wx-h2").textContent=r(c.relative_humidity_2m)+"%";
  const D=d.daily;$("wx-days").innerHTML=D.time.slice(0,7).map((s,i)=>{const [l,k]=W(D.weather_code[i]),p=D.precipitation_probability_max?.[i];
    return '<li title="'+l+(p==null?"":", "+r(p)+"% chance of rain")+'"><b class="wx-dn">'+dayName(s,i)+'</b>'+svg(k,"wx-di")+'<span class="sr">'+l+'.</span><span class="wx-hl"><b>'+r(D.temperature_2m_max[i])+'°</b>/'+r(D.temperature_2m_min[i])+'°</span>'+(p==null||p<20?"":'<span class="wx-p">'+r(p)+'%<span class="sr"> chance of rain</span></span>')+'</li>';}).join("");
  $("wx-status").textContent=live?"Updated "+new Date().toLocaleTimeString("en-ZA",{hour:"2-digit",minute:"2-digit",hour12:false})+".":"Example forecast.";
  $("wx").classList.toggle("is-example",!live);};
let cur;
const load=t=>{cur=t;try{localStorage.setItem("wx-town",t)}catch(e){}
  $("wx-town").value=t;
  const [,lat,lon]=TOWNS[t],ctl=new AbortController(),tm=setTimeout(()=>ctl.abort(),6000);
  fetch("https://api.open-meteo.com/v1/forecast?latitude="+lat+"&longitude="+lon+"&current=temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=Africa%2FJohannesburg&forecast_days=7",{signal:ctl.signal})
   .then(x=>{if(!x.ok)throw 0;return x.json();}).then(d=>{if(cur===t)draw(d,true,t);}).catch(()=>{if(cur===t)draw(sample(t),false,t);}).finally(()=>clearTimeout(tm));};
$("wx-town").addEventListener("change",e=>load(e.target.value));
let saved="delareyville";try{const v=localStorage.getItem("wx-town");if(v&&TOWNS[v])saved=v;}catch(e){}
load(saved);
}</script>"""
# Popular services: the eight things people come to the site for most, as big tap targets. Each has an icon and a
# short line saying what it is for (from the services list); phones show the title only, to stay compact.
POPULAR = [("report.html","bolt","Report an outage or fault","Power, streetlights, potholes and leaks"),
           ("services.html#svc-collection","bin","Refuse collection days","Which day refuse is collected in your area"),
           ("services.html#svc-account","card","Pay or query my account","A bill that looks wrong or a missing payment"),
           ("services.html#svc-indigent","heart","Apply for indigent support","Free basic services for low-income households"),
           ("services.html#svc-objection","home","Object to a property valuation","While the valuation roll is open for inspection"),
           ("services.html#svc-clearance","check","Rates clearance certificate","Needed to transfer a property"),
           ("services.html#svc-plans","doc","Building plan approval","Needed before you build or extend"),
           ("services.html#svc-ward","pin","Find my ward councillor","Tswaing has 15 wards, each with a councillor")]
POPULAR_HOME = '''<section class="block tight popular-row textured" aria-labelledby="pop-h"><div class="wrap">
  <div class="hd"><h2 id="pop-h">Popular services</h2><a href="services.html">View all services →</a></div>
  <ul class="pop">''' + "".join(f'<li><a href="{h}">{svg(i,"pop-i")}<span class="pop-t"><b>{t}</b><small>{d}</small></span>{svg("chev","chev")}</a></li>'
                         for h,i,t,d in POPULAR) + '''</ul>
</div></section>'''
home = f'''{WEATHER_HOME}
<section class="hero compact hero-day">{HERO_SLIDES}<div class="wrap">
  <div class="hero-text">
    <h1 id="hero-h1">Dumelang, Tswaing</h1>
    <p class="lead" id="hero-lead">Services, notices and council news for Delareyville, Ottosdal, Sanieshof and the villages around them.</p>
    <div class="chips"><a href="search.html?q=tariffs">2026/27 tariffs</a><a href="search.html?q=valuation">Valuation roll</a><a href="search.html?q=water">Water</a><a href="council.html#year">IDP &amp; budget</a></div>
  </div>
  <section class="day" aria-labelledby="day-date">
    <div class="day-head">
      <h2 id="day-date" aria-live="polite">Today in Tswaing</h2>
      <div class="day-pick">
        <button type="button" class="btn-date" id="pick-btn" aria-haspopup="dialog" aria-expanded="false" aria-controls="cal">{svg("calendar","bi")}<span>Select date</span></button>
        <div class="cal" id="cal" role="dialog" aria-label="Choose a date" hidden>
          <div class="cal-h"><button type="button" class="cal-nav" data-m="-1" aria-label="Previous month">‹</button><b id="cal-m" aria-live="polite"></b><button type="button" class="cal-nav" data-m="1" aria-label="Next month">›</button></div>
          <div class="cal-g" id="cal-g"></div>
          <div class="cal-f"><span><i class="dot"></i> Public holiday</span><button type="button" id="cal-today">Today</button></div>
        </div>
      </div>
    </div>
    <p class="day-note" id="day-note" hidden></p>
    <ul class="day-list">
      <li id="r-elec">{svg("bolt","di")}<a href="services.html#svc-electricity">Electricity</a><span class="pill-s"></span></li>
      <li id="r-refuse">{svg("bin","di")}<a href="services.html#svc-collection">Refuse collection</a><span class="pill-s"></span></li>
      <li id="r-water">{svg("drop","di")}<a href="services.html#svc-water">Water supply</a><span class="pill-s"></span></li>
      <li id="r-office">{svg("civic","di")}<a href="contact.html#visit">Municipal offices</a><span class="pill-s"></span></li>
    </ul>
  </section>
</div>{HERO_CTL}</section>
{PHOTO_DEAL_JS}
{NEWS_HOME}
{POPULAR_HOME}
{HAPPENING}
{EVENTS_HOME}
{EMERGENCY_HOME}
{NOTICES_HOME}
<section class="block feature-row" aria-labelledby="ft-h"><div class="wrap">
  <article class="feature">
    <div class="feature-t">
      <h2 id="ft-h">Opportunities for you</h2>
      <p>Jobs, EPWP work and internships, plus help for small businesses to register as suppliers and bid for municipal work.</p>
      <div class="feature-a"><a class="btn sun feature-btn" href="vacancies.html">See jobs</a><a class="feature-l" href="supply-chain.html#register">Register as a supplier →</a></div>
    </div>
    <div class="feature-ph"><img src="assets/sunflowers.jpg" alt="Sunflower fields in Tswaing" loading="lazy"></div>
  </article>
</div></section>'''
page("index.html","Tswaing Local Municipality | Delareyville, Ottosdal, Sanieshof","index.html",home,DAY_JS+FX_JS+EVENTS_JS+WEATHER_JS+SLIDER_JS)

# ---------- EVENTS ----------
events_pg = head("Events","Upcoming events","Community events, public meetings and Council sittings across Tswaing. Add any of them to your phone's calendar.") + '''
<section class="block tight textured"><div class="wrap">
  <div class="ev-grid">''' + "".join(ev_card(e, True) for e in EVENTS) + '''</div>
  <p class="fine">These events are examples to show the layout. The live page lists the municipality's real events.</p>
</div></section>'''
EV_DATA = json.dumps({k:{"t":t,"d":d,"date":date,"a":a,"b":b,"p":place} for k,t,d,date,a,b,place,tag in EVENTS})
events_js = '''<script>{''' + EV_HIDE_PAST + '''
const EV=''' + EV_DATA + ''';
const z=(d,t)=>{const [h,m]=t.split(":").map(Number);const x=new Date(Date.UTC(+d.slice(0,4),+d.slice(5,7)-1,+d.slice(8,10),h-2,m));return x.toISOString().replace(/[-:]/g,"").slice(0,15)+"Z";};
document.querySelectorAll(".ics").forEach(b=>b.addEventListener("click",()=>{const e=EV[b.dataset.k];
  const ics=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Tswaing LM//Events//EN","BEGIN:VEVENT","UID:"+b.dataset.k+"@tswaing.gov.za","DTSTAMP:"+z(e.date,e.a),"DTSTART:"+z(e.date,e.a),"DTEND:"+z(e.date,e.b),"SUMMARY:"+e.t,"LOCATION:"+e.p,"DESCRIPTION:"+e.d,"END:VEVENT","END:VCALENDAR"].join("\\r\\n");
  const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([ics],{type:"text/calendar"}));a.download=b.dataset.k+".ics";a.click();}));
if(!document.querySelector(".ev"))document.querySelector(".ev-grid").outerHTML='<p class="empty">No upcoming events. Check back soon.</p>';
}</script>'''
page("events.html","Events | Tswaing Local Municipality","events.html",events_pg,events_js)

# ---------- DOCUMENTS ----------
# Most asked for first: six cards for the documents residents come for, then every document in one list that the
# search and the topic buttons filter. The list is written into the page, so it works without JavaScript;
# the script shows it a batch at a time ("Show more documents").
_DOC_RX = re.compile(r'\{t:"([^"]*)",\s*c:"([^"]*)",\s*y:(\d+),\s*f:"([^"]*)"([^}]*)\}')
DOC_LIST = [dict(t=t, c=c, y=int(y), f=f, tender="tender:true" in rest, ext=f.rsplit(".", 1)[-1].lower())
            for t, c, y, f, rest in _DOC_RX.findall(_DOCS_JS)]
assert len(DOC_LIST) == _DOCS_JS.count("{t:"), "docs.js entry the Documents page could not read"
for _d in DOC_LIST: _d["url"] = "https://tswaing.gov.za" + _q(_unq(_d["f"]), safe=";,/?:@&=+$-_.!~*'()#")
DOC_LIST.sort(key=lambda d: -d["y"])          # newest first; docs.js order is kept within a year
DOC_TYPE = {"pdf": "PDF", "xlsx": "Excel spreadsheet", "docx": "Word document"}
# Topic buttons, in the order residents need them, with the words people use for each topic (matched by the search).
DOC_TOPICS = [("Budget & finance", "budget money spending tariff tariffs prices deposits recovery plan financial"),
              ("Property rates & valuation", "rates value valuation objection property land GVR"),
              ("Indigent support", "free basic services poor low income indigent subsidy"),
              ("Tenders", "tender bid bids procurement supply quotation"),
              ("Council & notices", "council notice meeting public participation mayor"),
              ("IDP & performance", "IDP report reports performance SDBIP quarterly annual oversight MPAC"),
              ("Vacancies", "job jobs work vacancy post advert")]
assert {c for c, _ in DOC_TOPICS} == set(DOC_CATS), "a docs.js category has no topic button"
DOC_TIPS = {"Tenders": 'Bids that are open now, and how to bid, are on the <a href="supply-chain.html#tenders">Supply Chain page</a>. Register on the Central Supplier Database before you bid.',
            "Vacancies": 'For open posts and how to apply, see the <a href="vacancies.html">Vacancies page</a>.'}
_doc_by_title = {d["t"]: d for d in DOC_LIST}
# (title in docs.js, shorter card title, icon, what it is for)
DOC_KEY = [("Tariffs for the 2026/27 financial year", "Tariffs 2026/27", "tag", "What you pay for electricity, water, refuse and rates from 1 July 2026."),
           ("Final Annual Budget 2026/27", None, "coins", "How the municipality plans to raise and spend its money this year."),
           ("General Valuation Roll 2025–2030", None, "home", "Look up the municipal value of your property."),
           ("Valuation objection form: residential", "Objection form: residential property", "form", "Disagree with your property value? Fill in this form."),
           ("Indigent support application form 2024/25", "Indigent support application form", "heart", "Apply for free basic services if your household income is low.")]
def _dmeta(d, cat=True):
    parts = ([d["c"]] if cat else []) + ([str(d["y"])] if cat else []) + ([DOC_TYPE[d["ext"]]] if d["ext"] != "pdf" else []) + ([] if cat else [str(d["y"])])
    return "".join(f"<span>{_h(p)}</span>" for p in parts) + ('<span class="dc-open">Open for bids</span>' if d["tender"] else "")
def doc_key(t, short, icon, what):
    d = _doc_by_title[t]
    return (f'<li><a class="dc-key" href="{d["url"]}" target="_blank" rel="noopener">{svg(icon, "dc-ki")}<span class="dc-kt"><b>{_h(short or t)}</b>'
            f'<span class="dc-kd">{_h(what)}</span><span class="dc-meta">{_dmeta(d, False)}</span></span>'
            f'<span class="sr">({DOC_TYPE[d["ext"]]}, opens in a new tab)</span></a></li>')
DOC_KEYS = ("".join(doc_key(*k) for k in DOC_KEY)
            + f'<li><a class="dc-key" href="supply-chain.html#tenders">{svg("case", "dc-ki")}<span class="dc-kt"><b>Open tenders</b>'
              '<span class="dc-kd">Invitations to bid that are open now, and how to bid.</span></span></a></li>')
def doc_row(d):
    icon = "form" if d["ext"] == "docx" or re.search(r"\bform\b", d["t"], re.I) else "doc"
    return (f'<li data-c="{_h(d["c"])}"><a class="dc-row" href="{d["url"]}" target="_blank" rel="noopener">{svg(icon, "dc-i")}'
            f'<span class="dc-rt"><b>{_h(d["t"])}</b><span class="dc-meta">{_dmeta(d)}</span></span>{svg("ext", "dc-go")}'
            f'<span class="sr">({DOC_TYPE[d["ext"]]}, opens in a new tab)</span></a></li>')
DOC_CHIPS = ('<a href="documents.html" data-cat="" aria-current="true">All topics</a>'
             + "".join(f'<a href="documents.html?cat={_enc(c)}" data-cat="{_h(c)}">{_h(c)}</a>' for c, _ in DOC_TOPICS))
DOCS_JS_PAGE = '<script>{' + ESC_JS + '''
const sec=document.getElementById("dc"),rows=[...document.querySelectorAll("#dc-list>li")],q=document.getElementById("dq"),
 more=document.getElementById("dc-more"),none=document.getElementById("dc-none"),tip=document.getElementById("dc-tip"),
 status=document.getElementById("dc-status"),head=document.getElementById("dc-all-h"),site=document.getElementById("dc-site"),
 chips=[...document.querySelectorAll(".dc-topics a")],dd=[...document.querySelectorAll("#dd-docs a[data-cat]")];
const STEP=matchMedia("(max-width:760px)").matches?6:8, K=''' + json.dumps(dict(DOC_TOPICS)) + ''', TIPS=''' + json.dumps(DOC_TIPS) + ''';
const STOP=new Set("and the of to for a an in on at is it i how do what where can me my get want need".split(" "));
// Titles and the topic, year and type first; a topic's everyday words only when no title matches ("free basic services").
const HAY=rows.map(li=>li.textContent.toLowerCase()), KW=rows.map(li=>(K[li.dataset.c]||"").toLowerCase());
const has=(h,x)=>{for(let i=h.indexOf(x);i>-1;i=h.indexOf(x,i+1))if(!i||!/[a-z0-9]/.test(h[i-1]))return true;return false;};   // x at the start of a word
// The longest search hint that fits the box (phones get a shorter one)
const PH=["Search documents, e.g. Section 52, 2024, objection form","Search, e.g. Section 52, 2024","Search, e.g. Section 52","Search documents"],cv=document.createElement("canvas").getContext("2d");
function fit(){const cs=getComputedStyle(q),room=q.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight)-4;cv.font=cs.fontSize+" "+cs.fontFamily;q.placeholder=PH.find(t=>cv.measureText(t).width<=room)||PH[PH.length-1];}
fit();document.fonts&&document.fonts.ready.then(fit);let ft=0;addEventListener("resize",()=>{clearTimeout(ft);ft=setTimeout(fit,150);});
let cat="",shown=STEP,said=0,last=[];
function apply(){
  const w=q.value.toLowerCase().split(/\\s+/).filter(x=>x&&!STOP.has(x));
  const inTopic=rows.map((li,i)=>i).filter(i=>!cat||rows[i].dataset.c===cat);
  let hit=inTopic.filter(i=>w.every(x=>has(HAY[i],x)));
  if(!hit.length&&w.length)hit=inTopic.filter(i=>w.every(x=>has(HAY[i]+" "+KW[i],x)));
  last=hit.map(i=>rows[i]);
  rows.forEach(li=>li.hidden=true); last.slice(0,shown).forEach(li=>li.hidden=false);
  more.hidden=last.length<=shown; none.hidden=last.length>0;
  site.href="search.html"+(q.value.trim()?"?q="+encodeURIComponent(q.value.trim()):"");
}
function say(){clearTimeout(said);said=setTimeout(()=>{status.textContent=last.length?"Matching documents are listed below.":"No document matches that.";},600);}
function setCat(c,push){
  cat=K[c]!==undefined?c:""; shown=STEP;
  chips.forEach(a=>a.dataset.cat===cat?a.setAttribute("aria-current","true"):a.removeAttribute("aria-current"));
  const on=chips.find(a=>a.dataset.cat===cat),bar=on.parentNode;   // on phones the topics scroll sideways: keep the chosen one in view
  if(bar.scrollWidth>bar.clientWidth&&(on.offsetLeft<bar.scrollLeft||on.offsetLeft+on.offsetWidth>bar.scrollLeft+bar.clientWidth))bar.scrollLeft=on.offsetLeft-20;
  dd.forEach(a=>a.dataset.cat===cat?a.setAttribute("aria-current","page"):a.removeAttribute("aria-current"));
  tip.innerHTML=TIPS[cat]||""; tip.hidden=!TIPS[cat];
  document.title=(cat?cat+" | Documents":"Documents & notices")+" | Tswaing Local Municipality";
  if(push){const p=new URLSearchParams();if(cat)p.set("cat",cat);if(q.value.trim())p.set("q",q.value.trim());history.pushState(null,"","documents.html"+(p.size?"?"+p:""));}
  apply();
}
function reveal(focus){
  const r=head.getBoundingClientRect();
  if(focus)head.focus({preventScroll:true});
  if(r.top<60||r.top>innerHeight*.6)head.scrollIntoView({behavior:document.documentElement.classList.contains("mo")?"smooth":"auto",block:"start"});
}
chips.forEach(a=>a.addEventListener("click",e=>{if(e.ctrlKey||e.metaKey||e.shiftKey)return;e.preventDefault();setCat(a.dataset.cat,true);say();}));
dd.forEach(a=>a.addEventListener("click",e=>{if(e.ctrlKey||e.metaKey||e.shiftKey)return;e.preventDefault();
  if(window.closeDD)closeDD();if(window.closeNav)closeNav();
  q.value="";setCat(a.dataset.cat,true);reveal(true);}));
more.addEventListener("click",()=>{const first=last[shown];shown+=STEP;apply();if(first)first.querySelector("a").focus();});
q.addEventListener("input",()=>{shown=STEP;apply();say();});
document.getElementById("dc-find").addEventListener("submit",e=>{e.preventDefault();q.blur();say();});
addEventListener("popstate",()=>{const p=new URLSearchParams(location.search);q.value=p.get("q")||"";setCat(p.get("cat")||"",false);});
const P=new URLSearchParams(location.search); q.value=P.get("q")||"";
setCat(P.get("cat")||"",false);
if(P.get("cat")||P.get("q"))reveal(false);
}</script>'''
docs = head("Documents &amp; notices", "Documents &amp; notices", "The documents people ask for most, then everything else. Search to find any document.") + f'''
<section class="block tight dc" id="dc"><div class="wrap">
  <h2 class="dc-h" id="dc-top-h">Most asked for</h2>
  <ul class="dc-keys" aria-labelledby="dc-top-h">{DOC_KEYS}</ul>
  <h2 class="dc-h" id="dc-all-h" tabindex="-1">All documents</h2>
  <form class="sv-find dc-find" id="dc-find" role="search" action="documents.html">{svg("search", "sv-fi")}<label class="sr" for="dq">Search documents</label><input id="dq" name="q" type="search" placeholder="Search documents" autocomplete="off" enterkeyhint="search"></form>
  <nav class="dc-topics" aria-label="Document topics">{DOC_CHIPS}</nav>
  <p class="dc-tip" id="dc-tip" hidden></p>
  <ul class="dc-list" id="dc-list">{"".join(doc_row(d) for d in DOC_LIST)}</ul>
  <p class="sv-none dc-none" id="dc-none" hidden>No document matches that. Try another word, <a id="dc-site" href="search.html">search the whole site</a> or <a href="contact.html">ask us</a>.</p>
  <button class="dc-more" id="dc-more" type="button" hidden>Show more documents{svg("down", "dc-mi")}</button>
  <p class="fine dc-fine">Documents open in a new tab, as PDFs unless they say otherwise.</p>
  <p class="sr" id="dc-status" role="status"></p>
</div></section>
{DOCS_JS_PAGE}'''
page("documents.html","Documents &amp; notices | Tswaing Local Municipality","documents.html",docs,"")

# ---------- COUNCIL ----------
people = [("NM","Cllr Norah Mahlangu","Mayor","Leads the executive and tables the IDP and budget."),
          ("SL","Cllr Sam Letlakane","Speaker","Chairs Council meetings and oversees ward committees."),
          ("ZM","Cllr Zein Molehabangwe","Chief Whip","Keeps Council business running between parties."),
          ("PM","Cllr Papi Molatudi","Chairperson, MPAC","Leads oversight of how public money was spent."),
          ("BP","Mr Borman Phutiyagae","Acting Municipal Manager","Heads the administration and is the accounting officer.")]
depts = [
 ("Office of the Municipal Manager","Planning, performance and economic development",
  [("Integrated Development Planning","Mr Edward Maano, Manager"),("Local Economic Development","Mr Staff Mopalami, Manager"),("Performance management","Ms Agreenet Monnapula, M&amp;E Officer"),("Internal audit and risk","")]),
 ("Corporate Services","Administration, people and council support",
  [("Corporate administration","Ms Ouma Tlhale, Manager"),("Human resources","Mr Lebogang Letlakane, Manager"),("Council secretariat and records","")]),
 ("Community Services","Services in your street and community",
  [("Waste removal and landfill sites",""),("Parks, cemeteries and community halls",""),("Libraries",""),("Traffic services","")]),
 ("Finance","Money in, money out, and accountability",
  [("Billing, accounts and the indigent register",""),("Property rates and valuation",""),("Budget and financial reporting",""),("Supply chain management","")]),
 ("Technical Services","Roads, electricity and infrastructure projects. Acting Director: Mr Kutlwano Dikgwatlhe",
  [("Roads &amp; stormwater","Mr Thabang Mathabatha, Manager · 053 948 0074. Maintains and builds roads and stormwater drains, and improves road safety."),
   ("Electricity &amp; mechanical","053 948 1630. Electricity supply, street and community lighting, new connections, fleet and workshop."),
   ("Water &amp; sanitation","Works with Ngaka Modiri Molema District, which provides water and sanitation: connections, emergency water tankers, VIP toilets and treatment works."),
   ("Project Management Unit","Mr Kutlwano Dikgwatlhe, Manager. Plans and manages grant-funded capital projects.")])]
YEAR = [("Jul","New financial year starts","The budget and the Service Delivery and Budget Implementation Plan (SDBIP) take effect.",None),
        ("Aug","Process plan tabled","The Mayor tables the timetable for preparing next year's IDP and budget.",None),
        ("Jan","Mid-year check","The mid-year budget and performance assessment, and the annual report, are tabled.",("Mid-year assessment 2025/26",DOC+"2026/MIDTERM_PERFOMANCE_ASSESSMENT_REPORT_2025_2026_SIGNED.pdf")),
        ("Mar","Drafts tabled and oversight","The draft IDP and budget are tabled. MPAC reports on the annual report.",("MPAC Oversight Report 2024/25",DOC+"2026/MPAC_Oversight_Report_2024-2025.pdf")),
        ("Apr","Your say","Public participation meetings on the draft IDP and budget are held across the wards.",("IDP Executive Summary",DOC+"2026/Tswaing_IDP_Executive_Summary.pdf")),
        ("May","Final budget adopted","Council adopts the final IDP, budget and tariffs for the new year.",("Final Budget 2026/27",DOC+"2026/2026-27_Budget.pdf")),
        ("Jun","Plan for delivery","The Mayor approves the SDBIP, which sets quarterly delivery targets.",None)]
leader = '<div class="council small lift">' + "".join(f'<div class="person">{portrait(n)}<b>{n}</b><span>{r}</span><p>{d}</p></div>' for i,n,r,d in people) + '</div><p class="fine">Names are from the current website. They need confirming after the 2026 local government election.</p>'
deps = '<div class="deps">' + "".join(f'<details class="dep"{" open" if k==4 else ""}><summary><b>{n}</b><span>{s}</span></summary><ul>' + "".join(f'<li><b>{u}</b>{f"<span>{w}</span>" if w else ""}</li>' for u,w in units) + '</ul></details>' for k,(n,s,units) in enumerate(depts)) + '</div>'
wards = '<p class="fine" style="margin-top:0">Each ward elects a councillor, who chairs a ward committee of up to ten residents. Councillor details will be added once the 2026 election results are confirmed.</p><div class="wards">' + "".join(f'<div class="ward"><b>Ward {n}</b><span>Councillor to be confirmed</span></div>' for n in range(1,16)) + '</div>'
year = '<p class="fine" style="margin-top:0">Every municipality follows the same yearly cycle. The financial year runs from July to June.</p><ol class="year">' + "".join(f'<li><span class="mo">{m}</span><b>{t}</b><p>{d}</p>{f"<a href=\"{l[1]}\">{l[0]} ↗</a>" if l else ""}</li>' for m,t,d,l in YEAR) + '</ol>'
council = head("Council","Council &amp; administration","Who leads Tswaing, the 15 wards, and when you can have your say. For the administration, see <a href=\"directorates.html\">Directorates</a>.") + f'''
<section class="block tight textured"><div class="wrap">
  {sections([("leadership","Leadership",leader),("wards","Wards",wards),("year","The year in Council",year)])}
</div></section>'''
page("council.html","Council | Tswaing Local Municipality","council.html",council,SECTIONS_JS)

# ---------- DIRECTORATES ----------
# Everyone gets their own box. One directorate is shown at a time, picked from the menu.
T = None   # name to be confirmed
TEL = lambda n: f'<a href="tel:{n.replace(" ","")}">{n}</a>'
DIRECTORATES = [
 ("mm","Office of the Municipal Manager","Leads the administration. Planning, performance and economic development.",
  [("Mr Borman Phutiyagae","Acting Municipal Manager","Head of the administration and accounting officer",None),
   ("Mr Edward Maano","Manager","Integrated Development Planning",None),
   ("Mr Staff Mopalami","Manager","Local Economic Development",None),
   ("Ms Agreenet Monnapula","M&amp;E Officer","Performance management",None),
   (T,"Manager","Internal audit and risk",None)]),
 ("corporate","Corporate Services","Administration, people and support to Council.",
  [(T,"Director","Corporate Services",None),
   ("Ms Ouma Tlhale","Manager","Corporate administration",None),
   ("Mr Lebogang Letlakane","Manager","Human resources",None),
   (T,"Manager","Council secretariat and records",None)]),
 ("community","Community Services","Refuse, parks, cemeteries, libraries and traffic.",
  [(T,"Director","Community Services",None),
   (T,"Manager","Waste removal and landfill sites",None),
   (T,"Manager","Parks, cemeteries and halls",None),
   (T,"Manager","Libraries",None),
   (T,"Chief Traffic Officer","Traffic services",None)]),
 ("finance","Finance","Money in, money out, and accountability.",
  [(T,"Chief Financial Officer","Finance",None),
   (T,"Manager","Billing, accounts and the indigent register",None),
   (T,"Manager","Property rates and valuation",None),
   (T,"Manager","Budget and reporting",None),
   (T,"Manager","Supply chain management",None)]),
 ("technical","Technical Services","Roads, electricity, building control and infrastructure projects.",
  [("Mr Kutlwano Dikgwatlhe","Acting Director","Technical Services",None),
   ("Mr Thabang Mathabatha","Manager","Roads &amp; stormwater","053 948 0074"),
   (T,"Manager","Electricity &amp; mechanical","053 948 1630"),
   ("Mr Kutlwano Dikgwatlhe","Manager","Project Management Unit",None),
   (T,"Coordinator","Water &amp; sanitation, with Ngaka Modiri Molema District",None)]),
 ("council-offices","Offices of Council","Staff who support the Mayor, the Speaker and oversight. For the councillors themselves, see <a href=\"council.html\">Council</a>.",
  [("Mr Thabang Lehana","Manager","Office of the Mayor",None),
   ("Ms Lerato Mosella","Secretary","Office of the Mayor",None),
   ("Mr Tumelo Skosana","Acting Manager","Office of the Speaker",None),
   ("Ms Dikeledi Molete","Secretary","Office of the Speaker",None),
   ("Mr Mokao Letsoalo","Manager","MPAC",None)])]
def pcard(who, role, unit, tel, lead=False):
    return (f'<div class="pcard{" lead" if lead else ""}">{portrait(who)}'
            f'{"<span class=\"lead-tag\">Head</span>" if lead else ""}<b>{who or "To be confirmed"}</b><span class="role">{role}</span><span class="unit">{unit}</span>'
            f'{f"<span class=\"tel\">{TEL(tel)}</span>" if tel else ""}</div>')
def dsection(k, n, d, ppl):
    lead = k != "council-offices"
    return (f'<p class="dd-desc">{d}</p><div class="pgrid">' + "".join(pcard(*x, lead=(lead and i==0)) for i,x in enumerate(ppl)) + '</div>')
direct = head('Directorates',"Directorates","Who runs each part of the administration. Every office is on the switchboard: <a href=\"tel:0539480900\">053 948 0900</a>.") + f'''
<section class="block tight textured"><div class="wrap">
  {sections([(k,n,dsection(k,n,d,ppl)) for k,n,d,ppl in DIRECTORATES])}
  <p class="fine">Names are from the current website. Portraits and the posts marked “To be confirmed” will be added once the municipality supplies them.</p>
</div></section>'''
page("directorates.html","Directorates | Tswaing Local Municipality","directorates.html",direct,SECTIONS_JS)

# ---------- SUPPLY CHAIN ----------
SCM_OPEN = [("Supply and delivery of meter seals and uPVC pipes",DOC+"INVITATION_TO_BID_1.pdf"),
            ("Supply and delivery of water saddles",DOC+"Notices/INVITATION_TO_BID_2.pdf"),
            ("Supply and delivery of water",DOC+"Notices/INVITATION_TO_BID_3.pdf")]
def bidlist(items):
    return '<ul class="bids">' + "".join(f'<li><a href="{u}" target="_blank" rel="noopener"><span class="ft pdf">PDF</span><span class="t"><b>{t}</b><small>{m}</small></span><span class="go">Open ↗</span></a></li>' for t,u,m in items) + '</ul>'
def extable(head_, rows):
    return ('<div class="tbl-wrap"><table class="tbl"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head_) + '</tr></thead><tbody>'
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + '</tbody></table></div>')
EX = '<span class="tag-ex">Example</span> '
scm_open = ('<p class="lead-s">Bids above R300 000. Read the bid document for the closing date, any compulsory briefing session and the documents you must include.</p>'
            + bidlist([(t,u,"Invitation to bid · 2026") for t,u in SCM_OPEN])
            + '<p class="fine">Older adverts are in <a href="documents.html?cat=Tenders">Documents → Tenders</a>.</p>')
scm_results = ('<p class="lead-s">Who won each tender, for how much, and their B-BBEE level, published after the award.</p>'
            + extable(["Bid","Awarded to","Amount","B-BBEE"],[[EX+"TLM/SCM/04/2026: Road marking paint","Example Trading (Pty) Ltd","R 412 300.00","Level 1"],[EX+"TLM/SCM/02/2026: Security services","Sample Security CC","R 1 284 000.00","Level 2"]]))
scm_quotes = ('<p class="lead-s">Purchases from R30 000 to R300 000. Quotations are usually open for seven days.</p>'
            + extable(["Request","Closes","Document"],[[EX+"Repair of borehole pump, Sanieshof","18 December 2026","RFQ (PDF)"],[EX+"Printing of IDP summary booklets","15 January 2027","RFQ (PDF)"]]))
scm_qresults = ('<p class="lead-s">Quotations awarded each month.</p>'
            + extable(["Request","Awarded to","Amount"],[[EX+"Catering for ward committee training","Example Catering","R 38 450.00"],[EX+"Supply of protective clothing","Sample Supplies","R 96 120.00"]]))
scm_register = '''<p class="lead-s">You must be on the national Central Supplier Database (CSD) to sell to any municipality. Registration is free.</p>
  <ol class="steps-n"><li><b>Register on the CSD</b> at <a href="https://secure.csd.gov.za" target="_blank" rel="noopener">csd.gov.za ↗</a>, with your company documents, tax number and bank details.</li>
  <li><b>Keep your tax status compliant.</b> The CSD checks it with SARS.</li>
  <li><b>Get a B-BBEE certificate or sworn affidavit</b> to claim preference points.</li>
  <li><b>Quote your CSD supplier number</b> on every bid and quotation you send us.</li></ol>
  <p class="warn">Nobody may charge you to register or to be put on a supplier list. Report it to <a href="tel:0539480900">053 948 0900</a>.</p>'''
scm_plan = '''<p class="lead-s">What the municipality plans to buy this financial year, and roughly when. It helps suppliers prepare.</p>
  <div class="placeholder-doc"><span class="ft pdf">PDF</span><div><b>Procurement plan 2026/27</b><small>To be published by the municipality</small></div></div>'''
scm_policies = '''<p class="lead-s">The rules that every purchase must follow.</p>
  <div class="placeholder-doc"><span class="ft pdf">PDF</span><div><b>Supply Chain Management Policy</b><small>To be uploaded</small></div></div>
  <div class="placeholder-doc"><span class="ft pdf">PDF</span><div><b>Preferential Procurement Policy</b><small>To be uploaded</small></div></div>
  <p class="fine">These follow the MFMA Supply Chain Management Regulations and the Preferential Procurement Policy Framework Act.</p>'''
SCM = [("tenders","Open tenders",scm_open),("tender-results","Tender results",scm_results),("quotations","Open quotations",scm_quotes),
       ("quotation-results","Quotation results",scm_qresults),("register","Supplier registration",scm_register),("plan","Procurement plan",scm_plan),("policies","SCM policies",scm_policies)]
scm = head("Supply Chain","Supply Chain","Tenders, quotations and how to become a supplier to Tswaing Local Municipality.") + f'''
<section class="block tight textured"><div class="wrap">
  {sections(SCM)}
</div></section>'''
page("supply-chain.html","Supply Chain | Tswaing Local Municipality","supply-chain.html",scm,SECTIONS_JS)

# ---------- VACANCIES ----------
JOBS = [("Electrician","Technical Services · Electricity","Delareyville","Permanent","23 January 2027","TLM/TS/01/2027",
         ["N3 and a trade test certificate as an electrician","Code EB driving licence","Two years' experience on low and medium voltage networks"]),
        ("Finance interns (2 posts)","Finance","Delareyville","24-month internship","30 January 2027","TLM/FIN/INT/2027",
         ["Degree or diploma in accounting or finance","Unemployed South African, aged 18 to 35","No previous finance internship"]),
        ("General workers: parks (3 posts)","Community Services","Ottosdal","12-month contract","16 January 2027","TLM/CS/03/2027",
         ["Able to read and write","Live in Ottosdal or nearby","Physically fit for outdoor work"])]
jobcards = "".join(f'''<article class="job"><div class="job-top"><span class="tag-ex">Example</span><span class="closes">Closes <b>{c}</b></span></div>
  <h3>{t}</h3><p class="job-meta">{dpt}</p><p class="chips-s"><span>{typ}</span><span>{town}</span><span>Ref {ref}</span></p>
  <details><summary>Requirements</summary><ul>''' + "".join(f"<li>{r}</li>" for r in req) + '''</ul></details></article>''' for t,dpt,town,typ,c,ref,req in JOBS)
vac = head("Vacancies","Work for Tswaing","Jobs, internships and learnerships at the municipality. It is free to apply: we never ask for money.") + f'''
<section class="block tight textured"><div class="wrap vac">
  <div>
    <h2 class="sec-h">Open posts</h2>
    <div class="jobs">{jobcards}</div>
    <p class="fine">The three posts above are examples to show the layout. The live page lists the municipality's real adverts.</p>
    <h3 class="past-h">Past adverts</h3>
    <ul class="past"><li><a href="{DOC}CLO_Advert_-_Ward_14_Roads_Phase_1.pdf" target="_blank" rel="noopener">Community Liaison Officer: Ward 14 roads, phase 1 <span>2024 · PDF ↗</span></a></li>
      <li><a href="documents.html?cat=Vacancies">All vacancy adverts in Documents →</a></li></ul>
  </div>
  <aside class="apply" id="apply"><h2>How to apply</h2>
    <ol><li><b>Fill in the application form (Z83).</b> Get it from Human Resources at the head office.</li>
      <li><b>Attach your CV</b> and certified copies of your ID and qualifications.</li>
      <li><b>Quote the reference number</b> and hand it in at the head office before the closing date.</li></ol>
    <p class="fine">If we have not contacted you within three months of the closing date, please take it that your application was not successful.</p>
    <p class="warn">Nobody may ask you for money to apply or to get a job here. Report it to <a href="tel:0539480900">053 948 0900</a>.</p>
    <a class="btn ghost" href="contact.html#subscribe">Get job alerts by SMS</a>
  </aside>
</div></section>'''
page("vacancies.html","Vacancies | Tswaing Local Municipality","vacancies.html",vac)

# ---------- NEWS ----------
LEAD_STORY = f'''<div class="wrap"><article class="pstory" id="public-meeting" aria-labelledby="pm-h">
  <div class="pstory-ph">{photo_img("meeting-3","(max-width:1020px) calc(100vw - 64px), 660px",lazy=False)}</div>
  <div class="pstory-body"><span class="pill g">Community</span>
    <h2 id="pm-h">{MEETING_TITLE}</h2>
    <p>{MEETING_TEXT}</p></div>
</article></div>'''
_card_sizes = "(max-width:760px) calc(100vw - 40px), (max-width:1020px) calc(50vw - 30px), 380px"
news = head("News","News from Tswaing","Council decisions, projects and community updates.") + f'''
<section class="block tight textured">{LEAD_STORY}<div class="wrap news row3 lift">
  <article class="story">{photo_img("chamber",_card_sizes)}<div class="body"><span class="pill o">Council</span> <time class="when">2026</time>
    <h3><a href="{DOC}Notice of Inaugural Council Meeting copy.pdf">Newly elected Council holds its inaugural meeting</a></h3>
    <p>The first meeting of the newly elected Council has been called. Read the official notice.</p></div></article>
  <article class="story">{photo_img("offices",_card_sizes)}<div class="body"><span class="pill g">Budget</span> <time class="when">2026</time>
    <h3><a href="{DOC}2026/2026-27_Budget.pdf">2026/27 Budget and tariffs published</a></h3>
    <p>The final annual budget and the tariffs for the new financial year are available.</p></div></article>
  <article class="story">{photo_img("school",_card_sizes)}<div class="body"><span class="pill">Property</span> <time class="when">2026</time>
    <h3><a href="{DOC}2026/Public Notice - Supplementary Valuation Roll.pdf">Supplementary Valuation Roll open for inspection</a></h3>
    <p>Property owners can inspect the supplementary roll and lodge objections.</p></div></article>
</div>
<div class="wrap"><nav class="pager" aria-label="News pages"><button disabled><span aria-hidden="true">‹</span> Previous</button><button>Next <span aria-hidden="true">›</span></button></nav></div>
</section>'''
page("news.html","News | Tswaing Local Municipality","news.html",news)

# ---------- ABOUT ----------
about = head("About","About Tswaing","A Category B municipality in the Ngaka Modiri Molema District, North West Province.") + '''
<section class="block tight textured"><div class="wrap split">
  <div>
    <p>Tswaing Local Municipality is one of five local municipalities in the Ngaka Modiri Molema District. The head office is in Delareyville; the other main towns are Ottosdal and Sanieshof, with villages and farms between them. Tswaing means "place of salt" in Setswana.</p>
    <p>The municipality provides electricity, roads, refuse removal, community services and property rates. Water and sanitation are provided by Ngaka Modiri Molema District Municipality. Farming drives the local economy, with maize and sunflowers the main crops.</p>
    <div class="facts lift"><div class="fact"><b>15</b><span>wards</span></div><div class="fact"><b>130 478</b><span>people (2010 estimate)</span></div><div class="fact"><b>81.5%</b><span>speak Setswana at home</span></div></div>
    <div class="towns"><span class="pill">Delareyville (head office)</span><span class="pill">Ottosdal</span><span class="pill">Sanieshof</span><span class="pill g">Agisanang</span><span class="pill g">Letsopa</span><span class="pill g">Geysdorp</span></div>
    <p class="fine">Population figures will be updated from Census 2022.</p>
  </div>
  <figure class="photo-stack"><img src="assets/sunflowers.jpg" alt="Sunflower fields in Tswaing" loading="lazy"><img class="back" src="assets/offices.jpg" alt="Tswaing municipal offices in Delareyville" loading="lazy"></figure>
</div></section>'''
page("about.html","About | Tswaing Local Municipality","about.html",about)

# ---------- SERVICES ----------
# Two questions: what is it about (a topic), then what do you need (a service in that topic). A service opens its
# details panel. The search box above both matches service names and summaries, and the everyday words people use
# for them (the k field in services.js, e.g. "bins" for refuse). The topics, their order and their short descriptions
# come from the Services menu (DROPDOWNS) and must match SERVICE_GROUPS in services.js. The lists are written into the
# page, so it still shows every service if its script does not run.
from html import escape as _h
SVC_TOPICS = [(u.split("#")[1], name, desc, icon) for u, name, desc, _a, _s, icon in DROPDOWNS["services.html"][1] if "#" in u]
_SVC_SRC = (ROOT/"services.js").read_text(encoding="utf-8")
SVC_LIST = re.findall(r'\{id:"([^"]+)",\s*g:"([^"]+)",\s*t:"([^"]+)",\s*s:"([^"]+)"', _SVC_SRC)
assert len(SVC_LIST) == _SVC_SRC.count('{id:"') and {x[1] for x in SVC_LIST} == {x[0] for x in SVC_TOPICS}, "services.js and the Services menu disagree"
def svc_row(i, t, s):
    return f'<li><a class="sv-row" href="#svc-{i}"><span class="sv-rt"><b>{_h(t)}</b><small>{_h(s)}</small></span>{svg("chev", "sv-go")}</a></li>'
def svc_topic(n, g, name, desc, icon):
    cur = ' aria-current="true"' if n == 0 else ""
    return f'<li><a class="sv-topic" href="#{g}"{cur}>{svg(icon, "sv-ti")}<span class="sv-tt"><b>{name}</b><small>{desc}</small></span></a></li>'
def svc_list(n, g, name):
    rows = "".join(svc_row(i, t, s) for i, gg, t, s in SVC_LIST if gg == g)
    return f'<div class="sv-q2{" on" if n == 0 else ""}" data-g="{g}"><h2 class="sv-h" tabindex="-1">{name}: what do you need?</h2><ul class="sv-list">{rows}</ul></div>'
# Shows the topic named in the address (#pay, or the topic of #svc-indigent) before the page is first drawn.
SVC_FIRST = '''<script>{const s=document.getElementById("sv");let h="";try{h=decodeURIComponent(location.hash.slice(1));}catch(e){}
const r=h.startsWith("svc-")&&s.querySelector('.sv-row[href="#'+CSS.escape(h)+'"]'),g=r?r.closest(".sv-q2").dataset.g:h,q=g&&s.querySelector('.sv-q2[data-g="'+CSS.escape(g)+'"]');
s.classList.add("sv-js");if(q){s.querySelectorAll(".sv-q2").forEach(e=>e.classList.toggle("on",e===q));
s.querySelectorAll(".sv-topic").forEach(a=>{if(a.getAttribute("href")==="#"+g)a.setAttribute("aria-current","true");else a.removeAttribute("aria-current");});}}</script>'''
services = head("Services", "All services", "Search for a service, or choose a topic and then the service you need. Each one shows what you need, how it works and where to go.") + f'''
<section class="block tight sv" id="sv"><div class="wrap">
  <form class="sv-find" id="sv-find" role="search" action="search.html">{svg("search", "sv-fi")}<label class="sr" for="sq">Search services</label><input id="sq" name="q" type="search" placeholder="Search, e.g. bins, power cut" autocomplete="off" enterkeyhint="search"></form>
  <div id="sv-ask">
    <h2 class="sv-h" id="sv-q1">What is it about?</h2>
    <ul class="sv-topics" aria-labelledby="sv-q1">{"".join(svc_topic(n, *t) for n, t in enumerate(SVC_TOPICS))}</ul>
    {"".join(svc_list(n, g, name) for n, (g, name, _d, _i) in enumerate(SVC_TOPICS))}
    <p class="sv-more">Not sure where it belongs? <a href="contact.html">Ask us</a> and we will point you to the right office.</p>
  </div>
  <div class="sv-res" id="sv-res" hidden>
    <div class="sv-res-hd"><h2 class="sv-h" id="sv-res-h" tabindex="-1">Results for “<span id="sv-res-q"></span>”</h2><button type="button" class="sv-clear" id="sv-clear">Clear search</button></div>
    <ul class="sv-list" id="sv-res-list"></ul>
    <p class="sv-none" id="svc-empty" hidden>No service matches that. Try another word, <a href="search.html" id="svc-search">search the whole site</a> or <a href="contact.html">ask us</a>.</p>
  </div>
  <p class="sr" id="sv-status" role="status"></p>
</div></section>
{SVC_FIRST}
<div class="drawer-back" id="drawer-back" hidden></div>
<aside class="drawer" id="drawer" role="dialog" aria-modal="true" aria-labelledby="dr-title" hidden>
  <button class="drawer-x" id="drawer-x" aria-label="Close">×</button>
  <div id="drawer-body"></div>
</aside>'''
_SVC_IC = json.dumps({k: '<svg viewBox="0 0 24 24" fill="currentColor" fill-rule="evenodd" aria-hidden="true" focusable="false">' + ICON[k] + '</svg>' for k in ("check", "pin", "doc", "chev")})
svc_js = '<script src="services.js"></script><script src="docs.js"></script><script>{' + ESC_JS + '''
const IC=''' + _SVC_IC + ''';
const S=document.getElementById("sv"),G=SERVICE_GROUPS.map(x=>x[0]),GN=Object.fromEntries(SERVICE_GROUPS);
const lists=[...S.querySelectorAll(".sv-q2")],topics=[...S.querySelectorAll(".sv-topic")];
const sq=document.getElementById("sq"),ask=document.getElementById("sv-ask"),res=document.getElementById("sv-res"),rl=document.getElementById("sv-res-list"),none=document.getElementById("svc-empty"),st=document.getElementById("sv-status");
const mo=document.documentElement.classList.contains("mo");
let topic=(S.querySelector(".sv-q2.on")||lists[0]).dataset.g,want=false;
// First question: which topic is shown
function setTopic(g){topic=g;lists.forEach(e=>e.classList.toggle("on",e.dataset.g===g));
  topics.forEach(a=>{if(a.getAttribute("href")==="#"+g)a.setAttribute("aria-current","true");else a.removeAttribute("aria-current");});}
function reveal(focus,smooth){const h=S.querySelector(".sv-q2.on .sv-h");if(!h)return;if(focus)h.focus({preventScroll:true});
  const t=h.getBoundingClientRect().top;if(t<60||t>innerHeight*.7)h.scrollIntoView({block:"start",behavior:smooth&&mo?"smooth":"instant"});}
// Search: every word must start a word in the name, the everyday words or the summary. A whole-word match counts
// for more than the start of a longer word ("grave" before "gravel"), and the name counts for more than the rest.
const row=s=>`<li><a class="sv-row" href="#svc-${s.id}"><span class="sv-rt"><b>${esc(s.t)}</b><small>${esc(s.s)}</small></span><span class="sv-go">${IC.chev}</span></a></li>`;
const STOP=new Set("and the of to for a an in on at is it i how do what where can me my get want need".split(" "));
const HAY=SERVICES.map(s=>[s,s.t.toLowerCase(),(s.k||"").toLowerCase(),(s.s+" "+GN[s.g]).toLowerCase()]);
const wordRx=w=>{const e=w.replace(/[.*+?^${}()|[\\]\\\\]/g,"\\\\$&");return [new RegExp("\\\\b"+e+"\\\\b"),new RegExp("\\\\b"+e)];};
function find(q){const ws=q.toLowerCase().split(/[\\s,.;:!?()&\\/"“”]+/).filter(w=>w.length>1&&!STOP.has(w));if(!ws.length)return null;const R=ws.map(wordRx);
  return HAY.map(([s,t,k,r])=>{let n=0;for(const [x,p] of R){const v=x.test(t)?6:p.test(t)?5:x.test(k)?4:p.test(k)?3:x.test(r)?2:p.test(r)?1:0;if(!v)return null;n+=v;}return [s,n];})
    .filter(Boolean).sort((a,b)=>b[1]-a[1]).map(x=>x[0]);}
let tm=0;
function search(){const q=sq.value.trim(),f=find(q);clearTimeout(tm);
  if(!f){ask.hidden=false;res.hidden=true;st.textContent="";return;}
  ask.hidden=true;res.hidden=false;document.getElementById("sv-res-q").textContent=q;
  rl.innerHTML=f.map(row).join("");rl.hidden=!f.length;none.hidden=!!f.length;
  document.getElementById("svc-search").href="search.html?q="+encodeURIComponent(q);
  tm=setTimeout(()=>{st.textContent=f.length?"Matching services are listed below the search box.":"No service matches that."},600);}
sq.addEventListener("input",search);
document.getElementById("sv-find").addEventListener("submit",e=>{e.preventDefault();search();if(!res.hidden)document.getElementById("sv-res-h").focus();});
document.getElementById("sv-clear").addEventListener("click",()=>{sq.value="";search();sq.focus();});
// Second answer: the service's details panel
const drawer=document.getElementById("drawer"),back=document.getElementById("drawer-back"),body=document.getElementById("drawer-body");
let lastFocus=null,pushed=false;
function open(s,inPage){
  if(drawer.hidden){lastFocus=document.activeElement;if(!lastFocus||lastFocus===document.body)lastFocus=S.querySelector('.sv-q2.on .sv-row[href="#svc-'+s.id+'"]');}
  pushed=inPage;
  const docs=s.q?DOCS.filter(d=>(d.t+" "+d.c).toLowerCase().includes(s.q.toLowerCase())).slice(0,3):[];
  body.innerHTML=`<p class="dr-grp">${esc(GN[s.g])}</p><h2 id="dr-title">${esc(s.t)}</h2><p class="lead">${esc(s.s)}</p>
   ${s.need.length?`<h3>What you need</h3><ul class="dr-ticks">${s.need.map(n=>`<li>${IC.check}${esc(n)}</li>`).join("")}</ul>`:""}
   ${s.steps.length?`<h3>How it works</h3><ol class="dr-steps">${s.steps.map(n=>`<li>${esc(n)}</li>`).join("")}</ol>`:""}
   <h3>Where to go</h3><p class="dr-where">${IC.pin}<span>${esc(s.where)}</span></p>
   ${s.note?`<p class="dr-note">${esc(s.note)}</p>`:""}
   ${docs.length?`<h3>Forms and documents</h3><ul class="dr-docs">${docs.map(d=>`<li><a href="${esc(d.url)}" target="_blank" rel="noopener">${IC.doc}<span class="dr-dt">${esc(d.t)}</span><span class="dr-nt" aria-hidden="true">↗</span><span class="sr"> (${esc(d.ext.toUpperCase())}, opens in a new tab)</span></a></li>`).join("")}</ul>`:""}
   <p class="dr-go"><a class="dr-btn" href="${esc(s.a[1])}">${esc(s.a[0])}</a></p>
   <p class="fine">Requirements shown are typical and are being confirmed with the municipality.</p>`;
  if(drawer.hidden){drawer.hidden=back.hidden=false;requestAnimationFrame(()=>{drawer.classList.add("open");back.classList.add("open");});document.body.style.overflow="hidden";}
  drawer.scrollTop=0;document.getElementById("drawer-x").focus();}
function shut(){if(drawer.hidden)return;drawer.classList.remove("open");back.classList.remove("open");document.body.style.overflow="";
  setTimeout(()=>{if(!drawer.classList.contains("open"))drawer.hidden=back.hidden=true;},200);
  const f=lastFocus;lastFocus=null;if(f&&document.contains(f))f.focus();}
function close(){if(pushed){pushed=false;history.back();}else{history.replaceState(null,"",location.pathname+location.search+"#"+topic);shut();}}
document.getElementById("drawer-x").addEventListener("click",close);back.addEventListener("click",close);
document.addEventListener("keydown",e=>{if(drawer.hidden||!drawer.classList.contains("open"))return;if(e.key==="Escape")close();
  if(e.key==="Tab"){const f=[...drawer.querySelectorAll("a,button")];const a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus();}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus();}}});
// The address says what to show: #pay is a topic, #svc-indigent a service
function route(load){let h="";try{h=decodeURIComponent(location.hash.slice(1));}catch(e){}
  if(h.startsWith("svc-")){const s=SERVICES.find(x=>x.id===h.slice(4));if(s){setTopic(s.g);open(s,!load);want=false;return;}}
  shut();
  if(G.includes(h)){if(h!==topic)setTopic(h);if(load)reveal(false,false);else if(want)reveal(true,true);}
  else if(!h&&!load&&topic!==G[0])setTopic(G[0]);
  want=false;}
document.addEventListener("click",e=>{const a=e.target.closest&&e.target.closest("a[href]");if(!a||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
  const u=new URL(a.href,location.href),g=u.hash.slice(1);if(u.pathname!==location.pathname||!G.includes(g))return;
  if(sq.value){sq.value="";search();}
  if(u.hash===location.hash){e.preventDefault();setTopic(g);reveal(true,true);}else want=true;});
addEventListener("hashchange",()=>route(false));
search();route(true);
}</script>'''
page("services.html","Services | Tswaing Local Municipality","services.html",services,svc_js)

# ---------- FAQ (used by Contact and Search) ----------
FAQ = [
 ("Who do I call about water or sewer problems?","Water and sanitation are provided by Ngaka Modiri Molema District Municipality. Report the problem to us and we pass it on to the district, or contact the district directly.","services.html#svc-water"),
 ("My electricity is off. Is it planned?","Check Today in Tswaing on the home page and the power interruption notices. If nothing is planned, report it on 053 948 1630 or online. If Eskom supplies your area directly, call Eskom on 08600 37566.","services.html#svc-electricity"),
 ("How do I apply for indigent support?","Complete the indigent application form, attach your ID, proof of income (or an affidavit) and your municipal account, and hand it in at any municipal office. Apply again every financial year.","services.html#svc-indigent"),
 ("How do I object to my property's value?","While the valuation roll is open for inspection, complete the objection form for your property type and hand it in before the closing date in the public notice.","services.html#svc-objection"),
 ("How do I become a municipal supplier?","Register on the national Central Supplier Database (csd.gov.za), then quote your CSD number on every bid or quotation.","services.html#svc-supplier"),
 ("When are the municipal offices open?","Monday to Friday, 07:30 to 16:30. The head office is on the corner of General Delarey and Government Street, Delareyville.","contact.html#visit"),
 ("How do I find my ward councillor?","See the Wards tab on the Council page. Councillor details are being updated after the 2026 election.","council.html#wards"),
 ("When can I comment on the budget?","The draft IDP and budget are tabled in March, and public participation meetings follow in April. See The year in Council.","council.html#year"),
]
faq_html = '<div class="faq">' + "".join(f'<details><summary>{q}</summary><p>{a}</p><a href="{l}">More →</a></details>' for q,a,l in FAQ) + '</div>'

# ---------- CONTACT ----------
dirs = [("Office of the Municipal Manager",["Mr Borman Phutiyagae, Acting Municipal Manager"]),
        ("Office of the Mayor",["Cllr Norah Mahlangu, Mayor","Mr Thabang Lehana, Manager","Ms Lerato Mosella, Secretary"]),
        ("Office of the Speaker",["Cllr Sam Letlakane, Speaker","Mr Tumelo Skosana, Acting Manager","Ms Dikeledi Molete, Secretary"]),
        ("MPAC",["Cllr Papi Molatudi, Chairperson","Mr Mokao Letsoalo, Manager"]),
        ("Local Economic Development",["Mr Staff Mopalami, Manager"]),("Integrated Development Planning",["Mr Edward Maano, Manager"]),
        ("Performance Management",["Ms Agreenet Monnapula, M&amp;E Officer"]),
        ("Corporate Services",["Ms Ouma Tlhale, Corporate Administration","Mr Lebogang Letlakane, Human Resources"]),
        ("Technical Services",["Mr Kutlwano Dikgwatlhe, Acting Director","Roads: <a href=\"tel:0539480074\">053 948 0074</a> · Electricity: <a href=\"tel:0539481630\">053 948 1630</a>"])]
KINDS = [("electricity","bolt","Electricity","No power, sparks, fallen lines","e.g. The whole street has had no power since 6 pm"),
         ("streetlight","lamp","Streetlight","Off, flickering or on all day","e.g. The light outside number 12 has been off for a week"),
         ("road","road","Pothole or road","Potholes, signs, blocked drains","e.g. A deep pothole in the left lane, near the school"),
         ("water","drop","Water or sewer","Leaks, bursts, blocked sewers","e.g. Water has been running down the street since this morning"),
         ("refuse","bin","Refuse","Missed bins, illegal dumping","e.g. Our bins were not collected on Tuesday"),
         ("account","card","Account query","Bills, payments, meter readings","e.g. My account shows a payment I did not make"),
         ("other","chat","Something else","Anything not listed here","Tell us what is wrong")]
TICK = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m5 12.5 4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
kinds = "".join(f'<label class="rp-kind"><input type="radio" name="kind" value="{v}" data-ph="{ph}">{svg(ic_,"rp-ic")}<span class="rp-t"><b>{l}</b><small>{h}</small></span><span class="rp-tick" aria-hidden="true">{TICK}</span></label>' for v,ic_,l,h,ph in KINDS)
report = f'''<p class="rp-urgent">{svg("phone","rp-uic")}<span><b>In danger?</b> Don't wait for a report: call <a href="tel:10177">10177</a> for an ambulance. Electricity faults after hours: <a href="tel:0539481630">053 948 1630</a>.</span></p>
    <div class="rp">
    <form class="rp-form" id="reportform" novalidate>
      <fieldset class="rp-step" id="st-kind">
        <legend>What is the problem?</legend>
        <p class="rp-err" id="e-kind" hidden>Choose what the problem is.</p>
        <div class="rp-pickrow"><div class="rp-kinds">{kinds}</div><button type="button" class="rp-change" hidden>Change</button></div>
        <p class="rp-note" id="kind-note" aria-live="polite" hidden></p>
      </fieldset>
      <fieldset class="rp-step">
        <legend>Where is it?</legend>
        <div class="rp-two">
          <div><label for="w">Town</label><select id="w"><option>Delareyville</option><option>Ottosdal</option><option>Sanieshof</option><option>Other village or farm</option></select></div>
          <div><label for="loc">Street address or landmark</label><input id="loc" autocomplete="street-address" required aria-describedby="h-loc e-loc">
            <p class="rp-hint" id="h-loc">A street and house number, or something close by, like a school or shop.</p>
            <p class="rp-err" id="e-loc" hidden>Enter a street address or a landmark near the problem.</p></div>
        </div>
      </fieldset>
      <fieldset class="rp-step">
        <legend>How can we reach you?</legend>
        <div class="rp-two">
          <div><label for="ph">Cellphone number</label><input id="ph" type="tel" inputmode="tel" autocomplete="tel" required aria-describedby="h-ph e-ph">
            <p class="rp-hint" id="h-ph">We send your reference number to this number by SMS.</p>
            <p class="rp-err" id="e-ph" hidden>Enter a South African cellphone number, like 072 123 4567.</p></div>
          <div><label for="nm">Your name <span class="opt">(optional)</span></label><input id="nm" autocomplete="name"></div>
        </div>
      </fieldset>
      <fieldset class="rp-step">
        <legend>Anything else? <span class="opt">(optional)</span></legend>
        <label for="msg">What is wrong, and since when?</label><textarea id="msg" placeholder="Tell us what is wrong"></textarea>
        <div class="rp-photo"><input type="file" id="pic" accept="image/*"><label for="pic" class="rp-pick">{svg("camera","rp-cam")}Add a photo</label>
          <div class="rp-thumb" hidden><img alt="The photo you chose"><span class="rp-fn"></span><button type="button" class="rp-rm">Remove</button></div></div>
      </fieldset>
      <div class="rp-send"><button class="btn rp-btn" type="submit">Send report</button><p class="fine">Design concept: nothing is sent.</p></div>
    </form>
    <div class="rp-done" id="rp-done" tabindex="-1" hidden>
      <h3 class="rp-ok"><span class="rp-okic" aria-hidden="true">{TICK}</span>Report sent</h3>
      <p class="rp-refl">Your reference number</p>
      <p class="rp-ref" id="rp-ref">TSW-2026-01482</p>
      <p>We have sent it by SMS to <b id="rp-phone"></b>. Keep it to follow progress.</p>
      <dl class="rp-sum"><dt>Problem</dt><dd id="rp-s-kind"></dd><dt>Where</dt><dd id="rp-s-loc"></dd></dl>
      <div class="rp-acts"><a class="btn" href="#track" id="rp-track">Track this report</a><button type="button" class="btn ghost" id="rp-again">Report another problem</button></div>
      <p class="fine">Design concept: an example reference, nothing was sent.</p>
    </div>
    <aside class="rp-next" aria-labelledby="rp-next-h"><h3 id="rp-next-h">What happens next</h3>
      <ol class="rp-flow">
        <li><b>You get an SMS</b><span>It has your reference number, like TSW-2026-01482.</span></li>
        <li><b>A team is assigned</b><span>Water and sewer reports go to Ngaka Modiri Molema District, which runs those services.</span></li>
        <li><b>You follow progress</b><span>Enter your reference under <a href="#track">Track my report</a> to see it go from logged to resolved.</span></li>
      </ol>
      <p class="rp-call">Rather phone? Call <a href="tel:0539480900">053 948 0900</a>, Monday to Friday, 07:30–16:30.</p>
    </aside>
    </div>'''
track = '''<form class="f track" id="trackform"><div><label for="ref">Reference number (from your SMS)</label><input id="ref" placeholder="e.g. TSW-2026-01482" required autocapitalize="characters"></div>
      <button class="btn" type="submit">Check status</button></form>
    <div id="trackresult" aria-live="polite"></div>'''
directory = '<div class="dir three lift">' + "".join(f'<div class="card"><h3>{n}</h3>' + "".join(f"<p>{l}</p>" for l in ls) + "</div>" for n,ls in dirs) + '</div>'
visit = '''<div class="split"><div><h3 style="margin-top:0">Head office, Delareyville</h3><p>Corner of General Delarey and Government Street, Delareyville, 2770</p>
      <p><strong>Switchboard:</strong> <a href="tel:0539480900">053 948 0900</a><br><strong>Fax:</strong> 053 948 1500<br><strong>Hours:</strong> Monday to Friday, 07:30–16:30</p>
      <a class="btn" href="https://www.openstreetmap.org/search?query=Delareyville">Open in map ↗</a></div>
      <img src="assets/offices.jpg" alt="Tswaing municipal offices" loading="lazy" class="framed"></div>'''
subscribe = '''<form class="f grid2" onsubmit="event.preventDefault();this.innerHTML='<div class=&quot;card full&quot; style=&quot;padding:22px&quot;><h3>You are signed up</h3><p>Design concept only.</p></div>'">
      <div><label for="sn">Cellphone or email</label><input id="sn"></div>
      <div><label for="st">Town</label><select id="st"><option>Delareyville</option><option>Ottosdal</option><option>Sanieshof</option><option>Other</option></select></div>
      <p class="full"><button class="btn" type="submit">Sign up for notices</button></p>
    </form>'''
reportpg = head("Report","Report it, track it","Power cuts, streetlights, potholes, leaks and missed refuse. You get an SMS reference number so you can track it.") + f'''
<section class="block tight textured"><div class="wrap">
  {sections([("report","Report a problem",report),("track","Track my report",track)])}
</div></section>'''
contact = head("Contact","Contact the municipality","Visit or call us, find a quick answer, or get notices on your phone. To report a fault, use <a href=\"report.html\">Report</a>. For a specific office, see <a href=\"directorates.html\">Directorates</a>.") + f'''
<section class="block tight textured"><div class="wrap">
  {sections([("visit","Visit us",visit),("questions","Common questions",faq_html),("subscribe","Get notices",subscribe)])}
</div></section>'''
report_js = SECTIONS_JS + r'''<script>{
const f=document.getElementById("reportform"),st=document.getElementById("st-kind"),kinds=[...f.querySelectorAll("[name=kind]")];
const note=document.getElementById("kind-note"),chg=st.querySelector(".rp-change"),msg=document.getElementById("msg");
const loc=document.getElementById("loc"),ph=document.getElementById("ph"),town=document.getElementById("w");
const done=document.getElementById("rp-done"),REF="TSW-2026-01482";
const notes={electricity:'A fallen line or sparks? Keep away and call <a href="tel:0539481630">053 948 1630</a> now. If Eskom supplies your area directly, report the fault to Eskom on <a href="tel:0860037566">08600 37566</a>.',
  water:"Water and sanitation are run by Ngaka Modiri Molema District. We log your report and pass it on.",
  account:"Have your municipal account number ready, and add it under step 4."};
const cur=()=>kinds.find(k=>k.checked);
const err=(id,on)=>{document.getElementById("e-"+id).hidden=!on;const el=document.getElementById(id);if(el)el.setAttribute("aria-invalid",on?"true":"false");};
const mark=()=>{kinds.forEach(k=>k.closest(".rp-kind").classList.toggle("on",k.checked));const k=cur(),n=k&&notes[k.value];
  note.innerHTML=n||"";note.hidden=!n;if(k){msg.placeholder=k.dataset.ph;err("kind",false);}};
const fold=on=>{st.classList.toggle("is-set",on);chg.hidden=!on;};
let ptr=false;/* true while the last press was on the problem list: a tap folds it, keys and Tab do not until focus leaves */
document.addEventListener("pointerdown",e=>{ptr=st.contains(e.target);},true);document.addEventListener("keydown",()=>{ptr=false;},true);
kinds.forEach(k=>{k.addEventListener("change",mark);
  k.addEventListener("click",()=>{mark();if(ptr)setTimeout(()=>fold(true),160);});});
st.addEventListener("focusout",e=>{if(!ptr&&cur()&&!st.contains(e.relatedTarget))fold(true);});
chg.addEventListener("click",()=>{st.classList.remove("is-set");(cur()||kinds[0]).focus();chg.hidden=true;});
const phOk=v=>/^(\+27|0)\d{9}$/.test(v.replace(/[\s()-]/g,""));
loc.addEventListener("input",()=>{if(loc.value.trim())err("loc",false);});
ph.addEventListener("input",()=>{if(phOk(ph.value))err("ph",false);});
const pic=document.getElementById("pic"),th=f.querySelector(".rp-thumb"),pick=f.querySelector(".rp-pick");
pic.addEventListener("change",()=>{const p=pic.files[0];if(!p)return;th.querySelector("img").src=URL.createObjectURL(p);
  th.querySelector(".rp-fn").textContent=p.name;th.hidden=false;pick.hidden=true;pic.tabIndex=-1;});
const clearPic=()=>{pic.value="";th.hidden=true;pick.hidden=false;pic.tabIndex=0;};
f.querySelector(".rp-rm").addEventListener("click",()=>{clearPic();pic.focus();});
f.addEventListener("submit",e=>{e.preventDefault();const bad=[];
  if(!cur()){err("kind",true);fold(false);bad.push(kinds[0]);}
  const l=!loc.value.trim();err("loc",l);if(l)bad.push(loc);
  const p=!phOk(ph.value);err("ph",p);if(p)bad.push(ph);
  if(bad.length){bad[0].focus();return;}
  let d=ph.value.replace(/\D/g,"");if(d.startsWith("27"))d="0"+d.slice(2);
  document.getElementById("rp-phone").textContent=d.slice(0,3)+" *** **"+d.slice(-2);
  document.getElementById("rp-s-kind").textContent=cur().closest(".rp-kind").querySelector("b").textContent;
  document.getElementById("rp-s-loc").textContent=loc.value.trim()+", "+town.value;
  f.hidden=true;done.hidden=false;done.focus({preventScroll:true});
  scrollTo({top:Math.max(0,done.getBoundingClientRect().top+scrollY-140)});});
document.getElementById("rp-again").addEventListener("click",()=>{f.reset();clearPic();fold(false);mark();
  ["loc","ph"].forEach(i=>err(i,false));done.hidden=true;f.hidden=false;kinds[0].focus({preventScroll:true});
  scrollTo({top:Math.max(0,f.getBoundingClientRect().top+scrollY-140)});});
const tf=document.getElementById("trackform"),ref=document.getElementById("ref");
document.getElementById("rp-track").addEventListener("click",()=>{ref.value=REF;tf.requestSubmit();});
tf.addEventListener("submit",e=>{e.preventDefault();
  const r=ref.value.trim().toUpperCase().replace(/[<>&"]/g,""),mine=r===REF&&!done.hidden;
  const what=mine?document.getElementById("rp-s-kind").textContent:"Streetlight not working";
  const steps=mine?[["Logged","Report received just now"],["Assigned",""],["In progress",""],["Resolved",""]]
    :[["Logged","Report received from 072 *** **18"],["Assigned","Electricity section, Delareyville"],["In progress","Team on site"],["Resolved",""]];
  const at=mine?0:2;
  document.getElementById("trackresult").innerHTML=`<div class="card" style="padding:18px;margin-top:16px"><h3 style="margin:0 0 4px">${r}: ${what.replace(/[<>&"]/g,"")}</h3><p class="meta" style="margin:0 0 12px">Example result for the design concept. The live version reads from the fault-logging system.</p><ol class="timeline">${steps.map(([t,d],i)=>`<li class="${i<=at?"done":""}${i===at?" now":""}"><b>${t}</b>${d?`<span>${d}</span>`:""}</li>`).join("")}</ol></div>`;});
}</script>'''
page("report.html","Report a problem | Tswaing Local Municipality","report.html",reportpg,report_js)
page("contact.html","Contact | Tswaing Local Municipality","contact.html",contact,SECTIONS_JS)

# ---------- SEARCH ----------
PAGES = [("Report a problem","report.html","report fault complaint outage power streetlight pothole leak sewer refuse"),
         ("Track my report","report.html#track","track reference number status follow up progress"),
         ("Council leadership","council.html","Mayor Speaker Chief Whip MPAC municipal manager council"),
         ("Directorates","directorates.html","directorates departments technical services finance corporate community roads electricity director manager CFO"),
         ("Supply Chain: tenders and quotations","supply-chain.html","tenders bids quotations RFQ supplier CSD procurement SCM awards results"),
         ("Vacancies","vacancies.html","jobs vacancies internships learnerships apply careers work Z83"),
         ("Wards","council.html#wards","ward councillor committee"),
         ("The year in Council: IDP and budget cycle","council.html#year","IDP budget public participation SDBIP annual report oversight"),
         ("About Tswaing","about.html","about history population towns Delareyville Ottosdal Sanieshof"),
         ("News","news.html","news updates"),
         ("Upcoming events","events.html","events calendar meeting clean-up library council sitting workshop"),
         ("Visit the head office","contact.html#visit","address hours map visit office"),
         ("Get notices by SMS or email","contact.html#subscribe","sms email alerts subscribe")]
search = head("Search","Search the website","Services, documents, pages and answers to common questions, all in one place.") + '''
<section class="block tight textured"><div class="wrap">
  <form class="search big" role="search" id="sform"><label class="sr" for="sq2">Search the website</label><input id="sq2" name="q" type="search" placeholder="e.g. water, tender, objection, clearance"><button type="submit">Search</button></form>
  <div class="count" id="scount" aria-live="polite"></div>
  <div class="sres" id="sres"></div>
</div></section>'''
search_js = '<script src="services.js"></script><script src="docs.js"></script><script>{' + ESC_JS + '''
const FAQ=''' + json.dumps([{"q":q,"a":a,"l":l} for q,a,l in FAQ]) + ''';
const PAGES=''' + json.dumps([{"t":t,"u":u,"k":k} for t,u,k in PAGES]) + ''';
const inp=document.getElementById("sq2"); inp.value=new URLSearchParams(location.search).get("q")||"";
const score=(text,words)=>{const s=text.toLowerCase();let n=0;for(const w of words){if(!s.includes(w))return 0;n+=s.split(w).length-1;}return n;};
const hl=(t,words)=>{let h=esc(t);for(const w of words){if(w.length>1)h=h.replace(new RegExp("("+w.replace(/[.*+?^${}()|[\\]\\\\]/g,"\\\\$&")+")","gi"),"<mark>$1</mark>");}return h;};
function run(){const q=inp.value.trim();const words=q.toLowerCase().split(/\\s+/).filter(Boolean);
  if(!words.length){document.getElementById("scount").textContent="";document.getElementById("sres").innerHTML='<p class="fine">Try: <a href="?q=water">water</a> · <a href="?q=tender">tender</a> · <a href="?q=valuation">valuation</a> · <a href="?q=indigent">indigent</a> · <a href="?q=budget">budget</a></p>';return;}
  const rank=(arr,f)=>arr.map(x=>[x,score(f(x),words)]).filter(x=>x[1]).sort((a,b)=>b[1]-a[1]).map(x=>x[0]);
  const S=rank(SERVICES,s=>s.t+" "+s.t+" "+s.s+" "+(s.k||"")+" "+s.need.join(" ")+" "+s.where),D=rank(DOCS,d=>d.t+" "+d.c),F=rank(FAQ,f=>f.q+" "+f.a),P=rank(PAGES,p=>p.t+" "+p.k);
  const total=S.length+D.length+F.length+P.length;
  document.getElementById("scount").textContent=total?`Results for “${q}”`:"";
  const grp=(title,items,fn,more)=>items.length?`<div class="sgroup"><h2>${title}</h2><ul>${items.slice(0,5).map(fn).join("")}</ul>${items.length>5&&more?`<a class="more" href="${more}">See all →</a>`:""}</div>`:"";
  document.getElementById("sres").innerHTML=total?
    grp("Services",S,s=>`<li><a href="services.html#svc-${s.id}"><b>${hl(s.t,words)}</b><span>${hl(s.s,words)}</span></a></li>`)+
    grp("Questions",F,f=>`<li><a href="${f.l}"><b>${hl(f.q,words)}</b><span>${hl(f.a,words)}</span></a></li>`)+
    grp("Documents",D,d=>`<li><a href="${d.url}" target="_blank" rel="noopener"><b>${hl(d.t,words)}</b><span>${esc(d.c)} · ${d.y} · ${d.ext.toUpperCase()}</span></a></li>`,"documents.html?q="+encodeURIComponent(q))+
    grp("Pages",P,p=>`<li><a href="${p.u}"><b>${hl(p.t,words)}</b></a></li>`)
    :`<div class="empty">Nothing found for “${esc(q)}”. Try a shorter word, browse <a href="services.html">all services</a>, or <a href="contact.html">ask us</a>.</div>`;}
document.getElementById("sform").addEventListener("submit",e=>{e.preventDefault();history.replaceState(null,"","?q="+encodeURIComponent(inp.value));run();});
let t;inp.addEventListener("input",()=>{clearTimeout(t);t=setTimeout(run,150);});
run();
}</script>'''
page("search.html","Search | Tswaing Local Municipality","search.html",search,search_js)
print("built")
