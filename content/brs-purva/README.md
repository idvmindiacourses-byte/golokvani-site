# BRS Pūrva-vibhāga — course folder

| File | What it is |
|---|---|
| `book.json` | course settings: URL folder (`brs`), titles, dates, playlist, quiz note, `publish` |
| `days.csv` | the 17 class days — open in Google Sheets / Excel (see `UPDATING.md` §3) |
| `welcome.json` | welcome text on golokvani.com/brs/ |
| `verses.json` | the 329 verse entries (1.1.1 – 1.4.21): verse, meaning, VCT commentary and its translation — generated from the Word translations |
| `pdfs/` | class notes per day, complete notes, Q&A + glossary (names: see `UPDATING.md` §3) |
| `quality-report.md` | checks from the last Word conversion |

Regenerate `verses.json` after editing the Word files (developer, needs `pip install python-docx`):

    python3 tools/convert_text.py <Telugu.docx> <English.docx> content/brs-purva
