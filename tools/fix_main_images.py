"""Make the product photo the main picture; keep the measurement drawing as a thumbnail.

Many variant pages opened on /asset_content/<range>/exp2_specN (a drawing with
measurements) and many range pages used that drawing for og:image and schema.
  python tools/fix_main_images.py [--dry]
English pages only: rebuild zh afterwards (build_lang.py zh, then add_lang_picker.py).
"""
import glob, json, os, re, sys, collections
from urllib.parse import unquote, quote
from PIL import Image
DRY = '--dry' in sys.argv
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SITE = 'https://www.storagesystem.com.my/'
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
FEED = {}
for n in os.listdir('docs/feed-img'):
    if n.startswith('asset3__'): FEED.setdefault(norm(n[8:-4]), n)
made = []
def feed_jpg(webp):
    """asset3/X.webp -> absolute URL of its 1200x1200 JPEG in /feed-img/ (made when missing)."""
    stem = unquote(webp).split('/')[-1][:-5]
    n = FEED.get(norm(stem))
    if not n:
        n = 'asset3__' + re.sub(r'-+', '-', re.sub(r'[^A-Za-z0-9.+-]', '-', stem)).strip('-') + '.jpg'
        if not DRY:
            im = Image.open('docs/asset3/' + stem + '.webp').convert('RGBA')
            im.thumbnail((1200, 1200)); bg = Image.new('RGB', (1200, 1200), 'white')
            bg.paste(im, ((1200 - im.width) // 2, (1200 - im.height) // 2), im)
            bg.save('docs/feed-img/' + n, quality=88)
        FEED[norm(stem)] = n; made.append(n)
    return SITE + 'feed-img/' + n
# Range covers, following Tanko's own product list pictures.
COVER = {'locker/fc': 'FCB-306G', 'locker/fd': 'FDA-309G',
         'locker/locker-white': 'FBA-204AW', 'locker/locker-gray': 'FBB-306A'}
pages = {f.replace('\\', '/')[5:-11]: f for f in glob.glob('docs/**/index.html', recursive=True)}
pages = {k: v for k, v in pages.items() if not k.startswith('zh') and not k.startswith('sales')}
txt = {k: open(v, encoding='utf-8', newline='').read() for k, v in pages.items()}
SPECURL = re.compile(re.escape(SITE) + r'feed-img/asset_content__(.+?)__(?:exp\d*_)?(?:spec|paired)\d+\.jpg')
log = collections.Counter(); skipped = []

def range_cover(t, k):
    """Set the chooser default and every static copy of it to the cover model."""
    sku = COVER[k]
    m = re.search(r'(<script type="application/json" id="picker-data">)(.*?)(</script>)', t, re.S)
    d = json.loads(m[2]); v = next(x for x in d['variants'] if x['sku'] == sku)
    old = d.get('defaultSku') or d['variants'][0]['sku']
    if old == sku: return t
    ov = next(x for x in d['variants'] if x['sku'] == old)
    if re.search(r'"defaultSku": ?"', m[2]):
        pj = re.sub(r'"defaultSku": ?"[^"]*"', '"defaultSku": "%s"' % sku, m[2], count=1)
    else: pj = '{"defaultSku": "%s", ' % sku + m[2].lstrip()[1:]
    t = t[:m.start(2)] + pj + t[m.end(2):]
    oi, ni = ov['image'][:-4], v['image'][:-4]
    def swap(s): return s.replace(oi + '.webp', ni + '.webp').replace(oi + '-w800.webp', ni + '-w800.webp').replace(oi + '.jpg', ni + '.jpg')
    for pat in (r'<link rel="preload" as="image"[^>]*>', r'<img id="stage-img"[^>]*>', r'<button[^>]*id="add-to-basket"[^>]*>',
                r'<a[^>]*id="details-link"[^>]*>', r'<span class="val" id="model-val">[^<]*</span>'):
        def one(mm):
            s = swap(mm[0])
            s = s.replace('/' + ov['url'].strip('/').split('/')[-1] + '/', '/' + v['url'].strip('/').split('/')[-1] + '/') if ov.get('url') and v.get('url') else s
            return re.sub(r'(?<![\w/.-])' + re.escape(old) + r'(?![\w-])', sku, s)
        t = re.sub(pat, one, t, count=1)
    log['range cover'] += 1
    return t

for k in COVER: txt[k] = range_cover(txt[k], k) if 'fc' in k or True else txt[k]

def fix_group(t, url):
    """ProductGroup image = cover. Its own "image" key only, never a variant's."""
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        j = json.loads(m[1])
        for o in (j if isinstance(j, list) else j.get('@graph', [j])):
            if o.get('@type') == 'ProductGroup' and o.get('image') != url:
                o['image'] = url
                return t[:m.start(1)] + json.dumps(j, ensure_ascii=False) + t[m.end(1):]
    return t

def main_img(t):
    m = re.search(r'<img[^>]*\bid="(?:main-img|stage-img)"[^>]*>|<img[^>]*>', t[t.find('<main'):])
    return m and unquote(re.search(r'src="/([^"]+)"', m[0])[1])
RC = {}
for k, t in txt.items():
    if len(k.split('/')) == 2:
        mi = main_img(t) or ''
        if mi.startswith('asset3/'): RC[k.split('/')[1]] = feed_jpg(mi)

for k, t0 in txt.items():
    t = t0
    # 1. variant pages that open on a drawing
    m = re.search(r'<img[^>]*id="main-img"[^>]*>', t)
    if m and 'src="/asset_content/' in m[0]:
        tm = re.search(r'(<div class="variant-thumbs">)(.*?)(</div>)', t, re.S)
        items = re.findall(r'\s*<a href="#".*?</a>', tm[2], re.S) if tm else []
        src = lambda a: re.search(r"\.src='/([^']+)'", a)[1]
        photos = [a for a in items if src(a).startswith('asset3/')]
        if not photos: skipped.append(k)
        else:
            typ = re.search(r'<span class="k">Type</span><span class="v">([^<]+)', t)
            best = next((a for a in photos if typ and norm(typ[1]) in norm(src(a))), photos[0])
            p = src(best); q = quote(p, safe='/()'); w = q[:-5] + '-w800.webp'
            assert os.path.exists('docs/' + p) and os.path.exists('docs/' + p[:-5] + '-w800.webp'), p
            new = re.sub(r' src="[^"]*"', lambda _: ' src="/%s"' % q, m[0], count=1)
            new = re.sub(r' srcset="[^"]*"', lambda _: ' srcset="/%s 800w, /%s 1200w"' % (w, q), new)
            order = [best] + [a for a in photos if a is not best] + [a for a in items if a not in photos]
            order = [re.sub(r' view \d+"', ' view %d"' % (i + 1), a) for i, a in enumerate(order)]
            t = t.replace(tm[0], tm[1] + ''.join(order) + re.search(r'\s*$', tm[2])[0] + tm[3])
            t = t.replace(m[0], new)
            t = re.sub(r'<link rel="preload" as="image" href="/asset_content/[^"]*" imagesrcset="[^"]*"',
                       lambda _: '<link rel="preload" as="image" href="/%s" imagesrcset="/%s 800w, /%s 1200w"' % (q, w, q), t)
            t = re.sub(r'data-image="asset_content/[^"]*"', lambda _: 'data-image="%s.jpg"' % p[:-5], t)
            log['variant swapped'] += 1
    # 2. head and schema
    mi = main_img(t) or ''
    if len(k.split('/')) == 3 and mi.startswith('asset3/') and SPECURL.search(t):
        own = feed_jpg(mi); rng = k.split('/')[1]
        def lst(mm):
            a = json.loads(mm[1])
            keep = [u for u in a if u != own and (not SPECURL.match(u) or SPECURL.match(u)[1] == rng)]
            keep.sort(key=lambda u: bool(SPECURL.match(u)))
            return '"image": ' + json.dumps([own] + keep, ensure_ascii=False)
        t = re.sub(r'"image": (\[[^\]]*asset_content__[^\]]*\])', lst, t)
        t = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*feed-img/asset_content__[^"]*(?:spec|paired)\d+\.jpg"', lambda mm: mm[1] + own + '"', t)
    elif SPECURL.search(t):
        if len(k.split('/')) == 2 and k.split('/')[1] in RC and not k.startswith('guides'):
            t = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*feed-img/asset_content__[^"]*(?:spec|paired)\d+\.jpg"', lambda mm: mm[1] + RC[k.split('/')[1]] + '"', t)
        t = SPECURL.sub(lambda mm: RC.get(mm[1], mm[0]), t)
    if k in COVER:
        url = RC[k.split('/')[1]]
        t = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*"', lambda mm: mm[1] + url + '"', t)
        t = fix_group(t, url)
        st = re.search(r'<img id="stage-img" src="([^"]*)" srcset="([^"]*)"', t)
        t = re.sub(r'<link rel="preload" as="image" href="[^"]*" imagesrcset="[^"]*"', lambda _: '<link rel="preload" as="image" href="%s" imagesrcset="%s"' % (st[1], st[2]), t, count=1)
    if t != open(pages[k], encoding='utf-8', newline='').read():
        log['pages changed'] += 1
        if not DRY: open(pages[k], 'w', encoding='utf-8', newline='').write(t)

# 3. range pages: every model in the schema list shows its own photo
def own_photos(t, hv):
    """[(variant, feed jpg)] using the chooser's sku -> photo list; same-SKU rows go by position."""
    m = re.search(r'id="picker-data">(.*?)</script>', t, re.S)
    pv = [(norm(x['sku']), x.get('image') or '') for x in json.loads(m[1])['variants']] if m else []
    same = [norm(v.get('sku', '')) for v in hv] == [s for s, _ in pv]
    by = dict(reversed(pv)); out = []
    for i, v in enumerate(hv):
        im = pv[i][1] if same else by.get(norm(v.get('sku', '')), '')
        webp = re.sub(r'\.(jpg|png)$', '.webp', im)
        out.append((v, feed_jpg(webp) if webp.startswith('asset3/') and os.path.exists('docs/' + webp) else None))
    return out
for k in [x for x in pages if len(x.split('/')) == 2]:
    t = open(pages[k], encoding='utf-8', newline='').read(); n = 0
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        j = json.loads(m[1]); hit = 0
        for o in (j if isinstance(j, list) else j.get('@graph', [j])):
            if not isinstance(o, dict) or not o.get('hasVariant'): continue
            for v, w in own_photos(t, o['hasVariant']):
                if v.get('image') and w and norm(w.split('__')[-1][:-4]) not in norm(unquote(str(v['image']))): v['image'] = w; hit += 1
        if hit:
            t = t.replace(m[1], json.dumps(j, ensure_ascii=False)); n += hit
    if n:
        log['variant photos in range schema'] += n
        if not DRY: open(pages[k], 'w', encoding='utf-8', newline='').write(t)
print(dict(log)); print('no photo thumbnail:', len(skipped), skipped[:40]); print('jpgs made', len(made), made[:10])
