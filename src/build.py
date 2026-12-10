# Builds every page from one shared header and footer. Run: python3 src/build.py
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

NAV = [("index.html","Home"),("services.html","Services"),("documents.html","Documents"),("documents.html?cat=Tenders","Tenders"),
       ("documents.html?cat=Vacancies","Vacancies"),("council.html","Council"),("news.html","News"),
       ("contact.html","Contact")]

ICON = {
 "bolt":'<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>',
 "card":'<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
 "heart":'<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/>',
 "home":'<path d="m3 10 9-7 9 7v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/>',
 "doc":'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
 "case":'<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/>',
}
def ic(n): return f'<span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICON[n]}</svg></span>'

MENU_JS = '<script>const mb=document.querySelector(".menu-btn"),nv=document.getElementById("nav");mb.addEventListener("click",()=>{const o=nv.classList.toggle("open");mb.setAttribute("aria-expanded",o)});document.querySelectorAll(".lang button").forEach(b=>b.addEventListener("click",()=>document.querySelectorAll(".lang button").forEach(x=>x.setAttribute("aria-pressed",x===b))));</script>'
ESC_JS = 'const esc=s=>s.replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;"}[c]));'

def page(fname, title, current, body, scripts=""):
    nav = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h==current else ""}>{l}</a></li>' for h,l in NAV)
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="Redesign concept for a South African local municipality website, shown to the client for review. Visitors can browse services, search and filter public documents, see a daily status strip, report a fault and track it, and view council and contact pages. Earthy maroon, orange and green civic design that works on phones.">
<meta name="robots" content="noindex,nofollow">
<meta name="description" content="Official website of Tswaing Local Municipality, North West Province: services, notices, tenders, vacancies, budgets and council information.">
<link rel="icon" href="assets/crest.png">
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
  <button class="menu-btn" aria-expanded="false" aria-controls="nav">Menu</button>
  <nav class="main" id="nav" aria-label="Main"><ul>{nav}</ul></nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="site slim"><div class="wrap">
  <div class="row">
    <div><b style="color:#fff">Tswaing Local Municipality</b><br>Cnr General Delarey &amp; Government St, Delareyville, 2770<br>Tel <a href="tel:0539480900">053 948 0900</a> · Fax 053 948 1500 · Mon–Fri 07:30–16:30</div>
    <ul>
      <li><a href="about.html">About Tswaing</a></li><li><a href="contact.html">Report a fault</a></li><li><a href="documents.html?cat=Budget%20%26%20finance">Budget &amp; finance</a></li>
      <li><a href="documents.html?cat=IDP%20%26%20performance">IDP &amp; reports</a></li><li><a href="#">MFMA s75 documents</a></li><li><a href="#">PAIA manual</a></li>
      <li><a href="http://www.nwpg.gov.za">NW Provincial Government</a></li><li><a href="http://www.salga.org.za/">SALGA</a></li>
      <li><a href="https://www.facebook.com/tswainglocal.municipality">Facebook</a></li>
    </ul>
  </div>
  <div class="legal"><span>© 2026 Tswaing Local Municipality</span><span><a href="#">Privacy</a> · <a href="#">POPIA</a> · <a href="#">Accessibility</a></span></div>
</div></footer>
{MENU_JS}
{scripts}
</body>
</html>
'''
    (ROOT/fname).write_text(html)

def head(crumb, h1, lead):
    return f'''<section class="pagehead slim"><div class="wrap">
  <div class="crumbs"><a href="index.html">Home</a> / {crumb}</div><h1>{h1}</h1><p>{lead}</p>
</div></section>'''

# ---------- HOME ----------
tiles = [("contact.html#report","bolt","Report a fault"),("documents.html?q=tariffs","card","Account &amp; tariffs"),
         ("documents.html?cat=Indigent%20support","heart","Indigent support"),("documents.html?cat=Property%20rates%20%26%20valuation","home","Rates &amp; valuation"),
         ("documents.html?cat=Tenders","doc","Tenders"),("documents.html?cat=Vacancies","case","Jobs &amp; internships")]
home = f'''<section class="hero compact"><div class="wrap">
  <span class="hello">Dumelang · Welcome · Welkom</span>
  <h1>Serving Delareyville, Ottosdal, Sanieshof and surrounding villages</h1>
  <p class="lead">Find a service, report a fault, or download notices, the budget and tariffs.</p>
  <form class="search" action="documents.html" role="search"><label class="sr" for="q">Search the website</label>
    <input id="q" name="q" type="search" placeholder="e.g. tariffs, valuation roll, indigent form"><button type="submit">Search</button></form>
  <div class="chips"><a href="documents.html?q=tariffs">2026/27 tariffs</a><a href="documents.html?q=valuation">Valuation roll</a><a href="documents.html?q=budget">Budget</a><a href="council.html">Council</a></div>
</div></section>
<section class="today" aria-label="Today in Tswaing"><div class="wrap">
  <div class="today-date"><span>Today in Tswaing</span><b id="today-date"></b></div>
  <ul class="status">
    <li class="warn"><span class="lbl">Electricity</span><b>Planned interruption</b><a href="https://tswaing.gov.za/images/documents/2026/Power_Interruption_Notice.pdf">See affected areas</a></li>
    <li class="ok"><span class="lbl">Refuse collection</span><b>On schedule</b><a href="services.html#community">Collection days</a></li>
    <li class="ok"><span class="lbl">Water supply</span><b>No notices</b><a href="services.html#report">Report a leak</a></li>
    <li id="office-status"><span class="lbl">Municipal offices</span><b>…</b><a href="contact.html#visit">Hours &amp; address</a></li>
  </ul>
</div></section>
<section class="block tight"><div class="wrap dash">
  <div>
    <div class="hd"><h2>Services</h2></div>
    <div class="tiles mini">{"".join(f'<a class="tile" href="{h}">{ic(i)}<span><h3>{t}</h3></span></a>' for h,i,t in tiles)}</div>
  </div>
  <div>
    <div class="hd"><h2>Latest notices</h2><a href="documents.html">All →</a></div>
    <div class="card compact"><ul class="list mobile-limit" id="latest"></ul></div>
  </div>
  <div>
    <div class="hd"><h2>Open tenders</h2><a href="documents.html?cat=Tenders">All →</a></div>
    <div class="card compact"><ul class="list" id="tenderlist"></ul></div>
    <div class="report-box"><b>Report a problem</b><p>Outages, potholes, streetlights, missed refuse. Not for emergencies.</p>
      <div><a class="btn sun" href="contact.html#report">Report</a> <a class="btn ghost light" href="contact.html#track">Track my report</a></div></div>
  </div>
</div></section>'''
home_js = '<script src="docs.js"></script><script>' + ESC_JS + '''
const item=d=>`<li><div class="date"><b>${d.y}</b><small>${d.ext}</small></div><div><a href="${d.url}">${esc(d.t)}</a></div></li>`;
document.getElementById("latest").innerHTML=DOCS.filter(d=>d.featured).slice(0,5).map(item).join("");
const cap=s=>s[0].toUpperCase()+s.slice(1);
const now=new Date(), sa=new Date(now.toLocaleString("en-US",{timeZone:"Africa/Johannesburg"}));
document.getElementById("today-date").textContent=now.toLocaleDateString("en-ZA",{weekday:"long",day:"numeric",month:"long",year:"numeric",timeZone:"Africa/Johannesburg"});
const mins=sa.getHours()*60+sa.getMinutes(), wk=sa.getDay()>=1&&sa.getDay()<=5, open=wk&&mins>=450&&mins<990;
const os=document.getElementById("office-status"); os.className=open?"ok":"off";
const d=sa.getDay(), nextDay=(d===5&&mins>=990)||d===6||d===0?"Monday":"tomorrow";
os.querySelector("b").textContent=open?"Open until 16:30":(wk&&mins<450?"Opens today at 07:30":`Closed, opens ${nextDay} 07:30`);
document.getElementById("tenderlist").innerHTML=DOCS.filter(d=>d.tender).map(d=>`<li><div><a href="${d.url}">${esc(cap(d.t.replace("Invitation to bid: ","")))}</a><div class="meta"><span class="status">● Open</span></div></div></li>`).join("");
</script>'''
page("index.html","Tswaing Local Municipality | Delareyville, Ottosdal, Sanieshof","index.html",home,home_js)

# ---------- DOCUMENTS ----------
docs = head("Documents &amp; notices","Documents &amp; notices","Budgets, tariffs, valuation rolls, reports, tenders, forms and public notices. Search or filter to find what you need.") + '''
<section class="block tight"><div class="wrap lib">
  <aside class="filters" aria-label="Filter documents">
    <h3 class="hide-m">Category</h3><div id="cats" class="hide-m"></div>
    <div class="mfilters"><label class="sr" for="catsel">Category</label><select id="catsel" class="show-m"></select>
    <h3 class="hide-m" style="margin-top:14px">Year</h3><label class="sr" for="year">Year</label><select id="year"><option value="">All years</option></select></div>
  </aside>
  <div>
    <div class="libsearch"><label class="sr" for="dq">Search documents</label><input id="dq" type="search" placeholder="Search by title, e.g. tariffs, Section 52, objection form"></div>
    <div class="count" id="count" aria-live="polite"></div>
    <div id="results"></div>
    <nav class="pager" id="pager" aria-label="Pages"></nav>
  </div>
</div></section>'''
docs_js = '<script src="docs.js"></script><script>' + ESC_JS + '''
const PER=matchMedia('(max-width:760px)').matches?5:8,params=new URLSearchParams(location.search);
const state={q:params.get("q")||"",cat:params.get("cat")||"",year:"",page:1};
const cats=[...new Set(DOCS.map(d=>d.c))].sort(), years=[...new Set(DOCS.map(d=>d.y))].sort((a,b)=>b-a);
const catBox=document.getElementById("cats");
catBox.innerHTML=[["","All documents",DOCS.length],...cats.map(c=>[c,c,DOCS.filter(d=>d.c===c).length])].map(([v,l,n])=>`<label><input type="radio" name="cat" value="${esc(v)}" ${v===state.cat?"checked":""}> ${esc(l)} <span class="n">${n}</span></label>`).join("");
const cSel=document.getElementById("catsel");
cSel.innerHTML=[["","All categories"],...cats.map(c=>[c,c])].map(([v,l])=>`<option value="${esc(v)}" ${v===state.cat?"selected":""}>${esc(l)}</option>`).join("");
cSel.addEventListener("change",e=>{state.cat=e.target.value;state.page=1;render();});
const ySel=document.getElementById("year"); ySel.innerHTML+=years.map(y=>`<option>${y}</option>`).join("");
const q=document.getElementById("dq"); q.value=state.q;
function render(){
  const w=state.q.toLowerCase().split(/\\s+/).filter(Boolean);
  const list=DOCS.filter(d=>(!state.cat||d.c===state.cat)&&(!state.year||d.y==state.year)&&w.every(x=>(d.t+" "+d.c).toLowerCase().includes(x))).sort((a,b)=>b.y-a.y);
  const pages=Math.max(1,Math.ceil(list.length/PER)); state.page=Math.min(state.page,pages);
  const from=(state.page-1)*PER, shown=list.slice(from,from+PER);
  document.getElementById("count").textContent=list.length?`Showing ${from+1}–${from+shown.length} of ${list.length} documents`+(state.cat?` in ${state.cat}`:""):"";
  document.getElementById("results").innerHTML=shown.length?shown.map(d=>`<div class="doc"><span class="ft ${d.ext}">${d.ext.toUpperCase()}</span><div class="t"><a href="${d.url}">${esc(d.t)}</a><div class="meta"><span class="pill">${esc(d.c)}</span><span>${d.y}</span></div></div><a class="dl hide-m" href="${d.url}" target="_blank" rel="noopener">Open</a></div>`).join(""):`<div class="empty">No documents match. Try a different word, or <a href="contact.html">ask us</a>.</div>`;
  const pg=document.getElementById("pager");
  pg.innerHTML=pages<2?"":`<button data-p="${state.page-1}" ${state.page===1?"disabled":""} aria-label="Previous page">‹</button>`+Array.from({length:pages},(_,i)=>`<button data-p="${i+1}" ${i+1===state.page?'aria-current="page"':""}>${i+1}</button>`).join("")+`<button data-p="${state.page+1}" ${state.page===pages?"disabled":""} aria-label="Next page">›</button>`;
}
document.getElementById("pager").addEventListener("click",e=>{const p=e.target.dataset.p;if(p){state.page=+p;render();document.getElementById("count").scrollIntoView({block:"center"});}});
catBox.addEventListener("change",e=>{state.cat=e.target.value;state.page=1;render();});
ySel.addEventListener("change",e=>{state.year=e.target.value;state.page=1;render();});
q.addEventListener("input",e=>{state.q=e.target.value;state.page=1;render();});
render();
</script>'''
page("documents.html","Documents &amp; notices | Tswaing Local Municipality","documents.html",docs,docs_js)

# ---------- COUNCIL ----------
people = [("NM","Cllr Norah Mahlangu","Mayor"),("SL","Cllr Sam Letlakane","Speaker"),("ZM","Cllr Zein Molehabangwe","Chief Whip"),
          ("PM","Cllr Papi Molatudi","Chairperson, MPAC"),("BP","Mr Borman Phutiyagae","Acting Municipal Manager")]
depts = [("Office of the Municipal Manager","IDP, performance, LED, internal audit"),("Corporate Services","Administration, HR, council support"),
         ("Community Services","Waste, parks, cemeteries, libraries, traffic"),("Finance","Accounts, rates, supply chain, indigent register"),
         ("Technical Services","Roads, electricity, water, PMU")]
council = head("Council","Council &amp; administration","Tswaing has 15 wards. Meet the Council leadership and see how the administration is organised.") + f'''
<section class="block tight"><div class="wrap">
  <div class="dash" style="grid-template-columns:1fr"><div class="hd"><h2>Council leadership</h2><a href="#">Find my ward councillor →</a></div></div>
  <div class="council small">{"".join(f'<div class="person"><div class="avatar" aria-hidden="true">{i}</div><b>{n}</b><span>{r}</span></div>' for i,n,r in people)}</div>
  <div class="dash" style="grid-template-columns:1fr;margin-top:28px"><div class="hd"><h2>Departments</h2></div></div>
  <div class="depts small">{"".join(f'<a class="dept" href="#"><b>{n}</b><span>{d}</span></a>' for n,d in depts)}</div>
</div></section>'''
page("council.html","Council | Tswaing Local Municipality","council.html",council)

# ---------- NEWS ----------
news = head("News","News from Tswaing","Council decisions, projects and community updates.") + '''
<section class="block tight"><div class="wrap news row3">
  <article class="story"><div class="ph">New Council<br>2026–2031</div><div class="body"><span class="pill o">Council</span> <time class="when">2026</time>
    <h3><a href="https://tswaing.gov.za/images/documents/Notice of Inaugural Council Meeting copy.pdf">Newly elected Council holds its inaugural meeting</a></h3>
    <p>The first meeting of the newly elected Council has been called. Read the official notice.</p></div></article>
  <article class="story"><img src="assets/offices.jpg" alt="Tswaing municipal offices" loading="lazy"><div class="body"><span class="pill g">Budget</span> <time class="when">2026</time>
    <h3><a href="https://tswaing.gov.za/images/documents/2026/2026-27_Budget.pdf">2026/27 Budget and tariffs published</a></h3>
    <p>The final annual budget and the tariffs for the new financial year are available.</p></div></article>
  <article class="story"><img src="assets/school.jpg" alt="Phumelela School building" loading="lazy"><div class="body"><span class="pill">Property</span> <time class="when">2026</time>
    <h3><a href="https://tswaing.gov.za/images/documents/2026/Public Notice - Supplementary Valuation Roll.pdf">Supplementary Valuation Roll open for inspection</a></h3>
    <p>Property owners can inspect the supplementary roll and lodge objections.</p></div></article>
</div>
<div class="wrap"><nav class="pager" aria-label="News pages"><button disabled aria-label="Previous page">‹</button><button aria-current="page">1</button><button>2</button><button aria-label="Next page">›</button></nav></div>
</section>'''
page("news.html","News | Tswaing Local Municipality","news.html",news)

# ---------- ABOUT ----------
about = head("About","About Tswaing","A Category B municipality in the Ngaka Modiri Molema District, North West Province.") + '''
<section class="block tight"><div class="wrap split">
  <div>
    <p>Tswaing Local Municipality is one of five local municipalities in the Ngaka Modiri Molema District. The head office is in Delareyville; the other main towns are Ottosdal and Sanieshof. The municipality provides all basic services except water and sanitation, which the district provides.</p>
    <p>Agriculture drives the local economy, with maize and sunflowers the main crops. The name Tswaing, "place of salt", comes from the salt lake inside the Tswaing meteorite crater, a 1 946 hectare conservation area.</p>
    <div class="facts"><div class="fact"><b>15</b><span>wards</span></div><div class="fact"><b>3</b><span>main towns</span></div><div class="fact"><b>81.5%</b><span>Setswana home language</span></div></div>
    <div class="towns"><span class="pill">Delareyville</span><span class="pill">Ottosdal</span><span class="pill">Sanieshof</span><span class="pill g">Agisanang</span><span class="pill g">Letsopa</span><span class="pill g">Geysdorp</span></div>
  </div>
  <img src="assets/sunflowers.jpg" alt="Sunflower fields in Tswaing" loading="lazy">
</div></section>'''
page("about.html","About | Tswaing Local Municipality","about.html",about)

# ---------- SERVICES ----------
groups=[("report","Report a problem",[("Electricity outage or fault","contact.html#report"),("Streetlight not working","contact.html#report"),("Pothole or damaged road","contact.html#report"),("Refuse not collected","contact.html#report"),("Water leak or burst pipe","contact.html#report"),("Track my report","contact.html#track")]),
 ("pay","Accounts &amp; payments",[("Tariffs 2026/27","documents.html?q=tariffs"),("Account or billing query","contact.html#report"),("Apply for indigent support","documents.html?cat=Indigent%20support"),("Unallocated deposits","documents.html?q=unallocated"),("Rates clearance certificate","contact.html"),("Budget &amp; financial reports","documents.html?cat=Budget%20%26%20finance")]),
 ("property","Property &amp; land",[("General Valuation Roll 2025–2030","documents.html?q=general%20valuation"),("Supplementary Valuation Roll","documents.html?q=supplementary"),("Object to a property valuation","documents.html?q=objection"),("Property Rates Policy","documents.html?q=rates%20policy"),("Building plan approval","contact.html"),("Rezoning &amp; land use","contact.html")]),
 ("business","Business &amp; work",[("Open tenders","documents.html?cat=Tenders"),("Register as a supplier","contact.html"),("Vacancies","documents.html?cat=Vacancies"),("EPWP &amp; internships","documents.html?cat=Vacancies"),("SMME support","documents.html?q=smme"),("Local Economic Development","contact.html#directory")]),
 ("community","Community",[("Refuse collection days","contact.html"),("Cemeteries &amp; burials","contact.html"),("Libraries","contact.html"),("Parks &amp; community halls","contact.html"),("Traffic services","contact.html")]),
 ("council-g","Council &amp; participation",[("Council leadership","council.html"),("Find my ward councillor","council.html"),("IDP &amp; public participation","documents.html?cat=IDP%20%26%20performance"),("Council notices","documents.html?cat=Council%20%26%20notices"),("Get notices by SMS or email","contact.html#subscribe")])]
services = head("Services","All services","Everything the municipality does, named by what you need to do.") + f'''
<section class="block tight"><div class="wrap">
  <div class="libsearch"><label class="sr" for="sq">Filter services</label><input id="sq" type="search" placeholder="Filter services, e.g. pothole, tender, valuation"></div>
  <div class="svc-grid">{"".join(f'<div class="svc" id="{gid}"><h2>{gt}</h2><ul>' + "".join(f'<li><a href="{h}">{t}</a></li>' for t,h in items) + '</ul></div>' for gid,gt,items in groups)}</div>
  <p class="empty" id="svc-empty" hidden>No service matches. <a href="contact.html">Ask us</a> or <a href="documents.html">search documents</a>.</p>
</div></section>'''
svc_js = '''<script>
const sq=document.getElementById("sq");
sq.addEventListener("input",()=>{const w=sq.value.toLowerCase().trim();let any=false;
  document.querySelectorAll(".svc").forEach(g=>{let n=0;g.querySelectorAll("li").forEach(li=>{const m=!w||li.textContent.toLowerCase().includes(w);li.hidden=!m;if(m)n++;});g.hidden=!n;if(n)any=true;});
  document.getElementById("svc-empty").hidden=any;});
</script>'''
page("services.html","Services | Tswaing Local Municipality","services.html",services,svc_js)

# ---------- CONTACT ----------
dirs = [("Office of the Municipal Manager",["Mr Borman Phutiyagae, Acting Municipal Manager"]),
        ("Office of the Mayor",["Cllr Norah Mahlangu, Mayor","Mr Thabang Lehana, Manager","Ms Lerato Mosella, Secretary"]),
        ("Office of the Speaker",["Cllr Sam Letlakane, Speaker","Mr Tumelo Skosana, Acting Manager","Ms Dikeledi Molete, Secretary"]),
        ("MPAC",["Cllr Papi Molatudi, Chairperson","Mr Mokao Letsoalo, Manager"]),
        ("Local Economic Development",["Mr Staff Mopalami, Manager"]),("Integrated Development Planning",["Mr Edward Maano, Manager"]),
        ("Performance Management",["Ms Agreenet Monnapula, M&amp;E Officer"]),
        ("Corporate Services",["Ms Ouma Tlhale, Corporate Administration","Mr Lebogang Letlakane, Human Resources"]),
        ("Technical Services",["Mr Kutlwano Dikgwatlhe, Acting Director","Roads: <a href=\"tel:0539480074\">053 948 0074</a> · Electricity: <a href=\"tel:0539481630\">053 948 1630</a>"])]
contact = head("Contact","Contact the municipality","Report a fault, find the right office, or visit us in Delareyville.") + f'''
<section class="block tight"><div class="wrap">
  <div class="tabs" role="tablist">
    <button role="tab" id="t-report" aria-controls="p-report" aria-selected="true">Report a fault</button>
    <button role="tab" id="t-track" aria-controls="p-track" aria-selected="false">Track my report</button>
    <button role="tab" id="t-dir" aria-controls="p-dir" aria-selected="false">Directory</button>
    <button role="tab" id="t-visit" aria-controls="p-visit" aria-selected="false">Visit us</button>
    <button role="tab" id="t-sub" aria-controls="p-sub" aria-selected="false">Get notices</button>
  </div>
  <div role="tabpanel" id="p-report" aria-labelledby="t-report">
    <form class="f grid2" onsubmit="event.preventDefault();this.innerHTML='<div class=&quot;card full&quot; style=&quot;padding:22px&quot;><h3>Report logged: TSW-2026-01482</h3><p>We have sent this reference number to your cellphone. Use it under <a href=&quot;#track&quot;>Track my report</a> to follow progress. (Design concept: example only.)</p></div>'">
      <div><label for="t">Type</label><select id="t"><option>Electricity outage or fault</option><option>Streetlight</option><option>Pothole or road</option><option>Water leak or burst pipe</option><option>Refuse not collected</option><option>Account or billing query</option><option>General enquiry</option></select></div>
      <div><label for="w">Town</label><select id="w"><option>Delareyville</option><option>Ottosdal</option><option>Sanieshof</option><option>Other village or farm</option></select></div>
      <div><label for="nm">Your name</label><input id="nm" autocomplete="name"></div>
      <div><label for="ph">Cellphone (for your reference number)</label><input id="ph" type="tel" autocomplete="tel"></div>
      <div class="full"><label for="loc">Street address or landmark</label><input id="loc" autocomplete="street-address"></div>
      <div class="full"><label for="msg">Details</label><textarea id="msg"></textarea></div>
      <p class="full"><button class="btn" type="submit">Submit report</button></p>
    </form>
  </div>
  <div role="tabpanel" id="p-track" aria-labelledby="t-track" hidden>
    <form class="f track" id="trackform"><div><label for="ref">Reference number (from your SMS)</label><input id="ref" placeholder="e.g. TSW-2026-01482" required></div>
      <button class="btn" type="submit">Check status</button></form>
    <div id="trackresult" aria-live="polite"></div>
  </div>
  <div role="tabpanel" id="p-dir" aria-labelledby="t-dir" hidden>
    <div class="dir three">{"".join(f'<div class="card"><h3>{n}</h3>' + "".join(f"<p>{l}</p>" for l in ls) + "</div>" for n,ls in dirs)}</div>
  </div>
  <div role="tabpanel" id="p-visit" aria-labelledby="t-visit" hidden>
    <div class="split"><div><h3 style="margin-top:0">Head office, Delareyville</h3><p>Corner of General Delarey and Government Street, Delareyville, 2770</p>
      <p><strong>Switchboard:</strong> <a href="tel:0539480900">053 948 0900</a><br><strong>Fax:</strong> 053 948 1500<br><strong>Hours:</strong> Monday to Friday, 07:30–16:30</p>
      <a class="btn" href="https://www.openstreetmap.org/search?query=Delareyville">Open in map</a></div>
      <img src="assets/offices.jpg" alt="Tswaing municipal offices" loading="lazy"></div>
  </div>
  <div role="tabpanel" id="p-sub" aria-labelledby="t-sub" hidden>
    <form class="f grid2" onsubmit="event.preventDefault();this.innerHTML='<div class=&quot;card full&quot; style=&quot;padding:22px&quot;><h3>You are signed up</h3><p>Design concept only.</p></div>'">
      <div><label for="sn">Cellphone or email</label><input id="sn"></div>
      <div><label for="st">Town</label><select id="st"><option>Delareyville</option><option>Ottosdal</option><option>Sanieshof</option><option>Other</option></select></div>
      <p class="full"><button class="btn" type="submit">Sign up for notices</button></p>
    </form>
  </div>
</div></section>'''
contact_js = '''<script>
const tabs=[...document.querySelectorAll('[role=tab]')];
function show(t){tabs.forEach(x=>{const on=x===t;x.setAttribute("aria-selected",on);document.getElementById(x.getAttribute("aria-controls")).hidden=!on;});}
tabs.forEach(t=>t.addEventListener("click",()=>show(t)));
document.getElementById("trackform").addEventListener("submit",e=>{e.preventDefault();
  const ref=document.getElementById("ref").value.trim().toUpperCase().replace(/[<>&"]/g,"");
  const steps=[["Logged","Report received from 072 *** **18"],["Assigned","Electricity section, Delareyville"],["In progress","Team on site"],["Resolved",""]];
  document.getElementById("trackresult").innerHTML=`<div class="card" style="padding:18px;margin-top:16px"><h3 style="margin:0 0 4px">${ref}: Streetlight not working</h3><p class="meta" style="margin:0 0 12px">Example result for the design concept. The live version reads from the fault-logging system.</p><ol class="timeline">${steps.map(([t,d],i)=>`<li class="${i<3?"done":""}${i===2?" now":""}"><b>${t}</b>${d?`<span>${d}</span>`:""}</li>`).join("")}</ol></div>`;});
const map={"#track":"t-track","#report":"t-report","#directory":"t-dir","#visit":"t-visit","#subscribe":"t-sub"};
const fromHash=()=>{if(map[location.hash])show(document.getElementById(map[location.hash]));};fromHash();addEventListener("hashchange",fromHash);
</script>'''
page("contact.html","Contact | Tswaing Local Municipality","contact.html",contact,contact_js)
print("built")
