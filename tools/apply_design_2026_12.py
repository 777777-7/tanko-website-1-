"""Move every page in docs/ to the December 2026 design (assets/css/main.css). Safe to re-run.

  python tools/apply_design_2026_12.py --dry    count only
  python tools/apply_design_2026_12.py          write

Changes the shell and decoration only. Titles, descriptions, URLs, JSON-LD and body copy are untouched.
- one stylesheet and one font family in <head>
- phone menu lists the product categories (it only had "View all")
- homepages: slider becomes a lead tile plus three smaller ones; the carousel that repeated the
  category grid, slide counters, chapter numbers and capital-letter labels are removed
"""
import glob, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
DRY = "--dry" in sys.argv
VER = "202612220900"
FONT = "https://fonts.googleapis.com/css2?family=Public+Sans:wght@400;500;600;700&display=swap"


def head(t):
    t = re.sub(r'/assets/css/(?:site|main)\.css\?v=\d+', f'/assets/css/main.css?v={VER}', t)
    if 'Public+Sans:wght@400;500;600;700' in t and 'rel="preload" as="style"' in t:
        return t
    t = re.sub(r'[ \t]*<link rel="preload" as="style" href="https://fonts\.googleapis[^>]*>\n?', '', t)
    pre = f'<link rel="preload" as="style" href="{FONT}" onload="this.rel=\'stylesheet\'">'
    return re.sub(r'<noscript><link rel="stylesheet" href="https://fonts\.googleapis[^>]*></noscript>',
                  lambda m: f'{pre}\n<noscript><link rel="stylesheet" href="{FONT}"></noscript>', t)


def phone_menu(t):
    items = re.findall(r'<a class="mega-item"[^>]*href="([^"]+)"[^>]*>\s*<span class="mi-name">(.*?)</span>', t, re.S)
    if not items:
        return t
    links = "".join(f'<a href="{u}">{n.strip()}</a>' for u, n in items)
    # the first group in the phone menu is Products; add the categories once
    return re.sub(r'(<li class="mob-group">\s*<a href="[^"]*products/" class="grp-link">.*?<div class="subgrp">\s*)(<a href="[^"]*products/"><strong>.*?</a>)(\s*</div>)',
                  lambda m: m[1] + links + m[2] + m[3], t, count=1, flags=re.S)


def home_new_ranges(t):
    """New ranges sat between </main> and the footer; they belong straight after the featured models."""
    if t.find('<!-- new-from-tanko -->') < t.find('</main>') or 'id="featured"' not in t:
        return t
    m = re.search(r'\s*<!-- new-from-tanko --><section class="section">(.*?)</section>(?:\s*<!-- /new-from-tanko -->)?', t, re.S)
    t = t.replace(m[0], '', 1)
    cut = t.index('</section>', t.index('id="featured"')) + len('</section>')
    return t[:cut] + '\n\n<!-- new-from-tanko --><section class="v4-section">' + m[1] + '</section><!-- /new-from-tanko -->' + t[cut:]


def home(t):
    if 'class="tkc-row"' not in t:
        return t
    t = re.sub(r'<style>body\.home-v4 picture\{display:contents\}</style>\n?', '', t)
    t = re.sub(r'\s*<style>\s*\.tkc-row\{.*?</style>', '', t, flags=re.S)
    t = re.sub(r'\s*<section class="tkc-row".*?</section>', '', t, flags=re.S)
    t = re.sub(r"\s*<script>\s*\(function\(\)\{\s*var track=document\.querySelector\('\.tkc-track'\);.*?</script>", '', t, flags=re.S)
    t = re.sub(r'\s*<nav class="v4-hero-ticks".*?</nav>', '', t, flags=re.S)
    t = re.sub(r'\s*<figcaption class="v4-hero-caption">.*?</figcaption>', '', t, flags=re.S)
    t = re.sub(r'\s*<p class="v4-eyebrow">.*?</p>', '', t, flags=re.S)
    t = re.sub(r'\s*<span class="(?:v4-chapter|v4-kicker|v4-cat-num|v4-ind-num|v4-feat-hairline|v4-trust-k)[^"]*">.*?</span>(?=\s)', '', t, flags=re.S)
    t = re.sub(r'\s*<span class="v4-(?:cat|feat)-more">.*?</span>', '', t, flags=re.S)
    parts = re.split(r'(?=<article class="v4-slide)', t)
    for i, p in enumerate(parts[2:], 2):          # slides 2-4 repeated the logo, paragraph and first button of slide 1
        a, end, rest = p.partition('</article>')
        a = re.sub(r'\s*<img[^>]*v4-hero-tanko-logo[^>]*>', '', a)
        a = re.sub(r'\s*<p class="v4-hero-sub">.*?</p>', '', a, flags=re.S)
        a = re.sub(r'\s*<a class="v4-btn v4-btn-primary".*?</a>', '', a, flags=re.S)
        parts[i] = a + end + rest
    t = "".join(parts)
    t = t.replace('v4-slide is-active', 'v4-slide').replace(' id="hero-track"', '')
    t = re.sub(r'(<a class="v4-btn[^>]*>[^<]*?)(?:&nbsp;|\s)*→', r'\1', t)
    t = re.sub(r'(<div class="v4-ind-links">)(.*?)(</div>)', lambda m: m[1] + re.sub(r'(?:&nbsp;|\s)*[—→]</a>', '</a>', m[2]) + m[3], t, flags=re.S)
    t = re.sub(r'(v4-hero-tanko-logo"[^>]*?) loading="lazy"', r'\1', t)
    cta = re.search(r'<a class="v4-btn v4-btn-primary" href="([^"]*)">([^<]*)</a>', t)
    tile = f'<li class="v4-cat v4-cat-ask"><a href="{cta[1]}">{cta[2].strip()}<span aria-hidden="true">→</span></a></li>\n '
    return re.sub(r'(<ul class="v4-cats".*?)(</ul>)', lambda m: m[1] + tile + m[2], t, count=1, flags=re.S)


n = 0
for f in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True):
    s = open(f, encoding="utf-8", newline="").read()
    t = head(s)
    if t != s and s.count("mega-item") and 'main.css?v=' not in s:
        t = phone_menu(t)
    t = home_new_ranges(home(t)).replace('Ã—</button>', '×</button>')   # close buttons were mis-encoded
    t = re.sub(r'(<h1 class="v4-hero-h">)(.*?)(</h1>)',
               lambda m: m[1] + re.sub(r'<br>\s*', '' if re.search('[\u4e00-\u9fff]', m[2]) else ' ', m[2]).replace('柜—', '柜 —') + m[3], t)
    if t != s:
        n += 1
        if not DRY:
            open(f, "w", encoding="utf-8", newline="").write(t)
print("pages", n, "(dry)" if DRY else "")
