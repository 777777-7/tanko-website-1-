"""Variant-page answers for search and AI engines.
1. Every page: the size FAQ states the size shown in the spec list (was "Contact us for exact dimensions").
2. Ranges in NEW: adds a price answer, one range-specific answer and the matching guide.
  python tools/improve_variant_faqs.py [--dry]   (safe to re-run)
"""
import collections, glob, html, json, os, re, sys
DRY = '--dry' in sys.argv
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SITE = 'https://www.storagesystem.com.my/'
NEW = ['locker/fc', 'locker/fd', 'locker/fe', 'locker/fp', 'locker/locker-white', 'locker/locker-gray',
       'tool-cabinet/ekk-1m', 'rack/me', 'workbench/wkt_5102', 'perforated-board/te_211']
EXTRA = ['tool-cabinet/ekc/ekc-p07']
GUIDE = {'locker/fc': ('steel-shoe-cabinet-malaysia', 'Steel Shoe Cabinet Guide', 'How many doors, which layout and where to put them: shoe cabinets for factories, cleanrooms and surau.'),
         'locker/fp': ('steel-shoe-cabinet-malaysia', 'Steel Shoe Cabinet Guide', 'Shoe cabinets and benches for changing rooms: doors, layouts and room planning.'),
         'locker/fe': ('phone-locker-malaysia', 'Phone Locker Guide', 'Drawer count, wall mounting or castors, and key control for factories, cleanrooms and exam halls.')}
OLD = 'Contact us for exact dimensions — measured in millimetres, width × depth × height.'
DET = ('<details style="border:1px solid var(--line);border-radius:4px;padding:.75rem 1rem;margin-bottom:.5rem;">\n'
       '        <summary style="cursor:pointer;font-weight:600;">%s</summary>\n        <p style="margin-top:.5rem;">%s</p>\n      </details>\n      ')
log = collections.Counter()

def spec(t, k):
    m = re.search(r'<span class="k">%s</span>\s*<span class="v">(.*?)</span>' % k, t, re.S)
    return html.unescape(re.sub(r'<[^>]+>', '', m[1])).strip() if m else ''

def add_faq(t, q, a, at=0):
    """Insert question into the visible list and the FAQPage schema at position `at`."""
    if '>%s</summary>' % html.escape(q, quote=False) in t: return t
    h = t.index('Frequently asked'); pos = [m.start() for m in re.finditer(r'<details', t[h:])]
    p = h + pos[at]
    t = t[:p] + DET % (html.escape(q, quote=False), html.escape(a, quote=False)) + t[p:]
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        j = json.loads(m[1])
        for o in (j if isinstance(j, list) else j.get('@graph', [j])):
            if o.get('@type') == 'FAQPage':
                o['mainEntity'].insert(at, {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}})
                log['faq added'] += 1
                return t[:m.start(1)] + json.dumps(j, ensure_ascii=False) + t[m.end(1):]
    raise SystemExit('no FAQPage')

def second(rng, sku, t):
    lay = spec(t, 'Layer'); n = re.search(r'(\d+) compartments', lay)
    L = int((re.search(r'(\d+) large', lay) or [0, 0])[1]); Sm = int((re.search(r'(\d+) small', lay) or [0, 0])[1])
    if rng == 'locker/fc' and n:
        parts = []
        if Sm: parts.append(f'{Sm} small compartments take one pair of work shoes or boots each')
        if L: parts.append(f'{L} large compartments take about two pairs each, or safety boots plus a helmet')
        a = ', and the '.join(parts) + '.'
        return f'How many pairs of shoes fit in the {sku}?', f'About {Sm + 2 * L} pairs. The {a}'
    if rng == 'locker/fd' and n:
        return f'Does every door on the {sku} have its own lock?', f'Yes. All {n[1]} doors have their own key lock and a hook inside. Ask us when you quote if you need master keying or spare keys.'
    u = spec(t, 'Storage unit')
    if rng == 'locker/fe' and u:
        mob = ' It stands on 2-inch PU castors, so it can move between rooms.' if sku.endswith('M') else ''
        return f'How many phones does the {sku} hold?', f'{u} phones, one per drawer. Each drawer has its own lock and 2 keys.{mob}'
    if rng == 'locker/fp': return f'What load does the {sku} bench take?', '300 kg. FP benches can be linked, so a row can run the full length of a locker bank.'
    if rng.startswith('locker/locker-') and u:
        lock = spec(t, 'Lock').lower()
        return f'How many people can use the {sku}?', f'{u} people, one compartment each.' + (f' This model has a {lock}.' if lock else '')
    if sku == 'EKC-P07': return 'Which cart does the EKC-P07 fit?', 'It fits layer C, the open bottom section of a standard Tanko EKC tilt-out bin cart. Tanko hooks and hanging bins fit the panel.'
    if sku == 'WPK-21': return 'Which packing station does the WPK-21 fit?', 'It fits the WKT-5102F1 and WKT-5102W1 packing stations and holds up to 3 kg.'

for f in sorted(glob.glob('docs/*/*/*/index.html')):
    f = f.replace('\\', '/'); k = f[5:-11]
    if k.startswith(('zh', 'sales')): continue
    s = t = open(f, encoding='utf-8', newline='').read()
    if OLD in t:
        d = spec(t, 'Dimensions')
        if re.search(r'\d', d):
            tail = ' — measured in millimetres, width × depth × height.' if re.match(r'W[\d.]+\D+D[\d.]+\D+H[\d.]', d) else '.'
            assert '"' not in d and '<' not in d
            t = t.replace(OLD, d + tail); log['size answered'] += 1
        else: log['size unknown, left'] += 1
    rng = '/'.join(k.split('/')[:2])
    if (rng in NEW or k in EXTRA) and 'Frequently asked' in t:
        sku = re.search(r'data-sku="([^"]+)"', t)[1]
        pr = re.search(r'class="ref-price">[^<]*<strong>\s*RM\s*([\d,.]+)', t)
        q2 = second(rng, sku, t)
        if q2: t = add_faq(t, *q2)
        if pr: t = add_faq(t, f'How much is the {sku} in Malaysia?', f'The guide price is RM{pr[1]}. Delivery and installation are free in Selangor and Kuala Lumpur; outstation delivery is charged separately. Send the model and quantity for a confirmed quotation.')
        g = GUIDE.get(rng)
        if g and '/guides/%s/" style' % g[0] not in t:
            card = ('<a href="%sguides/%s/" style="display:block;padding:1rem;border:1px solid var(--line);border-radius:6px;text-decoration:none;color:inherit;transition:border-color .2s;">\n'
                    '          <strong style="display:block;margin-bottom:.35rem;">%s</strong> <span style="font-size:.875rem;color:var(--ink-muted);">%s</span>\n       </a>\n        ') % (SITE, *g)
            h = t.index('class="related-guides"'); p = t.index('<a ', h); t = t[:p] + card + t[p:]; log['guide linked'] += 1
    if t != s:
        log['pages'] += 1
        if not DRY: open(f, 'w', encoding='utf-8', newline='').write(t)
print(dict(log))
