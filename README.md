# Tswaing Local Municipality: website redesign concept

A redesign concept for [tswaing.gov.za](https://tswaing.gov.za/), the website of Tswaing Local Municipality (Ngaka Modiri Molema District, North West, South Africa). It is a design concept for client review, not the official website.

## Pages

| Page | What it does |
|---|---|
| `index.html` | Search and a "Today in Tswaing" panel with a date picker (status by date, public holidays, seasonal greeting), "What's happening" cards, service tiles, latest notices (the ones residents may need to act on first, each with its next step, then the rest as a list), open tenders, report-a-problem box |
| `services.html` | Asks two questions: what the need is about (six topics), then which service. A search box above matches service names and the everyday words people use ("bins", "power cut"). Each service opens a panel: what you need, how it works, where to go, forms. The main menu's Services item drops down to the six topics |
| `documents.html` | "Most asked for" first: six cards for the documents people want most (tariffs, budget, valuation roll, objection form, indigent form, open tenders). Then one list of every document, newest first, with a search box (titles first, then everyday words for each topic, such as "free basic services") and topic buttons that sideways-scroll on phones. Tenders and Vacancies show a tip pointing to their own pages. "Show more documents" instead of page numbers. The Documents menu opens the page on a topic. Works without JavaScript. No counts are shown |
| `supply-chain.html` | Supply Chain, in the main menu with a dropdown: open tenders (the real 2026 bids), tender results, open quotations, quotation results, supplier registration, procurement plan, SCM policies |
| `council.html` | One section at a time (leadership with portrait placeholders, the 15 wards, the yearly IDP and budget cycle), picked from the Council dropdown, with Previous / Next links |
| `directorates.html` | One directorate at a time, picked from the Directorates dropdown: every person in their own box with a portrait placeholder, the head marked. Previous / Next links |
| `news.html` | Dated news stories |
| `events.html` | Upcoming events (examples), each with Add to calendar (.ics). Past events hide themselves. The home page has a row of event cards you page through |
| `about.html` | About the municipality |
| `report.html` | Report a problem as four steps (what, where, a cellphone number, optional details and photo), with messages beside the fields that need fixing and a confirmation that shows the reference number; and Track my report. Both are picked from the Report dropdown, with Previous / Next links. No tab bar. Reports are saved in a test system (see [Reports test system](#reports-test-system)) |
| `contact.html` | One section at a time (visit us, common questions, get notices), picked from the Contact dropdown, with Previous / Next links |
| `vacancies.html` | Open posts (three example listings), how to apply, a warning about job scams, and past adverts. In the main menu, and linked from the home tiles and the Services page |
| `search.html` | Searches services, documents, common questions and pages at once |

## How it's built

Plain HTML, CSS and a little JavaScript, with no framework or build tools, so it loads fast on phones and slow connections.

- `src/build.py` holds the shared header and footer and every page's content. Edit it, then run `python3 src/build.py` to regenerate the `.html` files.
- Pages link `styles.css`, `docs.js` and `services.js` with a fingerprint of the file (`styles.css?v=…`), so visitors get a changed file at once instead of a copy their browser saved. After editing any of those three files, run `python3 src/build.py` again so the links change too.
- `styles.css` holds all styling; the colours come from the municipal crest.
- `content/` holds what staff will update, as JSON files a content management system can edit: `documents.json` (every document, with its topic, year and file), `events.json`, `vacancies.json`, `tenders.json` (open tenders, tender results, quotations and quotation results), `news.json`, `happening.json` (the home page's What's happening cards), `home.json` (banner photos, popular services, the most-asked documents and the notices with a next step), `council.json` (leadership, wards, the year in Council), `directorates.json`, `emergency.json`, `services.json` and `faq.json`. Edit a file there, then run `python3 src/build.py`. Items marked `"example": true` show an Example tag.
- `docs.js` is written by the build from `content/documents.json`, because the Documents and Search pages read it in the browser. Don't edit it by hand: the next build overwrites it. Each document links to the file on the live site. The "most asked for" cards are `most_asked` in `content/home.json`; the everyday words for each topic are `DOC_TOPICS` in `src/build.py`.
- The home page's latest notices are the documents marked `"featured": true` in `content/documents.json`. To show one at the top with its next step, add it to `notice_steps` in `content/home.json`, and take it out again when its closing date has passed.
- `services.js` is written by the build from `content/services.json`, like `docs.js`, because the Services and Search pages read it in the browser. Each service's `words` are the everyday words residents use for it; the Services search and the site search match them.
- `assets/` holds the crest and photos, taken from the current site.
- `reports.js` connects Report a problem and Track my report to the reports test system. `supabase/migrations/` holds the database setup behind them.
- `tests/` holds browser tests for reporting and tracking: `node --test tests/*.test.mjs` (needs Playwright). They answer every request to the test system themselves, so they send nothing.

To view it, open `index.html` in a browser, or serve the folder:

```bash
python3 -m http.server 8000
```

## Editing content with Pages CMS

`.pages.yml` tells [Pages CMS](https://pagescms.org) which files in `content/` staff can edit and what each form looks like: documents and notices, events, vacancies, supply chain, news, What's happening, home page picks, Council, directorates and staff, emergency numbers, services and common questions. Still in `src/build.py`: the office address and hours on the Contact page, its staff directory, the About page and the menus. Every save is a commit to this repository, recorded under the editor's name, and the publish workflow then rebuilds and publishes the site.

To connect it: sign in to Pages CMS with GitHub, install its GitHub app on this repository, and open the repository there. Editors can then be invited by email and don't need a GitHub account.

### Review before publishing

Staff edit on the **drafts** branch, never on `main`. In Pages CMS, open the repository on the `drafts` branch and invite editors there.

1. An editor saves a change in Pages CMS. It lands on `drafts`, which is not published.
2. `.github/workflows/drafts.yml` opens one pull request from `drafts` to `main` called "Content changes waiting for approval", or adds the change to the one already open. It also checks the pages still build.
3. The approver reads the changed files and merges the pull request with **Create a merge commit**. That publishes the change.
4. When `main` changes, the same workflow merges `main` back into `drafts`, so editors start from the live content.

To make this binding, protect `main` in Settings, Branches, with "Require a pull request before merging". Then a save made on `main` by mistake is refused instead of going live.

The workflow needs one setting turned on once: Settings, Actions, General, "Allow GitHub Actions to create and approve pull requests". The `drafts` branch is created the first time `main` changes after this is merged.

## Reports test system

Report a problem and Track my report work for real, against a test database on [Supabase](https://supabase.com) (project `guqtzsguojmpqfllbvgy`). Reports there do not reach the municipality, and every page says so.

- **Residents** can only send a report (`submit_report`) and look one up by its reference number (`track_report`). They cannot read the reports. `submit_report` checks every value, limits one phone number to 5 reports an hour and the whole system to 500 a day, and returns a reference number such as `TSW-2026-00001`. `track_report` returns the problem, town, status, dates and the staff's notes; never the phone number, name, address or photo.
- **Photos** go to a private storage bucket, `report-photos` (pictures only, up to 5 MB). The page first redraws a photo as a smaller JPEG, which also drops the hidden details a phone keeps in it, such as where it was taken. Anyone can add a photo; only staff can see one.
- **Staff** are people with a row in the `staff` table. They sign in to the website admin (a separate app) with the email and password of their Supabase account, and can read reports and change their status with a note (`set_report_status`). The website itself has no staff sign-in, and nobody can edit or delete a report.

The key in `reports.js` is a publishable key: it is meant to be in a web page, and the database rules decide what it can do. The rules, tables and functions are in `supabase/migrations/`.

**To add a staff member:** in the Supabase dashboard, open **Authentication → Users → Add user** and create them with an email and password. Then add a row for them in the `staff` table (Table Editor), with their user ID, full name and role (`editor`, `approver` or `admin`).

**Still to do in the dashboard:** turn on leaked password protection in the Authentication settings ([how](https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection)), so staff can't pick a password known from a data breach.

## Working in VS Code

You need [VS Code](https://code.visualstudio.com), [Git](https://git-scm.com) and [Python 3](https://www.python.org/downloads/) (on Windows, tick **Add Python to PATH** when installing).

1. **Get the project once.** In VS Code press **Ctrl+Shift+P** (Cmd+Shift+P on a Mac), choose **Git: Clone**, paste `https://github.com/ommaano/tswaing-redesign`, pick a folder and open it. Install **Live Server** when VS Code suggests it.
2. **Before you start each time,** click **Sync Changes** in the Source Control panel: staff edits made in Pages CMS land on GitHub too.
3. **Make the change** in `content/` (what staff update), `src/build.py`, `styles.css` or `reports.js`. Don't edit the `.html` files, `docs.js` or `services.js`: the build rewrites them.
4. **Rebuild the pages** with **Ctrl+Shift+B** (Cmd+Shift+B on a Mac). The terminal only opens if something goes wrong.
5. **Look at it:** right-click `index.html` and choose **Open with Live Server**. The browser reloads after each rebuild.
6. **Publish:** in Source Control, type a short message, click **Commit**, then **Sync Changes**. GitHub Pages rebuilds and publishes about a minute later.

## Fonts

- **Open Sans** (headings and text), the typeface lacity.gov uses, is included in `assets/fonts/` under the SIL Open Font License (`assets/fonts/OpenSans-OFL.txt`). It is one variable file per character set, covering every weight from 300 to 800: the latin file (48 KB) covers English, Setswana and Afrikaans, and the latin-ext file loads only for rarer letters.

## Publishing on GitHub Pages

`.github/workflows/pages.yml` publishes the site to https://ommaano.github.io/tswaing-redesign/ after every push to `main`. It runs `python3 src/build.py` first, so a change to `content/` goes live without anyone running the build by hand. It copies only the 13 pages, `styles.css`, `docs.js`, `services.js`, `reports.js` and `assets/`; `src/`, `supabase/`, `tests/` and the preview screenshots are not published. Every page carries `noindex`, so search engines leave the concept out of their results.

To switch it on once: in the repository's **Settings → Pages**, set **Source** to **GitHub Actions**. On GitHub's free plan the repository must be public for Pages to work; with GitHub Pro it can stay private.

## Before this goes live

The notes for the client, kept outside this repository, list what must be confirmed with the municipality: councillor names after the 2026 election, office hours, which services it offers, and who updates the daily status strip. Report a problem saves to a test system, not to the municipality; the other forms send nothing. Going live needs the municipality's own database account, an SMS service to send the reference number, and a privacy notice for the phone numbers and names residents give.
