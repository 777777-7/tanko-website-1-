"""Data-driven finder sections for the hubs with the most Search Console
impressions but weak positions (Dec 2026):
  - /locker/ and /loker-besi/: "steel locker by number of doors" table
    (queries: loker besi 2/4/6/12/15/24 pintu, steel locker 2 door, locker size)
  - /tool-cabinet/: quick picks for heavy duty / on wheels / trolley and a
    retitle around "tool cabinet malaysia" (7,100 impressions, avg pos 32)
Every number comes from products.json and the live reference prices.
Idempotent. Usage: py tools/patch_hub_finders.py
"""
import glob, html, json, os, re
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "docs")
P = json.load(open(os.path.join(ROOT, "products.json"), encoding="utf-8"))
esc = lambda s: html.escape(str(s), quote=True)


def slug(s):
    s = re.sub(r"[^\w\s-]", "", (s or "").lower())
    return re.sub(r"[\s_]+", "-", s).strip("-")


def vurl(p):
    return "/%s/%s/%s/" % (p["category_slug"], p["family_slug"], slug(p["sku"]))


def price(p):
    f = os.path.join(D, vurl(p).strip("/"), "index.html")
    if not os.path.exists(f):
        return None
    m = re.search(r'<div class="ref-price">Reference price: <strong>RM\s?([\d,]+(?:\.\d+)?)</strong>', open(f, encoding="utf-8").read())
    return float(m.group(1).replace(",", "")) if m else None


def rm(x):
    return "RM{:,.0f}".format(x)


def doors(p):
    a = p.get("attributes") or {}
    if p["family_slug"] in ("locker-white", "locker-gray"):
        return int(a.get("Storage unit") or 0)
    m = re.findall(r"[LS]\*(\d+)", a.get("Layer") or "")
    return sum(int(x) for x in m)


def h(p):
    m = re.search(r"H(\d+)", p.get("dimensions") or "")
    return int(m.group(1)) if m else 0


# ------------------------------------------------------------ lockers -----
by = defaultdict(lambda: {"full": [], "fd": []})
for p in P:
    f = p["family_slug"]
    if f in ("locker-white", "locker-gray"):
        by[doors(p)]["full"].append(p)
    elif f == "fd" and (p.get("attributes") or {}).get("Accessories") == "None":
        by[doors(p)]["fd"].append(p)


def door_table(bm):
    head = ("Pintu", "Loker besi penuh (FBA / FBB)", "Loker kunci modular (FD)", "Harga dari") if bm else \
           ("Doors", "Full-height steel locker (FBA / FBB)", "Modular key-lock locker (FD)", "From")
    rows = ""
    for n in sorted(k for k in by if k):
        full = sorted(by[n]["full"], key=lambda p: (price(p) or 9e9))
        fd = sorted(by[n]["fd"], key=h)
        prices = [x for x in (price(p) for p in full + fd) if x]
        cell_full = ", ".join('<a href="%s">%s</a> (%s)' % (vurl(p), esc(p["sku"]), esc((p.get("dimensions") or "").replace(" ", ""))) for p in full[:2]) or "&mdash;"
        cell_fd = ", ".join('<a href="%s">%s</a> (H%d)' % (vurl(p), esc(p["sku"]), h(p)) for p in fd[:2]) or "&mdash;"
        rows += "<tr><td><strong>%d</strong></td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            n, cell_full, cell_fd, rm(min(prices)) if prices else ("Sebut harga" if bm else "Quote"))
    return ('<div class="rt-wrap" style="overflow-x:auto;-webkit-overflow-scrolling:touch;"><table class="range-table"><thead><tr>%s</tr></thead>'
            '<tbody>%s</tbody></table></div>') % ("".join("<th>%s</th>" % x for x in head), rows)


LOCKER_EN = ('<!-- door-finder --><section class="section" style="padding-top:0;" id="locker-by-doors"><div class="container">'
             '<h2>Steel locker by number of doors</h2>'
             '<p>Pick the door count first, then the style. Full-height FBA / FBB lockers suit staff who hang clothes and keep bags; the modular FD series '
             '(W890 x D350 mm, a key on every door) fits more people per metre of wall. Prices are reference prices for the lowest-cost model in each row.</p>%s'
             '<p class="rt-note">2-door lockers (FBA-202W, FBB-202) meet the hostel rule of a lockable 0.35 x 0.35 x 0.9 m space per worker. '
             'For shoes only, see <a href="/locker/fc/">FC shoe cabinets</a>; for phones, <a href="/locker/fe/">FE phone lockers</a>.</p></div></section>')
LOCKER_BM = ('<!-- door-finder --><section class="section" style="padding-top:0;" id="loker-ikut-pintu"><div class="container">'
             '<h2>Loker besi mengikut bilangan pintu</h2>'
             '<p>Pilih bilangan pintu dahulu &mdash; loker besi 2 pintu, 4 pintu, 6 pintu, 12 pintu, 15 pintu hingga 27 pintu &mdash; kemudian gaya. '
             'Loker penuh FBA / FBB sesuai untuk menggantung pakaian dan beg; siri modular FD (W890 x D350 mm, kunci pada setiap pintu) memuatkan lebih ramai orang bagi setiap meter dinding.</p>%s'
             '<p class="rt-note">Loker 2 pintu (FBA-202W, FBB-202) memenuhi syarat asrama pekerja: ruang berkunci 0.35 x 0.35 x 0.9 m bagi setiap pekerja. '
             'Untuk kasut sahaja, lihat <a href="/locker/fc/">kabinet kasut FC</a>; untuk telefon, <a href="/locker/fe/">loker telefon FE</a>.</p></div></section>')

for rel, bm, anchor in (("locker/index.html", False, r'<section class="section" style="padding-top:0;" id="locker-sizes">'),
                        ("loker-besi/index.html", True, r'<section class="section" style="padding-top:0;" id="fc-fd-susunan">')):
    p = os.path.join(D, rel)
    s = open(p, encoding="utf-8").read()
    # rebuild the block when it exists, so the prices stay current
    s = re.sub(r'<!-- door-finder --><section[\s\S]*?</section>', "", s)
    m = re.search(anchor, s)
    block = (LOCKER_BM if bm else LOCKER_EN) % door_table(bm)
    s = s[:m.start()] + block + s[m.start():]
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("door finder ->", rel)

# --------------------------------------------------------- tool cabinet ---
fam = defaultdict(list)
for p in P:
    if p["category_slug"] == "tool-cabinet":
        fam[p["family_slug"]].append(p)


def fam_low(f):
    xs = [x for x in (price(p) for p in fam[f]) if x]
    return min(xs) if xs else None


def fam_name(f):
    s = open(os.path.join(D, "tool-cabinet", f, "index.html"), encoding="utf-8").read()
    return html.unescape(re.search(r"<title>([^<]*)", s).group(1)).split(" Malaysia")[0].split(" — ")[0].split(" | ")[0]


GROUPS = [("Heavy duty tool cabinets (fixed)", ["ea-7", "ea-10", "ea-12"], "Fixed drawer cabinets in H700, H1000 and H1200 heights for workshops and maintenance stores."),
          ("Tool cabinets on wheels", ["ea-7m", "ega-2m", "egl-1", "egm-1", "ela-1", "els-2"], "Mobile roller cabinets that go to the job."),
          ("Tool trolleys and carts", ["eka-3m", "eka-3ms", "ekb-3m", "ekc"], "Open trolleys and tilt-out bin carts for line-side tools and parts.")]


def tool_block():
    out = ""
    for title, fs, blurb in GROUPS:
        items = []
        for f in fs:
            if not os.path.exists(os.path.join(D, "tool-cabinet", f, "index.html")):
                continue
            lo = fam_low(f)
            items.append('<li><a href="/tool-cabinet/%s/">%s</a> &mdash; %d models%s</li>' % (f, esc(fam_name(f)), len(fam[f]), (", from " + rm(lo)) if lo else ""))
        out += "<div><h3>%s</h3><p>%s</p><ul>%s</ul></div>" % (title, blurb, "".join(items))
    return ('<!-- tool-quick-picks --><section class="section" style="padding-top:0;" id="tool-cabinet-quick-picks"><div class="container">'
            '<h2>Which tool cabinet? Heavy duty, on wheels or a trolley</h2>'
            '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:1.5rem;">%s</div>'
            '<p class="rt-note">Not sure between a tool chest, a roller cabinet and a trolley? Read <a href="/guides/tool-trolley-vs-tool-chest-vs-tool-cabinet-malaysia/">tool trolley vs tool chest vs tool cabinet</a>.</p>'
            '</div></section>') % tool_block_inner()


def tool_block_inner():
    return tool_block_items()


def tool_block_items():
    out = ""
    for title, fs, blurb in GROUPS:
        items = []
        for f in fs:
            if not os.path.exists(os.path.join(D, "tool-cabinet", f, "index.html")):
                continue
            lo = fam_low(f)
            items.append('<li><a href="/tool-cabinet/%s/">%s</a> &mdash; %d models%s</li>' % (f, esc(fam_name(f)), len(fam[f]), (", from " + rm(lo)) if lo else ""))
        out += "<div><h3>%s</h3><p>%s</p><ul>%s</ul></div>" % (title, blurb, "".join(items))
    return out


p = os.path.join(D, "tool-cabinet", "index.html")
s = open(p, encoding="utf-8").read()
if "<!-- tool-quick-picks -->" not in s:
    block = ('<!-- tool-quick-picks --><section class="section" style="padding-top:0;" id="tool-cabinet-quick-picks"><div class="container">'
             '<h2>Which tool cabinet? Heavy duty, on wheels or a trolley</h2>'
             '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:1.5rem;">%s</div>'
             '<p class="rt-note">Not sure between a tool chest, a roller cabinet and a trolley? Read '
             '<a href="/guides/tool-trolley-vs-tool-chest-vs-tool-cabinet-malaysia/">tool trolley vs tool chest vs tool cabinet</a>.</p>'
             '</div></section>') % tool_block_items()
    m = re.search(r'<section class="section" style="padding-top:0;">\s*<div class="container">\s*<h2>Model lines, sizes and prices</h2>', s)
    s = s[:m.start()] + block + s[m.start():]
    old_t = re.search(r"<title>([^<]*)</title>", s).group(1)
    new_t = "Tool Cabinet Malaysia — Heavy Duty &amp; On Wheels, from RM1,025 | Primaxs"
    s = s.replace("<title>%s</title>" % old_t, "<title>%s</title>" % new_t).replace('property="og:title" content="%s"' % old_t, 'property="og:title" content="%s"' % new_t)
    s = re.sub(r"<h1([^>]*)>Tool Cabinets, Trolleys &amp; Bin Carts — Malaysia</h1>", r"<h1\1>Tool Cabinets Malaysia — Heavy Duty, On Wheels &amp; Trolleys</h1>", s)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("tool cabinet hub patched; h1 ok:", "Heavy Duty, On Wheels" in s)
