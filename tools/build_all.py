"""Build the whole website into public/.

This is the ONLY command needed:   python3 tools/build_all.py
Cloudflare runs it automatically on every upload to GitHub (Build command in the Worker settings).

It builds every course folder content/<name>/ whose book.json says "publish": true,
then the shared pages (home, courses, about, connect, search, 404).
"""
import os, shutil, sys, time
here = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.dirname(here))            # always work from the repository root
sys.path.insert(0, here)
import build_site

OUT = 'public'
t0 = time.time()
if os.path.exists(OUT):
    shutil.rmtree(OUT)
published = [k for k, b in build_site.BOOKS.items() if b['publish']]
skipped = [k for k, b in build_site.BOOKS.items() if not b['publish']]
for book in published:
    build_site.main(book, OUT)
build_site.site_pages(OUT, [build_site.BOOKS[b]['slug'] for b in published])
print(f'Built {len(published)} course(s): {", ".join(published) or "-"}' + (f' · not published: {", ".join(skipped)}' if skipped else ''))
print(f'Done in {time.time() - t0:.1f}s → {OUT}/')
