"""Golok Vani site builder – turns the files in content/ into the web pages in public/.

Normally you do not run this file directly: tools/build_all.py runs it for every course
(Cloudflare does that automatically on every upload). See DEVELOPERS.md.
Only the Python standard library is used – nothing to install.
"""
import json, html, sys, os, shutil, re, csv, glob

def load_books():
    """Every folder content/<book>/ that has a book.json is a course/book."""
    books = {}
    for path in sorted(glob.glob('content/*/book.json')):
        key = os.path.basename(os.path.dirname(path))
        b = json.load(open(path, encoding='utf-8'))
        books[key] = {'slug': b['slug'], 'publish': b.get('publish', False), 'en': b['title']['en'], 'te': b['title']['te'],
                      'part_en': b['part']['en'], 'part_te': b['part']['te'], 'playlist': b.get('playlist', ''),
                      'dates': b.get('course_dates', {}), 'quiz_note': b.get('quiz_note', {})}
    return books

BOOKS = load_books()

def esc(t):
    return html.escape(t).replace('\n', '<br>')

def paras(items, cls=''):
    return ''.join(f'<p class="{cls}">{esc(t)}</p>' for t in items)

def tl(te, en):
    """Telugu / English pair of inline labels."""
    return f'<span lang="te" class="te">{te}</span><span lang="en" class="en">{en}</span>'

NEWS = json.load(open('content/site/news.json', encoding='utf-8')) if os.path.exists('content/site/news.json') else []
NEW_DAYS = 30   # "New" labels and the homepage strip hide themselves this many days after the date
NEWW = {'te': 'కొత్తది', 'en': 'New', 'hi': 'नया'}
def new_pill(key):
    """A small "New" label, shown only for NEW_DAYS after the news item's date (site.js hides it later)."""
    for n in NEWS:
        if key in n.get('pill', []):
            return f' <span class="newpill" data-new="{n["date"]}" hidden>{L3(NEWW)}</span>'
    return ''
def news_strip():
    items = ''.join(f'<li class="{" ".join("has-" + lg for lg in n["text"])}" data-new="{n["date"]}" hidden><a href="{n["href"]}"><b>{L3({lg: NEWW[lg] + ":" for lg in n["text"]})}</b> {L3(n["text"])} →</a></li>'
                    for n in sorted(NEWS, key=lambda n: n['date'], reverse=True))
    return f'<ul class="newsstrip" hidden>{items}</ul>' if items else ''

def shell(title, desc, body, root='..', wide=False, has_hi=False):
    return f'''<!doctype html>
<html lang="en" data-lang="te" data-view="advanced">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · Golok Vani</title>
<meta name="description" content="{html.escape(desc[:160])}">
<meta property="og:site_name" content="Golok Vani">
<meta property="og:title" content="{html.escape(title)} · Golok Vani">
<meta property="og:description" content="{html.escape(desc[:200])}">
<meta property="og:image" content="https://golokvani.com/assets/og-image.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#232642">
<link rel="icon" href="{root}/assets/icons/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="{root}/assets/icons/icon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="{root}/assets/icons/icon-192.png">
<link rel="apple-touch-icon" href="{root}/assets/icons/icon-180.png">
<link rel="manifest" href="{root}/manifest.webmanifest">
<script>try{{var d=document.documentElement,s=localStorage;if(s.getItem('theme')==='dark')d.setAttribute('data-theme','dark');var q=location.search.match(/[?&]lang=(te|en|hi)\\b/);if(q){{d.setAttribute('data-lang',q[1]);s.setItem('lang',q[1]);}}else if(s.getItem('lang'))d.setAttribute('data-lang',s.getItem('lang'));else d.setAttribute('data-first','1');if(s.getItem('view2'))d.setAttribute('data-view',s.getItem('view2'));JSON.parse(s.getItem('hide')||'[]').forEach(function(k){{d.classList.add('hide-'+k)}});}}catch(e){{}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif:ital,wght@0,400;0,500;1,400&family=Noto+Serif+Telugu:wght@400;500&family=Noto+Sans+Telugu:wght@400;500;600&family=Noto+Sans+Devanagari:wght@400;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}/assets/site.css">
</head>
<body>
<div class="band-strip" aria-hidden="true"></div>
<header class="top">
  <div class="wrap bar">
    <a class="brand" href="{root}/index.html"><span class="dot"></span>Golok Vani</a>
    <nav class="menu" id="menu"><a href="{root}/index.html"><span lang="te" class="te">హోమ్</span><span lang="en" class="en">Home</span><span lang="hi" class="hi">होम</span></a><a href="{root}/courses.html"><span lang="te" class="te">కోర్సులు</span><span lang="en" class="en">Courses</span><span lang="hi" class="hi">कोर्स</span></a><a href="{root}/videos.html"><span lang="te" class="te">వీడియోలు</span><span lang="en" class="en">Videos</span><span lang="hi" class="hi">वीडियो</span></a><a href="{root}/material.html"><span lang="te" class="te">మెటీరియల్</span><span lang="en" class="en">Material</span><span lang="hi" class="hi">मटीरियल</span>{new_pill("material")}</a><a href="{root}/commentaries.html"><span lang="te" class="te">వ్యాఖ్యలు</span><span lang="en" class="en">Commentaries</span><span lang="hi" class="hi">टीकाएँ</span>{new_pill("commentaries")}</a><a href="{root}/articles.html"><span lang="te" class="te">వ్యాసాలు</span><span lang="en" class="en">Articles</span><span lang="hi" class="hi">लेख</span>{new_pill("articles")}</a><a href="{root}/posts.html"><span lang="te" class="te">పోస్ట్‌లు</span><span lang="en" class="en">Posts</span><span lang="hi" class="hi">पोस्ट</span></a><a href="{root}/about.html"><span lang="te" class="te">మా గురించి</span><span lang="en" class="en">About</span><span lang="hi" class="hi">हमारे बारे में</span></a><a href="{root}/connect.html"><span lang="te" class="te">సంప్రదించండి</span><span lang="en" class="en">Connect</span><span lang="hi" class="hi">जुड़ें</span></a></nav>
    <div class="tools">
      <a class="icon" href="{root}/help.html" aria-label="How to use this site" title="How to use this site"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9.5"/><path d="M9.3 9.2a2.8 2.8 0 0 1 5.4 1c0 1.9-2.7 2.4-2.7 4.1"/><circle cx="12" cy="17.6" r=".6" fill="currentColor"/></svg></a>
      <a class="icon" href="{root}/search.html" aria-label="Search" title="Search"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg></a>
      <button type="button" class="icon" id="theme" aria-label="Dark theme"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path class="moon" d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg></button>
      <button type="button" class="icon menubtn" id="menubtn" aria-label="Menu" aria-controls="menu" aria-expanded="false"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path class="mb-open" d="M4 7h16M4 12h16M4 17h16"/><path class="mb-close" d="M6 6l12 12M18 6L6 18"/></svg></button>
    </div>
  </div>
  <div class="langbar"><div class="wrap"><div class="seg langseg" role="group" aria-label="Language · భాష · भाषा"><button type="button" data-set-lang="te" class="tefont" lang="te">తెలుగు</button><button type="button" data-set-lang="en" lang="en">English</button><button type="button" data-set-lang="hi" class="hifont" lang="hi">हिन्दी</button></div></div></div>
</header>
<main class="wrap {'wide' if wide else 'narrow'}{' has-hi' if has_hi else ''}">
<div class="hi-note" lang="hi"><p>यह सामग्री अभी तेलुगु और अंग्रेज़ी में उपलब्ध है।</p><div class="matbtns"><a class="btn solid" href="#" data-set-lang="te">తెలుగు</a><a class="btn ghost" href="#" data-set-lang="en">English</a></div></div>
{body}
</main>
<div class="firstlang" role="dialog" aria-modal="true" aria-label="Choose your language"><div class="fl-box">
  <p class="fl-hk">Hare Kṛṣṇa · <span lang="te">హరే కృష్ణ</span> · <span lang="hi">हरे कृष्ण</span></p>
  <p class="fl-q"><span lang="te">మీ భాషను ఎంచుకోండి</span><br>Choose your language<br><span lang="hi">अपनी भाषा चुनें</span></p>
  <div class="fl-btns"><button type="button" data-set-lang="te" lang="te" class="tefont">తెలుగు</button><button type="button" data-set-lang="en" lang="en">English</button><button type="button" data-set-lang="hi" lang="hi" class="hifont">हिन्दी</button></div>
  <p class="fl-note">You can change it any time at the top of every page.<br><a href="{root}/help.html" data-fl-help>How to use this site →</a></p>
</div></div>
<div class="band-strip" aria-hidden="true"></div>
<footer class="foot"><div class="wrap">
  <div class="footorg">
    <img src="{root}/assets/iskcon-logo.png" alt="ISKCON" width="86" height="70">
    <p lang="en">International Society for Krishna Consciousness<br><span>Founder-Ācārya: His Divine Grace A. C. Bhaktivedanta Swami Prabhupāda</span><br><span class="offered">Courses offered by<br><span class="orgname">ISKCON Daiva Varṇāśrama Ministry&nbsp;– India</span></span></p>
    <img class="idvm" src="{root}/assets/idvm-seal.png" alt="ISKCON Daiva Varṇāśrama Ministry (India)" width="72" height="72">
  </div>
  <div class="footrow"><span>Golok Vani · golokvani.com</span><nav><a href="{root}/courses.html"><span lang="te" class="te">కోర్సులు</span><span lang="en" class="en">Courses</span><span lang="hi" class="hi">कोर्स</span></a><a href="{root}/videos.html"><span lang="te" class="te">వీడియోలు</span><span lang="en" class="en">Videos</span><span lang="hi" class="hi">वीडियो</span></a><a href="{root}/material.html"><span lang="te" class="te">మెటీరియల్</span><span lang="en" class="en">Material</span><span lang="hi" class="hi">मटीरियल</span></a><a href="{root}/commentaries.html"><span lang="te" class="te">వ్యాఖ్యలు</span><span lang="en" class="en">Commentaries</span><span lang="hi" class="hi">टीकाएँ</span></a><a href="{root}/articles.html"><span lang="te" class="te">వ్యాసాలు</span><span lang="en" class="en">Articles</span><span lang="hi" class="hi">लेख</span></a><a href="{root}/posts.html"><span lang="te" class="te">పోస్ట్‌లు</span><span lang="en" class="en">Posts</span><span lang="hi" class="hi">पोस्ट</span></a><a href="{root}/about.html"><span lang="te" class="te">మా గురించి</span><span lang="en" class="en">About</span><span lang="hi" class="hi">हमारे बारे में</span></a><a href="{root}/connect.html"><span lang="te" class="te">సంప్రదించండి</span><span lang="en" class="en">Connect</span><span lang="hi" class="hi">जुड़ें</span></a><a href="{root}/help.html"><span lang="te" class="te">సైట్ ఎలా వాడాలి</span><span lang="en" class="en">How to use this site</span><span lang="hi" class="hi">उपयोग कैसे करें</span></a><a href="{root}/help.html#support"><span lang="te" class="te">వెబ్‌సైట్ సపోర్ట్</span><span lang="en" class="en">Website support</span><span lang="hi" class="hi">वेबसाइट सपोर्ट</span></a></nav></div>
</div></footer>
<script src="{root}/assets/site.js"></script>
</body>
</html>'''

SECTIONS = [('verse', 'శ్లోకం', 'Verse', 'श्लोक'), ('mula', 'మూలం', 'Mūla', 'मूल'),
            ('meaning', 'భావార్థం', 'Translation', 'भावार्थ'), ('comm', 'వ్యాఖ్య', 'Commentary', 'टीका')]
_l3 = lambda te, en, hi: f'<span lang="te" class="te">{te}</span><span lang="en" class="en">{en}</span><span lang="hi" class="hi">{hi}</span>'
VIEW_SWITCH = ('<div class="viewbar"><div class="seg" role="group" aria-label="View">'
               '<button type="button" data-set-view="advanced">' + _l3('వ్యాఖ్యతో', 'With commentary', 'टीका सहित') + '</button>'
               '<button type="button" data-set-view="default">' + _l3('శ్లోకం, భావార్థం', 'Verse &amp; translation', 'श्लोक और भावार्थ') + '</button></div>'
               '</div><div class="display" role="group" aria-label="Show">'
               '<span class="show-label">' + _l3('చూపించు:', 'Show:', 'दिखाएँ:') + '</span>'
               + ''.join(f'<label class="chip"><input type="checkbox" data-show="{k}" checked>{_l3(te, en, hi)}</label>' for k, te, en, hi in SECTIONS)
               + '</div></div>')

def verse_text(v):
    return (f'<p lang="te" class="te-verse te">{esc(chr(10).join(v["verse"]["te"]))}</p>'
            f'<p lang="sa-Latn" class="iast en">{esc(chr(10).join(v["verse"]["iast"]))}</p>')

def both(v, field, cls=''):
    te, en = v[field]['te'], v[field]['en']
    return ((f'<div lang="te" class="te">{paras(te, cls)}</div>' if te else '') +
            (f'<div lang="en" class="en">{paras(en, cls)}</div>' if en else ''))

def blocks(v):
    intro = ''.join(f'<p class="intro">{esc(t)}</p>' for t in v['intro']['iast'])
    out = {'intro': f'<div class="sec-intro">{intro}</div>' if intro else '',
           'verse': f'<div class="sec-verse">{verse_text(v)}</div>',
           'meaning': f'<div class="sec-meaning">{both(v, "meaning")}</div>',
           'double': '', 'comm': '', 'sanskrit': '', 'notes': ''}
    if v['double_meaning']['en'] or v['double_meaning']['te']:
        out['double'] = f'<div class="sec-double card"><h3>{tl("శ్లేషార్థం · చంద్రుని పక్షం", "Double meaning · the moon")}</h3>{both(v, "double_meaning")}</div>'
    if v['commentary']:
        comm = ''.join(f'<p class="{"quote" if c["quote"] else ""}">{esc(c["text"])}</p>' for c in v['commentary'])
        out['sanskrit'] = f'<div class="sec-sanskrit sanskrit"><p class="part">{tl("మూలం (సంస్కృతం)", "Mūla (Sanskrit)")}</p>{comm}</div>'
        out['comm'] = f'<div class="sec-comm"><p class="part">{tl("వ్యాఖ్య భావార్థం", "Commentary (translation)")}</p>{both(v, "commentary_meaning")}</div>'
    if not v['commentary'] and v['no_commentary_note']:
        out['sanskrit'] = f'<div class="sec-sanskrit sanskrit"><p class="part">{tl("మూలం (సంస్కృతం)", "Mūla (Sanskrit)")}</p>' + ''.join(f'<p>{esc(t)}</p>' for t in v['no_commentary_note']) + '</div>'
        out['comm'] = f'<div class="sec-comm"><p class="nocomm">{tl("ఈ శ్లోకానికి వ్యాఖ్య లేదు.", "There is no commentary on this verse.")}</p></div>'
    return out

def verse_page(book, v, prev_id, next_id, L, taught=None, days=None):
    b = BOOKS[book]
    B = blocks(v)
    commentary = ''
    if v['commentary'] or v['no_commentary_note']:
        commentary = f'''<section class="commentary sec-commwrap">
  <h2>{tl("శ్రీల విశ్వనాథ చక్రవర్తి ఠాకుర వ్యాఖ్య", "Commentary of Śrīla Viśvanātha Cakravartī Ṭhākura")}</h2>
  <p class="work">Bhakti-sāra-pradarśinī</p>
  {B['sanskrit']}{B['comm']}
</section>'''
    prev = f'<a class="btn ghost" href="{prev_id}.html">← {prev_id}</a>' if prev_id else f'<a class="btn ghost" href="lahari-{v["laharī"]}.html">↑ {tl("లహరి", "Laharī")}</a>'
    nxt = f'<a class="btn solid" href="{next_id}.html">{tl("తదుపరి", "Next")} · {next_id} →</a>' if next_id else '<span></span>'
    body = f'''<p class="crumbs"><a href="index.html">{b['en']}</a> · {b['part_en']} · <a href="lahari-{v['laharī']}.html">{tl(esc(L['title']['te']), esc(L['title']['en']))}</a></p>
{VIEW_SWITCH}
<p class="eyebrow big">ŚLOKA {v['id']}</p>
<section class="verse sec-versebox">{B['intro']}{B['verse']}</section>
{taught_link(taught, days)}
<section class="meaning sec-meaningwrap"><h2>{tl("భావార్థం", "Translation")}</h2>{B['meaning']}</section>
{B['double']}{commentary}
<nav class="pager">{prev}{nxt}</nav>'''
    return shell(f"{b['en']} {v['id']}", ' '.join(v['meaning']['en']), body)

def taught_link(t, days):
    if not t: return ''
    links = ', '.join(f'<a href="notes/day-{n}.html">{tl(f"{n}వ రోజు", f"Day {n}")}</a>' for n in t)
    title = ''
    if len(t) == 1:
        d = days[t[0] - 1]
        title = f' · {tl(esc(d["title"]["te"]), esc(d["title"]["en"]))}'
    return f'<p class="taught">{tl("తరగతిలో", "Taught in class")}: {links}{title}</p>'

def notes_toc(frag):
    items = re.findall(r'<h2 id="(s\d+)"[^>]*>(.*?)</h2>', frag, re.S)
    return ''.join(f'<li><a href="#{sid}">{html.escape(re.sub(r"<[^>]+>", "", t).strip())}</a></li>' for sid, t in items)

READW = {'te': 'చదవండి', 'en': 'Read', 'hi': 'पढ़ें'}
DLW = {'te': 'Download', 'en': 'Download', 'hi': 'Download'}

def read_dl(href, title, read_label, cls='btn ghost', lg=None, small=False, frag=''):
    """Two buttons for one PDF: Read (opens it in the site's own reader, view.html) and Download."""
    la = f' {lg}" lang="{lg}' if lg else ''
    sz = ' small' if small else ''
    return (f'<a class="{cls}{sz}{la}" href="{href}{frag}" data-reader data-title="{html.escape(title)}" target="_blank" rel="noopener">{read_label}</a>'
            f'<a class="btn ghost{sz} dlbtn{la}" href="{href}" download>⬇ {DLW[lg] if lg else L3(DLW)}</a>')

def pdf_buttons(files, root, label_te, label_en, page=None, icon='📄'):
    """Read + Download buttons per language; each language tab shows only its own file."""
    out = []
    for lg in ('te', 'en'):
        if files.get(lg):
            frag = f'#page={page[lg]}' if page and page.get(lg) else ''
            out.append(read_dl(f'{root}/{files[lg]}', label_te if lg == 'te' else label_en, f'{icon} {READW[lg]}', lg=lg, frag=frag))
    if not out: return ''
    only = [lg for lg in ('te', 'en') if files.get(lg)]
    cls = ' only-' + only[0] if len(only) == 1 else ''
    return f'<div class="matrow{cls}"><p class="matlabel">{tl(label_te, label_en)}</p><div class="matbtns">{"".join(out)}</div></div>'

SEARCH_SLUGS = ['brs']
GLANCE = {}   # content/<book>/notes/glance.json : the "Contents – At a Glance" summary of each day
def glance(n, tag='p', cls='glance'):
    g = GLANCE.get(str(n), {})
    return ''.join(f'<{tag} lang="{lg}" class="{cls} {lg}">{esc(g[lg])}</{tag}>' for lg in ('te', 'en') if g.get(lg))

def notes_day_page(book, d, n_days, verses_by_id, playlist, mat, course):
    b = BOOKS[book]; n = d['n']; m = mat.get(str(n), {})
    first = d.get('first'); lah = verses_by_id[first]['laharī'] if first else 1
    read = (f'<a class="taught" href="../lahari-{lah}.html#v{first}">{tl("ఈ శ్లోకాలను మూల గ్రంథంలో చదవండి", "Read these verses in the text")}: '
            f'{esc(d.get("range", ""))} →</a>') if first else ''
    vid = m.get('video')
    video = (f'<a class="btn solid" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">▶ {tl("తరగతి వీడియో", "Watch the class")}</a>' if vid
             else f'<a class="btn solid" href="{playlist}" target="_blank" rel="noopener">▶ {tl("తరగతుల ప్లేలిస్ట్", "Class playlist")}</a>')
    quiz = ''.join(f'<a class="btn ghost {lg}" lang="{lg}" href="{html.escape(d["quiz"][lg])}" target="_blank" rel="noopener">{lbl}</a>'
                   for lg, lbl in (('te', 'స్వీయ పరీక్ష (క్విజ్)'), ('en', 'Self-check quiz')) if d['quiz'].get(lg))
    mats = pdf_buttons(m.get('notes', {}), '../files', 'ఈ రోజు తరగతి నోట్స్ (PDF)', "This class's notes (PDF)")
    prev = f'<a class="btn ghost" href="day-{n-1}.html">← {tl(f"{n-1}వ రోజు", f"Day {n-1}")}</a>' if n > 1 else '<span></span>'
    nxt = f'<a class="btn solid" href="day-{n+1}.html">{tl(f"{n+1}వ రోజు", f"Day {n+1}")} →</a>' if n < n_days else '<span></span>'
    summary = (d.get('summary') or {}).get('en', '')
    body = f"""<p class="crumbs"><a href="../index.html">{b['en']}</a> · <a href="index.html">{tl("తరగతి నోట్స్", "Class notes")}</a></p>
<p class="eyebrow big">{tl(f"{n}వ రోజు", f"DAY {n}")} · {esc(d.get('date', ''))}</p>
<h1 class="page-title">{tl(esc(d['title']['te']), esc(d['title']['en']))}</h1>
<p class="subtitle">{tl("శ్లోకాలు", "Verses")} {esc(d.get('range', ''))}</p>
{glance(n, 'p', 'daysum') or (f'<p class="en daysum">{esc(summary)}</p>' if summary else '')}
<div class="daybar">{video}{quiz}</div>
{f'<p class="quiznote">{tl(esc(b["quiz_note"].get("te", "")), esc(b["quiz_note"].get("en", "")))}</p>' if quiz and b.get('quiz_note') else ''}
{read}
{''.join(pdf_buttons(p['files'], '../files', p['title'].get('te') or p['title']['en'], p['title']['en'], icon='🖥️') for p in course.get('presentations', []) if p.get('day') == n)}
<section class="materials">{mats}</section>
<nav class="pager">{prev}{nxt}</nav>"""
    return shell(f"{b['en']} · Day {n}", summary, body, root='../..')

def downloads(course, root, n=0):
    """Class-notes downloads: complete notes, Q&A, quizzes, presentations. (The text PDF sits in The text column.)"""
    rows = (pdf_buttons(course.get('notes_complete', {}), root, f'పూర్తి తరగతి నోట్స్ · 1–{n} రోజులు', f'Complete class notes · Days 1–{n}', icon='📘')
            + pdf_buttons(course.get('qa', {}), root, 'Q&A, glossary', 'Questions & answers, and glossary', icon='💬'))
    q = course.get('quizzes', {})
    if q:
        # quizzes first, answers only for revision: the answer book sits behind one extra tap
        notes_dir = 'notes' if root == 'files' else '.'   # from the course page, or from inside notes/
        btns = ''.join(read_dl(f'{root}/{q[lg]}', t, f'📝 {w}', lg=lg)
                       for lg, w, t in (('te', 'జవాబులు చదవండి', 'క్విజ్ జవాబులు'), ('en', 'Read answers', 'Quiz answers')) if q.get(lg))
        rows += f'''<div class="matrow quizrow"><p class="matlabel">{tl("క్విజ్‌లు", "Quizzes")}</p>
<p class="quizhint">{tl("దయచేసి ముందుగా క్విజ్‌లు ప్రయత్నించండి. ప్రతి తరగతి క్విజ్ ఆ రోజు తరగతి నోట్స్ పేజీలో, నోట్స్, వీడియోతో పాటు ఉంటుంది (1–17 రోజులు).", "Please attempt the quizzes first. Each class has its quiz on that day's class notes page, along with the notes and the video (Days 1–17).")}</p>
<div class="matbtns"><a class="btn solid" href="{notes_dir}/day-1.html">{tl("1వ రోజు క్విజ్‌తో ప్రారంభించండి", "Start with the Day 1 quiz")} →</a><a class="btn ghost" href="{'#notes' if root == 'files' else 'index.html'}">{tl("అన్ని తరగతి రోజులు", "All class days")}</a></div>
<details class="quizans"><summary>{tl("క్విజ్‌లు ప్రయత్నించాను – revision కోసం జవాబులు చూపించు", "I have attempted the quizzes – show answers for revision")}</summary>
<p class="quizhint">{tl("అన్ని రోజుల ప్రశ్నలు, జవాబులు, వివరణలు – revision కోసం మాత్రమే.", "Questions, answers and explanations of all days – only for revision.")}</p>
<div class="matbtns">{btns}</div></details></div>'''
    pres = course.get('presentations', [])
    if pres:
        rows += f'<p class="dlsub">{tl("ప్రజెంటేషన్లు", "Presentations")}</p>' + ''.join(
            pdf_buttons(p['files'], root, p['title'].get('te') or p['title']['en'], p['title']['en'], icon='🖥️') for p in pres)
    return f'<section class="downloads"><h3>{tl("చదవండి లేదా Download చేసుకోండి (PDF)", "Read or download (PDF)")}</h3>{rows}</section>'

def notes_index(book, days, course):
    b = BOOKS[book]
    rows = ''.join(f"""<a class="dayrow" href="day-{d['n']}.html"><span class="dnum">{tl(f"{d['n']}వ రోజు", f"Day {d['n']}")}</span>
<span class="dmain"><span class="dtitle">{tl(esc(d['title']['te']), esc(d['title']['en']))}</span>
<span class="dmeta">{esc(d.get('date', ''))} · {tl("శ్లోకాలు", "Verses")} {esc(d.get('range', ''))}</span></span></a>""" for d in days)
    body = f"""<p class="crumbs"><a href="../index.html">{b['en']}</a></p>
<p class="eyebrow big">{tl("తరగతి నోట్స్", "CLASS NOTES")} · {esc(b['dates'].get('en', '')).upper()}</p>
<h1 class="page-title">{tl("తరగతి నోట్స్", "Class notes")}</h1>
<p class="subtitle">{tl(f"HG Venu Gopal Prabhuji తరగతులు · {len(days)} రోజులు", f"Classes by HG Venu Gopal Prabhuji · {len(days)} days")}</p>
<div class="days">{rows}</div>
{downloads(course, '../files', len(days))}"""
    return shell(f"{b['en']} · Class notes", 'Class notes', body, root='../..')

def lahari_page(book, L, verses, laharis):
    b = BOOKS[book]
    items = []
    for v in verses:
        B = blocks(v)
        comm = (f'<div class="row-comm"><p class="mini">{tl("శ్రీల విశ్వనాథ చక్రవర్తి ఠాకుర వ్యాఖ్య", "Commentary of Śrīla Viśvanātha Cakravartī Ṭhākura")}</p>{B["sanskrit"]}{B["comm"]}</div>' if (v['commentary'] or v['no_commentary_note']) else '')
        items.append(f'''<article class="row" id="v{v['id']}">
  <a class="num" href="{v['id']}.html">{tl("శ్లోకం", "TEXT")} {v['id']}</a>
  <div class="row-verse">{B['intro']}{B['verse']}</div>
  {B['meaning']}{B['double']}{comm}
</article>''')
    n = L['n']
    prev = f'<a class="btn ghost" href="lahari-{n-1}.html">← {tl("మునుపటి లహరి", "Previous laharī")}</a>' if n > 1 else '<span></span>'
    nxt = f'<a class="btn solid" href="lahari-{n+1}.html">{tl("తదుపరి లహరి", "Next laharī")} →</a>' if n < len(laharis) else '<span></span>'
    body = f'''<p class="crumbs"><a href="index.html">{b['en']}</a> · {b['part_en']}</p>
<p class="eyebrow big">{tl(f"{n}వ లహరి", f"LAHARĪ {n}")} · {L['first']} – {L['last']}</p>
<h1 class="page-title">{tl(esc(L['title']['te']), esc(L['title']['en']))}</h1>
<p class="subtitle">{tl(esc(L['subtitle']['te']), esc(L['subtitle']['en']))}</p>
{VIEW_SWITCH}
<div class="rows">{''.join(items)}</div>
<nav class="pager">{prev}{nxt}</nav>'''
    return shell(f"{b['en']} · {L['title']['en']}", L['subtitle']['en'], body)

def welcome_block(book):
    path = f'content/{book}/welcome.json'
    if not os.path.exists(path): return ''
    w = json.load(open(path, encoding='utf-8'))
    def one(lg):
        x = w[lg]
        items = ''.join(f'<li><strong>{esc(q)}</strong> {esc(a)}</li>' for q, a in x.get('howto', []))
        howto = f'<div class="howto"><h2>{esc(x["howto_title"])}</h2><ul>{items}</ul></div>' if items else ''
        greet = f'<p class="greeting">{esc(x["greeting"])}</p>' if x.get('greeting') else ''
        close = f'<p class="welcome-intro closing">{esc(x["closing"])}</p>' if x.get('closing') else ''
        return f'<div lang="{lg}" class="{lg}">{greet}<p class="welcome-intro">{esc(x["intro"])}</p>{close}{howto}</div>'
    return f'<section class="welcome">' + ''.join(one(lg) for lg in ('te', 'en', 'hi') if lg in w) + '</section>'

def book_index(book, laharis, course=None, ndays=None):
    b = BOOKS[book]
    tf = (course or {}).get('text', {})
    text_pdf = (f'<div class="textpdf"><p class="quizhint">{tl("క్రింది లహరులను Onlineలో చదవండి, లేదా పూర్తి గ్రంథాన్ని PDFగా చదవండి / Download చేసుకోండి.", "Read online below, or read or download the whole text as a PDF.")}</p>'
                + ''.join(read_dl(f'files/{tf[lg]}', t, f'📖 {w}', lg=lg)
                          for lg, w, t in (('te', 'పూర్తి గ్రంథం (PDF)', 'పూర్తి గ్రంథం'), ('en', 'Full text (PDF)', 'Full text')) if tf.get(lg)) + '</div>') if tf else ''
    cards = ''.join(f'''<a class="lcard" href="lahari-{L['n']}.html"><span class="small">{tl(f"{L['n']}వ లహరి", f"Laharī {L['n']}")} · {L['first']} – {L['last']}</span>
<span class="ltitle">{tl(esc(L['title']['te']), esc(L['title']['en']))}</span><span class="small">{tl(esc(L['subtitle']['te']), esc(L['subtitle']['en']))}</span></a>''' for L in laharis)
    def drow(d):
        n = d['n']
        return f"""<a class="dayrow" href="notes/day-{n}.html"><span class="dnum">{tl(f"{n}వ రోజు", f"Day {n}")}</span>
<span class="dmain"><span class="dtitle">{tl(esc(d['title']['te']), esc(d['title']['en']))}</span>
<span class="dmeta">{esc(d.get('date', '').replace(' 2026', ''))} · {tl("శ్లోకాలు", "Verses")} {esc(d.get('range', ''))}</span>
{glance(n, 'span', 'dglance')}</span></a>"""
    days = ''.join(drow(d) for d in (ndays or []))
    dl = downloads(course, 'files', len(ndays or [])) if course else ''
    body = f'''<header class="bookhead">
<p class="eyebrow big">ŚRĪ RŪPA GOSVĀMĪ</p>
<h1 class="page-title">{tl(b['te'], b['en'])}</h1>
<p class="subtitle">{tl(b['part_te'], b['part_en'])} · {tl("శ్రీల విశ్వనాథ చక్రవర్తి ఠాకుర వ్యాఖ్యతో", "with the commentary of Śrīla Viśvanātha Cakravartī Ṭhākura")}</p>
{welcome_block(book)}
<nav class="jump"><a href="#notes">{tl("తరగతి నోట్స్", "Class notes")}</a><a href="#text">{tl("మూల గ్రంథం", "The text")}</a></nav>
</header>
<div class="booklayout">
  <section class="col-main" id="notes">
    <h2 class="sect">{tl("తరగతి నోట్స్", "Class notes")} <small>{tl(f"{esc(b['dates'].get('te', ''))} · {len(ndays or [])} తరగతులు", f"{esc(b['dates'].get('en', ''))} · {len(ndays or [])} classes")}</small></h2>
    <p class="sect-note">{tl("ప్రతి రోజు: నోట్స్ (తెలుగు, ఇంగ్లీష్), తరగతి వీడియో, స్వీయ పరీక్ష", "Each day: notes (Telugu, English), class video and self-check quiz")}</p>
    {dl}
    <div class="days">{days}</div>
  </section>
  <aside class="col-side" id="text">
    <h2 class="sect">{tl("మూల గ్రంథం", "The text")}</h2>
    <p class="sect-note">{tl("శ్లోకాలు, భావార్థం, వ్యాఖ్య", "Verses, translation and commentary")}</p>
    {text_pdf}
    <div class="lgrid side">{cards}</div>
  </aside>
</div>
<p class="teach endteach">{tl(TEACH['te'], TEACH['en'])}</p>'''
    return shell(b['en'], b['part_en'], body, wide=True)

def L3(d, tag='span', cls=''):
    """Text in te / en / hi (Hindi falls back to English when empty)."""
    out = []
    for lg in ('te', 'en', 'hi'):
        t = d.get(lg) or (d.get('en') if lg == 'hi' else '')
        if t: out.append(f'<{tag} lang="{lg}" class="{(lg + " " + cls).strip()}">{esc(t)}</{tag}>')
    return ''.join(out)

LANG_NAMES = {'te': 'తెలుగు', 'en': 'English', 'hi': 'हिन्दी'}
STATUS = {'public': {'en': 'Completed', 'te': 'పూర్తయింది', 'hi': 'Completed'},
          'upcoming': {'en': 'Coming soon', 'te': 'త్వరలో', 'hi': 'जल्द ही'}}

def course_card(x, root="."):
    pub = x['status'] == 'public'
    links = ''.join(f'<a class="btn {"solid" if l.get("main") else "ghost"}" href="{root}/{l["href"]}">{L3(l["label"])}</a>'
                    for l in x.get('links', [])) if pub else ''
    has = lambda k: any((x.get(k) or {}).values())
    langs = ' · '.join(LANG_NAMES[l] for l in x.get('langs', []))
    return f"""<article class="ccard {x['status']}">
  <div class="chead"><p class="cstatus">{L3(STATUS[x['status']])}</p>{f'<span class="blangs">{langs}</span>' if langs else ''}</div>
  <h3 class="ctitle">{L3(x['title'])}</h3>
  {L3(x['author'], 'p', 'bauthor') if has('author') else ''}
  {L3(x['when'], 'p', 'cmeta') if has('when') and x['when'] != STATUS.get(x['status']) else ''}
  {L3(x['taught_in'], 'p', 'cmeta') if has('taught_in') else ''}
  {L3(x['about'], 'p', 'cabout') if has('about') else ''}
  {L3(x['certificate'], 'p', 'ccert') if pub and has('certificate') else ''}
  {f'<div class="cbtns">{links}</div>' if links else ''}
  {L3(x['offered_by'], 'p', 'coffered') if has('offered_by') else ''}
</article>"""

SA_TAG = {'en': 'In Sanskrit', 'te': 'సంస్కృతంలో', 'hi': 'संस्कृत में'}
YT_STATUS = {'completed': {'en': 'Completed', 'te': 'పూర్తయింది', 'hi': 'Completed'},
             'ongoing': {'en': 'Ongoing', 'te': 'కొనసాగుతోంది', 'hi': 'Ongoing'}}

def load_videos():
    """content/site/videos.csv – one row per playlist (edit in Google Sheets / Excel).
    Columns: status (Completed / Ongoing), course, course_te, course_hi, month (e.g. Aug 2025), language (Telugu / English / Hindi / Sanskrit – a Sanskrit class shows in every tab with an "In Sanskrit" label),
    link, notes (link to class notes on this site, optional), material (file names in content/site/material/, separated by ;).
    Rows with the same course name become one entry with a ▶ button per language."""
    path = 'content/site/videos.csv'
    if not os.path.exists(path): return None
    LG = {'telugu': 'te', 'english': 'en', 'hindi': 'hi', 'sanskrit': 'sa'}   # Sanskrit: shown in every tab, with a label
    MON = {m: i for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'], 1)}
    out = {}
    for r in csv.DictReader(open(path, encoding='utf-8-sig')):
        name = (r.get('course') or '').strip()
        if not name or not (r.get('link') or '').strip(): continue
        lg = LG.get((r.get('language') or '').strip().lower(), 'en')
        e = out.setdefault(name, {'title': {'en': name}, 'group': (r.get('group') or 'other').strip().lower(), 'status': (r.get('status') or 'completed').strip().lower(),
                                  'playlists': {}, 'material': [], 'notes': '', 'date': (0, 0), 'month': ''})
        for k, col in (('te', 'course_te'), ('hi', 'course_hi')):
            if (r.get(col) or '').strip(): e['title'][k] = r[col].strip()
        link = r['link'].strip().split('&si=')[0].split('?si=')[0]
        if lg == 'sa':
            e['sanskrit'] = True
            for t in ('te', 'en', 'hi'): e['playlists'].setdefault(t, link)
        else:
            e['playlists'][lg] = link
        nv = (r.get('notes') or '').strip()
        mn = re.match(r'^(te|en|hi):(.+)$', nv)   # "en:material.html#x" = notes exist only in English
        if mn: e['notes'], e['notes_langs'], e['notes_only'] = mn.group(2).strip(), [mn.group(1)], mn.group(1)
        elif nv: e['notes'] = nv
        for it in (r.get('others') or '').split(';;'):   # older recordings of the same topic, this language: "label|link;;label|link"
            if '|' in it:
                lab, u = it.split('|', 1)
                e.setdefault('others', {}).setdefault(lg, []).append((lab.strip(), u.strip()))
        for f in (r.get('material') or '').split(';'):
            f = f.strip()
            if f:
                m = re.search(r'-(te|en|hi)\.pdf$', f)
                e['material'].append({'title': {'en': 'Study material (PDF)', 'te': 'Study material (PDF)', 'hi': 'study material (PDF)'},
                                      'file': f, 'language': m.group(1) if m else None})
        mm = re.match(r'^\s*([A-Za-z]{3})[a-z]*\.?\s+(\d{4})', r.get('month') or '')
        if mm:
            d = (int(mm.group(2)), MON.get(mm.group(1).lower(), 0))
            if d > e['date']: e['date'], e['month'] = d, f'{mm.group(1).title()} {mm.group(2)}'
            ds = e.setdefault('dates', {})
            if lg == 'sa':
                for t in ('te', 'en', 'hi'): ds.setdefault(t, d)
            else:
                ds[lg] = d                                 # each language tab shows its own recording's month
    items = list(out.values())
    items.sort(key=lambda x: x['date'], reverse=True)      # newest first
    return items

def roman_sub(title):
    """Under a Telugu/Hindi title, the Roman title in small text – easier to recognise and search."""
    en = title.get('en', '')
    return ''.join(f'<span class="roman {lg}" lang="{lg}">{esc(en)}</span>' for lg in ('te', 'hi') if title.get(lg) and title.get(lg) != en)

def month_label(d):
    y, m = d
    return L3({lg: (f'{MONTHS[lg][m - 1]} {y}' if m else str(y)) for lg in ('en', 'te', 'hi')})

_MLANGS = None
def material_langs():
    """{card id: [languages its files are in]} from content/site/catalog.json, for the Videos page notes buttons."""
    global _MLANGS
    if _MLANGS is None:
        _MLANGS = {}
        for m in json.load(open('content/site/catalog.json', encoding='utf-8')).get('material', []):
            ls = {f.get('language') for f in (m.get('files') or [m]) if f.get('language')}
            _MLANGS[m.get('id')] = [lg for lg in ('te', 'en', 'hi') if lg in ls]
    return _MLANGS

def youtube_list(items):
    """Videos page: one row per topic. Each language tab shows only topics with a playlist in that language,
    and only that language's ▶ button. Rows grouped: ongoing first, then completed."""
    ALL = ('te', 'en', 'hi')
    def row(x):
        pls = x.get('playlists') or ({x.get('language', 'te'): x['playlist']} if x.get('playlist') else {})
        langs = [lg for lg in ALL if pls.get(lg)]
        watch = ''.join(f'<a class="btn solid small {lg}" lang="{lg}" href="{pls[lg]}" target="_blank" rel="noopener">▶ {L3({"en": "Watch", "te": "చూడండి", "hi": "देखें"})}</a>'
                        for lg in langs)
        word = {'en': 'Class notes', 'te': 'తరగతి నోట్స్', 'hi': 'कक्षा नोट्स'}
        notes = ''
        if x.get('notes'):
            # Which languages are the notes in? From the "en:" prefix, else from the Study material card, else Telugu + English (BRS).
            m_id = x['notes'].split('#', 1)[1] if x['notes'].startswith('material.html#') else None
            avail = [x['notes_only']] if x.get('notes_only') else (material_langs().get(m_id) or ['te', 'en']) if m_id else ['te', 'en']
            other = 'en' if 'en' in avail else avail[0]
            cross = {'en': {'en': 'Notes (English)', 'te': 'నోట్స్ (ఇంగ్లీష్)', 'hi': 'नोट्स (अंग्रेज़ी)'},
                     'te': {'en': 'Notes (Telugu)', 'te': 'నోట్స్ (తెలుగు)', 'hi': 'नोट्स (तेलुगु)'},
                     'hi': {'en': 'Notes (Hindi)', 'te': 'నోట్స్ (హిందీ)', 'hi': 'नोट्स (हिंदी)'}}[other]
            base, _, frag = x['notes'].partition('#')
            href_other = base + ('&' if '?' in base else '?') + 'lang=' + other + ('#' + frag if frag else '')
            for lg in langs:
                if lg in avail:
                    notes += f'<a class="btn ghost small {lg}" lang="{lg}" href="{x["notes"]}">{word[lg]}</a>'
                else:   # deliberate exception: no notes in this tab's language, so the button says which language they are in
                    notes += f'<a class="btn ghost small {lg}" lang="{lg}" href="{href_other}">{cross[lg]}</a>'
        oth = x.get('others') or {}
        OR = {'en': 'Other class videos', 'te': 'ఇతర తరగతి వీడియోలు', 'hi': 'अन्य कक्षा वीडियो'}
        others = ''.join(f'<details class="others {lg}" lang="{lg}"><summary>{OR[lg]} ({len(oth[lg])})</summary>'
                         + '<ul>' + ''.join(f'<li><a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(lab)}</a></li>' for lab, u in oth[lg]) + '</ul>'
                         + '</details>' for lg in langs if oth.get(lg))
        mats = x.get('material') or []
        files = ''
        if mats:
            def item(m):
                lg = m.get('language')
                cls = ' '.join('fl-' + l for l in ((lg,) if lg in ALL else ALL))
                return f'<li class="{cls}"><a href="material/{m["file"]}" target="_blank" rel="noopener">{L3(m["title"])}</a></li>'
            files = (f'<details class="ytmat"><summary>{L3({"en": "Material", "te": "Material", "hi": "Material"})}</summary>'
                     f'<ul>{"".join(item(m) for m in mats)}</ul></details>')
        return f"""<div class="ytrow {" ".join("has-" + lg for lg in langs)}">
  <div class="ytmain"><span class="yttitle">{L3(x['title'])}{f' <span class="ongoing-tag">{L3(YT_STATUS["ongoing"])}</span>' if x.get('status') == 'ongoing' else ''}{f' <span class="sa-tag">{L3(SA_TAG)}</span>' if x.get('sanskrit') else ''}</span>{roman_sub(x['title'])}{''.join(f'<span class="ytmeta {lg}" lang="{lg}">{MONTHS[lg][x["dates"][lg][1] - 1] + " " if x["dates"][lg][1] else ""}{x["dates"][lg][0]}</span>' for lg in langs if (x.get('dates') or {}).get(lg))}{files}{others}</div>
  <div class="ytbtns">{watch}{notes}</div>
</div>"""
    out = ''
    VGROUPS = [('bg', {'en': 'Bhagavad-gītā', 'te': 'భగవద్గీత', 'hi': 'भगवद्गीता'}),
               ('sb', {'en': 'Śrīmad-Bhāgavatam', 'te': 'శ్రీమద్భాగవతం', 'hi': 'श्रीमद्भागवतम्'}),
               ('acarya', {'en': 'Works of the Gosvāmīs and ācāryas', 'te': 'గోస్వాముల, ఆచార్యుల గ్రంథాలు', 'hi': 'गोस्वामियों और आचार्यों के ग्रंथ'}),
               ('other', {'en': 'Other topics', 'te': 'ఇతర అంశాలు', 'hi': 'अन्य विषय'})]
    for key, label in VGROUPS:
        group = [x for x in items if x.get('group', 'other') == key]
        if not group: continue
        group.sort(key=lambda x: (x.get('status') != 'ongoing', [-v for v in x.get('date', (0, 0))]))
        gl = sorted({lg for x in group for lg in ALL if (x.get('playlists') or {}).get(lg)})
        out += (f'<div class="ytsec {" ".join("has-" + lg for lg in gl)}"><h2 class="sect">{L3(label)}</h2>'
                f'<div class="ytlist">{"".join(row(x) for x in group)}</div></div>')
    present = {lg for x in items for lg in ALL if (x.get('playlists') or {}).get(lg)}
    names = {'te': 'తెలుగు', 'en': 'English', 'hi': 'हिन्दी'}
    EMPTY = {'te': 'తెలుగులో తరగతి వీడియోలు త్వరలో ఇక్కడ చేర్చబడతాయి.', 'en': 'Class videos in English will be listed here soon.',
             'hi': 'हिन्दी में कक्षा वीडियो जल्द ही यहाँ जोड़े जाएँगे।'}
    for lg in ALL:
        if lg not in present:
            others = ''.join(f'<a class="btn ghost small" href="#" data-set-lang="{o}">{names[o]}</a>' for o in ALL if o in present)
            out += f'<div class="mempty {lg}" lang="{lg}"><p>{EMPTY[lg]}</p><div class="cbtns">{others}</div></div>'
    return out

ADDEDW = {'en': 'Added: ', 'te': 'చేర్చిన తేదీ: ', 'hi': 'जोड़ने की तारीख: '}
def added_line(files):
    """'Added: <date>' under a Study material card – per language tab, the latest date a file in that language was added."""
    out = ''
    for lg in ('te', 'en', 'hi'):
        ds = [f['added'] for f in files if f.get('added') and f.get('language', lg) == lg]
        if ds: out += f'<span lang="{lg}" class="{lg}">{ADDEDW[lg]}{nice_date(max(ds))[lg]}</span>'
    return f'<p class="cmeta madded">{out}</p>' if out else ''

def material_page():
    """Study material. Each tab (te / en / hi) shows only material in that language; a file with no language shows everywhere."""
    c = json.load(open('content/site/catalog.json', encoding='utf-8'))
    ALL = ('te', 'en', 'hi')
    flangs = lambda f: (f['language'],) if f.get('language') in ALL else ALL
    dl = L3({'en': 'Download', 'te': 'Download', 'hi': 'Download'})
    def pg(f): return f' · {f["pages"]} {L3({"en": "pages", "te": "పేజీలు", "hi": "पृष्ठ"})}' if f.get('pages') else ''
    def url(f): return f.get('href') or f'material/{f["file"]}'
    def card(m):
        has = lambda k: any((m.get(k) or {}).values())
        files = m.get('files', [])
        langs = sorted({lg for f in files for lg in flangs(f)})
        rel = (f'<a class="btn ghost small" href="{m["playlist"]}" target="_blank" rel="noopener">▶ {L3({"en": "Related classes", "te": "సంబంధిత తరగతులు", "hi": "संबंधित कक्षाएँ"})}</a>'
               if m.get('playlist') else '')
        if m.get('page'):
            rel = f'<a class="btn ghost small" href="{m["page"]}">{L3({"en": "Course page", "te": "కోర్సు పేజీ", "hi": "course पृष्ठ"})}</a>' + rel
        one_per_lang = len(files) > 1 and len({f.get('language') for f in files}) == len(files)
        if len(files) == 1 or one_per_lang:
            # one book, possibly in several languages: each tab shows its own download button
            body = ''.join(f'<div class="mone {" ".join("fl-" + lg for lg in flangs(f))}"><p class="cmeta">PDF · {LANG_NAMES.get(f.get("language", ""), "")}{pg(f)}</p>'
                           f'<div class="cbtns">{read_dl(url(f), m["title"].get("en", ""), "📖 " + L3(READW), cls="btn solid", small=True)}{rel}</div></div>'
                           for f in files)
        else:
            items = ''.join(f'<li class="{" ".join("fl-" + lg for lg in flangs(f))}"><div class="mfinfo"><span class="mfn">{L3(f["title"])}</span>'
                            f'<span class="mfm">PDF · {LANG_NAMES.get(f.get("language", ""), "")}{pg(f)}</span></div>'
                            f'<div class="mfbtns">{read_dl(url(f), m["title"].get("en", "") + " · " + f["title"].get("en", ""), "📖 " + L3(READW), small=True)}</div></li>'
                            for f in files)
            ul = f'<ul class="mfiles">{items}</ul>'
            nlg = {lg: sum(1 for f in files if lg in flangs(f)) for lg in ('te', 'en', 'hi')}   # files visible in each tab
            if max(nlg.values()) > 6:   # long session lists stay folded so the page stays short
                ul = (f'<details class="mfold"><summary>{L3({"en": "All " + str(nlg["en"]) + " files", "te": "అన్ని " + str(nlg["te"]) + " ఫైళ్లు", "hi": "सभी " + str(nlg["hi"]) + " फ़ाइलें"})}</summary>{ul}</details>')
            body = ul + (f'<div class="cbtns">{rel}</div>' if rel else '')
        return f"""<article class="mcard {" ".join("has-" + lg for lg in langs)}"{f' id="{m["id"]}"' if m.get("id") else ''}>
  <div class="mcover" aria-hidden="true"><span class="mct">{esc(m['title'].get('en', ''))}</span><span class="mcorn">◆</span><span class="mcgv">Golok Vani</span></div>
  <div class="mbody">
    <h3 class="ctitle">{L3(m['title'])}</h3>{roman_sub(m['title'])}
    {L3(m['subtitle'], 'p', 'msub') if has('subtitle') else ''}
    {L3(m['source'], 'p', 'cmeta') if has('source') else ''}
    {added_line(files)}
    {body}
  </div>
</article>"""
    mats = c.get('material', [])
    present = {lg for m in mats for f in m.get('files', []) for lg in flangs(f)}
    EMPTY = {'te': 'తెలుగులో Study material త్వరలో వస్తుంది. ప్రస్తుతం ఇది ఈ భాషల్లో అందుబాటులో ఉంది:',
             'hi': 'हिन्दी में study material जल्द ही आएगा। तब तक यह इन भाषाओं में उपलब्ध है:',
             'en': 'Study material in English is coming soon. Meanwhile it is available in:'}
    NAMES = {'te': 'తెలుగు', 'en': 'English', 'hi': 'हिन्दी'}
    empty = ''.join(f'<div class="mempty {lg}" lang="{lg}"><p>{EMPTY[lg]}</p><div class="cbtns">'
                    + ''.join(f'<a class="btn solid small" href="#" data-set-lang="{o}">{NAMES[o]}</a>' for o in ALL if o in present and o != lg)
                    + '</div></div>' for lg in ALL if lg not in present)
    GROUPS = [('bg', {'en': 'Bhagavad-gītā', 'te': 'భగవద్గీత', 'hi': 'भगवद्गीता'}),
              ('sb', {'en': 'Śrīmad-Bhāgavatam', 'te': 'శ్రీమద్భాగవతం', 'hi': 'श्रीमद्भागवतम्'}),
              ('acarya', {'en': 'Works of the Gosvāmīs and ācāryas', 'te': 'గోస్వాముల, ఆచార్యుల గ్రంథాలు', 'hi': 'गोस्वामियों और आचार्यों के ग्रंथ'})]
    groups = jump = ''
    for key, label in GROUPS:
        g = [m for m in mats if m.get('group', 'acarya') == key]
        if not g: continue
        gl = sorted({lg for m in g for f in m.get('files', []) for lg in flangs(f)})
        jump += f'<a class="{" ".join("has-" + lg for lg in gl)}" href="#g-{key}">{L3(label)}</a>'
        groups += (f'<section class="mgroup {" ".join("has-" + lg for lg in gl)}" id="g-{key}"><h2 class="sect">{L3(label)}</h2>'
                   f'<div class="mgrid">{"".join(card(m) for m in g)}</div></section>')
    body = f"""<p class="eyebrow big">{L3({'en': 'STUDY MATERIAL', 'te': 'Study material', 'hi': 'Study material'})}</p>
<h1 class="page-title">{L3({'en': 'Study material', 'te': 'Study material', 'hi': 'Study material'})}</h1>
<p class="subtitle">{L3({'en': 'Books and notes from the classes of HG Venu Gopal Prabhuji, free to read and download', 'te': 'HG Venu Gopal Prabhuji తరగతుల పుస్తకాలు, నోట్స్ – ఉచితంగా చదవండి, Download చేసుకోండి', 'hi': 'HG Venu Gopal Prabhuji की कक्षाओं की पुस्तकें और नोट्स – मुफ़्त पढ़ें और Download करें'})}</p>
<p class="postsline"><a href="posts.html">{L3({'en': 'Teachings shared as images on our WhatsApp channels are all kept in Posts →', 'te': 'మా WhatsApp channels లో images గా పంచుకున్న బోధనలు అన్నీ పోస్ట్‌లు లో ఉన్నాయి →', 'hi': 'हमारे WhatsApp channels पर images के रूप में साझा की गई शिक्षाएँ पोस्ट में रखी हैं →'})}</a></p>
{L3(TEACH, 'p', 'teach')}
{empty}
<nav class="mjump" aria-label="Sections">{jump}</nav>
{groups}"""
    return shell('Study material', 'Books and notes from the classes of HG Venu Gopal Prabhuji', body, root='.', wide=True, has_hi=True)

MONTHS = {'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
          'te': ['జనవరి', 'ఫిబ్రవరి', 'మార్చి', 'ఏప్రిల్', 'మే', 'జూన్', 'జూలై', 'ఆగస్టు', 'సెప్టెంబర్', 'అక్టోబర్', 'నవంబర్', 'డిసెంబర్'],
          'hi': ['जनवरी', 'फ़रवरी', 'मार्च', 'अप्रैल', 'मई', 'जून', 'जुलाई', 'अगस्त', 'सितंबर', 'अक्टूबर', 'नवंबर', 'दिसंबर']}

def nice_date(iso):
    y, m, d = (int(x) for x in iso.split('-'))
    return {lg: f'{d} {MONTHS[lg][m - 1]} {y}' for lg in MONTHS}

def posts_pages(out_root):
    """Posts page (WhatsApp channel posts) + one page per series. Each language tab shows only its own images."""
    P = 'content/posts'
    if not os.path.exists(f'{P}/posts.json'): return
    cfg = json.load(open(f'{P}/posts.json', encoding='utf-8'))
    os.makedirs(os.path.join(out_root, 'posts'), exist_ok=True)
    def per_lang(paths, tpl):
        return ''.join(tpl(lg, p) for lg, p in paths.items())
    def post(it):
        imgs = {lg: f'{it["date"]}-{lg}.jpg' for lg in ('te', 'en', 'hi') if os.path.exists(f'{P}/{it["date"]}-{lg}.jpg')}
        for f in imgs.values(): shutil.copy(f'{P}/{f}', os.path.join(out_root, 'posts', f))
        return per_lang(imgs, lambda lg, f: f'<figure class="post {lg}" lang="{lg}"><a href="posts/{f}" target="_blank" rel="noopener">'
                        f'<img src="posts/{f}" alt="" loading="lazy"></a><figcaption>{nice_date(it["date"])[lg]}</figcaption></figure>')
    def series(it):
        name = it['series']; folder = f'{P}/{name}'
        dst = os.path.join(out_root, 'posts', name); os.makedirs(dst, exist_ok=True)
        slides, pdf = {}, {}
        for f in sorted(os.listdir(folder)):
            shutil.copy(f'{folder}/{f}', os.path.join(dst, f))
            m = re.match(r'^(te|en|hi)-\d+\.jpg$', f)
            if m: slides.setdefault(m.group(1), []).append(f)
            m = re.match(r'^.*-(te|en|hi)\.pdf$', f)
            if m: pdf[m.group(1)] = f
        n = max((len(v) for v in slides.values()), default=0)
        word = {'en': 'slides', 'te': 'స్లైడ్‌లు', 'hi': 'स्लाइड'}
        cards = per_lang({lg: v[0] for lg, v in slides.items()}, lambda lg, f:
            f'<figure class="post series {lg}" lang="{lg}"><a href="posts/{name}.html"><img src="posts/{name}/{f}" alt="" loading="lazy">'
            f'<span class="sbadge">▦ {len(slides[lg])} {word[lg]}</span></a><figcaption>{esc(it["title"].get(lg) or it["title"]["en"])}</figcaption></figure>')
        # the series page
        stack = ''.join(f'<div class="slides {lg}" lang="{lg}">' + ''.join(f'<img src="{name}/{f}" alt="" loading="lazy">' for f in v) + '</div>'
                        for lg, v in slides.items())
        dl = ''.join(read_dl(f'{name}/{pdf[lg]}', it['title'].get(lg) or it['title']['en'], f'📖 {READW[lg]} (PDF)', cls='btn solid', lg=lg, small=True) for lg in pdf)
        page = f"""<p class="crumbs"><a href="../posts.html">{L3({'en': 'Posts', 'te': 'పోస్ట్‌లు', 'hi': 'पोस्ट'})}</a></p>
<h1 class="page-title">{L3(it['title'])}</h1>
<p class="subtitle">{L3({'en': f'{n} slides', 'te': f'{n} స్లైడ్‌లు', 'hi': f'{n} स्लाइड'})}</p>
<div class="cbtns">{dl}</div>
{stack}"""
        open(os.path.join(out_root, 'posts', f'{name}.html'), 'w', encoding='utf-8').write(
            shell(it['title']['en'], f'{it["title"]["en"]} – Golok Vani', page, root='..', has_hi=True))
        return cards
    secs = ''
    for sec in cfg['sections']:
        items = ''.join(series(it) if it.get('series') else post(it) for it in sec['items'])
        secs += f'<h2 class="sect">{L3(sec["title"])}</h2><div class="postgrid">{items}</div>'
    body = f"""<p class="eyebrow big">{L3({'en': 'POSTS', 'te': 'పోస్ట్‌లు', 'hi': 'पोस्ट'})}</p>
<h1 class="page-title">{L3({'en': 'Posts', 'te': 'పోస్ట్‌లు', 'hi': 'पोस्ट'})}</h1>
<p class="subtitle">{L3({'en': 'From the Golok Vani WhatsApp channels', 'te': 'గోలోక్ వాణి WhatsApp చానెళ్ల నుండి', 'hi': 'गोलोक वाणी WhatsApp channels से'})}</p>
{secs}"""
    open(os.path.join(out_root, 'posts.html'), 'w', encoding='utf-8').write(
        shell('Posts', 'Posts from the Golok Vani WhatsApp channels', body, root='.', wide=True, has_hi=True))

# ---------- Articles tab (content/articles/: one folder per article with en/te/hi Word files) ----------
ART = 'content/articles'
ARTW = {'en': 'Articles', 'te': 'వ్యాసాలు', 'hi': 'लेख'}
ART_SUB = {'en': 'Short, simple reads based on the classes of HG Venu Gopal Prabhuji',
           'te': 'HG Venu Gopal Prabhuji classes ఆధారంగా చిన్న, సులభమైన వ్యాసాలు',
           'hi': 'HG Venu Gopal Prabhuji की classes पर आधारित छोटे, सरल लेख'}
ART_MORE = {'en': 'Read →', 'te': 'చదవండి →', 'hi': 'पढ़ें →'}

def docx_article(path):
    """A Word file → {'title', 'blocks': [(kind, html)]}; kind p | h | h3 | li (list item) | q (quote) | img (picture in the file)
    | fig (a [diagram: id] line). Links in the Word file stay links. Standard library only (no Word needed)."""
    import zipfile, posixpath, xml.etree.ElementTree as ET
    W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
    R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
    z = zipfile.ZipFile(path)
    root = ET.fromstring(z.read('word/document.xml'))
    rels = {}
    if 'word/_rels/document.xml.rels' in z.namelist():
        for r in ET.fromstring(z.read('word/_rels/document.xml.rels')):
            rels[r.get('Id')] = r.get('Target', '') if r.get('TargetMode') == 'External' else posixpath.normpath(posixpath.join('word', r.get('Target', '')))
    on = lambda rp, tag: rp is not None and rp.find(W + tag) is not None and rp.find(W + tag).get(W + 'val') not in ('0', 'false')
    title, out = '', []
    for p in root.iter(W + 'p'):
        st = p.find(f'{W}pPr/{W}pStyle')
        style = st.get(W + 'val') if st is not None else ''
        def runs(node):
            h = ''
            for r in node.iter(W + 'r'):
                rp = r.find(W + 'rPr'); b, i = on(rp, 'b'), on(rp, 'i')
                for el in r:
                    if el.tag == W + 't':
                        t = html.escape(el.text or '', quote=False)
                        if i: t = f'<i>{t}</i>'
                        if b: t = f'<b>{t}</b>'
                        h += t
                    elif el.tag == W + 'br': h += '<br>'
                    elif el.tag == W + 'tab': h += ' '
            return h
        h = ''
        for child in p:
            if child.tag == W + 'r': h += runs(child)
            elif child.tag == W + 'hyperlink':                 # a link in the Word file
                href = rels.get(child.get(R + 'id'), '')
                inner = runs(child).replace('</i><i>', '').replace('</b><b>', '')
                if href.startswith(SITE): href = '/' + href[len(SITE):]     # links to our own site stay on the site
                h += f'<a href="{html.escape(href)}">{inner}</a>' if href else inner
        for blip in p.iter(A + 'blip'):                      # pictures pasted into the Word file
            target = rels.get(blip.get(R + 'embed'))
            if target and target in z.namelist(): out.append(('img', target))
        h = h.replace('</i><i>', '').replace('</b><b>', '').strip()
        if not h: continue
        plain = re.sub(r'<[^>]+>', '', h)
        if style in ('Heading1', 'Title') and not title:
            title = plain; continue
        if not title and 'Simple reads' in h: continue          # the "Golok Vani · Simple reads" kicker line
        m = re.fullmatch(r'\s*\[\s*diagram\s*:\s*([\w-]+)\s*\]\s*', plain, re.I)
        if m: out.append(('fig', m.group(1))); continue
        is_list = p.find(f'{W}pPr/{W}numPr') is not None or style == 'ListParagraph'
        kind = ('h3' if style in ('Heading3', 'Heading4') else 'h' if style.startswith('Heading') else
                'li' if is_list else 'q' if style in ('BlockText', 'Quote', 'IntenseQuote') else 'p')
        out.append((kind, h))
    return {'title': html.unescape(title), 'blocks': out, 'zip': path}

def load_articles():
    if not os.path.exists(f'{ART}/articles.json'): return []
    arts = []
    for a in json.load(open(f'{ART}/articles.json', encoding='utf-8'))['articles']:
        folder = f'{ART}/{a["slug"]}'
        langs = {lg: docx_article(f'{folder}/{lg}.docx') for lg in ('te', 'en', 'hi') if os.path.exists(f'{folder}/{lg}.docx')}
        figs = json.load(open(f'{folder}/figures.json', encoding='utf-8')).get('figures', []) if os.path.exists(f'{folder}/figures.json') else []
        if langs: arts.append({**a, 'langs': langs, 'figures': figs})
    return arts

def figure_html(f, lg):
    """A diagram from figures.json, drawn with HTML and CSS so it fits phones and every script."""
    g = lambda d: (d or {}).get(lg) or (d or {}).get('en', '')
    if f.get('type') == 'hub':
        c = f['center'].get(lg) or f['center']['en']
        items = ''.join(f'<div class="hub-i hub-{k + 1}"><b><span class="hub-n">{esc(it["n"])}</span> {esc(g(it["t"]))}</b><i>{esc(g(it["s"]))}</i></div>'
                        for k, it in enumerate(f['items']))
        body = (f'<div class="hub"><div class="hub-c"><span class="hub-k">{esc(c["k"])}</span><b>{esc(c["t"])}</b><i>{esc(c["s"])}</i></div>{items}</div>')
    elif f.get('type') == 'exchange':
        L, Rt = f['left'], f['right']
        body = (f'<div class="xch"><div class="xch-l"><span class="xch-k">{esc(g(L["k"]))}</span><b>{esc(g(L["t"]))}</b><i>{esc(g(L["s"]))}</i></div>'
                f'<div class="xch-a" aria-hidden="true">→</div>'
                f'<div class="xch-r"><span class="xch-k">{esc(g(Rt["k"]))}</span>' + ''.join(f'<b>{esc(x)}</b>' for x in (Rt["items"].get(lg) or Rt["items"]["en"]))
                + f'<i>{esc(g(Rt["s"]))}</i></div></div><p class="xch-f">{esc(g(f["foot"]))}</p>')
    else:
        return ''
    cap = g(f.get('caption'))
    return f'<figure class="dgm">{body}{f"<figcaption>{esc(cap)}</figcaption>" if cap else ""}</figure>'

def article_body(a, lg, out_dir):
    doc = a['langs'][lg]; n_source = a.get('source_paras', 0)
    blocks = doc['blocks']
    srch = next((k for k, (kind, h) in enumerate(blocks) if kind == 'h' and 'Sources' in h), None)
    if srch is not None:                       # a "Sources" heading: everything after it is the small-print source list
        main, srcblocks = blocks[:srch], blocks[srch:]
    else:
        texty = [k for k, (kind, _) in enumerate(blocks) if kind in ('p', 'h', 'q')]
        cut = texty[-n_source] if n_source and len(texty) >= n_source else len(blocks)
        main, srcblocks = blocks[:cut], [(k, h) for k, h in blocks[cut:] if k == 'p']
    figs = {f.get('id'): f for f in a.get('figures', [])}
    placed = {k for k, _ in main if k == 'fig'} and {h for k, h in main if k == 'fig'}
    before = {f['before_heading']: f for f in a.get('figures', []) if f.get('before_heading') and f.get('id') not in placed}
    out, quote, items, nh, nimg = '', [], [], 0, 0
    def flush():
        nonlocal out, quote, items
        if quote: out += '<blockquote>' + ''.join(f'<p>{q}</p>' for q in quote) + '</blockquote>'; quote = []
        if items: out += '<ul>' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'; items = []
    for kind, h in main:
        if kind == 'q': quote.append(h); continue
        if kind == 'li': items.append(h); continue
        flush()
        if kind == 'h':
            nh += 1
            if nh in before: out += figure_html(before[nh], lg)
            out += f'<h2>{h}</h2>'
        elif kind == 'h3':
            out += f'<h3>{h}</h3>'
        elif kind == 'fig':
            if h in figs: out += figure_html(figs[h], lg)
        elif kind == 'img':
            import zipfile
            nimg += 1; ext = os.path.splitext(h)[1].lower() or '.png'
            name = f'{a["slug"]}-{lg}-{nimg}{ext}'
            open(os.path.join(out_dir, name), 'wb').write(zipfile.ZipFile(doc['zip']).read(h))
            out += f'<figure class="artimg"><img src="{name}" alt="" loading="lazy"></figure>'
        else:
            out += f'<p>{h}</p>'
    flush()
    out += ''.join(figure_html(f, lg) for f in a.get('figures', []) if f.get('at') == 'end' and f.get('id') not in placed)
    if srcblocks:
        src, lst = '', []
        for kind, h in srcblocks + [('end', '')]:
            if kind == 'li': lst.append(h); continue
            if lst: src += '<ul>' + ''.join(f'<li>{x}</li>' for x in lst) + '</ul>'; lst = []
            if kind == 'h': src += f'<p class="srchead">{h}</p>'
            elif kind == 'h3': src += f'<p class="srcsub">{h}</p>'
            elif kind == 'p': src += f'<p>{h}</p>'
        out += f'<div class="artsource">{src}</div>'
    return out

def article_summary(doc, a=None, lg='en'):
    """The card's short text: articles.json 'summary' if given, else the article's first paragraph."""
    if a and (a.get('summary') or {}).get(lg): return a['summary'][lg]
    p = next((h for k, h in doc['blocks'] if k == 'p'), '')
    return html.unescape(re.sub(r'<[^>]+>', '', p))

ART_KIND = {'classes': {'en': 'From the classes', 'te': 'తరగతుల నుండి', 'hi': 'कक्षाओं से'},
            'reflection': {'en': 'Reflection', 'te': 'ఆలోచనలు', 'hi': 'विचार'}}
ART_BY_CLASSES = {'en': 'From the classes of HG Venu Gopal Prabhuji', 'te': 'HG Venu Gopal Prabhuji తరగతుల నుండి',
                  'hi': 'HG Venu Gopal Prabhuji की कक्षाओं से'}
def art_label(a, lg):
    k = a.get('kind', 'classes')
    return f'<span class="artlabel {k}">{ART_KIND.get(k, ART_KIND["classes"])[lg]}</span>'
def art_byline(a, lg):
    b = a.get('byline') or (ART_BY_CLASSES if a.get('kind', 'classes') == 'classes' else {})
    t = b.get(lg) or b.get('en', '')
    return f'<p class="artby">{esc(t)}</p>' if t else ''

def cover_html(a, lg, prefix, cls):
    """The article's picture, or – when it has none – a title band in the site's colours."""
    if a.get('cover'):
        alt = (a.get('cover_alt') or {}).get(lg) or (a.get('cover_alt') or {}).get('en', '')
        return f'<figure class="{cls}"><img src="{prefix}{a["slug"]}-{a["cover"]}" alt="{html.escape(alt)}" width="1600" height="838" loading="lazy"></figure>'
    return f'<div class="{cls} artband" aria-hidden="true"><span>{esc(a["langs"][lg]["title"])}</span></div>'

def articles_pages(out_root):
    arts = load_articles()
    adir = os.path.join(out_root, 'articles'); os.makedirs(adir, exist_ok=True)
    cards = ''
    for a in arts:
        L = a['langs']; d = nice_date(a['date'])
        if a.get('cover'): shutil.copy(f'{ART}/{a["slug"]}/{a["cover"]}', os.path.join(adir, f'{a["slug"]}-{a["cover"]}'))
        has = ' '.join('has-' + lg for lg in L)
        cards += (f'<article class="tcard artcard {has}">' + ''.join(
            f'<div class="{lg}" lang="{lg}"><a class="artthumb" href="articles/{a["slug"]}.html" tabindex="-1">{cover_html(a, lg, "articles/", "artcover small")}</a>'
            f'{art_label(a, lg)}<h2><a href="articles/{a["slug"]}.html">{esc(L[lg]["title"])}</a></h2>{art_byline(a, lg)}'
            f'<p class="csub">{esc(article_summary(L[lg], a, lg))}</p><p class="cmeta">{d[lg]}</p>'
            f'<div class="cbtns"><a class="btn solid small" href="articles/{a["slug"]}.html">{ART_MORE[lg]}</a></div></div>'
            for lg in L) + '</article>')
        # the article page: each language tab shows its own text
        page = (f'<p class="crumbs"><a href="../articles.html">{L3(ARTW)}</a></p>'
                + ''.join(f'<div class="{lg}" lang="{lg}">{art_label(a, lg)}<h1 class="page-title">{esc(L[lg]["title"])}</h1>{art_byline(a, lg)}<p class="subtitle">{d[lg]}</p>'
                          f'{cover_html(a, lg, "", "artcover")}<div class="notes-body article">{article_body(a, lg, adir)}</div></div>' for lg in L)
                + f'<p class="artback"><a class="btn ghost small" href="../articles.html">← {L3(ARTW)}</a></p>')
        missing = [lg for lg in ('te', 'en', 'hi') if lg not in L]
        if missing:   # a tab without this article: say so and offer the others
            page += ''.join(f'<div class="{lg} mempty" lang="{lg}"><p>{ {"te": "ఈ వ్యాసం తెలుగులో ఇంకా లేదు.", "en": "This article is not yet in English.", "hi": "यह लेख अभी हिन्दी में नहीं है।"}[lg] }</p>'
                            + ''.join(f'<a class="btn ghost small" href="#" data-set-lang="{o}">{LANG_NAMES[o]}</a>' for o in L) + '</div>' for lg in missing)
        en = L.get('en') or next(iter(L.values()))
        url = f'{SITE}articles/{a["slug"]}'
        img = f'{SITE}articles/{a["slug"]}-{a["cover"]}' if a.get('cover') else f'{SITE}assets/og-image.jpg'
        enlg = 'en' if 'en' in L else next(iter(L))
        ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': en['title'][:110], 'description': article_summary(en, a, enlg)[:300],
              'inLanguage': [{'te': 'te-IN', 'en': 'en', 'hi': 'hi-IN'}[lg] for lg in L],
              'alternativeHeadline': [x['title'] for x in L.values() if x is not en],
              'datePublished': a['date'], 'dateModified': a.get('updated', a['date']), 'url': url, 'mainEntityOfPage': url, 'image': img,
              'author': ({'@type': 'Person', 'name': a['author']} if a.get('author') else {'@type': 'Person', 'name': 'HG Venu Gopal Prabhuji', 'url': f'{SITE}about'}),
              'publisher': {'@type': 'Organization', 'name': 'Golok Vani', 'url': SITE, 'logo': {'@type': 'ImageObject', 'url': f'{SITE}assets/icons/icon-512.png'}}}
        page += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
        out = shell(en['title'], article_summary(en, a, enlg), page, root='..', has_hi=True)
        out = out.replace('<meta property="og:type" content="website">', f'<meta property="og:type" content="article">\n<meta property="article:published_time" content="{a["date"]}">', 1)
        if a.get('cover'):
            out = out.replace('<meta property="og:image" content="https://golokvani.com/assets/og-image.jpg">\n<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
                              f'<meta property="og:image" content="{img}">\n<meta property="og:image:width" content="1600"><meta property="og:image:height" content="838">', 1)
        open(os.path.join(adir, f'{a["slug"]}.html'), 'w', encoding='utf-8').write(out)
    body = f"""<p class="eyebrow big">{L3({k: v.upper() if k == 'en' else v for k, v in ARTW.items()})}</p>
<h1 class="page-title">{L3(ARTW)}</h1>
<p class="subtitle">{L3(ART_SUB)}</p>
<div class="tcards">{cards}</div>"""
    open(os.path.join(out_root, 'articles.html'), 'w', encoding='utf-8').write(
        shell('Articles', ART_SUB['en'], body, root='.', has_hi=True))

def site_search_index(out_root):
    """assets/search-site.json: Videos courses and Study material books, searchable in all three languages."""
    c = json.load(open('content/site/catalog.json', encoding='utf-8'))
    items = []
    for x in (load_videos() or []):
        items.append({'k': 'video', 'u': 'videos.html', 't': x['title'], 'l': sorted(x['playlists']),
                      'm': x.get('month', '')})
    for m in c.get('material', []):
        langs = sorted({f.get('language') for f in m.get('files', []) if f.get('language')})
        items.append({'k': 'material', 'u': 'material.html', 't': m['title'], 'l': langs,
                      's': (m.get('subtitle') or {}).get('en', '')})
    for a in load_articles():
        items.append({'k': 'article', 'u': f'articles/{a["slug"]}.html', 't': {lg: d['title'] for lg, d in a['langs'].items()},
                      'l': sorted(a['langs']), 's': article_summary(a['langs'].get('en') or next(iter(a['langs'].values())), a, 'en')[:160]})
    json.dump(items, open(os.path.join(out_root, 'assets', 'search-site.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

def videos_page():
    c = json.load(open('content/site/catalog.json', encoding='utf-8'))
    k = json.load(open('content/site/links.json', encoding='utf-8'))
    body = f"""<p class="eyebrow big">{L3({'en': 'VIDEOS', 'te': 'వీడియోలు', 'hi': 'वीडियो'})}</p>
<h1 class="page-title">{L3({'en': 'Class videos', 'te': 'తరగతి వీడియోలు', 'hi': 'कक्षा वीडियो'})}</h1>
<p class="subtitle">{L3({'en': 'Courses by HG Venu Gopal Prabhuji on YouTube', 'te': 'HG Venu Gopal Prabhuji కోర్సులు – YouTubeలో', 'hi': 'HG Venu Gopal Prabhuji के courses – YouTube पर'})}</p>
<div class="cbtns"><a class="btn solid" href="{k['youtube']}" target="_blank" rel="noopener"><img class="ico" src="assets/icons/youtube-white.png" alt="" width="26" height="18"> {L3({'en': 'Golok Vani YouTube channel', 'te': 'గోలోక్ వాణి YouTube channel', 'hi': 'गोलोक वाणी YouTube channel'})}</a>{(chr(60) + 'a class="btn ghost" href="' + k["youtube_second"]["url"] + '" target="_blank" rel="noopener"><img class="ico" src="assets/icons/youtube.png" alt="" width="26" height="18"> ' + esc(k["youtube_second"]["name"]) + '</a>') if k.get("youtube_second") else ""}</div>{L3(YT2_DESC, "p", "ytsecond") if k.get("youtube_second") else ""}
<p class="vnote">{L3({'en': 'Some videos have notes linked with them. The notes are arranged by topic, so they may come from a different batch of the same course.', 'te': 'కొన్ని వీడియోలకు నోట్స్ కూడా జతచేయబడ్డాయి. ఈ నోట్స్ అంశాల వారీగా ఇవ్వబడ్డాయి, కాబట్టి అవి అదే కోర్సు యొక్క వేరే బ్యాచ్‌వి కావచ్చు.', 'hi': 'कुछ वीडियो के साथ नोट्स भी दिए गए हैं। ये नोट्स विषय के अनुसार हैं, इसलिए ये उसी course के किसी दूसरे बैच के हो सकते हैं।'})}</p>
{youtube_list(load_videos() or c.get('youtube_courses', []))}
<div style="height:40px"></div>"""
    return shell('Class videos', 'Courses by HG Venu Gopal Prabhuji on YouTube', body, root='.', wide=True, has_hi=True)

def courses_page():
    c = json.load(open('content/site/catalog.json', encoding='utf-8'))
    card = course_card
    cards = ''.join(card(x) for x in c['courses'] if x['status'] != 'hidden')
    body = f"""<p class="eyebrow big">{L3({'te': 'కోర్సులు', 'en': 'COURSES', 'hi': 'course'})}</p>
<h1 class="page-title">{L3({'te': 'కోర్సులు', 'en': 'Courses', 'hi': 'course'})}</h1>
<p class="subtitle">{L3({'te': 'HG Venu Gopal Prabhuji తరగతులు – ప్రతి కోర్సుకు తరగతి నోట్స్, అనువదించిన మూల గ్రంథం', 'en': 'Classes by HG Venu Gopal Prabhuji – each course with its class notes and the translated text', 'hi': 'HG Venu Gopal Prabhuji की कक्षाएँ – हर course के कक्षा नोट्स और अनूदित ग्रंथ'})}</p>
<div class="clist">{cards}</div>
<h2 class="sect">{L3({'en': 'Earlier courses', 'te': 'మునుపటి కోర్సులు', 'hi': 'पिछले courses'})}</h2>
<div class="earlier">
  {L3({'en': 'Class videos and study material from earlier courses are available here:',
       'te': 'మునుపటి కోర్సుల తరగతి వీడియోలు, Study material ఇక్కడ అందుబాటులో ఉన్నాయి:',
       'hi': 'पिछले courses की कक्षा वीडियो और study material यहाँ उपलब्ध है:'}, 'p', 'earlier-text')}
  <div class="cbtns"><a class="btn solid" href="videos.html">▶ {L3({'en': 'Class videos', 'te': 'తరగతి వీడియోలు', 'hi': 'कक्षा वीडियो'})}</a><a class="btn ghost" href="material.html">📚 {L3({'en': 'Study material', 'te': 'Study material', 'hi': 'Study material'})}</a></div>
</div>"""
    return shell('Courses', 'Courses by HG Venu Gopal Prabhuji, with class notes and translated texts', body, root='.', has_hi=True)

TEACH = {'en': "What we learn here is meant to be shared. Let's study well and help others learn too.",
         'te': 'ఇక్కడ మనం నేర్చుకునేది అందరితో పంచుకోవడానికే. బాగా అధ్యయనం చేద్దాం, ఇతరులు నేర్చుకోవడానికీ సహాయపడదాం.',
         'hi': 'यहाँ हम जो सीखते हैं, वह बाँटने के लिए है। आइए अच्छी तरह अध्ययन करें और दूसरों को भी सीखने में मदद करें।'}
YT2_DESC = {'en': 'Our secondary channel – where content from the main channel is presented as shorts or shorter videos to reach more people.', 'te': 'మా secondary channel – main channel లోని content ను shorts లేదా చిన్న videos రూపంలో ఇక్కడ అందిస్తాము, మరింత మందికి చేరాలనే ఉద్దేశంతో.', 'hi': 'हमारा secondary channel – जहाँ main channel के content को shorts और छोटे videos के रूप में प्रस्तुत किया जाता है, ताकि वे अधिक से अधिक लोगों तक पहुँच सकें।'}

def channel_tiles():
    """YouTube + the reader's own WhatsApp channel as tiles; the other WhatsApp channels as a small 'also in' line."""
    k = json.load(open('content/site/links.json', encoding='utf-8'))
    tile = lambda cls, href, name, desc, go: (f'<a class="chan {cls}" href="{href}" target="_blank" rel="noopener"><span class="cname">{name}</span>'
                                             f'<span class="cdesc">{desc}</span><span class="cgo">{go}</span></a>')
    yt = tile('yt', k['youtube'], 'YouTube · Golok Vani',
              L3({'en': 'Full class videos and course playlists', 'te': 'పూర్తి తరగతి వీడియోలు, కోర్సు ప్లేలిస్టులు', 'hi': 'पूरी कक्षा वीडियो और course playlists'}),
              L3({'en': 'Subscribe →', 'te': 'Subscribe →', 'hi': 'Subscribe करें →'}))
    y2 = k.get('youtube_second')
    if y2:
        yt += tile('yt yt2', y2['url'], f'YouTube · {esc(y2["name"])}', L3(YT2_DESC), L3({'en': 'Subscribe →', 'te': 'Subscribe →', 'hi': 'Subscribe करें →'}))
    WA = {'en': ('WhatsApp · English', 'Posts, articles and new course launches', 'Follow →'),
          'te': ('WhatsApp · తెలుగు', 'పోస్ట్‌లు, వ్యాసాలు, కొత్త కోర్సుల ప్రకటనలు', 'Follow అవ్వండి →'),
          'hi': ('WhatsApp · हिन्दी', 'पोस्ट, लेख और नए कोर्स की घोषणाएँ', 'Follow करें →')}
    own = ''.join(f'<span class="{lg} chanwrap" lang="{lg}">' + tile('wa', k['whatsapp'][lg], esc(WA[lg][0]), esc(WA[lg][1]), esc(WA[lg][2])) + '</span>'
                  for lg in ('te', 'en', 'hi'))
    names = {'te': 'తెలుగు', 'en': 'English', 'hi': 'हिन्दी'}
    also = ''.join(f'<p class="chanalso {lg}" lang="{lg}">{ {"te": "ఇతర భాషల WhatsApp channelలు:", "en": "WhatsApp channels in other languages:", "hi": "अन्य भाषाओं के WhatsApp channel:"}[lg] } '
                   + ' · '.join(f'<a href="{k["whatsapp"][o]}" target="_blank" rel="noopener">WhatsApp · {names[o]}</a>' for o in ('te', 'en', 'hi') if o != lg) + '</p>'
                   for lg in ('te', 'en', 'hi'))
    return f'<div class="chans">{yt}{own}</div>{also}'

def home_page():
    c = json.load(open('content/site/catalog.json', encoding='utf-8'))
    latest = next((x for x in c['courses'] if x['status'] == 'public'), None)
    body = f"""<section class="hero">
  <div class="darshan">
    <figure><img src="assets/radha-madhava.jpg" alt="Śrī Śrī Rādhā-Mādhava" width="600" height="600"><figcaption>śrī-śrī-rādhā-mādhavau vijayete</figcaption></figure>
    <figure><img src="assets/nrsimha.jpg" alt="Śrī Nṛsiṁhadeva" width="600" height="600"><figcaption>śrī-nṛsiṁha-devo vijayate</figcaption></figure>
  </div>
  <h1 class="hero-title">Golok Vani</h1>
  <p class="hero-tag">{L3({'en': 'The teachings of our ācāryas, as presented by HG Venu Gopal Prabhuji', 'te': 'మన ఆచార్యుల బోధనలు – HG Venu Gopal Prabhuji అందించిన విధంగా', 'hi': 'हमारे आचार्यों की शिक्षाएँ – HG Venu Gopal Prabhuji द्वारा प्रस्तुत'})}</p>
  {L3({'en': 'Hare Kṛṣṇa! Here you will find Prabhuji’s courses – class notes, the translated texts with the ācāryas’ commentaries, and the class videos. For new classes and articles, follow the WhatsApp channel in your language.',
       'te': 'హరే కృష్ణ! ఇక్కడ ప్రభుజీ కోర్సులు – తరగతి నోట్స్, ఆచార్యుల వ్యాఖ్యలతో అనువదించిన మూల గ్రంథాలు, తరగతి వీడియోలు – అన్నీ లభిస్తాయి. కొత్త తరగతులు, వ్యాసాల కోసం మీ భాషలోని WhatsApp channelను Follow అవ్వండి.',
       'hi': 'हरे कृष्ण! यहाँ प्रभुजी के courses मिलेंगे – कक्षा नोट्स, आचार्यों की टीकाओं सहित अनूदित ग्रंथ, और कक्षाओं के वीडियो। नई कक्षाओं और लेखों के लिए अपनी भाषा का WhatsApp channel Follow करें।'}, 'p', 'hero-intro')}
  <p class="newhere"><a href="help.html">{L3({"en": "New here? See how to use this site →", "te": "కొత్తగా వచ్చారా? ఈ సైట్‌ను ఎలా వాడాలో చూడండి →", "hi": "पहली बार आए हैं? देखें इस साइट का उपयोग कैसे करें →"})}</a></p>
  {news_strip()}
  <p class="installbox" data-install-wrap hidden><button type="button" class="btn solid" data-install>📲 {L3({"en": "Keep on my phone", "te": "ఫోన్‌లో ఉంచుకోండి", "hi": "फ़ोन पर रखें"})}</button></p>
</section>
<div class="orn" aria-hidden="true"><span></span>◆<span></span></div>
<section class="dedication">
  <img src="assets/prabhupada.jpg" alt="His Divine Grace A. C. Bhaktivedanta Swami Prabhupāda" width="720" height="716">
  <div>
    {L3({'en': 'With gratitude to', 'te': 'కృతజ్ఞతతో', 'hi': 'कृतज्ञतापूर्वक'}, 'p', 'ded-pre')}
    <p class="ded-name">His Divine Grace A. C. Bhaktivedanta Swami Prabhupāda</p>
    {L3({'en': 'Founder-Ācārya of the International Society for Krishna Consciousness. Everything we share here is by his mercy.', 'te': 'అంతర్జాతీయ కృష్ణ చైతన్య సంఘం (ఇస్కాన్) వ్యవస్థాపక ఆచార్యులు. ఇక్కడ అందిస్తున్న ప్రతిదీ వారి కృపా ప్రసాదమే.', 'hi': 'अंतर्राष्ट्रीय कृष्णभावनामृत संघ (इस्कॉन) के संस्थापक-आचार्य। यहाँ जो कुछ भी प्रस्तुत है, वह सब उन्हीं की कृपा का प्रसाद है।'}, 'p', 'ded-text')}
  </div>
</section>
<div class="orn" aria-hidden="true"><span></span>◆<span></span></div>
{f'<h2 class="sect">{L3({"en": "Latest course", "te": "తాజా కోర్సు", "hi": "Latest course"})}</h2><div class="clist home">{course_card(latest)}</div>' if latest else ''}
<p class="morelink"><a href="courses.html">{L3({'en': 'All courses →', 'te': 'అన్ని కోర్సులు →', 'hi': 'सभी courses →'})}</a></p>
<div class="orn" aria-hidden="true"><span></span>◆<span></span></div>
<h2 class="sect">{L3({'en': 'Stay connected', 'te': 'మాతో Connect అవ్వండి', 'hi': 'जुड़े रहें'})}</h2>
{channel_tiles()}
<p class="morelink"><a href="connect.html#contact">{L3({'en': 'Questions? Contact us →', 'te': 'సందేహాలా? మమ్మల్ని సంప్రదించండి →', 'hi': 'कोई प्रश्न? हमसे संपर्क करें →'})}</a></p>
{L3(TEACH, 'p', 'teach')}
{L3({'en': 'May the mercy of Śrī Śrī Rādhā-Kṛṣṇa always be upon you.', 'te': 'శ్రీ శ్రీ రాధాకృష్ణుల కృప మీపై ఎల్లప్పుడూ ఉండాలి.', 'hi': 'श्री श्री राधा-कृष्ण की कृपा आप पर सदा बनी रहे।'}, 'p', 'blessing')}"""
    T = 'Golok Vani · Venu Gopal Das'
    return (shell('Home', 'The teachings of our ācāryas, as presented by HG Venu Gopal Prabhuji', body, root='.', wide=True, has_hi=True)
            .replace('<title>Home · Golok Vani</title>', f'<title>{T}</title>')
            .replace('<meta property="og:title" content="Home · Golok Vani">', f'<meta property="og:title" content="{T}">'))

def fmt_phone(n):
    """919264914467 -> +91 92649 14467"""
    return f'+{n[:2]} {n[2:7]} {n[7:]}' if len(n) == 12 and n.startswith('91') else '+' + n

def contact_section(k):
    """Contact us: from content/site/links.json (contacts + email)."""
    cs = k.get('contacts') or []
    if not cs and not k.get('email'): return ''
    import urllib.parse
    msg = urllib.parse.quote('Hare Krishna! (via golokvani.com) ')
    CALL = L3({'en': 'Call', 'te': 'Call', 'hi': 'Call'})
    def nm(n): return L3(n) if isinstance(n, dict) else esc(n)
    WA = '<img class="ico" src="assets/icons/whatsapp.svg" alt="" width="18" height="18">'
    PH = '<svg class="ico" viewBox="0 0 24 24" width="17" height="17" aria-hidden="true"><path d="M6.6 3.5h2.6l1.4 4-2 1.4a12 12 0 0 0 6.5 6.5l1.4-2 4 1.4v2.6a2 2 0 0 1-2.2 2A17 17 0 0 1 4.6 5.7a2 2 0 0 1 2-2.2z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>'
    def row(c):
        lg = c.get('langs', '')
        lg = L3(lg) if isinstance(lg, dict) else esc(lg)
        sub = ' · '.join(x for x in ((L3(c['role']) if c.get('role') else ''), lg) if x)
        btns = ''
        if c.get('whatsapp'):
            btns += f'<a class="btn ghost small" href="https://wa.me/{c["phone"]}?text={msg}" target="_blank" rel="noopener">{WA} WhatsApp</a>'
        if c.get('call'):
            btns += f'<a class="btn ghost small" href="tel:+{c["phone"]}">{PH} {CALL}</a>'
        return (f'<li><div class="cwho"><span class="cname">{nm(c["name"])}</span>{f"<span class=csub>{sub}</span>" if sub else ""}</div>'
                f'<span class="cphone">{fmt_phone(c["phone"])}</span><span class="cbtns2">{btns}</span></li>')
    rows = ''.join(row(c) for c in cs)
    if k.get('email'):
        rows += (f'<li><div class="cwho"><span class="cname">{L3({"en": "Email", "te": "Email", "hi": "Email"})}</span><span class="csub">IDVM-India</span></div>'
                 f'<span class="cphone cmail">{k["email"]}</span><span class="cbtns2"><a class="btn ghost small" href="mailto:{k["email"]}">'
                 f'<svg class="ico" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="2.5" y="5" width="19" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3.5 6.5l8.5 6.5 8.5-6.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg> '
                 f'{L3({"en": "Email", "te": "Email", "hi": "Email"})}</a></span></li>')
    return (f'<h2 class="sect" id="contact">{L3({"en": "Contact us", "te": "మమ్మల్ని సంప్రదించండి", "hi": "हमसे संपर्क करें"})}</h2>'
            f'<p class="sect-note">{L3({"en": "For any questions about IDVM-India or our courses, you can reach us here.", "te": "IDVM-India లేదా మా కోర్సుల గురించి ఏవైనా సందేహాల కోసం ఇక్కడ మమ్మల్ని సంప్రదించవచ్చు.", "hi": "IDVM-India या हमारे courses के बारे में किसी भी प्रश्न के लिए आप यहाँ हमसे संपर्क कर सकते हैं।"})}</p>'
            f'<p class="waonly">{L3({"en": "WhatsApp messages only, please.", "te": "దయచేసి WhatsApp మెసేజ్ మాత్రమే చేయండి.", "hi": "कृपया केवल WhatsApp मैसेज करें।"})}</p>'
            f'<ul class="ctlist">{rows}</ul>')

def help_page():
    """How to use this site – short steps in Telugu, English and Hindi, with pictures of the real buttons."""
    B = lambda t, cls='ghost': f'<span class="btn {cls} small demo">{t}</span>'
    LB = '<span class="seg langseg demo"><button type="button" tabindex="-1" class="tefont">తెలుగు</button><button type="button" tabindex="-1" aria-pressed="true">English</button><button type="button" tabindex="-1" class="hifont">हिन्दी</button></span>'
    steps = [
        ({'en': 'Change the language', 'te': 'భాష మార్చుకోండి', 'hi': 'भाषा बदलें'},
         {'en': 'At the top of every page, tap తెలుగు, English or हिन्दी. The site remembers your choice on this phone.',
          'te': 'ప్రతి పేజీ పైభాగంలో తెలుగు, English లేదా हिन्दी నొక్కండి. మీ ఎంపికను ఈ ఫోన్ గుర్తుంచుకుంటుంది.',
          'hi': 'हर पेज के ऊपर తెలుగు, English या हिन्दी दबाएँ। आपकी पसंद इस फ़ोन पर याद रहती है।'}, LB),
        ({'en': 'Find classes', 'te': 'తరగతులు చూడండి', 'hi': 'कक्षाएँ देखें'},
         {'en': 'Courses lists the courses with notes. Videos lists all class videos, grouped by scripture. Tap Watch to open the playlist on YouTube.',
          'te': 'కోర్సులు పేజీలో నోట్స్‌తో ఉన్న కోర్సులు ఉంటాయి. వీడియోలు పేజీలో అన్ని తరగతి వీడియోలు గ్రంథాల వారీగా ఉంటాయి. YouTubeలో చూడటానికి చూడండి నొక్కండి.',
          'hi': 'Courses पेज पर नोट्स सहित courses हैं। वीडियो पेज पर सभी कक्षा वीडियो ग्रंथ के अनुसार हैं। YouTube पर देखने के लिए देखें दबाएँ।'},
         B('▶ ' + L3({'en': 'Watch', 'te': 'చూడండి', 'hi': 'देखें'}), 'solid')),
        ({'en': 'Read or download notes', 'te': 'నోట్స్ చదవండి లేదా Download చేసుకోండి', 'hi': 'नोट्स पढ़ें या Download करें'},
         {'en': 'Read opens the PDF inside the site, on any phone. Download saves it to your phone so you can read it offline.',
          'te': 'చదవండి నొక్కితే PDF ఈ సైట్‌లోనే తెరుచుకుంటుంది. Download నొక్కితే అది మీ ఫోన్‌లో సేవ్ అవుతుంది – ఇంటర్నెట్ లేకుండానూ చదవవచ్చు.',
          'hi': 'पढ़ें दबाने पर PDF इसी साइट में खुलती है। Download दबाने पर वह आपके फ़ोन में सेव हो जाती है – बिना इंटरनेट भी पढ़ सकते हैं।'},
         B('📖 ' + L3(READW), 'solid') + ' ' + B('⬇ ' + L3(DLW))),
        ({'en': 'Class notes and quizzes', 'te': 'తరగతి నోట్స్, క్విజ్‌లు', 'hi': 'कक्षा नोट्स और क्विज़'},
         {'en': 'On a course page, each class day has its notes, the video and a short quiz. Please attempt the quiz first; the answers are kept for revision.',
          'te': 'కోర్సు పేజీలో ప్రతి తరగతి రోజుకు నోట్స్, వీడియో, చిన్న క్విజ్ ఉంటాయి. ముందుగా క్విజ్ ప్రయత్నించండి; జవాబులు revision కోసం ఉన్నాయి.',
          'hi': 'course पेज पर हर कक्षा दिवस के नोट्स, वीडियो और एक छोटा क्विज़ है। पहले क्विज़ हल करें; revision के लिए उत्तर दिए गए हैं।'}, ''),
        ({'en': 'Search', 'te': 'వెతకండి', 'hi': 'खोजें'},
         {'en': 'Tap the magnifying glass at the top to find a verse, a topic or a class.',
          'te': 'శ్లోకం, అంశం లేదా తరగతి కోసం పైభాగంలోని search (🔍) button నొక్కండి.',
          'hi': 'कोई श्लोक, विषय या कक्षा खोजने के लिए ऊपर search (🔍) बटन दबाएँ।'}, B('🔍')),
        ({'en': 'Share a page', 'te': 'పేజీని పంచుకోండి', 'hi': 'पेज साझा करें'},
         {'en': 'Share the page from your browser. The link opens in the same language you are reading in. Short links: golokvani.com/te (Telugu) and golokvani.com/hi (Hindi).',
          'te': 'బ్రౌజర్‌లోని షేర్ ద్వారా పేజీని పంపండి. మీరు చదువుతున్న భాషలోనే ఆ లింక్ తెరుచుకుంటుంది. తెలుగుకు చిన్న లింక్: golokvani.com/te',
          'hi': 'ब्राउज़र के शेयर से पेज भेजें। लिंक उसी भाषा में खुलेगा जिसमें आप पढ़ रहे हैं। हिंदी के लिए छोटा लिंक: golokvani.com/hi'}, ''),
        ({'en': 'Keep the site on your phone', 'te': 'సైట్‌ను ఫోన్‌లో ఉంచుకోండి', 'hi': 'साइट को फ़ोन पर रखें'},
         {'en': 'If you see the "Keep on my phone" button below, tap it. Or in Chrome, tap ⋮ and choose "Install app" (on some phones it says "Install and create shortcut" or "Add to Home screen"). If you opened the link from WhatsApp, first tap ⋮ and "Open in Chrome". On iPhone, open the site in Safari, tap Share and choose "Add to Home Screen". Golok Vani then opens like an app. If you don’t see the icon on your home screen, find Golok Vani in your apps list and drag it to the home screen.',
          'te': 'కింద "ఫోన్‌లో ఉంచుకోండి" button కనిపిస్తే, దాన్ని నొక్కండి. లేదా Chromeలో ⋮ నొక్కి "Install app" ఎంచుకోండి (కొన్ని ఫోన్లలో "Install and create shortcut" లేదా "Add to Home screen" అని ఉంటుంది). WhatsApp నుండి లింక్ తెరిచినట్లయితే, ముందుగా ⋮ నొక్కి "Open in Chrome" ఎంచుకోండి. iPhoneలో Safariలో సైట్ తెరిచి, Share నొక్కి "Add to Home Screen" ఎంచుకోండి. అప్పుడు గోలోక్ వాణి యాప్‌లా తెరుచుకుంటుంది. Home screen లో icon కనిపించకపోతే, మీ apps list లో గోలోక్ వాణి ని వెతికి, దాన్ని home screen కి లాగండి.',
          'hi': 'नीचे "फ़ोन पर रखें" बटन दिखे, तो उसे दबाएँ। या Chrome में ⋮ दबाकर "Install app" चुनें (कुछ फ़ोन में "Install and create shortcut" या "Add to Home screen" लिखा होता है)। अगर लिंक WhatsApp से खोला है, तो पहले ⋮ दबाकर "Open in Chrome" चुनें। iPhone में साइट Safari में खोलें, Share दबाकर "Add to Home Screen" चुनें। फिर गोलोक वाणी ऐप की तरह खुलेगी। अगर home screen पर icon न दिखे, तो apps list में गोलोक वाणी ढूँढें और उसे home screen पर खींच लें।'},
         '<span data-install-wrap hidden><button type="button" class="btn solid small" data-install>📲 ' + L3({"en": "Keep on my phone", "te": "ఫోన్‌లో ఉంచుకోండి", "hi": "फ़ोन पर रखें"}) + '</button></span>'),
        ({'en': 'Questions?', 'te': 'సందేహాలా?', 'hi': 'कोई प्रश्न?'},
         {'en': 'The Connect page has WhatsApp contacts and the IDVM email.',
          'te': 'సంప్రదించండి పేజీలో WhatsApp నంబర్లు, IDVM Email ఉన్నాయి.',
          'hi': 'जुड़ें पेज पर WhatsApp संपर्क और IDVM Email हैं।'},
         f'<a class="btn ghost small" href="connect.html#contact">{L3({"en": "Contact us →", "te": "మమ్మల్ని సంప్రదించండి →", "hi": "हमसे संपर्क करें →"})}</a>'),
    ]
    items = ''.join(f'<li class="hstep"><h2>{L3(t)}</h2>{L3(d, "p")}{f"<div class=hdemo>{x}</div>" if x else ""}</li>' for t, d, x in steps)
    body = f"""<p class="eyebrow">{L3({'en': 'Help', 'te': 'సహాయం', 'hi': 'सहायता'})}</p>
<h1 class="page-title">{L3({'en': 'How to use this site', 'te': 'ఈ సైట్‌ను ఎలా వాడాలి', 'hi': 'इस साइट का उपयोग कैसे करें'})}</h1>
<ol class="hsteps">{items}</ol>
<section class="hsupport" id="support">
<h2>Website support: Priya Potti</h2>
{''.join(f'<p lang="{lg}" class="{lg}">{t}</p>' for lg, t in {'en': 'If something on the website isn’t working, or you’d like to help with it, write to us at the email in <a href="connect.html#contact">Contact</a>, or reach us on WhatsApp.',
     'te': 'Website లో ఏదైనా సరిగా పనిచేయకపోయినా, లేదా Website కి సహాయం చేయాలనుకున్నా, <a href="connect.html#contact">Contact</a> లో ఉన్న email కి రాయండి, లేదా WhatsApp లో మెసేజ్ చేయండి.',
     'hi': 'Website में कुछ ठीक से काम न करे, या आप Website में मदद करना चाहें, तो <a href="connect.html#contact">Contact</a> में दिए गए email पर लिखें, या WhatsApp पर मैसेज करें।'}.items())}
</section>"""
    return shell('How to use this site', 'How to use golokvani.com: languages, classes, notes, quizzes, search and sharing.', body, root='.', has_hi=True)

def connect_page():
    k = json.load(open('content/site/links.json', encoding='utf-8'))
    fb = ''
    if k.get('feedback_form'):
        fb = f"""<h2 class="sect">{L3({'en': 'Share your feedback', 'te': 'మీ అభిప్రాయం తెలపండి', 'hi': 'अपनी प्रतिक्रिया दें'})}</h2>
<p class="sect-note">{L3({'en': 'Tell us what helped you and what we can improve – it takes two minutes.', 'te': 'మీకు ఏది ఉపయోగపడిందో, ఏమి మెరుగుపరచాలో మాకు తెలపండి – రెండు నిమిషాలు చాలు.', 'hi': 'बताइए क्या उपयोगी लगा और क्या सुधारें – बस दो मिनट लगेंगे।'})}</p>
<p><a class="btn solid" href="{k['feedback_form']}" target="_blank" rel="noopener">{L3({'en': 'Feedback form', 'te': 'అభిప్రాయ ఫారం', 'hi': 'प्रतिक्रिया फ़ॉर्म'})}</a></p>"""
    body = f"""<p class="eyebrow big">{L3({'en': 'CONNECT', 'te': 'సంప్రదించండి', 'hi': 'जुड़ें'})}</p>
<h1 class="page-title">{L3({'en': 'Stay connected', 'te': 'మాతో Connect అవ్వండి', 'hi': 'जुड़े रहें'})}</h1>
<p class="subtitle">{L3({'en': 'New classes, course announcements and articles are shared first on our WhatsApp channels. Join the one in your language.', 'te': 'కొత్త తరగతులు, కోర్సు ప్రకటనలు, వ్యాసాలు ముందుగా మా WhatsApp చానెళ్లలో వస్తాయి. మీ భాషలోని channelలో చేరండి.', 'hi': 'नई कक्षाएँ, course की घोषणाएँ और लेख सबसे पहले हमारे WhatsApp channels पर आते हैं। अपनी भाषा का channel जॉइन करें।'})}</p>
<h2 class="sect">{L3({'en': 'Watch and follow', 'te': 'చూడండి, అనుసరించండి', 'hi': 'देखें और Follow करें'})}</h2>
{channel_tiles()}
{contact_section(k)}
{fb}"""
    return shell('Connect', 'YouTube and WhatsApp channels of Golok Vani', body, root='.', has_hi=True)

def search_index(book, verses, ndays):
    """Small JSON index for the search page: verses (text, translation, commentary translation) and class days."""
    j = lambda xs: ' '.join(xs or [])
    vs = [{'i': v['id'], 'vt': j(v['verse'].get('te')), 'vi': j(v['verse'].get('iast')),
           'mt': j(v['meaning'].get('te')) + ' ' + j(v['double_meaning'].get('te')),
           'me': j(v['meaning'].get('en')) + ' ' + j(v['double_meaning'].get('en')),
           'ct': j(v['commentary_meaning'].get('te')), 'ce': j(v['commentary_meaning'].get('en'))} for v in verses]
    ds = [{'n': d['n'], 'tt': d['title']['te'], 'te': d['title']['en'], 'r': d.get('range', ''), 'date': d.get('date', ''),
           'gt': GLANCE.get(str(d['n']), {}).get('te', ''), 'ge': GLANCE.get(str(d['n']), {}).get('en', '')} for d in ndays]
    return {'book': BOOKS[book]['en'], 'slug': BOOKS[book]['slug'], 'verses': vs, 'days': ds}

def search_page():
    lab = lambda en, te, hi: L3({'en': en, 'te': te, 'hi': hi})
    body = f"""<p class="eyebrow big">{lab('SEARCH', 'వెతకండి', 'खोजें')}</p>
<h1 class="page-title">{lab('Search', 'వెతకండి', 'खोजें')}</h1>
<p class="subtitle">{lab('Search the verses, translations, commentary and class notes – in Telugu, English or Sanskrit (with or without diacritics).', 'శ్లోకాలు, భావార్థాలు, వ్యాఖ్య, తరగతి నోట్స్‌లో వెతకండి – తెలుగు, ఇంగ్లీష్ లేదా సంస్కృతం (రోమన్ అక్షరాల్లో) లో.', 'श्लोक, अनुवाद, टीका और कक्षा नोट्स में खोजें – तेलुगु, अंग्रेज़ी या संस्कृत (रोमन लिपि) में।')}</p>
<form class="searchbox" role="search" onsubmit="return false">
  <input id="q" type="search" autocomplete="off" placeholder="e.g. sādhana · uttama bhakti · ఉత్తమ భక్తి · 1.2.8" aria-label="Search">
</form>
<p id="status" class="sstatus"></p>
<div id="results" class="results"></div>
<script>window.SEARCH_BOOKS = {json.dumps(SEARCH_SLUGS)};</script>
<script src="assets/search.js"></script>"""
    return shell('Search', 'Search the verses, translations and class notes', body, root='.', has_hi=True)

def not_found_page():
    body = f"""<section class="hero nf">
  <p class="eyebrow big">404</p>
  <h1 class="hero-title" style="font-size:44px">{L3({'en': 'Page not found', 'te': 'ఈ పేజీ దొరకలేదు', 'hi': 'पृष्ठ नहीं मिला'})}</h1>
  {L3({'en': 'The link may be old or mistyped. These may help:', 'te': 'లింక్ పాతది కావచ్చు లేదా తప్పుగా టైప్ అయి ఉండవచ్చు. ఇవి ఉపయోగపడవచ్చు:', 'hi': 'लिंक पुराना या गलत हो सकता है। ये मदद कर सकते हैं:'}, 'p', 'hero-intro')}
  <div class="cbtns" style="justify-content:center">
    <a class="btn solid" href="/index.html">{L3({'en': 'Home', 'te': 'హోమ్', 'hi': 'होम'})}</a>
    <a class="btn ghost" href="/courses.html">{L3({'en': 'Courses', 'te': 'కోర్సులు', 'hi': 'course'})}</a>
    <a class="btn ghost" href="/search.html">{L3({'en': 'Search', 'te': 'వెతకండి', 'hi': 'खोजें'})}</a>
  </div>
</section>"""
    return shell('Page not found', 'Golok Vani', body, root='', has_hi=True)

def about_page():
    a = json.load(open('content/site/about.json', encoding='utf-8'))
    def L(d, tag='span'): return ''.join(f'<{tag} lang="{lg}" class="{lg}">{esc(d[lg])}</{tag}>' for lg in ('te', 'en', 'hi') if d.get(lg))
    body = f"""<p class="eyebrow big">{L({'te': 'మా గురించి', 'en': 'ABOUT', 'hi': 'हमारे बारे में'})}</p>
<section class="about">
  <img class="about-photo" src="assets/prabhuji.jpg" alt="HG Venu Gopal Prabhuji" width="800" height="1000">
  <div class="about-text">
    <h1 class="page-title">{L(a['name'])}</h1>
    {''.join(f'<p lang="{lg}" class="{lg}">{esc(par)}</p>' for lg in ('te', 'en', 'hi') for par in a['bio'].get(lg, '').split(chr(10) * 2) if par.strip())}
  </div>
</section>"""
    person = {'@context': 'https://schema.org', '@type': 'Person', 'name': 'HG Venu Gopal Prabhuji',
              'alternateName': ['Venu Gopal Prabhuji', 'Venu Gopal Prabhu', 'HG Venu Gopal Prabhu', 'Venu Gopal Das', 'HG Venu Gopal Das', 'Venugopal Das', 'Venugopal Prabhu', 'Venugopal Prabhuji',
                                'వేణు గోపాల్ ప్రభుజీ', 'వేణు గోపాల్ దాస్', 'వేణుగోపాల్ ప్రభు', 'वेणु गोपाल प्रभुजी', 'वेणु गोपाल दास', 'वेणुगोपाल प्रभु'],
              'description': a['bio']['en'].split(chr(10))[0][:300], 'image': SITE + 'assets/prabhuji.jpg', 'url': SITE + 'about',
              'jobTitle': 'Co-Minister and Director of Education, ISKCON Daiva Varnasrama Ministry',
              'alumniOf': ['Banaras Hindu University', 'National Sanskrit University, Tirupati', 'Jadavpur University'],
              'sameAs': [u for u in ((lambda L: [L.get('youtube'), (L.get('youtube_second') or {}).get('url')])(json.load(open('content/site/links.json', encoding='utf-8')))) if u]}
    body += '<script type="application/ld+json">' + json.dumps(person, ensure_ascii=False) + '</script>'
    return shell('HG Venu Gopal Prabhuji (Venu Gopal Das)', a['bio']['en'], body, root='.', wide=True, has_hi=True)

def load_course(book, verses):
    """Read content/<book>/days.csv and the PDFs in content/<book>/pdfs/.
    Returns (days, taught, materials).  PDFs are found by their names:
      day-<N>-notes-te.pdf / day-<N>-notes-en.pdf      class notes of one day
      class-notes-complete-te.pdf / -en.pdf             all class notes in one file
      qa-glossary-te.pdf / -en.pdf                      questions & answers and glossary
    """
    folder = f'content/{book}'
    ids = [v['id'] for v in verses]
    def resolve(num):
        """'1.2.17' -> the verse id that contains it, e.g. '1.2.16-17'."""
        num = num.strip()
        if num in ids: return num
        m = re.match(r'^(\d+\.\d+)\.(\d+)$', num)
        if not m: return None
        pre, k = m.group(1), int(m.group(2))
        for i in ids:
            mm = re.match(r'^(\d+\.\d+)\.(\d+)(?:-(\d+))?$', i)
            if mm and mm.group(1) == pre and int(mm.group(2)) <= k <= int(mm.group(3) or mm.group(2)):
                return i
        return None
    days, taught, mats = [], {}, {'days': {}, 'course': {}}
    pdf = lambda name: name if os.path.exists(f'{folder}/pdfs/{name}') else None
    for kind, stem in (('text', 'text'), ('notes_complete', 'class-notes-complete'), ('qa', 'qa-glossary'), ('quizzes', 'quizzes-answers')):
        found = {lg: pdf(f'{stem}-{lg}.pdf') for lg in ('te', 'en')}
        found = {k: v for k, v in found.items() if v}
        if found: mats['course'][kind] = found
    book_cfg = json.load(open(f'{folder}/book.json', encoding='utf-8'))
    pres = []
    for pr in book_cfg.get('presentations', []):
        files = {lg: pdf(f'{pr["file"]}-{lg}.pdf') for lg in ('te', 'en')}
        files = {k: v for k, v in files.items() if v}
        if files: pres.append({'title': pr['title'], 'files': files, 'day': pr.get('day')})
    if pres: mats['course']['presentations'] = pres
    path = f'{folder}/days.csv'
    if not os.path.exists(path):
        return days, taught, mats
    for row in csv.DictReader(open(path, encoding='utf-8-sig')):
        if not (row.get('day') or '').strip(): continue
        n = int(row['day'])
        rng = (row.get('verses') or '').strip()
        parts = re.split(r'\s*[–-]\s*(?=\d)', re.sub(r'\(.*?\)', '', rng).strip())
        first = resolve(parts[0]) if parts and parts[0] else None
        last = resolve(parts[-1]) if parts and parts[-1] else first
        if rng and not first: print(f'  ! day {n}: cannot find verse "{parts[0]}" in verses.json')
        d = {'n': n, 'date': row.get('date', '').strip(), 'range': rng, 'first': first, 'last': last,
             'title': {'te': row.get('title_te', '').strip(), 'en': row.get('title_en', '').strip()},
             'summary': {'en': row.get('summary_en', '').strip()},
             'quiz': {lg: row.get(f'quiz_{lg}', '').strip() for lg in ('te', 'en') if row.get(f'quiz_{lg}', '').strip()}}
        days.append(d)
        GLANCE[str(n)] = {'te': row.get('summary_te', '').strip(), 'en': row.get('summary_en', '').strip()}
        notes = {lg: pdf(f'day-{n}-notes-{lg}.pdf') for lg in ('te', 'en')}
        mats['days'][str(n)] = {'notes': {k: v for k, v in notes.items() if v}, 'video': (row.get('video') or '').strip()}
        if first and last:
            for i in ids[ids.index(first): ids.index(last) + 1]:
                taught.setdefault(i, []).append(n)
    days.sort(key=lambda d: d['n'])
    return days, taught, mats

def main(book, out_root='public'):
    os.makedirs(os.path.join(out_root, 'assets'), exist_ok=True)
    d = json.load(open(f'content/{book}/verses.json', encoding='utf-8'))
    vs, laharis = d['verses'], d['laharis']
    out = os.path.join(out_root, BOOKS[book]['slug'])
    os.makedirs(out, exist_ok=True)
    os.makedirs(os.path.join(out_root, 'assets'), exist_ok=True)
    GLANCE.clear()
    ndays, taught, mats = load_course(book, vs)
    notes = {'days': ndays} if ndays else None
    for i, v in enumerate(vs):
        prev_id = vs[i-1]['id'] if i and vs[i-1]['laharī'] == v['laharī'] else None
        next_id = vs[i+1]['id'] if i + 1 < len(vs) else None
        open(f'{out}/{v["id"]}.html', 'w', encoding='utf-8').write(verse_page(book, v, prev_id, next_id, laharis[v['laharī'] - 1], taught.get(v['id']), ndays))
    for L in laharis:
        open(f'{out}/lahari-{L["n"]}.html', 'w', encoding='utf-8').write(lahari_page(book, L, [v for v in vs if v['laharī'] == L['n']], laharis))
    open(f'{out}/index.html', 'w', encoding='utf-8').write(book_index(book, laharis, mats['course'], (notes or {}).get('days')))
    if os.path.isdir(f'content/{book}/pdfs'):
        shutil.copytree(f'content/{book}/pdfs', os.path.join(out, 'files'), dirs_exist_ok=True)
    if notes:
        nd = os.path.join(out, 'notes'); os.makedirs(nd, exist_ok=True)
        by_id = {v['id']: v for v in vs}
        playlist = BOOKS[book]['playlist']
        for d in ndays:
            open(f'{nd}/day-{d["n"]}.html', 'w', encoding='utf-8').write(notes_day_page(book, d, len(ndays), by_id, playlist, mats['days'], mats['course']))
        open(f'{nd}/index.html', 'w', encoding='utf-8').write(notes_index(book, ndays, mats['course']))
    os.makedirs(os.path.join(out_root, 'assets'), exist_ok=True)
    json.dump(search_index(book, vs, ndays), open(os.path.join(out_root, 'assets', f'search-{BOOKS[book]["slug"]}.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print('built', out, len(vs), 'verses,', len(laharis), 'laharīs')

def site_pages(out_root='public', slugs=('brs',)):
    """Pages shared by the whole site: home, courses, about, connect, search, 404 – plus images and styles."""
    os.makedirs(os.path.join(out_root, 'assets'), exist_ok=True)
    global SEARCH_SLUGS; SEARCH_SLUGS = list(slugs)
    open(os.path.join(out_root, 'about.html'), 'w', encoding='utf-8').write(about_page())
    open(os.path.join(out_root, 'courses.html'), 'w', encoding='utf-8').write(courses_page())
    open(os.path.join(out_root, 'connect.html'), 'w', encoding='utf-8').write(connect_page())
    open(os.path.join(out_root, 'help.html'), 'w', encoding='utf-8').write(help_page())
    open(os.path.join(out_root, 'videos.html'), 'w', encoding='utf-8').write(videos_page())
    site_search_index(out_root)
    open(os.path.join(out_root, 'material.html'), 'w', encoding='utf-8').write(material_page())
    posts_pages(out_root)
    articles_pages(out_root)
    bg_pages(out_root)
    open(os.path.join(out_root, 'commentaries.html'), 'w', encoding='utf-8').write(commentaries_page())
    if os.path.isdir('content/site/material'):
        shutil.copytree('content/site/material', os.path.join(out_root, 'material'), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('README.md'))
    open(os.path.join(out_root, 'search.html'), 'w', encoding='utf-8').write(search_page())
    open(os.path.join(out_root, '404.html'), 'w', encoding='utf-8').write(not_found_page())
    shutil.copy('content/site/manifest.webmanifest', os.path.join(out_root, 'manifest.webmanifest'))
    shutil.copy('content/site/og-image.jpg', os.path.join(out_root, 'assets', 'og-image.jpg'))
    shutil.copytree('content/site/icons', os.path.join(out_root, 'assets', 'icons'), dirs_exist_ok=True)
    open(os.path.join(out_root, 'index.html'), 'w', encoding='utf-8').write(home_page())
    for img in ('prabhuji.jpg', 'radha-madhava.jpg', 'nrsimha.jpg', 'prabhupada.jpg', 'iskcon-logo.png', 'idvm-seal.png'):
        shutil.copy(f'content/site/{img}', os.path.join(out_root, 'assets', img))
    for f in ('site.css', 'site.js', 'search.js'):
        shutil.copy(f'tools/site-assets/{f}', os.path.join(out_root, 'assets', f))
    shutil.copy('tools/site-assets/view.html', os.path.join(out_root, 'view.html'))       # the PDF reader
    sitemap(out_root)
    shutil.copytree('tools/site-assets/pdfjs', os.path.join(out_root, 'assets', 'pdfjs'), dirs_exist_ok=True)

# ---------- Bhagavad-gītā with Śrīla Viśvanātha Cakravartī Ṭhākura's Sārārtha-varṣiṇī (content/bg-vct/text.json, made by tools/bg_parse.py) ----------
BG_DIR = 'content/bg-vct'
LGS = ('te', 'en', 'hi')
VCT_H = {'te': 'శ్రీల విశ్వనాథ చక్రవర్తి ఠాకుర వ్యాఖ్య', 'en': 'Commentary of Śrīla Viśvanātha Cakravartī Ṭhākura', 'hi': 'श्रील विश्वनाथ चक्रवर्ती ठाकुर की टीका'}
BG_T = {'te': 'శ్రీమద్భగవద్గీత', 'en': 'Śrīmad Bhagavad-gītā', 'hi': 'श्रीमद्भगवद्गीता'}
BG_SUB = {'te': '1–6 అధ్యాయాలు · శ్రీల విశ్వనాథ చక్రవర్తి ఠాకుర సారార్థవర్షిణీ వ్యాఖ్యతో',
          'en': 'Chapters 1–6 · with the Sārārtha-varṣiṇī commentary of Śrīla Viśvanātha Cakravartī Ṭhākura',
          'hi': 'अध्याय 1–6 · श्रील विश्वनाथ चक्रवर्ती ठाकुर की सारार्थवर्षिणी टीका सहित'}
BG_DRAFT = {'en': '<b>Draft translation</b> – not yet fully reviewed. It will be finalised when Prabhuji teaches this text in the upcoming course.',
            'te': '<b>ప్రాథమిక అనువాదం</b> – ఇంకా పూర్తిగా సరిచూడబడలేదు. రాబోయే కోర్సులో ప్రభుజీ ఈ గ్రంథాన్ని బోధించేటప్పుడు ఖరారు చేయబడుతుంది.',
            'hi': '<b>प्रारंभिक अनुवाद</b> – अभी पूरी तरह जाँचा नहीं गया है। आगामी course में प्रभुजी के पढ़ाते समय इसे अंतिम रूप दिया जाएगा।'}
def bg_draft(cls='draftnote'):
    return f'<div class="{cls}">' + ''.join(f'<p lang="{lg}" class="{lg}">{t}</p>' for lg, t in BG_DRAFT.items()) + '</div>'
def bg_fn(vid): return vid.replace('–', '-')
def _br(t): return esc(t).replace('\n', '<br>')
def bg_blocks(V):
    en = V['en']
    verse = (f'<div class="sec-verse"><p lang="te" class="te-verse te">{_br(V["te"]["script"])}</p>'
             f'<p lang="hi" class="hi-verse hi">{_br(V["hi"]["script"])}</p><p lang="sa-Latn" class="iast en">{_br(en["iast"])}</p></div>')
    meaning = '<div class="sec-meaning">' + ''.join(f'<div lang="{lg}" class="{lg}">{paras(V[lg]["meaning"].split(chr(10)))}</div>' for lg in LGS) + '</div>'
    if en['sa'] or any(V[lg]['comm'] for lg in LGS):
        sa = (f'<div class="sec-sanskrit sanskrit"><p class="part">{L3({"te": "మూలం (సంస్కృతం)", "en": "Mūla (Sanskrit)", "hi": "मूल (संस्कृत)"})}</p>'
              + ''.join(f'<p>{_br(t)}</p>' for t in en['sa']) + '</div>')
        cm = (f'<div class="sec-comm"><p class="part">{L3({"te": "వ్యాఖ్య భావార్థం", "en": "Commentary (translation)", "hi": "टीका का भावार्थ"})}</p>'
              + ''.join(f'<div lang="{lg}" class="{lg}">' + ''.join(f'<p>{_br(t)}</p>' for t in V[lg]['comm']) + '</div>' for lg in LGS) + '</div>')
    else:
        sa = ''
        cm = f'<div class="sec-comm"><p class="nocomm">{L3({"te": "ఈ శ్లోకానికి వ్యాఖ్య లేదు.", "en": "There is no commentary on this verse.", "hi": "इस श्लोक पर टीका नहीं है।"})}</p></div>'
    return verse, meaning, sa, cm

def bg_pages(out_root):
    if not os.path.exists(f'{BG_DIR}/text.json'): return
    d = json.load(open(f'{BG_DIR}/text.json', encoding='utf-8'))
    out = os.path.join(out_root, 'bg'); os.makedirs(out, exist_ok=True)
    if os.path.isdir(f'{BG_DIR}/pdf'): shutil.copytree(f'{BG_DIR}/pdf', out, dirs_exist_ok=True)
    chs = d['en']['chapters']
    flat = [(ci, vi) for ci, c in enumerate(chs) for vi in range(len(c['verses']))]
    V = lambda ci, vi: {lg: d[lg]['chapters'][ci]['verses'][vi] for lg in LGS}
    ctitle = lambda ci: {lg: d[lg]['chapters'][ci]['title'] for lg in LGS}
    crumbs = lambda ci: f'<p class="crumbs"><a href="index.html">{L3(BG_T)}</a> · <a href="chapter-{ci+1}.html">{L3(ctitle(ci))}</a></p>'
    TXT = {'te': 'శ్లోకం', 'en': 'TEXT', 'hi': 'श्लोक'}
    W = lambda f, html_: open(os.path.join(out, f), 'w', encoding='utf-8').write(html_)
    for k, (ci, vi) in enumerate(flat):
        x = V(ci, vi); vid = x['en']['id']
        verse, meaning, sa, cm = bg_blocks(x)
        prev = flat[k-1] if k else None; nxt = flat[k+1] if k + 1 < len(flat) else None
        pv = (f'<a class="btn ghost" href="{bg_fn(V(*prev)["en"]["id"])}.html">← {V(*prev)["en"]["id"]}</a>' if prev else f'<a class="btn ghost" href="index.html">↑ {L3(BG_T)}</a>')
        nx = (f'<a class="btn solid" href="{bg_fn(V(*nxt)["en"]["id"])}.html">{L3({"te": "తదుపరి", "en": "Next", "hi": "आगे"})} · {V(*nxt)["en"]["id"]} →</a>' if nxt else '<span></span>')
        body = f"""{crumbs(ci)}
{VIEW_SWITCH}
<p class="eyebrow big">{L3({lg: f"{TXT[lg]} {vid}" for lg in LGS})}</p>
<section class="verse sec-versebox">{verse}</section>
<section class="meaning sec-meaningwrap"><h2>{L3({"te": "భావార్థం", "en": "Translation", "hi": "भावार्थ"})}</h2>{meaning}</section>
<section class="commentary sec-commwrap"><h2>{L3(VCT_H)}</h2><p class="work">Sārārtha-varṣiṇī</p>{sa}{cm}</section>
{bg_draft("draftnote small")}
<nav class="pager">{pv}{nx}</nav>"""
        W(f'{bg_fn(vid)}.html', shell(f"Bhagavad-gītā {vid}", x['en']['meaning'], body, has_hi=True))
    for ci, c in enumerate(chs):
        rows = []
        for vi in range(len(c['verses'])):
            x = V(ci, vi); vid = x['en']['id']; verse, meaning, sa, cm = bg_blocks(x)
            rows.append(f"""<article class="row" id="v{bg_fn(vid)}"><a class="num" href="{bg_fn(vid)}.html">{L3({lg: f"{TXT[lg]} {vid}" for lg in LGS})}</a>
<div class="row-verse">{verse}</div>{meaning}<div class="row-comm"><p class="mini">{L3(VCT_H)}</p>{sa}{cm}</div></article>""")
        n = ci + 1
        pv = f'<a class="btn ghost" href="chapter-{n-1}.html">← {L3({"te": "మునుపటి అధ్యాయం", "en": "Previous chapter", "hi": "पिछला अध्याय"})}</a>' if n > 1 else '<span></span>'
        nx = f'<a class="btn solid" href="chapter-{n+1}.html">{L3({"te": "తదుపరి అధ్యాయం", "en": "Next chapter", "hi": "अगला अध्याय"})} →</a>' if n < len(chs) else '<span></span>'
        body = f"""<p class="crumbs"><a href="index.html">{L3(BG_T)}</a></p>
<p class="eyebrow big">{L3({"te": f"{n}వ అధ్యాయం", "en": f"CHAPTER {n}", "hi": f"अध्याय {n}"})} · {len(c['verses'])} {L3({"te": "శ్లోక భాగాలు", "en": "sections", "hi": "श्लोक-खण्ड"})}</p>
<h1 class="page-title">{L3(ctitle(ci))}</h1>
<p class="subtitle">{esc(c['sub'])}</p>
{bg_draft('draftnote small')}
{VIEW_SWITCH}
<div class="rows">{''.join(rows)}</div>
<nav class="pager">{pv}{nx}</nav>"""
        W(f'chapter-{n}.html', shell(f"Bhagavad-gītā · {c['title']}", c['sub'], body, has_hi=True))
    cards = ''.join(f"""<a class="lcard" href="chapter-{ci+1}.html"><span class="small">{L3({"te": f"{ci+1}వ అధ్యాయం", "en": f"Chapter {ci+1}", "hi": f"अध्याय {ci+1}"})} · {c['verses'][0]['id'].split('–')[0]} – {c['verses'][-1]['id'].split('.')[0]}.{c['verses'][-1]['id'].split('.')[1].split('–')[-1]}</span>
<span class="ltitle">{L3(ctitle(ci))}</span><span class="small">{esc(c['sub'])}</span></a>""" for ci, c in enumerate(chs))
    note = {lg: d[lg]['front'][-1] for lg in LGS}
    body = f"""<header class="bookhead">
<p class="eyebrow big">ŚRĪLA VIŚVANĀTHA CAKRAVARTĪ ṬHĀKURA</p>
<h1 class="page-title">{L3(BG_T)}</h1>
<p class="subtitle">{L3(BG_SUB)}</p>
{course_status("bg-1-6", "../courses.html")}
{bg_draft()}
{L3({"te": "ప్రతి శ్లోకం: మూలం, భావార్థం, సారార్థవర్షిణీ వ్యాఖ్య (సంస్కృతం, భావార్థం). ఒక అధ్యాయం ఎంచుకోండి, లేదా శ్లోకం సంఖ్య నొక్కి ఒక్కో శ్లోకం చదవండి.", "en": "Each verse: the text, its translation, and the Sārārtha-varṣiṇī commentary (Sanskrit and translation). Choose a chapter, or tap a verse number to read one verse at a time.", "hi": "हर श्लोक: मूल, भावार्थ और सारार्थवर्षिणी टीका (संस्कृत और भावार्थ)। कोई अध्याय चुनें, या एक-एक श्लोक पढ़ने के लिए श्लोक संख्या दबाएँ।"}, 'p', 'sect-note')}
<div class="cbtns">{bg_pdf_buttons('')}</div>
</header>
<div class="lgrid">{cards}</div>
{L3(note, 'p', 'srcnote')}"""
    W('index.html', shell('Bhagavad-gītā · Sārārtha-varṣiṇī', BG_SUB['en'], body, has_hi=True))

def course_status(cid, course_href):
    """Status pill for a text's course, read from catalog.json courses (upcoming / ongoing / public = completed)."""
    st = {x['id']: x.get('status') for x in json.load(open('content/site/catalog.json', encoding='utf-8')).get('courses', [])}.get(cid)
    if st == 'upcoming':
        return (f'<p class="tstatus soon"><span class="pill">{L3({"te": "కోర్సు త్వరలో", "en": "Course coming soon", "hi": "Course जल्द ही"})}</span> '
                f'{L3({"te": "గ్రంథం ఇప్పుడే చదవవచ్చు – తరగతులు మొదలయ్యే ముందు సిద్ధం కావచ్చు.", "en": "The text is open to read now, so you can prepare before the classes begin.", "hi": "ग्रंथ अभी पढ़ सकते हैं – कक्षाएँ शुरू होने से पहले तैयारी कर सकते हैं।"})}</p>')
    if st == 'ongoing':
        return (f'<p class="tstatus live"><span class="pill">{L3({"te": "కోర్సు జరుగుతోంది", "en": "Course ongoing", "hi": "Course चल रहा है"})}</span> '
                f'<a href="{course_href}">{L3({"te": "తరగతుల్లో చేరండి →", "en": "Join the classes →", "hi": "कक्षाओं से जुड़ें →"})}</a></p>')
    if st in ('public', 'completed'):
        return (f'<p class="tstatus done"><span class="pill">{L3({"te": "కోర్సు పూర్తయింది", "en": "Course completed", "hi": "Course पूरा हुआ"})}</span> '
                f'<a href="{course_href}">{L3({"te": "తరగతి వీడియోలు, నోట్స్ →", "en": "Class videos and notes →", "hi": "कक्षा वीडियो और नोट्स →"})}</a></p>')
    return ''

BG_PDF = {'te': ('పూర్తి గ్రంథం (PDF · 116 పేజీలు)', 116), 'en': ('Full text (PDF · 103 pages)', 103), 'hi': ('पूरा ग्रंथ (PDF · 110 पृष्ठ)', 110)}
def bg_pdf_buttons(prefix):
    """Read / Download buttons for the whole BG 1–6 book, one pair per language tab."""
    return ''.join(read_dl(f'{prefix}bhagavad-gita-1-6-vct-{lg}.pdf', 'Bhagavad-gītā 1–6 · Sārārtha-varṣiṇī', f'📖 {BG_PDF[lg][0]}', cls='btn solid', lg=lg, small=True)
                   for lg in LGS if os.path.exists(f'{BG_DIR}/pdf/bhagavad-gita-1-6-vct-{lg}.pdf'))

def commentaries_page():
    btn = lambda href, d: f'<a class="btn solid small" href="{href}">{L3(d)}</a>'
    READ = {'te': 'శ్లోకం వారీగా చదవండి →', 'en': 'Read verse by verse →', 'hi': 'श्लोक-दर-श्लोक पढ़ें →'}
    bg = ''
    if os.path.exists(f'{BG_DIR}/text.json'):
        chips = ''.join(f'<a class="btn ghost small" href="bg/chapter-{n}.html">{L3({"te": f"అధ్యాయం {n}", "en": f"Chapter {n}", "hi": f"अध्याय {n}"})}</a>' for n in range(1, 7))
        bg = f"""<article class="tcard"><h2>{L3(BG_T)}{new_pill('bg')}</h2>{L3(BG_SUB, 'p', 'csub')}
{course_status('bg-1-6', 'courses.html')}{bg_draft('draftnote small')}<p class="cmeta">తెలుగు · English · हिन्दी</p><div class="cbtns">{btn('bg/index.html', READ)}{bg_pdf_buttons('bg/').replace('btn solid', 'btn ghost')}</div><div class="cbtns chaps">{chips}</div></article>"""
    brs = f"""<article class="tcard"><h2>{L3({"te": "భక్తిరసామృతసింధు · పూర్వ విభాగం", "en": "Bhakti-rasāmṛta-sindhu · Pūrva-vibhāga", "hi": "भक्तिरसामृतसिन्धु · पूर्व विभाग"})}</h2>
{L3({"te": "శ్రీల రూప గోస్వామి · శ్రీల విశ్వనాథ చక్రవర్తి ఠాకుర భక్తిసారప్రదర్శినీ వ్యాఖ్యతో", "en": "Śrīla Rūpa Gosvāmī · with the Bhakti-sāra-pradarśinī commentary of Śrīla Viśvanātha Cakravartī Ṭhākura", "hi": "श्रील रूप गोस्वामी · श्रील विश्वनाथ चक्रवर्ती ठाकुर की भक्तिसारप्रदर्शिनी टीका सहित"}, 'p', 'csub')}
{course_status('brs-purva-2026', 'brs/index.html#notes')}<p class="cmeta">తెలుగు · English</p><div class="cbtns">{btn('brs/lahari-1.html', READ)}<a class="btn ghost small" href="brs/index.html">{L3({"te": "కోర్సు పేజీ", "en": "Course page", "hi": "course पेज"})}</a></div>
<div class="cbtns chaps">{''.join(f'<a class="btn ghost small" href="brs/lahari-{n}.html">{L3({"te": f"{n}వ లహరి", "en": f"Laharī {n}", "hi": f"लहरी {n}"})}</a>' for n in range(1, 5))}</div></article>"""
    body = f"""<p class="eyebrow big">{L3({'en': 'COMMENTARIES', 'te': 'వ్యాఖ్యలు', 'hi': 'टीकाएँ'})}</p>
<h1 class="page-title">{L3({'en': 'Śāstra with the ācāryas’ commentaries', 'te': 'ఆచార్యుల వ్యాఖ్యలతో శాస్త్రం', 'hi': 'आचार्यों की टीकाओं सहित शास्त्र'})}</h1>
<p class="subtitle">{L3({'en': 'Read the texts verse by verse, with the commentary of our ācāryas – Sanskrit and translation.', 'te': 'మన ఆచార్యుల వ్యాఖ్యతో – సంస్కృతం, భావార్థంతో – గ్రంథాలను శ్లోకం వారీగా చదవండి.', 'hi': 'हमारे आचार्यों की टीका के साथ – संस्कृत और भावार्थ सहित – ग्रंथों को श्लोक-दर-श्लोक पढ़ें।'})}</p>
<div class="tcards">{bg}{brs}</div>"""
    return shell('Commentaries', 'Śāstra with the commentaries of our ācāryas, verse by verse', body, root='.', has_hi=True)

SITE = 'https://golokvani.com/'

def sitemap(out_root):
    """sitemap.xml + robots.txt, so Google finds every page (run after all pages are built)."""
    urls = []
    for dp, _, fs in os.walk(out_root):
        for f in sorted(fs):
            if f.endswith('.html') and f not in ('404.html', 'view.html', 'search.html'):
                rel = os.path.relpath(os.path.join(dp, f), out_root).replace(os.sep, '/')
                urls.append(SITE + ('' if rel == 'index.html' else rel))
    urls.sort(key=lambda u: (u.count('/'), u))
    clean = lambda u: u[:-10] if u.endswith('index.html') else (u[:-5] if u.endswith('.html') else u)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + ''.join(f'<url><loc>{html.escape(clean(u))}</loc></url>\n' for u in urls) + '</urlset>\n')
    open(os.path.join(out_root, 'sitemap.xml'), 'w', encoding='utf-8').write(xml)
    # one canonical address per page, so ?lang=te / ?lang=hi links count as the same page for Google
    for u in urls:
        rel = u[len(SITE):] or 'index.html'
        fp = os.path.join(out_root, rel)
        t = open(fp, encoding='utf-8').read()
        if 'rel="canonical"' not in t:
            open(fp, 'w', encoding='utf-8').write(t.replace('</head>', f'<link rel="canonical" href="{clean(u)}">\n</head>', 1))
    # short links for channel descriptions: golokvani.com/te and golokvani.com/hi open the site in that language
    for lg in ('te', 'hi'):
        os.makedirs(os.path.join(out_root, lg), exist_ok=True)
        open(os.path.join(out_root, lg, 'index.html'), 'w', encoding='utf-8').write(
            f'<!doctype html><html><head><meta charset="utf-8"><meta name="robots" content="noindex">'
            f'<link rel="canonical" href="{SITE}"><meta http-equiv="refresh" content="0; url=../index.html?lang={lg}">'
            f'<script>location.replace("../index.html?lang={lg}")</script><title>Golok Vani</title></head>'
            f'<body><a href="../index.html?lang={lg}">Golok Vani</a></body></html>')
    open(os.path.join(out_root, 'robots.txt'), 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n')

if __name__ == '__main__':
    main(*sys.argv[1:3]); site_pages(*(sys.argv[2:3] or ['public']))   # test one course: python3 tools/build_site.py brs-purva /tmp/out
