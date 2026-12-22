# -*- coding: utf-8 -*-
"""December 2026 line-up design. Rebuilds the layout of every English and Malay page from the pages before it.

  git archive 12ceaa50ee docs | tar -x -C <folder>        # the pages before this design
  python tools/build_lineup.py <folder> [path filter]      # writes docs/

Titles, descriptions, canonicals, hreflang, JSON-LD and H1 wording are copied untouched. Text moves or folds; no sentence is changed, added or deleted.
Chinese pages: run the zh pipeline afterwards (build_lang, add_lang_picker, chrome_zh)."""
import glob, html, json, os, re, sys, urllib.parse
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lineup_data import RANGES, LINEUP, KINDS, UI

VER = '202612231200'
FONT = 'https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&display=swap'
WA = 'https://wa.me/601158419886?text='
WA_ICON = '<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M12 2a9.9 9.9 0 0 0-8.5 15L2 22l5.2-1.4A10 10 0 1 0 12 2Zm0 18.2a8.200 8.200 0 0 1-4.200-1.150l-.300-.180-3.100.820.830-3-.200-.310A8.200 8.200 0 1 1 12 20.200Zm4.500-6.100c-.250-.130-1.460-.720-1.690-.800-.220-.080-.390-.130-.550.120-.160.250-.630.800-.780.970-.140.160-.290.180-.530.060a6.700 6.700 0 0 1-3.350-2.930c-.250-.440.250-.400.720-1.350.080-.160.040-.300-.020-.420l-.760-1.820c-.200-.480-.400-.410-.550-.420h-.470a.900.900 0 0 0-.650.300 2.750 2.750 0 0 0-.860 2.050c0 1.200.880 2.370 1 2.530.120.170 1.730 2.640 4.190 3.700 1.560.670 2.170.730 2.950.610.470-.070 1.460-.600 1.660-1.170.210-.580.210-1.070.150-1.170-.060-.110-.220-.170-.470-.290Z"/></svg>'
BY_URL = {}
for k, r in RANGES.items():
    BY_URL['/%s/' % k] = BY_URL['/%s/' % r] = k
KIND_BY_URL = {u: (rk, pic) for rk, xs in KINDS.items() for u, pic in xs}
TOP_GUIDES = ['how-to-choose-a-workbench-malaysia', 'tool-trolley-vs-tool-chest-vs-tool-cabinet-malaysia', 'steel-locker-buying-guide-malaysia', 'cnc-tool-storage-management-malaysia',
              'metal-pegboard-malaysia', 'modular-workstations-5s-workplace-organisation-malaysia', 'warehouse-racking-mould-rack-shelving-malaysia', 'esd-anti-static-workbench-malaysia',
              'tanko-workbench-pricing-quote-guide-malaysia', 'new-factory-storage-fit-out-checklist-malaysia']
BASE = SIZES = PRICES = None


def esc(s): return html.escape(s, quote=True).replace('&#x27;', '&#39;')
def text(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()
def plain(s): return re.sub(r' style="[^"]*"', '', s)
def first(rx, s, d=''):
    m = re.search(rx, s, re.S)
    return (m[1] if m.lastindex else m[0]) if m else d


def img(key, alt, sizes, eager=False, cls=''):
    (w, h), (sw, _) = SIZES[key], SIZES[key + '-s']
    return ('<img%s src="/assets/range/%s.webp" srcset="/assets/range/%s-s.webp %dw, /assets/range/%s.webp %dw" sizes="%s" width="%d" height="%d" alt="%s" %s decoding="async">'
            % (cls and ' class="%s"' % cls, key, key, sw, key, w, sizes, w, h, esc(alt), 'fetchpriority="high"' if eager else 'loading="lazy"'))


def wa_link(name, lang, label, cls='btn'):
    msg = ("Hai Primaxs, saya berminat dengan %s. Boleh beri sebut harga?" if lang else "Hi Primaxs, I'm interested in %s. Could you send me a quotation?") % (name or ('produk Tanko' if lang else 'Tanko storage products'))
    return '<a class="%s" data-wa="%s" href="%s" target="_blank" rel="noopener">%s%s</a>' % (cls, esc(name), WA + urllib.parse.quote(msg), WA_ICON, label)


def h1_split(h, last=False):
    """Same words, two sizes: the name large, the qualifier after the dash small."""
    m = re.search(r'(<h1[^>]*>)(.*?)(</h1>)', h, re.S)
    if not m or ' — ' not in m[2]: return h
    a, b = (m[2].rsplit if last else m[2].split)(' — ', 1)
    return h.replace(m[0], '%s%s<span class="h-dash"> — </span><span class="h-sub">%s</span>%s' % (m[1], a.strip(), b.strip(), m[3]), 1)


def fold(title, body, cls=''):
    return '<details class="fold%s"><summary><h2>%s</h2></summary><div class="fold-body">%s</div></details>\n' % (cls and ' ' + cls, title, body)


# ---------------------------------------------------------------- header, closing band
def header(t, lang, path):
    h = first(r'<header class="site-header">.*?</header>', t)
    if not h: return t
    lab = lambda rx, d: first(rx, h, d).strip()
    nav = first(r'<ul class="nav-list">.*?</nav>', h)
    # 72 range and type pages had an empty product menu: every page takes the list from its homepage
    en = lab(r'<a href="/products/" class="nav-toggle"[^>]*>(.*?)<span', '') == 'Products'       # most Malay pages carry the English menu
    home_nav = open(os.path.join(BASE, 'index.html' if en else 'ms/index.html'), encoding='utf8').read()
    mega = re.findall(r'<a class="mega-item"[^>]*href="([^"]+)"[^>]*>\s*<span class="mi-name">(.*?)</span>', home_nav, re.S)
    assert len(mega) == 11
    order = list(RANGES)
    mega.sort(key=lambda m: order.index(BY_URL[m[0]]))
    drops = re.findall(r'<div class="dropdown" role="menu" aria-label="Guides[^>]*>(.*?)</div>', nav, re.S)[0]
    guides, places = re.split(r'<hr[^>]*>', drops)
    links = lambda s: re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>', s, re.S)
    gl = {u: n for u, n in links(guides)}
    gl.setdefault('/guides/steel-locker-buying-guide-malaysia/', 'Steel Lockers Guide')   # three locker guides swap this link for their own
    top = [('/guides/%s/' % g, gl['/guides/%s/' % g]) for g in TOP_GUIDES]
    pl = links(places)
    cut = [i for i, (u, _) in enumerate(pl) if u == '/industries/'][0]
    li = lambda u, n: '<a href="%s" role="menuitem">%s</a>' % (u, re.sub(r'</?strong>', '', n))
    cur = lambda *us: ' aria-current="true"' if any(path == u or (u != '/' and path.startswith(u)) for u in us) else ''
    prod = [u for u, _ in mega]
    head = '''<header class="site-header">
<div class="container">
<a class="brand" href="/"><img src="/assets/primaxs-logo-header.png" alt="Primaxs Marketing" class="brand-logo-primax" width="189" height="108" decoding="async"><span class="sr-only">Primaxs Marketing (M) Sdn Bhd</span></a>
<nav class="nav" aria-label="Primary">
<ul class="nav-list">
<li class="has-mega"><a href="/products/" class="nav-toggle" aria-haspopup="true"%s>%s<span class="caret"></span></a>
<div class="mega" role="menu" aria-label="Product categories"><div class="mega-grid">
%s
<a class="mega-item mega-all" role="menuitem" href="/products/"><span class="mi-name">%s</span></a>
</div></div></li>
<li><a href="/guides/" class="nav-toggle" aria-haspopup="true"%s>%s<span class="caret"></span></a>
<div class="dropdown" role="menu" aria-label="Guides and resources">%s%s</div></li>
<li><a href="/industries/" class="nav-toggle" aria-haspopup="true"%s>%s<span class="caret"></span></a>
<div class="dropdown dropdown-2" role="menu" aria-label="Industries and locations"><div>%s</div><div>%s</div></div></li>
<li><a href="/download/"%s>%s</a></li>
<li><a href="/about/"%s>%s</a></li>
<li><a href="/contact/"%s>%s</a></li>
<li class="nav-search-li">%s</li>
<li class="nav-list-link"><a href="/enquiry/" class="nav-icon" title="%s"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.800" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6h11M9 12h11M9 18h11M4.500 6h.010M4.500 12h.010M4.500 18h.010"/></svg><span class="sr-only">%s</span></a></li>
%s
<li class="nav-wa">%s</li>
</ul>
</nav>
''' % (cur('/products/', *prod), lab(r'<a href="/products/" class="nav-toggle"[^>]*>(.*?)<span', 'Products'),
       '\n'.join('<a class="mega-item" role="menuitem" href="%s">%s<span class="mi-name">%s</span></a>' % (u, img(BY_URL[u], '', '120px'), n.strip()) for u, n in mega),
       lab(r'class="mega-foot"><a[^>]*>(.*?)</a>', 'View all'),
       cur('/guides/'), lab(r'<a href="/guides/" class="nav-toggle"[^>]*>(.*?)<span', 'Guides'), ''.join(li(*x) for x in top), li('/guides/', gl['/guides/']).replace('<a ', '<a class="dd-all" '),
       cur('/industries/', '/locations/'), 'Industries' if en else 'Industri',
       li(*pl[cut]).replace('<a ', '<a class="dd-h" ') + ''.join(li(*x) for x in pl[cut + 1:]), li(*pl[0]).replace('<a ', '<a class="dd-h" ') + ''.join(li(*x) for x in pl[1:cut]),
       cur('/download/'), lab(r'<li><a href="/download/">(.*?)</a>', 'Download'), cur('/about/'), lab(r'<li><a href="/about/">(.*?)</a>', 'About Us'),
       cur('/contact/'), lab(r'<li><a href="/contact/">(.*?)</a>', 'Contact Us'), first(r'<button type="button" id="nav-search-btn".*?</button>', nav),
       lab(r'<a href="/enquiry/" class="btn"[^>]*>(.*?)</a>', 'Basket &amp; Send List'), lab(r'<a href="/enquiry/" class="btn"[^>]*>(.*?)</a>', 'Basket &amp; Send List'),
       first(r'<li class="lang-pick">.*?</li>', nav), wa_link('', lang, UI['wa'][lang], 'btn btn-sm'))
    tail = h[h.index('</nav>', h.index('class="nav-list"')) + 6:]          # phone search button and menu stay as they are
    tail = tail.replace('<summary aria-label="Open menu">&#9776;</summary>', '<summary aria-label="Open menu"><span class="burger" aria-hidden="true"></span></summary>')
    return t.replace(h, head + tail.lstrip(), 1)


def closing(t, lang):
    m = re.search(r'<section class="cta-band"[^>]*>(.*?)</section>', t, re.S)
    if not m: return t
    fig = first(r'<figure.*?</figure>', m[1])
    if fig:                                       # 25 guides had their photo inside the closing band: back into the article, before the middle heading
        hs = [x.start() for x in re.finditer(r'<h2\b', t[:t.index('</article>')])]
        at = hs[len(hs) // 2]
        t = t[:at] + fig + '\n' + t[at:].replace(fig, '', 1)
        m = re.search(r'<section class="cta-band"[^>]*>(.*?)</section>', t, re.S)
    b = m[1]
    q, c = first(r'<a class="btn" href="/enquiry/">(.*?)</a>', b), first(r'<a class="btn btn-outline"[^>]*href="/contact/">(.*?)</a>', b)
    new = '<section class="cta-band" aria-labelledby="cta-h">\n%s\n%s\n<div class="cta-actions">%s<a class="btn btn-ghost" href="/enquiry/">%s</a></div>\n<p class="cta-alt"><a href="/contact/">%s</a></p>\n</section>' % (
        first(r'<h2 id="cta-h">.*?</h2>', b), plain(first(r'<p(?: [^>]*)?>.*?</p>', b[b.index('id="cta-h"'):])), wa_link('', lang, UI['wa'][lang]), q, c)
    return t.replace(m[0], new, 1)


def shell(t, lang, path):
    t = re.sub(r'/assets/css/main\.css\?v=\d+', '/assets/css/main.css?v=' + VER, t)
    t = re.sub(r'https://fonts\.googleapis\.com/css2\?family=[^"\']+', FONT, t)
    t = re.sub(r'(/assets/js/(?:wa_float|analytics|picker)\.js)\?v=\d+', r'\1?v=' + VER, t)
    t = t.replace('<script src="/assets/js/basket.js', '<script src="/assets/js/site.js?v=%s" defer></script>\n<script src="/assets/js/basket.js' % VER, 1)
    t = re.sub(r'(  if\(seen\) return;[^\n]*\n)', lambda m: m[1] +
               "  var here=document.documentElement.lang.slice(0,2), want=(navigator.language||'').slice(0,2).toLowerCase();\n"
               "  if(want===here||!{en:1,ms:1,zh:1}[want]) return;   // only offer a language the browser asks for\n", t, count=1)
    return closing(header(t, lang, path), lang)


# ---------------------------------------------------------------- home
def home(t, lang):
    a, b = t.index('<main id="main-content">'), t.index('<section class="cta-band"')
    m = t[a:b]
    href = lambda k: '/%s/' % (RANGES[k] if lang else k)
    h2 = lambda s: first(r'<h2[^>]*>(.*?)</h2>', s).strip()
    sec = {i: first(r'<section[^>]*id="%s">(.*?)</section>' % i, m) for i in ('categories', 'featured', 'malaysia-guide', 'faq')}
    alts, name, desc = {}, {}, {}
    for h, body in re.findall(r'<li class="v4-cat">\s*<a href="([^"]+)">(.*?)</a>', m, re.S):
        k = BY_URL[h]
        alts[k], name[k], desc[k] = html.unescape(first(r'alt="([^"]*)"', body)), first(r'<h3[^>]*>(.*?)</h3>', body), first(r'<p class="v4-cat-desc">(.*?)</p>', body)
    head = lambda h, p='': '<div class="block-head"><h2>%s</h2>%s</div>' % (h, p and '<p>%s</p>' % p)
    wrap = lambda body, attr='': '<section class="block"%s>\n<div class="container">\n%s\n</div>\n</section>\n' % (attr, body)

    o = ['<main id="main-content">\n<section class="lineup" aria-labelledby="home-h">\n<div class="lineup-copy">\n<h1 id="home-h">%s</h1>\n<p class="lineup-display">%s</p>\n<p class="lineup-sub">%s</p>\n</div>\n<ul class="lineup-row" role="list">'
         % (first(r'<h1[^>]*>(.*?)</h1>', m).strip(), first(r'v4-hero-tagline">(.*?)</p>', m), first(r'v4-hero-sub">(.*?)</p>', m))]
    for i, (k, mm) in enumerate(LINEUP):
        o.append('<li style="--mm:%d;--i:%d"><a href="%s">%s<span>%s</span></a></li>' % (mm, i, href(k), img(k, alts[k], '(max-width: 899px) 220px, 300px', eager=True), name[k]))
    o.append('</ul>\n</section>\n')

    o.append(wrap('%s\n<ul class="tiles" role="list">%s</ul>' % (head(h2(sec['categories'])), '\n'.join(
        '<li class="tile%s"><a href="%s"><h3>%s</h3><p>%s</p><div class="tile-img">%s</div></a></li>' % (' tile-big' if i < 2 else '', href(k), name[k], desc[k],
            img(k, alts[k], '(max-width: 719px) %s, %s' % (('88vw', '600px') if i < 2 else ('42vw', '400px')))) for i, k in enumerate(RANGES))), ' id="range"'))

    slides = re.findall(r'<article class="v4-slide"[^>]*>(.*?)</article>', m, re.S)[1:]
    pics = {'workbench': 'wb-heavy-duty', 'cnc-tool': 'cn-cnc-tool-cabinet', 'workstation': 'ws-classic'}
    o.append(wrap('<ul class="leads" role="list">%s</ul>' % '\n'.join(
        '<li><a href="%s"><h2>%s</h2><span class="more">%s</span>%s</a></li>' % (first(r'href="([^"]+)"', x), h2(x), first(r'<a [^>]*>(.*?)</a>', x),
            img(pics[BY_URL[first(r'href="([^"]+)"', x)]], html.unescape(first(r'alt="([^"]*)"', x)), '(max-width: 719px) 80vw, 400px')) for x in slides)))

    cards = re.findall(r'<li class="v4-feat-card">(.*?)</li>', m, re.S)
    o.append('<section class="block block-shelf" id="featured">\n<div class="container"><div class="block-head"><h2>%s</h2><div class="shelf-nav"><button type="button" data-shelf="-1" aria-label="Previous products"></button><button type="button" data-shelf="1" aria-label="More products"></button></div></div></div>\n<ul class="shelf" role="list" tabindex="0" aria-label="%s">' % (h2(sec['featured']), text(h2(sec['featured']).replace('<br>', ' '))))
    for c in cards:
        pic = re.sub(r'sizes="[^"]*"', 'sizes="280px"', first(r'<picture>.*?</picture>', c) or first(r'<img[^>]*>', c))
        tags = re.findall(r'<span class="v4-badge[^>]*>(.*?)</span>', c)
        o.append('<li><a href="%s"><div class="shelf-img">%s</div><h3>%s</h3><p>%s</p><p>%s</p>%s</a></li>' % (first(r'href="([^"]+)"', c), pic, first(r'v4-feat-name">(.*?)</h3>', c), first(r'v4-feat-sku">(.*?)</span>', c),
                 first(r'v4-feat-dim">(.*?)</p>', c), tags and '<p class="tags">%s</p>' % ''.join('<span>%s</span>' % x for x in tags) or ''))
    o.append('</ul>\n</section>\n')

    new = first(r'<!-- new-from-tanko -->.*?</section>', t)
    ul = re.sub(r'sizes="[^"]*"', 'sizes="(max-width: 700px) 45vw, 300px"', first(r'<ul class="fam-grid">.*?</ul>', new))
    o.append(wrap('%s\n%s\n%s' % (head(h2(new), first(r'</h2>\s*<p[^>]*>(.*?)</p>', new)), ul.replace('fam-grid', 'fam-grid fam-grid-4'), plain(first(r'</ul>\s*(<p[^>]*>.*?</p>)', new)).replace('<p>', '<p class="shelf-note">'))))

    ind = re.findall(r'<li class="v4-ind-row">(.*?)</li>', m, re.S)
    o.append(wrap('%s\n<ul class="uses" role="list">%s</ul>' % (head(h2(m[m.rindex('<section', 0, m.index('v4-ind-row')):])), '\n'.join('<li><h3>%s</h3><p>%s</p><p class="uses-links">%s</p></li>' % (
        first(r'v4-ind-name">(.*?)</h3>', x), first(r'v4-ind-desc">(.*?)</p>', x), ' '.join(y.strip() for y in re.findall(r'<a .*?</a>', first(r'v4-ind-links">(.*?)</div>', x), re.S))) for x in ind))))

    send = first(r'<section class="v4-cta">(.*?)</section>', m)
    o.append(wrap('<div class="send"><h2>%s</h2><a class="btn" href="/enquiry/">%s</a></div>' % (h2(send), first(r'<a [^>]*>(.*?)</a>', send))))

    why = first(r'<div class="v4-why-copy">(.*?)</div>', m)
    trust = re.findall(r'<div class="v4-trust-item">\s*<strong>(.*?)</strong>\s*<span>(.*?)</span>', m, re.S)
    stats = re.findall(r'v4-stat-n">(.*?)</span>\s*<span class="v4-stat-l">(.*?)</span>', m, re.S)
    o.append(wrap('<div class="why">\n<div class="why-copy"><h2>%s</h2>%s<p>%s</p></div>\n<ul class="why-list" role="list">%s</ul>\n</div>\n<ul class="stats" role="list">%s</ul>' % (
        h2(why), first(r'<p>.*?</p>', why), re.sub(r'class="[^"]*"', 'class="more"', first(r'<a .*?</a>', why)),
        '\n'.join('<li><h3>%s</h3><p>%s</p></li>' % x for x in trust), '\n'.join('<li><b>%s</b> <span>%s</span></li>' % x for x in stats))))

    o.append(wrap('%s\n<div class="prose prose-cols">%s</div>' % (head(h2(sec['malaysia-guide'])), plain(first(r'<div class="v4-guide-content"[^>]*>(.*?)</div>', sec['malaysia-guide']))), ' id="malaysia-guide"'))
    items = re.findall(r'<details[^>]*>.*?</details>', sec['faq'], re.S)
    o.append(wrap('%s\n<div class="folds">\n%s\n</div>' % (head(h2(sec['faq'])), '\n'.join(plain(x) for x in items)), ' id="faq"') + '</main>')
    n = (len(slides), len(cards), new.count('fam-card"'), len(ind), len(trust), len(stats), len(alts), len(items))
    assert n[:7] == (3, 8, 4, 6, 4, 4, 11) and n[7] >= 7, n
    return t[:a] + '\n'.join(o) + t[b:]


# ---------------------------------------------------------------- range and type pages
def card_names(ul):
    """'Heavy Duty Workbench — Drawers': the family small, the kind large."""
    def one(m):
        n = m[2].strip()
        if ' — ' not in n: return m[0]
        a, b = n.rsplit(' — ', 1)
        return '%s<span class="n-base">%s<span class="h-dash"> — </span></span>%s%s' % (m[1], a, b, m[3])
    return re.sub(r'(<div class="name">)(.*?)(</div>)', one, ul, flags=re.S)


def inner(sec):
    s = first(r'<div class="container">(.*)</div>\s*</section>', sec)
    return s or first(r'<section[^>]*>(.*)</section>', sec)


def sort_sections(region):
    r = dict(models=[], folds=[], photos='', faq=('', ''), note='')
    for sec in re.findall(r'<section\b.*?</section>', region, re.S):
        s = inner(sec)
        hs = re.findall(r'<h2[^>]*>(.*?)</h2>', s, re.S)
        if 'fam-grid' in s:
            r['models'] += re.findall(r'<h2[^>]*>(.*?)</h2>\s*(<ul class="fam-grid">.*?</ul>)', s, re.S)
            left = re.sub(r'<h2[^>]*>.*?</h2>\s*<ul class="fam-grid">.*?</ul>', '', s, flags=re.S)
            if text(left): r['folds'].insert(0, ('', left))
        elif not hs:
            if 'callout' in s and not text(re.sub(r'<div class="callout">.*?</div>', '', s, flags=re.S)): r['note'] = plain(first(r'<div class="callout">(.*?)</div>', s))
            elif text(s): r['folds'].append(('', s))
        elif len(hs) == 1 and ('class="faq"' in s or s.count('<details') > 2):
            r['faq'] = (hs[0], '\n'.join(plain(x) for x in re.findall(r'<details.*?</details>', s, re.S)))
        else:
            parts = re.split(r'(?=<h2\b)', s)
            lead = parts[0]
            for p in parts[1:]:
                h, body = first(r'<h2[^>]*>(.*?)</h2>', p), re.sub(r'^<h2[^>]*>.*?</h2>', '', p, flags=re.S)
                if body.count('<details') > 2:
                    r['faq'] = (h, '\n'.join(plain(x) for x in re.findall(r'<details.*?</details>', body, re.S)))
                    continue
                if '<figure' in body and 'guide-card' not in body and '<table' not in body:
                    r['photos'] = '<section class="block">\n<div class="container">\n<div class="block-head"><h2>%s</h2></div>\n<div class="photo-row">%s</div>\n</div>\n</section>\n' % (h, '\n'.join(re.findall(r'<figure.*?</figure>', plain(body), re.S)))
                    if '<p' in re.sub(r'<figure.*?</figure>', '', body, flags=re.S): r['folds'].append((h, re.sub(r'<figure.*?</figure>', '', plain(body), flags=re.S)))
                else:
                    depth = body.count('</div>') - len(re.findall(r'<div\b', body))   # wrapper closings that belonged to the section
                    for _ in range(max(depth, 0)): body = re.sub(r'(.*)</div>', r'\1', body, count=1, flags=re.S)
                    if lead.strip() and re.search(r'<div', lead): body, lead = lead + body + '</div>' * max(0, len(re.findall(r'<div\b', lead)) - lead.count('</div>')), ''
                    r['folds'].append((h, body))
    return r


def fold_list(r, prose=''):
    """Text without a heading stays open; every section with a heading folds under that heading."""
    prose += ''.join(plain(b) for h, b in r['folds'] if not h) + (r['note'] and '<div class="callout">%s</div>' % r['note'])
    folds = ''.join(fold(h, b) for h, b in r['folds'] if h)
    return (prose and '<section class="block">\n<div class="container">\n<div class="prose prose-cols">%s</div>\n</div>\n</section>\n' % prose) + (
        folds and '<section class="block">\n<div class="container">\n<div class="folds">\n%s</div>\n</div>\n</section>\n' % folds)


def faq_block(r):
    h, items = r['faq']
    return '<section class="block">\n<div class="container">\n<div class="block-head"><h2>%s</h2></div>\n<div class="folds">\n%s\n</div>\n</div>\n</section>\n' % (h, items) if items else ''


def page_parts(t):
    a, b = t.index('<main id="main-content">'), t.index('<section class="cta-band"')
    reg = t[a:b]
    return a, b, reg, first(r'<nav class="crumbs.*?</nav>', reg), first(r'<h1[^>]*>.*?</h1>', reg), first(r'<div class="page-head[^>]*>(.*?)</div>\s*(?:<nav|</div>)', reg)


def pill_names(key):
    """link -> the name the old category buttons used"""
    s = open(os.path.join(BASE, key, 'index.html'), encoding='utf8').read()
    return {u: n.strip() for u, n in re.findall(r'<a href="([^"]+)" class="subcol-pill[^>]*>(.*?)</a>', s, re.S)}


def range_page(t, lang, key):
    a, b, reg, crumbs, h1, ph = page_parts(t)
    r, names = sort_sections(reg), pill_names(key)
    lede = ''.join(plain(x) for x in re.findall(r'<p class="page-(?:lede|sub)"[^>]*>.*?</p>', ph, re.S)).replace('page-lede', 'range-lede').replace('page-sub', 'range-lede')
    prose = ''.join(re.findall(r'<div class="(?:hub-narrative|cat-body-copy)[^>]*>(.*?)</div>', reg, re.S))      # the Malay pages keep their buying advice here
    switch = plain(first(r'<p class="lang-switch"[^>]*>.*?</p>', ph))
    o = ['<main id="main-content">\n<div class="container">%s\n<div class="range-head%s">%s%s</div>\n</div>\n' % (crumbs, ' range-head-w' if '-' in text(h1) else '', h1_split(h1), lede)]
    # big photos: one per kind, or one per model card where the range has no kinds
    pic, kinds, title = dict(KINDS[key]), [], ''
    if key in ('locker', 'household-items'):
        title, ul = r['models'][0]
        for c in re.findall(r'<li class="fam-card">(.*?)</li>', ul, re.S):
            u = first(r'href="([^"]+)"', c)
            kinds.append((u, pic.get(u) or KINDS[key][0][1], first(r'<div class="name">(.*?)</div>', c), '<p>%s</p>' % first(r'<div class="meta">(.*?)</div>', c)))
        if key == 'locker': assert {k[0] for k in kinds} == set(pic); kinds.sort(key=lambda k: list(pic).index(k[0]))
        elif not lang: title = '<a href="%s">%s</a>' % (KINDS[key][0][0], title)
        r['models'] = r['models'][1:]
    else:
        kinds = [(u, p, names[u], '') for u, p in KINDS[key]]
    o.append('<section class="kinds">\n<div class="container">\n%s<ul class="kind-grid k%d" role="list">' % (title and '<h2>%s</h2>\n' % title, len(kinds)))
    for i, (url, p, name, meta) in enumerate(kinds):
        o.append('<li><a href="%s"><div class="kind-img">%s</div><h3>%s</h3>%s</a></li>' % (url, img(p, text(name), '(max-width: 719px) 80vw, 560px', eager=i < 2), name, meta))
    o.append('</ul>\n</div>\n</section>\n')
    assert not [u for u in names if BY_URL.get(u) != key and u not in pic], (key, names)
    if r['models']:
        o.append('<section class="block">\n<div class="container">\n<div class="folds folds-models">\n')
        o += [fold(h, card_names(ul)) for h, ul in sorted(r['models'], key=lambda x: x[0] in ('Products', 'Produk'))]
        o.append('</div>\n</div>\n</section>\n')
    o += [fold_list(r, prose), r['photos'], faq_block(r)]
    if switch: o.append('<div class="container switch-row">%s</div>\n' % switch)
    return t[:a] + '\n'.join(o) + '</main>\n' + t[b:]


def type_page(t, lang, path):
    rk, pic = KIND_BY_URL[path]
    a, b, reg, crumbs, h1, ph = page_parts(t)
    r = sort_sections(reg)
    lede = plain(first(r'<p class="page-lede"[^>]*>.*?</p>', ph)).replace('page-lede', 'range-lede')
    subs = ''.join(plain(x) for x in re.findall(r'<p class="page-sub"[^>]*>.*?</p>', ph, re.S)).replace(' class="page-sub"', '')
    o = ['<main id="main-content">\n<div class="container">%s\n<div class="type-head"><div>%s%s</div><div class="type-img">%s</div></div>\n%s\n</div>\n' % (
        crumbs, h1_split(h1), lede, img(pic, text(h1).split(' — ')[0], '(max-width: 859px) 80vw, 560px', eager=True), first(r'<nav class="subcol-nav".*?</nav>', reg))]
    o.append('<section class="block block-models">\n<div class="container">\n%s\n</div>\n</section>\n' % '\n'.join('<div class="block-head"><h2>%s</h2></div>\n%s' % (h, card_names(ul)) for h, ul in r['models']))
    o += [fold_list(r, subs), r['photos'], faq_block(r)]
    return t[:a] + '\n'.join(o) + '</main>\n' + t[b:]


# ---------------------------------------------------------------- product pages
NOTE = UI['price_note'][0]       # the wording of the variant pages


def series_page(t, lang, path):
    m = re.search(r'(<script type="application/json" id="picker-data">)(.*?)(</script>)', t, re.S)
    d = json.loads(m[2])
    for v in d['variants']:
        p = PRICES.get('/' + (v.get('url') or '').strip('/') + '/')
        if p: v['price'] = p
    t = t.replace(m[0], m[1] + json.dumps(d, ensure_ascii=False) + m[3], 1)
    by = {}
    for v in d['variants']: by.setdefault(v['sku'], v)
    price = (by.get(d.get('defaultSku')) or d['variants'][0]).get('price')
    t = h1_split(t, last=True)
    fam = d.get('family', '')
    t = re.sub(r'(<div class="product-model">.*?</div>)', lambda x: x[1] + '\n        <div class="price" id="price"%s><strong id="price-val">%s</strong><span class="price-note">%s</span></div>' % ('' if price else ' hidden', price or '', NOTE), t, count=1, flags=re.S)
    cta = first(r'<div class="product-cta">.*?</div>', t)
    add = first(r'<button.*?</button>', cta).replace('class="btn"', 'class="btn btn-ghost"')
    more = first(r'<a [^>]*id="details-link".*?</a>', cta).replace('class="btn btn-outline"', 'class="more"')
    sku = first(r'id="model-val">(.*?)<', t)
    new = '<div class="product-cta">%s%s</div>\n        <p class="product-more">%s</p>' % (wa_link('%s (%s)' % (fam, html.unescape(sku)), lang, UI['wa_ask'][lang]).replace('<a ', '<a id="wa-product" ', 1), add, more)
    specs = first(r'<ul class="product-specs" id="product-specs"></ul>', t)      # choose, then act, then read
    return plain_note(t.replace(specs, '', 1).replace(cta, new + '\n        ' + specs, 1))


def plain_note(t):
    return re.sub(r'<p style="font-size:\.82rem;color:var\(--ink-muted\);margin-top:1rem;">', '<p class="small-note">', t)


def variant_h1(t):
    m = re.search(r'<h1>(.*?)</h1>', t, re.S)
    segs = m[1].strip().split(' — ')
    if len(segs) < 2: return t
    sku = first(r'data-sku="([^"]+)"', t)
    hit = [i for i, s in enumerate(segs) if sku and sku.split('(')[0].strip() in s]
    i = hit[-1] if hit else len(segs) - 1
    lo = 1 if i > 0 else 0
    d = '<span class="h-dash"> — </span>'
    out = (('<span class="h-pre">%s</span>' % segs[0] + d) if lo else '') + ' — '.join(segs[lo:i + 1]) + ((d + '<span class="h-sub">%s</span>' % ' — '.join(segs[i + 1:])) if segs[i + 1:] else '')
    return t.replace(m[0], '<h1>%s</h1>' % out, 1)


def variant_page(t, lang):
    t = variant_h1(t)
    btns = re.search(r'<p>\s*(<button type="button" class="btn add-to-basket-btn".*?</button>)\s*(<a class="btn btn-outline".*?</a>)\s*</p>', t, re.S)
    sku, fam = first(r'data-sku="([^"]+)"', btns[1]), text(first(r'class="sku-line">.*?<a[^>]*>(.*?)</a>', t))
    name = '%s (%s)' % (fam, html.unescape(sku)) if fam else html.unescape(sku)
    cta = '<div class="product-cta">%s%s</div>\n        <p class="product-more">%s</p>' % (
        wa_link(name, lang, UI['wa_ask'][lang]), btns[1].replace('class="btn ', 'class="btn btn-ghost '), btns[2].replace('class="btn btn-outline"', 'class="more"'))
    t = t.replace(btns[0], '', 1).replace('<ul class="spec-list">', cta + '\n        <ul class="spec-list">', 1)
    # everything after the product: the description stays open, the rest folds
    a = t.index('<section class="related"') if '<section class="related"' in t else t.index('<section class="product-description"')
    b = t.index('</main>')
    tail = t[a:b]
    secs = re.findall(r'<section\b.*?</section>', tail, re.S)
    rest = re.sub(r'<section\b.*?</section>', '', tail, flags=re.S)
    about, folds, faq = '', [], ''
    for s in secs:
        s = s.replace('text-transform:uppercase;', '')
        h, body = first(r'<h2[^>]*>(.*?)</h2>', s), plain(re.sub(r'^<section[^>]*>\s*<h2[^>]*>.*?</h2>', '', s, flags=re.S).rsplit('</section>', 1)[0])
        if 'product-description' in s[:60]: about = '<section class="about"><h2>%s</h2>%s</section>\n' % (h, body)
        elif '<details' in s: faq = '<div class="block-head block-head-s"><h2>%s</h2></div>\n<div class="folds">%s</div>\n' % (h, body)
        elif 'related-guides' in s[:60]: folds.append(fold(h, body.replace('<div>', '<div class="guide-grid">', 1).replace('<a href', '<a class="guide-card" href')))
        elif 'serving-malaysia' in s[:60]: folds.append(fold(h, body.replace('<div>', '<div class="cols">', 1)))
        else: folds.append(fold(h, body.replace('<ul>', '<ul class="link-list">', 1)))
    return t[:a] + about + '<div class="folds">\n%s</div>\n' % ''.join(folds) + faq + rest + t[b:]


def products_page(t, lang):
    ul = first(r'<ul class="cat-grid">.*?</ul>', t)
    o = []
    cards = {BY_URL[first(r'href="([^"]+)"', c)]: c for c in re.findall(r'<li class="cat-card">.*?</li>', ul, re.S)}
    for i, k in enumerate(RANGES):
        c = cards[k]
        o.append('<li class="tile%s"><a href="%s">%s%s<div class="tile-img">%s</div></a></li>' % (' tile-big' if i < 2 else '', first(r'href="([^"]+)"', c), first(r'<h2.*?</h2>', c).replace(' class="pf-h"', ''), first(r'<p>.*?</p>', c),
                 img(k, html.unescape(first(r'alt="([^"]*)"', c)), '(max-width: 719px) 80vw, 560px', eager=i < 2)))
    t = t.replace(ul, '<ul class="tiles" role="list">%s</ul>' % '\n'.join(o), 1)
    lede = first(r'<p class="page-lede">.*?</p>', t)
    ph = first(r'<div class="page-head page-head-with-logo">.*?</div>\s*<img[^>]*>\s*</div>', t)
    return t.replace(ph, '<div class="range-head">%s%s</div>' % (h1_split(first(r'<h1>.*?</h1>', ph)), lede.replace('page-lede', 'range-line')), 1)


def build(f):
    src = open(f, encoding='utf-8', newline='').read()
    path = f.replace(os.sep, '/').split('/docs', 1)[1].rsplit('index.html', 1)[0]
    lang = 1 if re.search(r'<html lang="ms', src) else 0
    if 'class="site-header"' not in src: return path, 'as is'
    t = shell(src, lang, path)
    if 'v4-hero' in t: kind = 'home'; t = home(t, lang)
    elif path in KIND_BY_URL and 'fam-grid' in t: kind = 'type'; t = type_page(t, lang, path)
    elif path in BY_URL: kind = 'range'; t = range_page(t, lang, BY_URL[path])
    elif 'id="picker-data"' in t: kind = 'series'; t = series_page(t, lang, path)
    elif 'class="variant"' in t: kind = 'variant'; t = variant_page(t, lang)
    elif 'class="cat-grid"' in t: kind = 'products'; t = products_page(t, lang)
    else: kind = 'page'; t = h1_split(t) if path in ('/guides/', '/industries/', '/locations/') else t
    out = 'docs' + path + 'index.html' if f.endswith('index.html') else 'docs/' + os.path.basename(f)
    if not os.path.exists(out) or open(out, encoding='utf-8', newline='').read() != t:
        open(out, 'w', encoding='utf-8', newline='').write(t)
    return path, kind


def price_of(f):
    s = open(f, encoding='utf-8').read()
    m = re.search(r'class="ref-price">[^<]*<strong>([^<]+)</strong>', s)
    return (f.replace(os.sep, '/').split('/docs', 1)[1].rsplit('index.html', 1)[0], m[1]) if m else None


def init(base, sizes, prices):
    global BASE, SIZES, PRICES
    BASE, SIZES, PRICES = base + '/docs', sizes, prices


def main():
    from PIL import Image
    base, only = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ''
    files = [f for f in glob.glob(base + '/docs/**/*.html', recursive=True) if '/zh/' not in f.replace(os.sep, '/')]
    sizes = {os.path.basename(p)[:-5]: Image.open(p).size for p in glob.glob('docs/assets/range/*.webp')}
    with Pool(4) as p: prices = dict(x for x in p.map(price_of, files, chunksize=60) if x)
    todo = [f for f in files if re.search(only, f.replace(os.sep, '/').split('/docs', 1)[1])] if only else files
    with Pool(4, init, (base, sizes, prices)) as p: done = p.map(build, todo, chunksize=40)
    n = {}
    for _, k in done: n[k] = n.get(k, 0) + 1
    print('prices', len(prices), '| pages', n)


if __name__ == '__main__':
    main()
