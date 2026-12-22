# -*- coding: utf-8 -*-
"""December 2026 line-up design. Rebuilds the layout of every English and Malay page from the pages before it.

  git archive 12ceaa50ee docs | tar -x -C <folder>        # the pages before this design
  python tools/build_lineup.py <folder> [path filter]      # writes docs/

Titles, descriptions, canonicals, hreflang, JSON-LD and H1 wording are copied untouched. Text moves or folds, it is not deleted.
Chinese pages: run the zh pipeline afterwards (build_lang, add_lang_picker, chrome_zh)."""
import glob, html, json, os, re, sys, urllib.parse
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lineup_data import RANGES, LINEUP, KINDS, UI

VER = '202612230900'
FONT = 'https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&display=swap'
WA = 'https://wa.me/601158419886?text='
WA_ICON = '<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M12 2a9.9 9.9 0 0 0-8.5 15L2 22l5.2-1.4A10 10 0 1 0 12 2Zm0 18.2a8.200 8.200 0 0 1-4.200-1.150l-.300-.180-3.100.820.830-3-.200-.310A8.200 8.200 0 1 1 12 20.200Zm4.500-6.100c-.250-.130-1.460-.720-1.690-.800-.220-.080-.390-.130-.550.120-.160.250-.630.800-.780.970-.140.160-.290.180-.530.060a6.700 6.700 0 0 1-3.350-2.930c-.250-.440.250-.400.720-1.350.080-.160.040-.300-.020-.420l-.760-1.820c-.200-.480-.400-.410-.550-.420h-.470a.900.900 0 0 0-.650.300 2.750 2.750 0 0 0-.860 2.050c0 1.200.880 2.370 1 2.530.120.170 1.730 2.640 4.190 3.700 1.560.670 2.170.730 2.950.610.470-.070 1.460-.600 1.660-1.170.210-.580.210-1.070.150-1.170-.060-.110-.220-.170-.470-.290Z"/></svg>'
BY_URL = {}
for k, r in RANGES.items():
    BY_URL['/%s/' % k] = BY_URL['/%s/' % r['bm']] = k
KIND_BY_URL = {x[0]: (rk, x) for rk, xs in KINDS.items() for x in xs}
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


def fix_words(s):
    """Damage from an old search-and-replace, plus full-width letters and one spelling mistake."""
    return s.replace('Tanko (Malaysia distributor: Primaxs)', 'Tanko').replace('Ｗ', 'W').replace('extention', 'extension')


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
    home_nav = open(os.path.join(BASE, 'ms/index.html' if lang else 'index.html'), encoding='utf8').read()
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
       cur('/industries/', '/locations/'), 'Industri' if lang else 'Industries',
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


def malay_frame(t):
    # Malay pages used to carry the English menu, closing band and footer: take them from the Malay home, keep the page's own language links
    ms = open(os.path.join(BASE, 'ms/index.html'), encoding='utf8').read()
    for rx in (r'<header class="site-header">.*?</header>', r'<section class="cta-band".*?</footer>'):
        old, new = first(rx, t), first(rx, ms)
        assert old and new, rx
        pick = first(r'<li class="lang-pick">.*?</li>', old)
        if pick: new = new.replace(first(r'<li class="lang-pick">.*?</li>', new), pick, 1)
        t = t.replace(old, new, 1)
    return t


def shell(t, lang, path):
    if lang and path != '/ms/': t = malay_frame(t)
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
    u = lambda k: UI[k][lang]
    href = lambda k: '/%s/' % (RANGES[k]['bm'] if lang else k)
    alts = {}
    for h, body in re.findall(r'<li class="v4-cat">\s*<a href="([^"]+)">(.*?)</a>', m, re.S):
        alts[BY_URL[h]] = first(r'alt="([^"]*)"', body)
    h1 = text(first(r'<h1[^>]*>(.*?)</h1>', m))
    o = ['<main id="main-content">\n<section class="lineup" aria-labelledby="home-h">\n<div class="lineup-copy">\n<h1 id="home-h">%s</h1>\n<p class="lineup-display">%s</p>\n<p class="lineup-sub">%s</p>\n</div>\n<ul class="lineup-row" role="list">'
         % (esc(h1), u('display'), u('sub'))]
    for i, (k, mm, name) in enumerate(LINEUP):
        o.append('<li style="--mm:%d;--i:%d"><a href="%s">%s<span>%s</span></a></li>' % (mm, i, href(k), img(k, html.unescape(alts[k]), '(max-width: 899px) 220px, 300px', eager=True), name[lang]))
    o.append('</ul>\n</section>\n\n<section class="block" id="range">\n<div class="container">\n<div class="block-head"><h2>%s</h2><p>%s</p></div>\n<ul class="tiles" role="list">' % (u('explore'), u('ranges_sub')))
    for i, (k, r) in enumerate(RANGES.items()):
        o.append('<li class="tile%s"><a href="%s"><h3>%s</h3><p>%s</p><div class="tile-img">%s</div></a></li>' % (' tile-big' if i < 2 else '', href(k), r['name'][lang], r['line'][lang],
                 img(k, html.unescape(alts[k]), '(max-width: 719px) %s, %s' % (('88vw', '600px') if i < 2 else ('42vw', '400px')))))
    o.append('</ul>\n</div>\n</section>\n')

    # new and popular: one row that scrolls sideways
    new = first(r'<!-- new-from-tanko -->.*?</section>', t)
    cards = []
    for c in re.findall(r'<li class="fam-card">(.*?)</li>', new, re.S):
        cards.append((first(r'href="([^"]+)"', c), first(r'<img[^>]*>', c), first(r'class="name">(.*?)</div>', c), first(r'class="meta">(.*?)</div>', c)))
    for c in re.findall(r'<li class="v4-feat-card">(.*?)</li>', m, re.S):
        pic = first(r'<picture>.*?</picture>', c) or first(r'<img[^>]*>', c)
        cards.append((first(r'href="([^"]+)"', c), pic, first(r'class="v4-feat-name">(.*?)</h3>', c), first(r'class="v4-feat-sku">(.*?)</span>', c)))
    o.append('<section class="block block-shelf" id="featured">\n<div class="container"><div class="block-head"><h2>%s</h2><div class="shelf-nav"><button type="button" data-shelf="-1" aria-label="Previous products"></button><button type="button" data-shelf="1" aria-label="More products"></button></div></div></div>\n<ul class="shelf" role="list" tabindex="0" aria-label="%s">' % (u('popular'), u('popular')))
    for h, pic, n, meta in cards:
        pic = re.sub(r'sizes="[^"]*"', 'sizes="280px"', pic)
        o.append('<li><a href="%s"><div class="shelf-img">%s</div><h3>%s</h3><p>%s</p></a></li>' % (h, pic, n, re.sub(r'&(?!\w+;|#)', '&amp;', meta)))
    o.append('</ul>\n<div class="container">%s</div>\n</section>\n' % plain(first(r'</ul>(<p[^>]*>.*?</p>)', new)).replace('<p>', '<p class="shelf-note">'))

    ind = re.findall(r'<li class="v4-ind-row">(.*?)</li>', m, re.S)
    o.append('<section class="block">\n<div class="container">\n<div class="block-head"><h2>%s</h2></div>\n<ul class="uses" role="list">' % u('industries'))
    for r in ind:
        o.append('<li><h3>%s</h3><p>%s</p><p class="uses-links">%s</p></li>' % (first(r'v4-ind-name">(.*?)</h3>', r), first(r'v4-ind-desc">(.*?)</p>', r), ' '.join(x.strip() for x in re.findall(r'<a .*?</a>', first(r'v4-ind-links">(.*?)</div>', r), re.S))))
    o.append('</ul>\n</div>\n</section>\n')

    why = first(r'<div class="v4-why-copy">(.*?)</div>', m)
    o.append('<section class="block">\n<div class="container why">\n<div class="why-copy"><h2>%s</h2>%s<p>%s</p></div>\n<ul class="why-list" role="list">' % (u('why'), first(r'<p>.*?</p>', why), re.sub(r'class="[^"]*"', 'class="more"', first(r'<a .*?</a>', why))))
    for n, d in re.findall(r'<div class="v4-trust-item">\s*<strong>(.*?)</strong>\s*<span>(.*?)</span>', m, re.S):
        o.append('<li><h3>%s</h3><p>%s</p></li>' % (n, d))
    o.append('</ul>\n</div>\n</section>\n')

    guide = first(r'id="malaysia-guide">(.*?)</section>', m)
    gh = re.sub(r'<br>\s*', ' ', first(r'<h2[^>]*>(.*?)</h2>', guide))
    faq = first(r'<section[^>]*id="faq">(.*?)</section>', m)
    items = re.findall(r'<details[^>]*>.*?</details>', faq, re.S)
    o.append('<section class="block" id="faq">\n<div class="container">\n<div class="block-head"><h2>%s</h2></div>\n<div class="folds">\n%s\n%s</div>\n</div>\n</section>\n</main>' % (
        u('questions'), '\n'.join(plain(x) for x in items), '<details id="malaysia-guide"><summary>%s</summary>%s</details>' % (gh, plain(first(r'<div class="v4-guide-content"[^>]*>(.*?)</div>', guide)))))
    assert len(cards) == 12 and len(ind) == 6 and len(items) >= 7 and len(alts) == 11, (len(cards), len(ind), len(items), len(alts))
    return t[:a] + '\n'.join(o) + t[b:]


# ---------------------------------------------------------------- range and type pages
def card_names(ul):
    """'Heavy Duty Workbench — Drawers' reads 'Drawers' on a page that already says Heavy Duty Workbenches."""
    def one(m):
        n = m[2].strip()
        if ' — ' not in n: return m[0]
        a, b = n.rsplit(' — ', 1)
        return '%s<span class="n-base">%s — </span>%s%s' % (m[1], a, b, m[3])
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


def fold_list(r, lang, about):
    o = []
    for h, body in r['folds']:
        o.append(fold(h, body) if h else '')
    if about: o.append(fold(UI['about'][lang], about + ''.join(b for h, b in r['folds'] if not h) + r['note']))
    return '<section class="block">\n<div class="container">\n<div class="block-head"><h2>%s</h2></div>\n<div class="folds">\n%s</div>\n</div>\n</section>\n' % (UI['more'][lang], ''.join(o))


def faq_block(r):
    h, items = r['faq']
    return '<section class="block">\n<div class="container">\n<div class="block-head"><h2>%s</h2></div>\n<div class="folds">\n%s\n</div>\n</div>\n</section>\n' % (h, items) if items else ''


def page_parts(t):
    a, b = t.index('<main id="main-content">'), t.index('<section class="cta-band"')
    reg = t[a:b]
    return a, b, reg, first(r'<nav class="crumbs.*?</nav>', reg), first(r'<h1[^>]*>.*?</h1>', reg), first(r'<div class="page-head[^>]*>(.*?)</div>\s*(?:<nav|</div>)', reg)


def range_page(t, lang, key):
    a, b, reg, crumbs, h1, ph = page_parts(t)
    kinds, r = KINDS[key], sort_sections(reg)
    about = ''.join(plain(x) for x in re.findall(r'<p class="page-(?:lede|sub)"[^>]*>.*?</p>', ph, re.S)).replace(' class="page-lede"', '').replace(' class="page-sub"', '')
    about += ''.join(re.findall(r'<div class="(?:hub-narrative|cat-body-copy)[^>]*>(.*?)</div>', reg, re.S))      # the Malay pages keep their buying advice here
    switch = plain(first(r'<p class="lang-switch"[^>]*>.*?</p>', ph))
    o = ['<main id="main-content">\n<div class="container">%s\n<div class="range-head%s">%s<p class="range-line">%s</p></div>\n</div>\n' % (crumbs, ' range-head-w' if '-' in text(h1) else '', h1_split(h1), RANGES[key]['line'][lang])]
    o.append('<section class="kinds">\n<div class="container">\n<h2>%s</h2>\n<ul class="kind-grid k%d" role="list">' % (UI['which'][lang], len(kinds)))
    for i, (url, pic, name, line, facts) in enumerate(kinds):
        o.append('<li><a href="%s"><div class="kind-img">%s</div><h3>%s</h3><p>%s</p>%s</a></li>' % (url, img(pic, '%s — %s' % (RANGES[key]['name'][lang], name[lang]), '(max-width: 719px) 80vw, 560px', eager=i < 2), name[lang], line[lang],
                 '' if not facts else '<ul class="facts">%s</ul>' % ''.join('<li>%s</li>' % f[lang] for f in facts)))
    o.append('</ul>\n</div>\n</section>\n')
    subs = [u for u in re.findall(r'<a href="([^"]+)" class="subcol-pill', reg) if BY_URL.get(u) != key]
    assert not [u for u in subs if u not in [k[0] for k in kinds]], (key, subs)
    r['models'] = [(re.findall(r'<div class="name">(.*?)</div>', ul, re.S)[0] if h in ('Products', 'Produk') and ul.count('fam-card') == 1 else h, ul)
                   for h, ul in sorted(r['models'], key=lambda x: x[0] in ('Products', 'Produk'))]
    if len(r['models']) > 1:
        o.append('<section class="block">\n<div class="container">\n<div class="block-head"><h2>%s</h2></div>\n<div class="folds folds-models">\n' % UI['all_models'][lang])
        for h, ul in r['models']:
            o.append('<details class="fold"><summary><h3>%s</h3><span class="count">%d</span></summary><div class="fold-body">%s</div></details>' % (h, ul.count('<li class="fam-card">'), card_names(ul)))
        o.append('</div>\n</div>\n</section>\n')
    elif key != 'locker' and len(kinds) > 1:
        o.append('<section class="block">\n<div class="container">\n<div class="block-head"><h2>%s</h2></div>\n%s\n</div>\n</section>\n' % (r['models'][0][0], card_names(r['models'][0][1])))
    o += [fold_list(r, lang, about), r['photos'], faq_block(r)]
    if switch: o.append('<div class="container switch-row">%s</div>\n' % switch)
    return t[:a] + '\n'.join(o) + '</main>\n' + t[b:]


def type_page(t, lang, path):
    rk, (url, pic, name, line, facts) = KIND_BY_URL[path]
    a, b, reg, crumbs, h1, ph = page_parts(t)
    r = sort_sections(reg)
    about = ''.join(plain(x) for x in re.findall(r'<p class="page-(?:lede|sub)"[^>]*>.*?</p>', ph, re.S)).replace(' class="page-lede"', '').replace(' class="page-sub"', '')
    nav = first(r'<nav class="subcol-nav".*?</nav>', reg)
    parent = first(r'<a href="/%s/">([^<]+)</a>' % rk, first(r'<footer class="site-footer">.*', t)) or first(r'href="/%s/">.*?mi-name">(.*?)</span>' % rk, t)
    if '<a href="/%s/">' % rk not in crumbs:
        crumbs = crumbs.replace('<span class="current">', '<a href="/%s/">%s</a><span class="sep">/</span>\n    <span class="current">' % (rk, parent.strip()), 1)
    o = ['<main id="main-content">\n<div class="container">%s\n<div class="type-head"><div>%s<p class="range-line">%s</p>%s</div><div class="type-img">%s</div></div>\n%s\n</div>\n' % (
        crumbs, h1_split(h1), line[lang], '' if not facts else '<ul class="facts">%s</ul>' % ''.join('<li>%s</li>' % f[lang] for f in facts), img(pic, text(h1).split(' — ')[0], '(max-width: 859px) 80vw, 560px', eager=True), nav)]
    o.append('<section class="block block-models">\n<div class="container">\n<div class="block-head"><h2>%s</h2></div>\n%s\n</div>\n</section>\n' % (UI['choose_model'][lang], '\n'.join(card_names(ul) for _, ul in r['models'])))
    o += [fold_list(r, lang, about), r['photos'], faq_block(r)]
    return t[:a] + '\n'.join(o) + '</main>\n' + t[b:]


# ---------------------------------------------------------------- product pages
NOTE = 'Guide price in Ringgit. Your quotation confirms the final price.'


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
    c = t.index('<main') if '<main' in t else 0
    t = t[:c] + fix_words(t[c:])
    if lang: t = t[:c] + t[c:].replace('>Frequently asked questions', '>Soalan lazim')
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
