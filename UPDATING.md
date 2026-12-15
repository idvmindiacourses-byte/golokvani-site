# Updating golokvani.com — the everyday guide

This guide is for whoever looks after the website. You do **not** need to know programming.
Everything is done in the browser, on github.com. The website rebuilds itself after every change.

> Developers: read `DEVELOPERS.md` for how the site is built.

---

## 1. The big picture (read once)

```
 You edit files on GitHub  ──►  Cloudflare notices the change  ──►  rebuilds the site  ──►  golokvani.com is updated
  (text files and PDFs)           (within a minute)                  (about 1–2 minutes)
```

- **GitHub** (github.com, repository `golokvani-site`, *private*) keeps every file of the website and the full history of every change. Nothing is ever lost: any change can be undone.
- **Cloudflare** (dash.cloudflare.com → Workers & Pages → `golokvani-site`) turns those files into the website and serves it on golokvani.com. It is free.
- The domain **golokvani.com** is registered at Cloudflare. **Renew it every year** (reminder: each November). If it lapses, the site disappears.

Accounts: the team email signs in to both GitHub and Cloudflare. Keep that password and its two-step verification safe, and make sure at least two trusted people can sign in.

### Where things live

| What you want to change | File |
|---|---|
| Course cards (Courses page, "Coming soon" / live) | `content/site/catalog.json` → `courses` |
| Videos page (class recordings, old and new) | `content/site/videos.csv` – a spreadsheet, one row per playlist |
| Prabhuji's bio and photo | `content/site/about.json`, `content/site/prabhuji.jpg` |
| WhatsApp / YouTube links, feedback form | `content/site/links.json` |
| One course: settings (title, dates, playlist, quiz note) | `content/<course>/book.json` |
| One course: the class days (titles, dates, verses, summary, video, quizzes) | `content/<course>/days.csv` |
| One course: welcome text on its page | `content/<course>/welcome.json` |
| One course: PDFs | `content/<course>/pdfs/` |
| One course: the translated text (verses, commentary) | `content/<course>/verses.json` (made from the Word files — see §5) |

BRS Pūrva-vibhāga lives in `content/brs-purva/`.

---

## 2. The safe routine for every change

Small fixes can go straight to `main`. For anything bigger, use a **branch** so you can check it first:

1. On GitHub, open the file → click the ✏️ pencil (or **Add file → Upload files** for PDFs).
2. Make the change. At the bottom choose **"Create a new branch"**, give it a short name (e.g. `day-5-notes`), click **Propose changes** → **Create pull request**.
3. Wait 1–2 minutes. Cloudflare adds a comment to the pull request with a **preview link**. Open it and check the page.
4. All good? Click **Merge pull request**. golokvani.com updates in a minute or two.
5. Not good? Fix it on the same branch, or close the pull request — nothing on the live site changes.

**Undo a change that is already live:** open the merged pull request → **Revert** → merge the revert. Or ask a developer.

**Check that a build worked:** Cloudflare → `golokvani-site` → **Deployments**. Green = live. Red = failed; click it and read the last lines of the log (usually a typo in a file — see §8).

---

## 3. Editing the simple files

### Text files (`.json`)
They look like this — only change the text **between the quotes**:

```json
"en": "Taught in Telugu · notes in Telugu and English",
```

Rules: keep every `"` quote, `:` colon, `,` comma and `{ }` bracket exactly where they are. If a build fails right after you edited a `.json` file, a missing quote or comma is almost always the cause.

### The days file (`days.csv`)
This is a spreadsheet. The easiest way to edit it:

1. Download it from GitHub (**Download raw file**).
2. Open it in **Google Sheets** (File → Import → Upload) or Excel.
3. Edit, then **File → Download → Comma-separated values (.csv)**.
4. Upload it back to the same folder on GitHub with the **same name** `days.csv` (it replaces the old one).

Columns:

| Column | Example | Notes |
|---|---|---|
| `day` | `5` | number |
| `date` | `8 November 2026` | as you want it shown |
| `verses` | `1.1.12–1.1.23` | first–last verse taught. `1.1.11 (continued)` is fine. The site links these to the text automatically |
| `title_te`, `title_en` | | the day's title |
| `summary_te`, `summary_en` | | the 2-line "at a glance" summary |
| `video` | `07MxfrSrbX8` | the YouTube ID: the part after `v=` or after `/live/` in the link. Empty = the course playlist is shown |
| `quiz_te`, `quiz_en` | `https://forms.gle/…` | Google Form links. Empty = no quiz button |

### PDFs — names matter
Upload PDFs into `content/<course>/pdfs/` with **exactly** these names; the site finds them by name:

| File | Name |
|---|---|
| Class notes of day 5, Telugu / English | `day-5-notes-te.pdf` / `day-5-notes-en.pdf` |
| All class notes in one file | `class-notes-complete-te.pdf` / `class-notes-complete-en.pdf` |
| Questions & answers and glossary | `qa-glossary-te.pdf` / `qa-glossary-en.pdf` |

To replace a PDF, upload a new file with the same name. GitHub's web upload is limited to **25 MB per file** — compress larger PDFs first (e.g. ilovepdf.com → Compress).

---

## 4. During a live course — daily checklist

After each class:

- [ ] Upload `day-N-notes-te.pdf` and `day-N-notes-en.pdf` to `content/<course>/pdfs/`
- [ ] Add a row to `days.csv`: day, date, verses, titles, summaries, YouTube ID, quiz links
- [ ] Merge (or check the preview first, §2)
- [ ] Share the day's link on WhatsApp: `golokvani.com/<course>/notes/day-N.html`

At the end of the course:

- [ ] Upload the complete-notes and Q&A PDFs
- [ ] Update the course card in `content/site/catalog.json`: `"status": "public"`, dates, description, buttons
- [ ] Update `welcome.json` for the course page

---

## 5. Starting a new course (e.g. Bhagavad-gītā 1–6)

The site already shows BG 1–6 and Mādhurya Kādambinī as **"Coming soon"** cards (`catalog.json`, `"status": "upcoming"`). Nothing of their material is online.

To make a new course live you need:

1. **A course folder** `content/<course>/` with `book.json` (copy BRS's and change the title, slug, dates, playlist; keep `"publish": false` until ready), `welcome.json`, `days.csv`, `pdfs/`.
2. **The translated text** as `verses.json`. It is produced from the two Word files (Telugu + English) by `tools/convert_text.py`, which relies on the Word **paragraph styles** used in the BRS files (Chapter, Verse, Verse Roman, Meaning, Commentary, …). Use the BRS Word files as the template for new translations. **The converter was written for BRS's structure (laharīs); a book with chapters, like the Gītā, needs a developer to adapt it once** (see `DEVELOPERS.md`, "Adding a new book").
3. When ready: set `"publish": true` in `book.json`, and `"status": "public"` with buttons in `catalog.json`.

Until `"publish": true`, the course is not built into the website at all, even though its files are in the (private) repository.

**Keep the repository private.** Unreleased translations are stored there.

---

## 6. Other common changes

| Task | How |
|---|---|
| Add the feedback form | Paste the Google Form link into `"feedback_form"` in `content/site/links.json` → a button appears on Connect |
| Change a WhatsApp/YouTube link | `content/site/links.json` |
| Update Prabhuji's bio | `content/site/about.json` (all three languages) |
| Replace Prabhuji's photo | upload a square-ish JPG as `content/site/prabhuji.jpg` |
| Announce a course as "Coming soon" | `catalog.json` → `"status": "upcoming"` |
| Hide a course card completely | `catalog.json` → `"status": "hidden"` |
| Add a recording to the Videos page | add a row to `content/site/videos.csv` (open in Google Sheets): group (bg / sb / acarya / other), status (Completed / Ongoing), course, course_te, course_hi, month (e.g. Aug 2025), language (Telugu / English / Hindi, or Sanskrit – a Sanskrit class shows in every language tab with an "In Sanskrit" label), link, notes (optional: a link such as `material.html#sb-3-25-29`; if the notes exist only in English, write `en:material.html#sb-1-3-5` and the other language tabs get a "Notes (English)" button), material (optional file names, separated by ;). The same course name in two languages becomes one entry with two ▶ buttons. Newest appear first. |
| (old way, no longer used) | in `catalog.json` → `youtube_courses`, copy one block `{ … }`, put a comma between blocks, and change: `title` (en/te/hi), `playlist` (link), `language` (`te`/`en`/`hi`), `status` (`completed`/`ongoing`), `notes` (link to class notes on the site, or `""`) |
| Fix a typo in a verse / translation | best: fix the Word file and re-run the converter (developer). Quick fix: edit `verses.json` directly — search for the verse number, e.g. `"id": "1.2.8"` |
| Change the homepage darśana photos | replace `content/site/radha-madhava.jpg` / `nrsimha.jpg` (square, about 600×600) |
| Change the logo / site icon | replace the PNGs in `content/site/icons/` (same names and sizes) |

---

## 7. Yearly and occasional

- **Every November:** renew golokvani.com at Cloudflare → Domain Registration (or keep auto-renew on with a valid card).
- **Once a year:** sign in to GitHub and Cloudflare with the team account so they stay active; check that two people still have access.
- **Photos:** use only photos you have permission for (Mayapur.com for the Rādhā-Mādhava photo; BBT for Śrīla Prabhupāda's photo).

---

## 8. When something goes wrong

| Problem | Likely cause | Fix |
|---|---|---|
| Cloudflare build is red right after editing a `.json` file | missing quote / comma | open the file on GitHub, compare with the previous version (History → the change) |
| Build log says `cannot find verse "…"` | a verse number in `days.csv` that is not in the text | correct the `verses` column |
| A PDF button is missing | file name not exactly as in §3 | rename the file |
| The video button shows "playlist" | `video` column empty | add the YouTube ID |
| Site shows old content | browser cache | refresh, or wait a few minutes |
| golokvani.com does not open at all | domain expired or DNS changed | Cloudflare → Domain Registration / DNS |

If stuck: revert the last change (§2) — the site goes back to how it was — and ask a developer with this repository and `DEVELOPERS.md`.

## All channel playlists (internal record)
`content/site/playlists-all.csv` lists every playlist on the Golok Vani channel (from Google Takeout, 6 Dec 2026) and what the site does with it: **On site**, **Other recordings** (an older batch of a topic, shown under "▸ Other recordings" on the Videos page) or **Not on site** (with the reason). The site does not read this file; it is for the team.

Rule: one playlist per topic per language on the Videos page — Prabhuji's choice first, otherwise the newest complete batch. Older batches go in the `others` column of `videos.csv` as `label|link;;label|link` (label = place · month).
