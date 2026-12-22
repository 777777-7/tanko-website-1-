"""Fill sizes into range-page model tables and hub rows from products.json.

    python tools/fill_range_sizes.py <family_slug> [<family_slug> ...]

Range pages: adds a Dimensions column if the model table has none, and fills blank cells.
Hub pages (English and Malay): the range's row shows its size, or its size range.
"""
import json, re, sys, glob, collections
sys.stdout.reconfigure(encoding='utf-8')
norm = lambda s: re.sub(r'[^A-Z0-9]', '', s.upper())
P = json.load(open('products.json', encoding='utf-8'))
DM = {norm(p['sku']): p.get('dimensions') for p in P if p.get('dimensions')}
FAM = collections.OrderedDict()
for p in P: FAM.setdefault(p['family_slug'], []).append(p.get('dimensions') or '')

def summary(slug, ms):
    ds = list(collections.OrderedDict((re.sub(r'\s', '', d.split('(')[0]), 1) for d in FAM[slug] if d))
    if not ds: return None
    if len(ds) == 1: return ds[0]
    o = []
    for ax in 'WDH':
        v = [m.group(1) for d in ds for m in [re.search(ax + r'(\d[\d.~\-–]*\d)', d)] if m]
        if len(v) != len(ds) or slug.startswith('kp'): return f"{len(ds)} {'saiz' if ms else 'sizes'}"
        n = [float(x) for y in v for x in re.split(r'[~\-–]', y)]
        o.append(f'{ax}{min(n):g}' + (f'–{max(n):g}' if max(n) != min(n) else ''))
    return 'x'.join(o) + 'mm'

if __name__ == '__main__':
    fams = sys.argv[1:]; st = collections.Counter()
    for f in fams:
        for p in glob.glob(f'docs/*/{f}/index.html'):
            h = open(p, encoding='utf-8', newline='').read(); i = h.find('<th>Model</th>')
            if i < 0: continue
            a, b = h.rfind('<table', 0, i), h.find('</table>', i); t = h[a:b]
            hd = re.findall(r'<th[^>]*>(.*?)</th>', t[:t.find('</thead>')]); add = 'Dimensions' not in hd
            if add: t = t.replace('<th>Model</th>', '<th>Model</th><th>Dimensions</th>', 1)
            k = 1 if add else hd.index('Dimensions')
            def row(m):
                r = m.group(0); s = re.search(r'<td><strong>([^<]+)</strong></td>', r)
                if not s: return r
                d = DM.get(norm(s.group(1)))
                if add:
                    st['cell'] += 1; return r.replace(s.group(0), s.group(0) + f' <td>{d or "—"}</td>', 1)
                td = list(re.finditer(r'<td[^>]*>([\s\S]*?)</td>', r))
                if d and not re.search(r'\d', td[k].group(1)):
                    st['cell'] += 1; return r[:td[k].start(1)] + d + r[td[k].end(1):]
                return r
            j = t.find('</thead>'); t = t[:j] + re.sub(r'<tr>[\s\S]*?</tr>', row, t[j:])
            if t != h[a:b]: st['range page'] += 1; open(p, 'w', encoding='utf-8', newline='').write(h[:a] + t + h[b:])
    for p in glob.glob('docs/*/index.html') + glob.glob('docs/*/*/index.html'):
        h = open(p, encoding='utf-8', newline='').read(); ms = 'lang="ms' in h[:600]
        def hub(m):
            r = m.group(0); s = re.search(r'<a href="/[^"/]+/([^"/]+)/"', r)
            if not s or s.group(1) not in fams: return r
            td = list(re.finditer(r'<td[^>]*>([\s\S]*?)</td>', r))
            if len(td) < 3 or not re.fullmatch(r'\s*(&mdash;|—|\d+ (sizes?|saiz))\s*', td[1].group(1)): return r
            n = summary(s.group(1), ms)
            if not n: return r
            st['hub row'] += 1; return r[:td[1].start(1)] + n + r[td[1].end(1):]
        n = re.sub(r'<tr[^>]*>[\s\S]*?</tr>', hub, h)
        if n != h: open(p, 'w', encoding='utf-8', newline='').write(n)
    print(dict(st))
