# -*- coding: utf-8 -*-
"""Puts the Workshop look (Dec 2026) into docs/. Safe to run again after editing the look.
Edit design/theme-directions-2026-12/workshop/theme.src.css, run build_theme.py there, then: python tools/apply_workshop.py <new version number>
It changes the style file, the font address, the ?v= number and one picture preload on the three home pages. No wording, link or page structure is touched."""
import glob, os, re, shutil, sys
from multiprocessing import Pool
V = sys.argv[1]; SRC = 'design/theme-directions-2026-12/workshop/'; PICS = ('room-blue', 'room-white', 'room-phone', 'wall', 'wall-only')
OLD = 'family=Geist:wght@400;500;600&display=swap'; NEW = 'family=Sofia+Sans+Extra+Condensed:wght@800&family=Sofia+Sans:wght@400;500;600;700&display=swap'
PRE = '<link rel="preload" as="image" href="/assets/theme/room-blue.webp" media="(min-width: 720px)" fetchpriority="high"><link rel="preload" as="image" href="/assets/theme/room-phone.webp" media="(max-width: 719px)" fetchpriority="high">'
A, Z = '/* ===== Workshop look: start (made by tools/apply_workshop.py, edit theme.src.css) ===== */', '/* ===== Workshop look: end ===== */'

def page(f):
    t = o = open(f, encoding='utf-8', newline='').read()
    t = t.replace(OLD, NEW); t = re.sub(r'main\.css\?v=\d+', 'main.css?v=' + V, t)
    if f.replace('\\', '/') in ('docs/index.html', 'docs/ms/index.html', 'docs/zh/index.html') and '/assets/theme/room-blue.webp' not in t:
        m = re.search(r'<link rel="stylesheet" href="/assets/css/main\.css[^>]*>', t); t = t[:m.start()] + PRE + '\n' + t[m.start():]
    if t != o: open(f, 'w', encoding='utf-8', newline='').write(t)
    return t != o

if __name__ == '__main__':
    os.makedirs('docs/assets/theme', exist_ok=True)
    for p in PICS: shutil.copyfile(SRC + p + '.webp', 'docs/assets/theme/' + p + '.webp')
    css = open('docs/assets/css/main.css', encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in css else '\n'
    look = re.sub(r'url\(([\w-]+\.webp)\)', r'url(/assets/theme/\1)', open(SRC + 'theme.css', encoding='utf-8').read())
    css = css.split(A)[0].rstrip() + '\n\n' + A + '\n' + look.rstrip() + '\n' + Z + '\n'
    open('docs/assets/css/main.css', 'w', encoding='utf-8', newline='').write(css.replace('\r\n', '\n').replace('\n', nl))
    with Pool() as pool: n = sum(pool.map(page, glob.glob('docs/**/*.html', recursive=True), 40))
    print('pages changed', n, 'style file', len(css))
