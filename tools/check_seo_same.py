# -*- coding: utf-8 -*-
"""Compare every page in docs/ with an earlier copy: nothing search engines rely on may change by accident.
Usage: python tools/check_seo_same.py <folder that holds the earlier docs/>"""
import collections, glob, html, os, re, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_lineup import fix_words

txt = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
flat = lambda s: re.sub(r'[\s—:：–-]+', '', html.unescape(re.sub(r'<[^>]+>', '', s)))


def facts(t):
    head = t[:t.find('</head>')]
    return {'title': re.findall(r'<title>.*?</title>', head, re.S), 'meta': sorted(re.findall(r'<meta (?:name|property)="(?!theme-color)[^>]*>', head)),
            'canonical': re.findall(r'<link rel="canonical"[^>]*>', head), 'hreflang': sorted(re.findall(r'<link rel="alternate"[^>]*>', head)),
            'json-ld': re.findall(r'<script type="application/ld\+json">.*?</script>', t, re.S), 'h1': [flat(x) for x in re.findall(r'<h1[^>]*>(.*?)</h1>', t, re.S)]}


def one(a):
    base, f = a
    old = open(f, encoding='utf-8').read(); rel = os.path.relpath(f, base + '/docs'); new = open(os.path.join('docs', rel), encoding='utf-8').read()
    out = []
    A, B = facts(old), facts(new)
    A['h1'] = [flat(fix_words(x)) for x in A['h1']]
    for k in A:
        if A[k] != B[k]: out.append((k, rel, str([x for x in A[k] if x not in B[k]][:1])[:160]))
    m = lambda t: t[t.find('<main'):t.find('</main>')] if '<main' in t else t
    links = set(re.findall(r'<a\b[^>]*href="([^"#]+)', m(old))) - set(re.findall(r'<a\b[^>]*href="([^"#]+)', new))
    if links: out.append(('link lost', rel, str(sorted(links)[:4])))
    body = re.sub(r'<(script|style|svg)\b.*?</\1>', '', m(old), flags=re.S)
    have = flat(re.sub(r'<(script|style)\b.*?</\1>', '', new, flags=re.S))
    gone = [s for s in (txt(x) for x in re.findall(r'>([^<>]{25,})<', body)) if len(s) > 24 and flat(fix_words(s)) not in have]
    if gone: out.append(('text lost', rel, str(gone[:3])[:400]))
    if len(re.findall(r'<h1', new)) != 1 and '<main' in new: out.append(('h1 count', rel, ''))
    ids = [k for k, n in collections.Counter(re.findall(r'\bid="([^"]+)"', new)).items() if n > 1]
    if ids: out.append(('double id', rel, str(ids[:4])))
    if re.findall(r'<img(?![^>]*\balt=)[^>]*>', new[new.find('<main'):]): out.append(('img without alt', rel, ''))
    return out


if __name__ == '__main__':
    base = sys.argv[1]; files = glob.glob(base + '/docs/**/*.html', recursive=True)
    with Pool(4) as p: res = [y for x in p.map(one, [(base, f) for f in files], chunksize=40) for y in x]
    c = collections.Counter(r[0] for r in res); print(len(files), 'pages compared |', dict(c) or 'all the same')
    seen = collections.Counter()
    for k, rel, d in res:
        seen[k] += 1
        if seen[k] <= 6: print(k, '|', rel, '|', d)
