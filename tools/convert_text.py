"""Convert the BRS Word translations (Telugu + English) into structured verse files.

Usage:  python3 tools/convert_text.py <telugu.docx> <english.docx> <out_dir>
Writes: <out_dir>/verses.json and <out_dir>/quality-report.md
"""
import sys, re, json, unicodedata, collections
import docx

NUM = re.compile(r'^\s*(\d\.\d+\.\d+(?:\s*[-–]\s*\d+)?)\s*\t?')
LABELS = {  # leading labels the translators typed, removed and turned into structure
    'meaning': [r'^Meaning:\s*', r'^భావార్థం:\s*'],
    'double': [r'^Double meaning\s*(\([^)]*\))?:\s*', r'^శ్లేషార్థం\s*(\([^)]*\))?:\s*'],
    'comm': [r'^Commentary:\s*', r'^వ్యాఖ్య:\s*'],
    'cmean': [r'^Commentary Meaning:\s*', r'^వ్యాఖ్య భావార్థం:\s*'],
}

def norm_id(s):
    return re.sub(r'\s', '', s).replace('–', '-')

def clean(t):
    t = unicodedata.normalize('NFC', t)
    t = t.replace(' ', ' ')
    return '\n'.join(line.strip(' \t') for line in t.split('\n')).strip()

def strip_label(text, kind):
    for pat in LABELS[kind]:
        m = re.match(pat, text)
        if m:
            return text[m.end():], m
    return text, None

def parse(path):
    doc = docx.Document(path)
    verses, order = {}, []
    chapter = {'title': '', 'subtitle': ''}
    chapters = []
    cur = None
    pending_intro = []
    for p in doc.paragraphs:
        raw = p.text
        if not raw.strip():
            continue
        st = p.style.name
        if st == 'Chapter':
            chapter = {'title': clean(raw), 'subtitle': ''}
            chapters.append(chapter)
            continue
        if st == 'Chapter Subtitle':
            chapter['subtitle'] = clean(raw)
            continue
        if st in ('Title Top', 'Cover Title', 'Title Line', 'Title By', 'Contents Heading', 'Contents Line', 'Colophon'):
            continue
        m = NUM.match(raw)
        if m:
            vid = norm_id(m.group(1))
            body = raw[m.end():]
            cur = {'id': vid, 'chapter': len(chapters), 'intro': [], 'verse': [], 'iast': [],
                   'meaning': [], 'double_meaning': [], 'commentary': [], 'commentary_meaning': [], 'notes': []}
            verses[vid] = cur
            order.append(vid)
            cur['intro'] += pending_intro
            pending_intro = []
            if st == 'Intro':
                cur['intro'].append(clean(body))
            else:
                cur['verse'].append(clean(body))
            continue
        text = clean(raw)
        if st == 'Intro':
            # Telugu file: the intro follows the Telugu-script verse (before the roman verse) -> same verse.
            # Otherwise it introduces the next verse.
            if cur is not None and cur['verse'] and not cur['iast'] and not cur['meaning']:
                cur['intro'].append(text)
            else:
                pending_intro.append(text)
            continue
        if cur is None:
            continue
        if st == 'Verse':
            cur['verse'].append(text)
        elif st == 'Verse Roman':
            cur['iast'].append(text)
        elif st == 'Meaning':
            t, lab = strip_label(text, 'double')
            if lab:
                cur['double_meaning'].append(clean(t))
            elif cur['double_meaning']:
                cur['double_meaning'].append(text)
            else:
                cur['meaning'].append(clean(strip_label(text, 'meaning')[0]))
        elif st in ('Commentary', 'Commentary Quote'):
            cur['commentary'].append({'quote': st == 'Commentary Quote', 'text': clean(strip_label(text, 'comm')[0])})
        elif st == 'Commentary Meaning':
            cur['commentary_meaning'].append(clean(strip_label(text, 'cmean')[0]))
        elif st == 'Note':
            cur['notes'].append(text)
    return verses, order, chapters

TELUGU = re.compile(r'[ఀ-౿]')
LATIN = re.compile(r'[A-Za-z]')

def telugu_problems(t):
    """Signs of broken Telugu text: replacement chars, a vowel sign or virama with no letter before it."""
    issues = []
    if '�' in t:
        issues.append('contains the � replacement character')
    for m in re.finditer(r'(^|[\s(“"\'])([ా-్ౕౖౢౣ])', t):
        issues.append(f'vowel sign without a letter: “{t[max(0, m.start()-6):m.end()+6]}”')
        break
    if re.search(r'్్', t):
        issues.append('double virama (్్)')
    return issues

def main(te_path, en_path, out_dir):
    te, te_order, te_ch = parse(te_path)
    en, en_order, en_ch = parse(en_path)
    report = []
    def flag(vid, msg):
        report.append((vid, msg))
    ids = te_order
    if te_order != en_order:
        missing_en = [v for v in te_order if v not in en]
        missing_te = [v for v in en_order if v not in te]
        for v in missing_en: flag(v, 'in the Telugu file but missing from the English file')
        for v in missing_te: flag(v, 'in the English file but missing from the Telugu file')
    out = []
    for vid in ids:
        t, e = te.get(vid), en.get(vid)
        if not t or not e:
            continue
        # IAST verse: English file's verse lines; Telugu file's "Verse Roman" should match
        iast = e['verse']
        if t['iast'] and '\n'.join(t['iast']).replace(' ', '') != '\n'.join(iast).replace(' ', ''):
            flag(vid, 'the IAST (roman) verse differs between the Telugu and English files')
        # the Sanskrit commentary should be identical in both files
        tc = [c['text'] for c in t['commentary']]; ec = [c['text'] for c in e['commentary']]
        if [x.replace(' ', '') for x in tc] != [x.replace(' ', '') for x in ec]:
            flag(vid, f'Sanskrit commentary differs between the files ({len(tc)} vs {len(ec)} paragraphs)')
        if [x.replace(' ', '') for x in t['intro']] != [x.replace(' ', '') for x in e['intro']]:
            flag(vid, 'the Sanskrit intro line differs between the Telugu and English files')
        if [x.replace(' ', '') for x in t['notes']] != [x.replace(' ', '') for x in e['notes']]:
            flag(vid, f'"no commentary" note differs — Telugu file: {t["notes"] or "none"}; English file: {e["notes"] or "none"}')
        if not t['verse']: flag(vid, 'no Telugu-script verse')
        if not t['meaning']: flag(vid, 'no Telugu meaning')
        if not e['meaning']: flag(vid, 'no English meaning')
        if e['commentary'] and not e['commentary_meaning']: flag(vid, 'commentary has no English meaning')
        if t['commentary'] and not t['commentary_meaning']: flag(vid, 'commentary has no Telugu meaning')
        for field in ('verse', 'meaning', 'double_meaning', 'commentary_meaning', 'intro'):
            for para in t[field]:
                for issue in telugu_problems(para):
                    flag(vid, f'Telugu {field.replace("_", " ")}: {issue}')
        for field in ('meaning', 'commentary_meaning'):
            for para in e[field]:
                if TELUGU.search(para):
                    flag(vid, f'English {field.replace("_", " ")} contains Telugu characters')
        out.append({
            'id': vid,
            'laharī': t['chapter'],
            'intro': {'iast': e['intro']},
            'verse': {'te': t['verse'], 'iast': iast},
            'meaning': {'te': t['meaning'], 'en': e['meaning']},
            'double_meaning': {'te': t['double_meaning'], 'en': e['double_meaning']},
            'commentary': e['commentary'],
            'commentary_meaning': {'te': t['commentary_meaning'], 'en': e['commentary_meaning']},
            'no_commentary_note': e['notes'] or t['notes'],
        })
    laharis = [{'n': i + 1, 'title': {'te': te_ch[i]['title'], 'en': en_ch[i]['title']},
                'subtitle': {'te': te_ch[i]['subtitle'], 'en': en_ch[i]['subtitle']},
                'first': next(v['id'] for v in out if v['laharī'] == i + 1),
                'last': [v['id'] for v in out if v['laharī'] == i + 1][-1],
                'count': sum(1 for v in out if v['laharī'] == i + 1)} for i in range(len(te_ch))]
    json.dump({'book': 'brs-purva', 'laharis': laharis, 'verses': out},
              open(f'{out_dir}/verses.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # report
    by = collections.defaultdict(list)
    for vid, msg in report: by[msg.split(':')[0]].append((vid, msg))
    lines = ['# BRS Pūrva-vibhāga — quality report', '',
             f'- Verses converted: **{len(out)}** (Telugu file {len(te_order)}, English file {len(en_order)})']
    for l in laharis:
        lines.append(f'- Laharī {l["n"]} · {l["title"]["en"]}: {l["first"]} – {l["last"]} ({l["count"]} verse entries)')
    lines += ['', f'## Items to look at ({len(report)})', '']
    if not report:
        lines.append('Nothing found. 🎉')
    for vid, msg in report:
        lines.append(f'- **{vid}** — {msg}')
    open(f'{out_dir}/quality-report.md', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines[:12])); print(f'... {len(report)} items')
    return report

if __name__ == '__main__':
    main(*sys.argv[1:4])
