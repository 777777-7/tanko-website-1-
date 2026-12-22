"""Apply one Tanko agent price list to the live pages in docs/.

    python tools/apply_price_list.py site/_price_20261218.json [--dry]

List: [{"sku": "FBB-202A", "usd": 153.069, "pack": 5?}, ...]. RM = ceil(USD) x 12.05.
"A+B" models are priced when both parts are on the list (USD added first, then rounded up).
Only the listed models change: their pages, their range page, and hub rows (re-sorted by price).
docs/zh is generated: run tools/build_lang.py afterwards.
"""
import json, re, sys, os, glob, math, html, copy, collections
sys.stdout.reconfigure(encoding='utf-8')
DRY = '--dry' in sys.argv
RATE, VALID, SITE = 12.05, '2027-12-31', 'https://www.storagesystem.com.my'
norm = lambda s: re.sub(r'[^A-Z0-9]', '', s.upper())
rm = lambda usd: round(math.ceil(usd - 1e-9) * RATE, 2)
fmt = lambda v: f'{v:,.2f}'
L = json.load(open(sys.argv[1], encoding='utf-8'))
usd = {norm(e['sku']): e['usd'] for e in L}; pack = {norm(e['sku']): e['pack'] for e in L if e.get('pack')}
P = json.load(open('products.json', encoding='utf-8'))
price, fams, main = {}, collections.OrderedDict(), collections.defaultdict(set)
for p in P: main[p['family_slug']].add(p.get('product_type'))
# a spare part sold inside a bigger range (a tray for a packing station) must not become the range's 'from' price
PART = {norm(p['sku']) for p in P if p.get('product_type') == 'accessory' and len(main[p['family_slug']]) > 1}
for p in P:
    parts = [norm(x) for x in re.split(r'\s*\+\s*', p['sku'])]
    if all(x in usd for x in parts):
        price[norm(p['sku'])] = rm(sum(usd[x] for x in parts)); fams[p['family_slug']] = p['category_slug']
ranges = {p['family_slug']: p['category_slug'] for p in P if norm(p['sku']) in price and norm(p['sku']) not in PART}
print('priced models', len(price), '| listed but not in products.json:', [e['sku'] for e in L if norm(e['sku']) not in price])

LD = re.compile(r'(<script type="application/ld\+json">)([\s\S]*?)(</script>)')
def nodes(d): return d if isinstance(d, list) else d.get('@graph', [d])
tpl_page = open('docs/locker/locker-white/fba-202w/index.html', encoding='utf-8').read()
TPL = next(n for m in LD.finditer(tpl_page) if '"Product"' in m.group(2) for n in nodes(json.loads(m.group(2))) if n.get('@type') == 'Product')['offers']
AGG = None
for m in LD.finditer(open('docs/locker/locker-gray/index.html', encoding='utf-8').read()):
    for n in nodes(json.loads(m.group(2))):
        if isinstance(n.get('offers'), dict) and n['offers'].get('@type') == 'AggregateOffer': AGG = n['offers']

def write(path, h, raw):
    if h != raw and not DRY: open(path, 'w', encoding='utf-8', newline='').write(h)
    return h != raw

def set_offer(o, v, sku):
    o.pop('description', None); o['price'] = v; o['priceValidUntil'] = VALID
    o['priceSpecification'] = {**TPL['priceSpecification'], 'price': v}
    if norm(sku) in pack: o['priceSpecification']['description'] = f'Reference price for a pack of {pack[norm(sku)]} pcs'
    for k in ('shippingDetails', 'hasMerchantReturnPolicy', 'itemCondition', 'seller'):
        if k in TPL and k not in o: o[k] = copy.deepcopy(TPL[k])

def reword(t, v, sku):
    pk = f' per pack of {pack[norm(sku)]}' if norm(sku) in pack else ''
    return re.sub(r'(?:Price on request|Reference price RM\s?[\d,]+(?:\.\d+)?(?: per pack of \d+)?)\.', lambda m: f'Reference price RM{fmt(v)}{pk}.', t)

def page_sku(h):
    for m in LD.finditer(h):
        if '"Product"' in m.group(2):
            for n in nodes(json.loads(m.group(2))):
                if n.get('@type') == 'Product' and n.get('sku'): return n['sku']

st = collections.Counter(); done = {}
allp = collections.defaultdict(dict)      # family -> {sku: price} after the update
for f, cat in fams.items():
    for path in glob.glob(f'docs/{cat}/{f}/*/index.html'):
        raw = h = open(path, encoding='utf-8', newline='').read(); sku = page_sku(h)
        if not sku: print('no sku', path); continue
        v = price.get(norm(sku))
        if v is None:
            m = re.search(r'class="ref-price">Reference price: <strong>RM ?([\d,.]+)', h)
            if m: allp[f][sku] = float(m.group(1).replace(',', ''))
            continue
        if norm(sku) not in PART: allp[f][sku] = v
        def ld(m):
            d = json.loads(m.group(2)); hit = False
            for n in nodes(d):
                if n.get('@type') == 'Product' and norm(n.get('sku', '')) == norm(sku):
                    set_offer(n['offers'], v, sku); n['description'] = reword(n['description'], v, sku); hit = True
            return m.group(1) + json.dumps(d, ensure_ascii=False) + m.group(3) if hit else m.group(0)
        h = LD.sub(ld, h)
        h = re.sub(r'<meta (?:name|property)="(?:description|og:description|twitter:description)"[^>]*>', lambda m: reword(m.group(0), v, sku), h)
        note = f'(per pack of {pack[norm(sku)]} pcs; guide price — final quotation on request)' if norm(sku) in pack else '(guide price — final quotation on request)'
        h, k = re.subn(r'<div class="ref-price">[\s\S]*?</div>', f'<div class="ref-price">Reference price: <strong>RM {fmt(v)}</strong> <span class="ref-price-note">{note}</span></div>', h, count=1)
        assert k == 1, path
        done[path] = sku; st['model pages'] += write(path, h, raw)

# "It sits 3 of 4 in its family" sentences: rewrite where the family's order moved
SENT = re.compile(r'(?:It is the entry point of its family:[^<]*?for the [A-Z0-9-]+\.|It sits \d+ of \d+ in its family, between the \S+ (?:at RM[\d,]+\.\d\d|\(price on request\)) and the \S+ (?:at RM[\d,]+\.\d\d|\(price on request\))\.|It is the fullest specification in its family[^<]*?for the [A-Z0-9-]+\.)')
for f, cat in ranges.items():
    ps = sorted(allp[f].items(), key=lambda x: (x[1], x[0])); n = len(ps)
    for path in glob.glob(f'docs/{cat}/{f}/*/index.html'):
        raw = h = open(path, encoding='utf-8', newline='').read()
        if not SENT.search(h): continue
        sku = page_sku(h); i = [s for s, _ in ps].index(sku)
        if i == 0: t = f'It is the entry point of its family: {n} variants share this frame, running up to RM{fmt(ps[-1][1])} for the {ps[-1][0]}.'
        elif i == n - 1: t = f'It is the fullest specification in its family, which starts at RM{fmt(ps[0][1])} for the {ps[0][0]}.'
        else: t = f'It sits {i+1} of {n} in its family, between the {ps[i-1][0]} at RM{fmt(ps[i-1][1])} and the {ps[i+1][0]} at RM{fmt(ps[i+1][1])}.'
        st['family-order sentences'] += write(path, SENT.sub(lambda m: t, h), raw)

LABEL = re.compile(r'Price on request\.|From RM[\d,]+(?:\.\d+)?(?: per pack)?\.')
floor = {f: min(v.values()) for f, v in allp.items() if v}
for f, cat in ranges.items():
    path = f'docs/{cat}/{f}/index.html'; raw = h = open(path, encoding='utf-8', newline='').read()
    lo, hi, cnt = floor[f], max(allp[f].values()), len(allp[f]); lab = f'From RM{lo:,.0f}.' if not pack else f'From RM{fmt(lo)} per pack.' if any(norm(k) in pack for k in allp[f]) else f'From RM{lo:,.0f}.'
    def ld(m):
        d = json.loads(m.group(2)); hit = False
        for n in nodes(d):
            if isinstance(n.get('description'), str) and LABEL.search(n['description']): n['description'] = LABEL.sub(lab, n['description']); hit = True
            if n.get('@type') != 'ProductGroup': continue
            hit = True
            for v in n.get('hasVariant') or []:
                if norm(v.get('sku', '')) in price: set_offer(v.setdefault('offers', {'@type': 'Offer'}), price[norm(v['sku'])], v['sku'])
            o = n.get('offers') if isinstance(n.get('offers'), dict) and n['offers'].get('@type') == 'AggregateOffer' else copy.deepcopy(AGG)
            o.update(lowPrice=lo, highPrice=hi, offerCount=cnt); n['offers'] = o
        return m.group(1) + json.dumps(d, ensure_ascii=False) + m.group(3) if hit else m.group(0)
    h = LD.sub(ld, h)
    h = re.sub(r'<meta (?:name|property)="(?:description|og:description|twitter:description)"[^>]*>', lambda m: LABEL.sub(lab, m.group(0)), h)
    st['range pages'] += write(path, h, raw); print(f'  {f:14} {cnt:3} priced  RM{fmt(lo)} - RM{fmt(hi)}')

# hub tables: price cell, then cheapest first with unpriced ranges last
def rowprice(r):
    c = re.findall(r'<td[^>]*>([\s\S]*?)</td>', r); m = re.search(r'(?:from|dari) RM\s?([\d,.]+)', c[-1]) if c else None
    return float(m.group(1).replace(',', '')) if m else math.inf
for path in glob.glob('docs/*/index.html') + glob.glob('docs/*/*/index.html'):
    raw = h = open(path, encoding='utf-8', newline='').read(); ms = 'lang="ms' in h[:600]
    def table(m):
        t = m.group(0); rows = list(re.finditer(r'<tr[^>]*>[\s\S]*?</tr>', t)); body = [r for r in rows if '<td' in r.group(0)]; hit = False; new = []
        for r in body:
            x = r.group(0); a = re.search(r'<a href="/([^"/]+)/([^"/]+)/"><strong>', x)
            if a and ranges.get(a.group(2)) == a.group(1):
                td = list(re.finditer(r'<td[^>]*>([\s\S]*?)</td>', x))
                if re.fullmatch(r'\s*(?:POA|Price on request|Sebut harga|Harga atas permintaan|&mdash;|—|(?:from|dari) RM\s?[\d,.]+)\s*', td[-1].group(1)):
                    x = x[:td[-1].start(1)] + f"{'dari' if ms else 'from'} RM{fmt(floor[a.group(2)])}" + x[td[-1].end(1):]; hit = True
            new.append(x)
        if not hit: return t
        st['hub tables'] += 1
        if all(re.search(r'<a href="/[^"/]+/[^"/]+/"><strong>', x) for x in new): new.sort(key=rowprice)
        out, last = [], 0
        for r, x in zip(body, new): out += [t[last:r.start()], x]; last = r.end()
        return ''.join(out) + t[last:]
    write(path, re.sub(r'<table[\s\S]*?</table>', table, h), raw)
print(dict(st)); miss = {norm(s) for s in done.values()}; print('priced models with no page:', [k for k in price if k not in miss])
