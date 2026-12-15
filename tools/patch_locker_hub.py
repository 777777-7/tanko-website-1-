"""Add the new Tanko locker ranges (FC shoe cabinet, FD key-lock locker, FE phone
locker, FP bench) to the live locker hubs: docs/locker/ (EN) and docs/loker-besi/ (BM).
Idempotent: skips a page that already carries the marker.
Usage: py tools/patch_locker_hub.py
"""
import html, json, os, re, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SITE = "https://www.storagesystem.com.my"
MARK = "<!-- new-locker-ranges -->"
products = json.load(open(os.path.join(ROOT, "products.json"), encoding="utf-8"))
fam = {f: [p for p in products if p["family_slug"] == f] for f in ("fc", "fd", "fe", "fp")}
esc = lambda s: html.escape(str(s or ""), quote=True)


def webp(rel, small=False):
    return "/" + urllib.parse.quote(rel.rsplit(".", 1)[0] + ("-w800" if small else "") + ".webp", safe="/()-_.")


def vurl(p):
    sku = re.sub(r"[\s_]+", "-", re.sub(r"[^\w\s-]", "", p["sku"].lower())).strip("-")
    return "/locker/%s/%s/" % (p["family_slug"], sku)


def height(d):
    m = re.search(r"H(\d+)", d or "")
    return int(m.group(1)) if m else 0


def layer(v):
    m = re.match(r"(\d+)\s*\(([^)]*)\)", v or "")
    parts = re.findall(r"([LS])\*(\d+)", m.group(2)) if m else []
    return (int(m.group(1)) if m else 0, sum(int(n) for _, n in parts),
            " + ".join("%s %s" % (n, "L" if t == "L" else "S") for t, n in parts))


NAMES = {"fc": ("Shoe Cabinet (FC)", "Kabinet Kasut (FC)"), "fd": ("Key-Lock Locker (FD)", "Loker Kunci (FD)"),
         "fe": ("Phone Locker with Drawers (FE)", "Loker Telefon Berlaci (FE)"), "fp": ("Changing-Room Bench (FP)", "Bangku Bilik Persalinan (FP)")}
HERO = {"fc": "FCC-30312", "fd": "FDC-30312", "fe": "FEA-630M", "fp": "FP-1154G"}


def hero(f):
    return next(p for p in fam[f] if p["sku"] == HERO[f])


def cards(bm=False):
    out = ""
    for f in ("fd", "fc", "fe", "fp"):
        img = hero(f)["image_paths"][0]
        name = NAMES[f][1 if bm else 0]
        out += ('<li class="fam-card"><a href="/locker/%s/"><div class="fam-thumb"><img src="%s" srcset="%s 800w, %s 1200w" '
                'sizes="(max-width: 700px) 45vw, 280px" alt="%s" width="1200" height="1200" loading="lazy" decoding="async"></div>'
                '<div class="fam-body"><div class="name">%s</div><div class="meta"> %d %s </div></div></a></li>') % (
            f, webp(img), webp(img, True), webp(img), esc(name), esc(name), len(fam[f]), "model" if bm else "variants")
    return out


def layout_rows():
    rows = {}
    for f in ("fc", "fd"):
        for p in fam[f]:
            a = p["attributes"]
            if a.get("Accessories") != "None":
                continue
            n_layers, total, mix = layer(a["Layer"])
            r = rows.setdefault(a["Layer"], {"layers": n_layers, "total": total, "mix": mix, "h": height(p["dimensions"])})
            r[f] = p
    return sorted(rows.values(), key=lambda r: (r["h"], r["total"]))


def layout_table(bm=False):
    head = ("Lapisan", "Petak", "Susunan", "Tinggi (tanpa top/kaki)", "Kabinet kasut FC", "Loker kunci FD") if bm else \
           ("Layers", "Doors", "Mix (L = large, S = small)", "Height (no top / legs)", "Shoe cabinet FC", "Key-lock locker FD")
    body = ""
    for r in layout_rows():
        cell = lambda f: '<a href="%s">%s</a>' % (vurl(r[f]), esc(r[f]["sku"])) if f in r else "&mdash;"
        body += "<tr><td>%d</td><td>%d</td><td>%s</td><td>%d mm</td><td>%s</td><td>%s</td></tr>" % (
            r["layers"], r["total"], esc(r["mix"]), r["h"], cell("fc"), cell("fd"))
    return ('<div class="rt-wrap" style="overflow-x:auto;-webkit-overflow-scrolling:touch;"><table class="range-table"><thead><tr>%s</tr></thead>'
            '<tbody>%s</tbody></table></div>') % ("".join("<th>%s</th>" % h for h in head), body)


EN_SECTION = """<section class="section" style="padding-top:0;" id="fc-fd-layouts">%s<div class="container">
<h2>New: modular shoe cabinets and key-lock lockers (FC / FD)</h2>
<p>Tanko's FC and FD series share one steel frame, <strong>W890 x D350 mm</strong>, in twelve door layouts. FC doors close on a magnetic catch (shoe cabinet); FD doors each have their own key lock (personal locker). Large (L) doors are full width for helmets, bags and coats; small (S) doors are one third of the width for shoes and personal items. Add a desktop top (model suffix <strong>G</strong>, +18 mm) and/or cabinet legs (<strong>+ FCP-2</strong>) to any layout.</p>
%s
<p class="rt-note">How to size it: count one door per person per shift. A 60-person shift on FD lockers is two 27-door units (FDD-30918) plus one 6-door unit, or four 15-door units (FDC-30312) if staff also need a large door for helmets.</p>
<p>Also new: the <a href="/locker/fe/">FE cell phone locker</a> (20 or 30 key-locked drawers with see-through fronts, wall-hung or mobile) for phone-free production floors and cleanrooms, and the <a href="/locker/fp/">FP steel bench</a> (W1000 / W1500 mm, 300 kg, linkable) for the front of a locker row.</p>
</div></section>"""

BM_SECTION = """<section class="section" style="padding-top:0;" id="fc-fd-susunan">%s<div class="container">
<h2>Baharu: kabinet kasut dan loker kunci modular (FC / FD)</h2>
<p>Siri FC dan FD Tanko berkongsi satu rangka keluli, <strong>W890 x D350 mm</strong>, dalam dua belas susunan pintu. Pintu FC ditutup dengan penangkap magnet (kabinet kasut); setiap pintu FD ada kunci sendiri (loker peribadi). Pintu besar (L) selebar penuh untuk topi keselamatan dan beg; pintu kecil (S) satu pertiga lebar untuk kasut dan barang peribadi. Tambah top meja (akhiran <strong>G</strong>) dan/atau kaki kabinet (<strong>+ FCP-2</strong>).</p>
%s
<p>Turut baharu: <a href="/locker/fe/">loker telefon FE</a> (20 atau 30 laci berkunci dengan muka lutsinar) untuk lantai pengeluaran bebas telefon, dan <a href="/locker/fp/">bangku keluli FP</a> (W1000 / W1500 mm, 300 kg) untuk bilik persalinan.</p>
</div></section>"""

FAQ_EN = [("What sizes do Tanko FC and FD lockers come in?",
           "All twelve layouts are W890 x D350 mm. Height runs from 412 mm (3 large or 6 small doors) to 1612 mm (27 small doors); a desktop top adds 18 mm and FCP-2 legs raise the unit off the floor."),
          ("What is the difference between the FC shoe cabinet and the FD locker?",
           "Same frame and layouts. FC doors close on a magnetic catch with no lock, for shoes at a clean-area entrance; FD doors each have a key lock, for personal belongings."),
          ("Is there a locker for mobile phones?",
           "Yes. The Tanko FE cell phone locker has 20 or 30 key-locked drawers with transparent fronts and 2 keys per drawer, wall-hung or on castors (FEA-420M / FEA-630M).")]
FAQ_BM = [("Apakah saiz loker Tanko FC dan FD?",
           "Kesemua dua belas susunan berukuran W890 x D350 mm. Ketinggian dari 412 mm (3 pintu besar atau 6 pintu kecil) hingga 1612 mm (27 pintu kecil)."),
          ("Ada loker untuk telefon bimbit?",
           "Ada. Loker telefon Tanko FE mempunyai 20 atau 30 laci berkunci dengan muka lutsinar dan 2 kunci setiap laci, boleh digantung di dinding atau beroda.")]


def patch(rel, bm):
    path = os.path.join(DOCS, rel)
    s = open(path, encoding="utf-8").read()
    if MARK in s:
        print("already patched", rel)
        return
    # 1. family cards
    s, n = re.subn(r'(<ul class="fam-grid">[\s\S]*?)(</ul>)', lambda m: m.group(1) + cards(bm) + m.group(2), s, count=1)
    print(rel, "cards", n)
    # 2. layout section: before the first section after the model-lines / products block
    section = (BM_SECTION if bm else EN_SECTION) % (MARK, layout_table(bm))
    anchor = re.search(r'<section class="section" style="padding-top:0;" id="locker-sizes">', s) or \
        re.search(r'<section[^>]*>\s*<div class="container">\s*<h2>Soalan|<section[^>]*>\s*<div class="container">\s*<h2>Frequently', s)
    s = s[:anchor.start()] + section + s[anchor.start():]
    # 3. model-lines table rows + count note (EN hub only has it)
    if not bm:
        rows = ""
        for f in ("fd", "fc", "fe", "fp"):
            ps = fam[f]
            sizes = len({p["dimensions"] for p in ps})
            loads = {p.get("load_capacity") for p in ps if p.get("load_capacity")}
            rows += ('<tr><td><a href="/locker/%s/"><strong>%s</strong></a></td><td>%d sizes</td><td>Steel</td><td>%s</td><td>%d</td><td>Price on request</td></tr>') % (
                f, esc(NAMES[f][0].upper()), sizes, esc(", ".join(sorted(loads)) or "—"), len(ps))
        s = re.sub(r'(<h2>Model lines, sizes and prices</h2>[\s\S]*?<tbody>[\s\S]*?)(</tbody>)', lambda m: m.group(1) + rows + m.group(2), s, count=1)
        total = 20 + sum(len(v) for v in fam.values())
        s = s.replace("20 models across 2 lines.", "%d models across 6 lines." % total)
    # 4. FAQs (visible + FAQPage)
    faqs = FAQ_BM if bm else FAQ_EN
    det = "".join("<details><summary>%s</summary><p>%s</p></details>" % (esc(q), esc(a)) for q, a in faqs)
    s, n = re.subn(r'(<div class="faq">)', lambda m: m.group(1) + det, s, count=1)
    print(rel, "faq", n)

    def ld(m):
        d = json.loads(m.group(1))
        ns = d if isinstance(d, list) else d.get("@graph", [d])
        for node in ns:
            if node.get("@type") == "FAQPage":
                node["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs] + node["mainEntity"]
            if node.get("@type") == "CollectionPage" and isinstance(node.get("mainEntity"), dict):
                items = node["mainEntity"].get("itemListElement", [])
                for f in ("fd", "fc", "fe", "fp"):
                    items.append({"@type": "ListItem", "position": len(items) + 1, "url": "%s/locker/%s/" % (SITE, f)})
                node["mainEntity"]["numberOfItems"] = len(items)
            if node.get("dateModified"):
                node["dateModified"] = __import__("datetime").date.today().isoformat()
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    s = re.sub(r'<script type="application/ld\+json">([\s\S]*?)</script>', ld, s)
    open(path, "w", encoding="utf-8", newline="").write(s)


patch("locker/index.html", False)
patch("loker-besi/index.html", True)
