"""Apply corrected sizes (output of dims_from_tanko.py --write) to products.json and docs/.

    python tools/apply_dims.py <dims.json> [--dry]

A size is only changed where the text it sits in belongs to that model: its own page, its table
row, its picker entry, a link to its page, or its Product node in the structured data.
docs/zh is generated, so it is skipped here; run tools/build_lang.py afterwards.
"""
import json, re, sys, os, collections
from concurrent.futures import ProcessPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
DRY = '--dry' in sys.argv
SITE = 'https://www.storagesystem.com.my'

def key(d): return re.sub(r'MM|\s|\|', '', (d or '').upper()).replace('×', 'X').replace('&TIMES;', 'X').replace('~', '-').replace('–', '-')
def norm(s): return re.sub(r'[^A-Z0-9]', '', s.upper())
fix = {}
for s, (slug, old, new) in json.load(open(sys.argv[1], encoding='utf-8')).items(): fix[norm(s)] = (key(old), new, slug)
DIM = re.compile(r'W\s?\d[\d.\-–~]*\s?(?:mm)?\s?(?:x|×|&times;)\s?D\s?\d[\d.\-–~]*\s?(?:mm)?\s?(?:x|×|&times;)\s?H\s?\d[\d.\-–~]*(?:\s?mm)?(?:\s\|)?')
SKUID = re.compile(r'"@type": "Product"')
LDS = re.compile(r'(<script type="application/ld\+json">)([\s\S]*?)(</script>)')

def nums(d):
    d = d.split('(')[0]; o = {}
    for ax, name in (('W', 'width'), ('D', 'depth'), ('H', 'height')):
        m = re.search(ax + r'(\d+)(?![\d]*[~\-–])(?=x|\s|$)', d)
        if m: o[name] = int(m.group(1))
    return o

def swap(text, sku, stats):
    """replace the model's old size in text with the new one, keeping the mm spacing"""
    f = fix.get(norm(sku or ''))
    if not f or not f[0]: return text
    def r(m):
        if key(m.group(0)) != f[0]: return m.group(0)
        stats['swap'] += 1
        new = f[1]
        return new.replace(' mm', 'mm') if re.search(r'\dmm', m.group(0)) else new if 'mm' in m.group(0) else new.replace(' mm', '')
    return DIM.sub(r, text)

def walk(o, sku, stats, page_sku):
    if isinstance(o, list): return [walk(x, sku, stats, page_sku) for x in o]
    if isinstance(o, str): return swap(o, sku, stats)
    if not isinstance(o, dict): return o
    t = o.get('@type')
    if t == 'Product': sku = o.get('sku') or sku
    elif t in ('ProductGroup', 'CollectionPage', 'ItemList') : sku = None
    o = {k: walk(v, sku, stats, page_sku) for k, v in o.items()}
    f = fix.get(norm(sku or '')) if t == 'Product' else None
    if f:
        n = nums(f[1]); full = 'additionalProperty' in o or 'width' in o or norm(sku) == norm(page_sku or '')
        if 'size' in o and re.match(r'W\s?\d', str(o['size'])): o['size'] = f[1]
        if full and not (f[1][0] in 'ØL'):
            ap = o.get('additionalProperty') or []
            names = {a.get('name'): a for a in ap}
            if 'Dimensions' in names: names['Dimensions']['value'] = f[1]
            else: ap.insert(0, {'@type': 'PropertyValue', 'name': 'Dimensions', 'value': f[1]})
            for ax, v in n.items():
                if ax.title() in names: names[ax.title()]['value'] = f'{v} mm'
                if isinstance(o.get(ax), dict) and 'value' in o[ax]: o[ax]['value'] = v
            for ax in ('width', 'depth', 'height'):      # a range (adjustable height) has no single number
                if ax not in n:
                    ap = [a for a in ap if a.get('name') != ax.title()]; o.pop(ax, None)
            o['additionalProperty'] = ap; stats['ld'] += 1
        elif full:
            ap = o.get('additionalProperty') or []
            if not any(a.get('name') == 'Dimensions' for a in ap): ap.insert(0, {'@type': 'PropertyValue', 'name': 'Dimensions', 'value': f[1]})
            o['additionalProperty'] = ap
    return o

def fam_range(slug):
    """'W1500xD750xH786-1400mm' for a range whose variants differ in size"""
    ds = FAMD.get(slug) or []; o = []
    for ax in 'WDH':
        v = [tuple(float(x) for x in re.split(r'[~\-–]', m.group(1))) for d in ds for m in [re.search(ax + r'(\d[\d.~\-–]*\d)', d.split('(')[0])] if m]
        if not v: return None
        lo, hi = min(x[0] for x in v), max(x[-1] for x in v)
        o.append(f'{ax}{lo:g}' + (f'–{hi:g}' if hi != lo else ''))
    return 'x'.join(o) + 'mm'

def owner(h, pos, page_sku, path2sku, here):
    """which model does the text at pos belong to?"""
    a0, a1 = h.rfind('<a ', 0, pos), h.rfind('</a>', 0, pos)
    if a0 > a1:
        m = re.match(r'<a [^>]*?href="([^"#?]*)', h[a0:a0+600])
        if m and m.group(1) in path2sku: return path2sku[m.group(1)]
    t0, t1 = h.rfind('<tr', 0, pos), h.rfind('</tr>', 0, pos)
    if t0 > t1:
        row = h[t0:h.find('</tr>', pos)]
        for u in re.findall(r'href="([^"#?]*)', row):
            if u in path2sku: return path2sku[u]
        m = re.search(r'<strong>([^<]+)</strong>', row)
        if m and norm(m.group(1)) in ALL: return m.group(1)
        m = re.search(r'<a href="/[^"]*?/([^/"]+)/"', row)
        if m and m.group(1) in FAMD: return '@' + m.group(1)
        if 'colspan' in row and '>Dimensions<' in row: return '@' + here.strip('/').split('/')[-1]
        return None
    if page_sku: return page_sku
    ms = re.findall(r'class="pspec-model">[^<]*<strong>([^<]+)</strong>|"(?:sku|model)":\s*"([^"]+)"|data-sku="([^"]+)"', h[max(0, pos-3000):pos])
    if ms: return next((x for x in ms[-1] if x), None)
    near = h[max(0, pos-170):pos]; c = [(near.rfind(k), len(k), k) for k in NAMES if k in near]
    return max(c)[2] if c else None

def do(args):
    path, page_sku = args
    raw = open(path, encoding='utf-8', newline='').read(); h = raw; st = collections.Counter(); left = []
    here = '/' + os.path.relpath(os.path.dirname(path), 'docs').replace('\\', '/') + '/'
    if DIM.search(h) or norm(page_sku or '') in fix:
        def ld(m):
            try: d = json.loads(m.group(2))
            except ValueError: return m.group(0)
            n = walk(d, page_sku, st, page_sku)
            return m.group(0) if n == d else m.group(1) + json.dumps(n, ensure_ascii=False) + m.group(3)
        h = LDS.sub(ld, h)
        spans = [(m.start(), m.end()) for m in LDS.finditer(h)]
        out, last = [], 0
        for m in DIM.finditer(h):
            if any(a <= m.start() < b for a, b in spans): continue
            o = owner(h, m.start(), page_sku, P2S, here); f = fix.get(norm(o or ''))
            if o and o[0] == '@':
                slug = o[1:]
                if slug in FIXF and key(m.group(0)) in FIXF[slug]:
                    new = fam_range(slug)
                    if new: out.append(h[last:m.start()]); out.append(new); last = m.end(); st['range'] += 1
                continue
            if f and f[0] and key(m.group(0)) == f[0]:
                out.append(h[last:m.start()]); out.append(swap(m.group(0), o, st)); last = m.end()
            elif o is None and key(m.group(0)) in OLDK: left.append((here, m.group(0), h[max(0, m.start()-90):m.start()].replace('\n', ' ')))
        h = ''.join(out) + h[last:]
        f = fix.get(norm(page_sku or ''))
        if f and '<ul class="spec-list">' in h:
            i = h.index('<ul class="spec-list">') + len('<ul class="spec-list">'); blk = h[i:h.index('</ul>', i)]
            if '>Dimensions<' not in blk:
                h = h[:i] + f'<li><span class="k">Dimensions</span><span class="v">{f[1]}</span></li>' + h[i:]; st['added'] += 1
            else:
                v = re.search(r'>Dimensions</span><span class="v">([^<]*)', blk).group(1)
                if key(v.replace('&times;', 'x')) != key(f[1]): h = h.replace(v, f[1]); st['spec'] += 1; left.append((here, 'SPEC', v + ' -> ' + f[1]))
    if h != raw:
        st['files'] += 1
        if not DRY: open(path, 'w', encoding='utf-8', newline='').write(h)
    return st, left

def page_index():
    pages, p2s = [], {}
    for r, ds, fs in os.walk('docs'):
        ds[:] = [d for d in ds if d not in ('zh', 'assets', 'asset3', 'asset_content', 'feed-img', 'sales')]
        if 'index.html' not in fs: continue
        p = os.path.join(r, 'index.html'); u = '/' + os.path.relpath(r, 'docs').replace('\\', '/') + '/'
        h = open(p, encoding='utf-8').read(); sku = None
        for m in LDS.finditer(h):
            if '"Product"' not in m.group(2): continue
            try: d = json.loads(m.group(2))
            except ValueError: continue
            for n in (d if isinstance(d, list) else d.get('@graph', [d])):
                if n.get('@type') == 'Product' and n.get('sku') and (n.get('url') or n.get('@id') or '').split('#')[0] in (SITE + u, ''): sku = n['sku']
                elif n.get('@type') == 'Product' and n.get('sku') and u.rstrip('/').count('/') >= 3 and sku is None: sku = n['sku']
        pages.append((p, sku))
        if sku: p2s[u] = sku
    return pages, p2s

_P = json.load(open('products.json', encoding='utf-8'))
ALL = {norm(p['sku']) for p in json.load(open('products.json', encoding='utf-8'))}
OLDK = {f[0] for f in fix.values() if f[0]}
P2S = {}
FIXF = collections.defaultdict(set)
for f_ in fix.values(): FIXF[f_[2]].add(f_[0])
FAMD = collections.defaultdict(list)
for p_ in _P:
    f_ = fix.get(norm(p_['sku'])); FAMD[p_['family_slug']].append(f_[1] if f_ else p_.get('dimensions') or '')
NAMES = [p_['sku'] for p_ in _P if fix.get(norm(p_['sku']), ('',))[0]]
def init(p2s): P2S.update(p2s)

if __name__ == '__main__':
    P = json.load(open('products.json', encoding='utf-8')); n = 0
    for p in P:
        f = fix.get(norm(p['sku']))
        if f and p.get('dimensions') != f[1]: p['dimensions'] = f[1]; n += 1
    if not DRY: open('products.json', 'w', encoding='utf-8', newline='').write(json.dumps(P, ensure_ascii=False, indent=2))
    pages, p2s = page_index()
    print('products.json', n, '| pages', len(pages), '| model pages', len(p2s))
    have = {norm(s) for s in p2s.values()}
    print('fixes with no page:', [s for s in fix if s not in have][:40])
    tot, left = collections.Counter(), []
    with ProcessPoolExecutor(6, initializer=init, initargs=(p2s,)) as ex:
        for st, l in ex.map(do, pages, chunksize=40): tot += st; left += l
    print(dict(tot)); print('LEFT', len(left))
    c = collections.OrderedDict()
    for a, b, d in left: c.setdefault(a, []).append((b, d))
    for a, v in c.items(): print(' ', a, len(v), v[0][0], '|', v[0][1][-110:])
