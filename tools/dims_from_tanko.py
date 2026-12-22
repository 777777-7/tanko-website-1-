"""Read the per-variant sizes out of a tanko.com.tw scrape and compare them with products.json.

    python tools/dims_from_tanko.py <site.json> [--write marketing/dim_fixes.json]

Tanko prints one size per variant in the spec text (a bench with a back panel is taller than
the bare bench, a mobile cabinet taller than the static one). Early imports gave every variant
the size of the base model. This lists each SKU whose size differs from Tanko's, or is blank.
"""
import json, re, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
site = {f['slug']: f for f in json.load(open(sys.argv[1], encoding='utf-8')) if not f.get('error')}
P = json.load(open('products.json', encoding='utf-8'))
ALIAS = {'locker-white': 'fba', 'locker-gray': 'fbb', 'ekk-1m': 'EKK-1M'}
SKIP = {'fc', 'fd'}   # Tanko prints two sizes as "A (B)" = without / with desktop; the site already splits them
NUM = r'\d[\d.]*(?:\s*[~\-–]\s*\d[\d.]*)?'
DIM = re.compile(rf'W\s*{NUM}\s*(?:mm)?\s*[x×]\s*D\s*{NUM}\s*(?:mm)?\s*[x×]\s*H\s*{NUM}(?:\s*mm)?(?:\s*\|\s*(TG|TH|P|Q)\b)?')
MODEL = re.compile(r'(?<![A-Za-z0-9-])[A-Z][A-Z0-9]{1,5}-\d[0-9A-Z□-]*(?:\+[A-Z]+-\d+[A-Z]*)?(?![a-z])')
TOP = re.compile(r'Workbench-?top\s*[:：]\s*((?:TG|TH|[NFSWPQT])(?:\s*\([^)]*\))?(?:\s*/\s*(?:TG|TH|[NFSWPQ])(?:\s*\([^)]*\))?)*)', re.I)
norm = lambda s: re.sub(r'\s', '', s.upper())
def tidy(d):
    d = re.sub(r'\s*\|.*', '', d); d = re.sub(r'mm|\s', '', d).replace('×', 'x').replace('–', '-')
    return d + ' mm'
def key(d): return re.sub(r'MM|\s|\|', '', (d or '').upper()).replace('×', 'X').replace('~', '-')


# Sizes Tanko prints in a layout the text parser cannot pair up. Checked by eye, 22 Dec 2026.
DIMS_O = {
 'KP-6101':'W17xD55xH52','KP-6102':'W17xD75xH52','KP-6103':'W47xD48xH52','KP-6104':'W26xD55xH52','KP-6208':'W65xD105xH60','KP-6308':'W50xD100xH60',
 'KP-7203':'L30','KP-7108':'L80','KP-7604':'W46xD36','KP-7308':'W80xD40xH40','KP-7502':'Ø26 (inner Ø20)','KP-7506':'Ø66 (inner Ø60)','KP-7510':'Ø106 (inner Ø100)',
 'KP-3108':'L80','KP-3112':'L120','KP-3116':'L160','KP-3130':'L300','KP-3208':'L80','KP-3212':'L120','KP-3216':'L160','KP-3230':'L300','KP-3305':'L50','KP-3405':'L50',
 'KP-3502':'Ø30 (inner Ø19)','KP-3503':'Ø40 (inner Ø29)','KP-3506':'Ø70 (inner Ø59)','KP-3510':'Ø110 (inner Ø99)','KP-3705':'L50','KP-3709':'L90','KP-3805':'Ø40xL53 (inner Ø29xL47)','KP-3810':'Ø40xL98 (inner Ø29xL92)',
 'TA-112':'W123xD180xH77 (inner W94xD133xH69)','TA-115':'W153xD250xH127 (inner W119xD191xH119)','TA-120':'W203xD350xH157 (inner W153xD276xH149)','TA-154':'W203xD450xH180 (inner W148xD367xH172)','TA-155':'W303xD450xH180 (inner W248xD367xH172)',
 'TKI-8301':'W105xD110xH50 (inner W86xD78xH45)','TKI-8302':'W105xD140xH75 (inner W86xD100xH70)','TKI-8303':'W105xD190xH75 (inner W86xD150xH70)','TKI-8304':'W140xD220xH124 (inner W115xD151xH118)','TKI-8305':'W140xD270xH125 (inner W115xD201xH118)',
 'TC-111':'W300xD98xH113','TC-112':'W300xD98xH113','TC-113':'W300xD98xH113','TKI-301':'W128xD195xH86','TKI-302':'W128xD195xH86','TKI-304':'W128xD195xH86',
 'WKT-5102F1':'W1500xD785xH965-1165','WKT-5102W1':'W1500xD785xH965-1165','A4A-345':'W880xD348xH880','A4A-354':'W880xD348xH1060',
 'WA-57S6':'W1500xD750xH1400','WET-5102W48':'W1500xD775xH1705',
 'KL-1404':'W936xD360xH1895',   # Tanko prints W972 for this one only; every other KL (linkable) unit is W936
}
EA = {'ea-7':('700',607,759),'ea-10':('1000',607,759),'ea-12':('1200',607,759),'ea-10n':('1000',607,759),'ea-12n':('1200',607,759),'ea-7mn':('994',640,792),'ea-10mn':('1291',640,792),'ea-7m':('850',640,None)}
def override(slug, sku, ds):
    base = re.split(r'\s*\+\s*', sku)[0].split('(')[0].strip()
    if slug == 'kpq-4306': return None
    if slug == 'ry': return 'W%sxD540xH2020 mm' % {'01':1240,'02':2140,'03':2760,'04':3660,'05':3660}[sku[3:5]]
    if slug[:3] in ('wha','whb') and sku.endswith('1A'): return 'W2500xD2165xH1100 mm'
    if base in DIMS_O:
        d = DIMS_O[base]; return d.replace(' (', ' mm (').replace(')', ' mm)') if '(' in d else d + ' mm'
    if slug in EA and re.match(r'E[ABD]-', sku):
        h, d, dd = EA[slug]; w = 566 if sku.startswith('EA') else 718
        if sku.startswith('ED'): d = dd
        if slug == 'ea-7m' and sku.endswith('MA'): h = '1380'
        return f'W{w}xD{d}xH{h} mm' if d else None
    if slug in ('ra-6091','rb-6098','rc-6094','rg-6091','rd-6091') and '+ RPQ' in sku: return 'W620xD540xH2020 mm'
    if slug == 'rd-6091': return 'W620xD510xH1220 mm'
    if slug == 'ra-9091' and '+ RPQ' in sku: return 'W900xD540xH2020 mm'
    if slug == 'ekc': return 'W786xD570xH1640 mm'
    return ds[0] if ds else None     # otherwise the product's own size is printed before its accessories'

fams = collections.OrderedDict()
for p in P: fams.setdefault(p['family_slug'], []).append(p)
fix, unresolved = collections.OrderedDict(), []
for slug, ps in fams.items():
    f = site.get(ALIAS.get(slug, slug))
    if not f or slug in SKIP: continue
    t = re.sub(r'\s+', ' ', ' '.join(f['body'])).replace('&rarr;', '→')
    t = re.sub(r'(?<=\d) □|□ (?=[\dA-Z]{1,2}\b)', '□', t); t = re.sub(r'W(\d\d) (\d\d)(?=xD)', r'W\1\2', t); t = re.sub(r'(EKC-) (\d)', r'\1\2', t)
    ev = sorted([(m.start(), 'M', m) for m in MODEL.finditer(t)] + [(m.start(), 'D', m) for m in DIM.finditer(t)] +
                [(m.start(), 'T', m) for m in TOP.finditer(t)], key=lambda e: e[0])
    rules, pend, tops, closed = [], [], None, False
    skus = {norm(re.split(r'\s*\+\s*', p['sku'])[0].split(' (')[0]) for p in ps}
    def matches(tok, s):
        if '□' in tok:
            m = re.fullmatch(re.escape(tok).replace('□', '(TG|TH|[NFSWPQ])'), s); return (True, m.group(1)) if m else (False, None)
        return (tok == s, None)
    for pos, k, m in ev:
        if k == 'M':
            tok = norm(m.group(0))
            if not any(matches(tok, s)[0] for s in skus): continue
            if t[max(0, pos-3):pos].strip().endswith('→'): continue
            if closed: pend, closed, tops = [], False, None
            pend.append(tok)
        elif k == 'T': tops = set(re.findall(r'TG|TH|[NFSWPQ]', re.sub(r'\([^)]*\)', '', m.group(1))))
        elif pend:
            if re.search(r'Inner\s+dimensions\s*[:：]?\s*$', t[max(0, pos-25):pos], re.I): continue
            rules.append((tuple(pend), {m.group(1)} if m.group(1) else tops, tidy(m.group(0)))); closed = True
    for p in ps:
        s = norm(re.split(r'\s*\+\s*', p['sku'])[0].split(' (')[0]); got = []
        for toks, tp, d in rules:
            for tok in toks:
                ok, top = matches(tok, s)
                if ok and (top is None or tp is None or top in tp): got.append((toks.index(tok), len(toks), d)); break
        ds = list(collections.OrderedDict((g[2], 1) for g in got))
        # "KR-1330 | KL-1330" followed by two sizes: first is KR, second KL
        if slug.startswith('kr-') and len(ds) == 2: ds = [ds[1] if s.startswith('KL') else ds[0]]
        n = len(ds); o = override(slug, p['sku'], ds)
        if not o:
            unresolved.append((slug, p['sku'], p.get('dimensions'), ds)); continue
        ds = [o]
        if key(ds[0]) != key(p.get('dimensions')): fix[p['sku']] = [slug, p.get('dimensions'), ds[0]]
by = collections.OrderedDict()
for s, (sl, a, b) in fix.items(): by.setdefault((sl, a, b), []).append(s)
print('SKUs to correct:', len(fix))
for (sl, a, b), s in by.items(): print(f'  {sl:12} {a!s:28} -> {b:28} {len(s):3} {", ".join(s[:5])}')
u = collections.OrderedDict()
for sl, s, a, d in unresolved: u.setdefault((sl, a, tuple(d)), []).append(s)
print('UNRESOLVED', len(unresolved))
for (sl, a, d), s in u.items(): print(f'  {sl:12} {a} {list(d)} {len(s)} {", ".join(s[:6])}')
if '--write' in sys.argv: json.dump(fix, open(sys.argv[sys.argv.index('--write')+1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
