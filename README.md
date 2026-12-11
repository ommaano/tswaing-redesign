# Tswaing Local Municipality: website redesign concept

A redesign concept for [tswaing.gov.za](https://tswaing.gov.za/), the website of Tswaing Local Municipality (Ngaka Modiri Molema District, North West, South Africa). It is a design concept for client review, not the official website.

## Pages

| Page | What it does |
|---|---|
| `index.html` | Search and a "Today in Tswaing" panel with a date picker (status by date, public holidays, seasonal greeting), "What's happening" cards, service tiles, latest notices, open tenders, report-a-problem box |
| `services.html` | All services named as tasks, with a filter box. Each opens a panel: what you need, steps, where to go, related documents. The main menu's Services item drops down to the six groups |
| `documents.html` | Every public document: search, a category filter (Tenders and Vacancies included), a year filter and pages of 8 (5 on phones). The main menu's Documents item drops down to the same categories |
| `supply-chain.html` | Supply Chain, in the main menu with a dropdown: open tenders (the real 2026 bids), tender results, open quotations, quotation results, supplier registration, procurement plan, SCM policies |
| `council.html` | One section at a time (leadership with portrait placeholders, the 15 wards, the yearly IDP and budget cycle), picked from the Council dropdown, with Previous / Next links |
| `directorates.html` | One directorate at a time, picked from the Directorates dropdown: every person in their own box with a portrait placeholder, the head marked. Previous / Next links |
| `news.html` | Dated news stories |
| `events.html` | Upcoming events (examples), each with Add to calendar (.ics). Past events hide themselves. The home page has a row of event cards you page through |
| `about.html` | About the municipality |
| `report.html` | Report a problem (picture picker) and Track my report, picked from the Report dropdown, with Previous / Next links. No tab bar |
| `contact.html` | One section at a time (visit us, common questions, get notices), picked from the Contact dropdown, with Previous / Next links |
| `vacancies.html` | Open posts (three example listings), how to apply, a warning about job scams, and past adverts. In the main menu, and linked from the home tiles and the Services page |
| `search.html` | Searches services, documents, common questions and pages at once |

## How it's built

Plain HTML, CSS and a little JavaScript, with no framework or build tools, so it loads fast on phones and slow connections.

- `src/build.py` holds the shared header and footer and every page's content. Edit it, then run `python3 src/build.py` to regenerate the `.html` files.
- `styles.css` holds all styling; the colours come from the municipal crest.
- `docs.js` lists the documents. Each links to the file on the live site.
- `services.js` holds every service's summary, requirements, steps and contact point.
- `assets/` holds the crest and photos, taken from the current site.

To view it, open `index.html` in a browser, or serve the folder:

```bash
python3 -m http.server 8000
```

## Fonts

- **Noto Sans** (body text) is included in `assets/fonts/` under the SIL Open Font License (`assets/fonts/NotoSans-OFL.txt`).
- **Clash Display** (headings) is **not included**. Its licence (ITF Free Font License) is free for commercial use but doesn't allow the files to be passed on, so whoever hosts the site must download their own copy:
  1. Download Clash Display free from https://www.fontshare.com/fonts/clash-display
  2. Copy `Fonts/WEB/fonts/ClashDisplay-Semibold.woff2` from the download into `assets/fonts/`, unchanged.

  Without it, headings fall back to Noto Sans and the site still works.

  The GitHub Pages copy (below) loads Clash Display from Fontshare's own servers instead, so no font file is passed on.

## Publishing on GitHub Pages

`.github/workflows/pages.yml` publishes the site to https://ommaano.github.io/tswaing-redesign/ after every push to `main`. It copies only the 13 pages, `styles.css`, `docs.js`, `services.js` and `assets/`; `src/` and the preview screenshots are not published. Every page carries `noindex`, so search engines leave the concept out of their results.

To switch it on once: in the repository's **Settings → Pages**, set **Source** to **GitHub Actions**. On GitHub's free plan the repository must be public for Pages to work; with GitHub Pro it can stay private.

## Before this goes live

The notes for the client, kept outside this repository, list what must be confirmed with the municipality: councillor names after the 2026 election, office hours, which services it offers, and who updates the daily status strip. The forms send nothing yet; they need a fault-logging system and SMS service behind them.
