"""Generate live-style pages in docs/ for products.json entries that have no page yet.

docs/ is the source of truth for the live site (it has been post-processed
since September, so site/build.py output no longer matches it). Instead of
rebuilding, this clones a live sibling page for each new product - keeping the
current header, menus, footer, warranty wording and schema shape - and swaps in
the product's own details, photos and description.

Usage: py tools/gen_new_pages.py [--dry]
  Writes variant pages, new family pages, WebP images, extends family pickers
  and appends the new URLs to docs/sitemap.xml.
"""
import html, json, os, re, sys, urllib.parse
from datetime import date
from PIL import Image

DRY = "--dry" in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SITE = "https://www.storagesystem.com.my"
TODAY = date.today().isoformat()
products = json.load(open(os.path.join(ROOT, "products.json"), encoding="utf-8"))


def slug(s):
    s = re.sub(r"[^\w\s-]", "", (s or "").lower())
    s = re.sub(r"[\s_]+", "-", s).strip("-")
    return s or "x"


def vpath(p):
    return "%s/%s/%s/" % (p["category_slug"], p["family_slug"], slug(p["sku"]))


def fpath(p):
    return "%s/%s/" % (p["category_slug"], p["family_slug"])


def exists(rel):
    return os.path.exists(os.path.join(DOCS, rel, "index.html"))


def esc(s):
    return html.escape(str(s or ""), quote=True)


def img_url(rel_jpg, small=False):
    stem = rel_jpg.rsplit(".", 1)[0]
    name = stem + ("-w800" if small else "") + ".webp"
    return "/" + urllib.parse.quote(name, safe="/()-_.")


def clip(text, n=155):
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= n:
        return text
    cut = text[:n].rsplit(" ", 1)[0].rstrip(" ,;:-—")
    return cut + "."


# ------------------------------------------------------------------ copy ---
# Original, fact-based copy per range (Tanko spec data + how buyers use them).
FAMILY = {
    "fc": dict(name="Shoe Cabinet", kind="steel shoe cabinet", h1="Tanko Steel Shoe Cabinet — Malaysia",
               intro="The FC shoe cabinet is a modular steel door-front cabinet in one footprint, W890 x D350 mm. "
                     "Twelve layouts run from two layers of three large compartments up to nine layers of 27 small ones, "
                     "so a site can match compartments to headcount instead of buying a bigger frame. Doors close on a "
                     "magnetic catch and hold open at 90°, every door has a colour label slot, and a tip-over restraint "
                     "anchors tall units to the wall.",
               uses="changing rooms, cleanroom gowning areas, food plants, schools, mosques and staff entrances"),
    "fd": dict(name="Locker (Key Lock)", kind="key-lock steel locker", h1="Tanko Key-Lock Steel Locker — Malaysia",
               intro="The FD locker uses the same modular steel frame as the FC shoe cabinet, W890 x D350 mm, but every "
                     "door has its own key lock. Twelve layouts mix large (L) and small (S) compartments, from 3 doors to 27 "
                     "doors per unit, so one series covers personal lockers for a small office and a full factory shift. "
                     "Magnetic door catch, 90° hold-open, coloured labels and a hook in each compartment are standard.",
               uses="factory staff lockers, hostels, schools, gyms, offices and visitor storage"),
    "fe": dict(name="Cell Phone Locker with Drawers", kind="phone locker", h1="Tanko Cell Phone Locker with Drawers — Malaysia",
               intro="The FE phone locker stores phones and small personal items in 20 or 30 individually key-locked "
                     "drawers. Each drawer has a transparent front window and comes with two keys, and a drawer stop keeps "
                     "it from being pulled out by accident. It can hang on a wall or stand alone, and the M versions run on "
                     "2-inch PU castors (200 kg load capacity) so it can follow the team to a briefing room. Each ABS drawer "
                     "is W107 x D194 x H66 mm inside, holds up to 10 kg and takes a coloured label.",
               uses="phone-free production lines, cleanrooms, exam halls, secure R&D areas and meeting rooms"),
    "fp": dict(name="Bench", kind="changing-room bench", h1="Tanko Steel Changing-Room Bench — Malaysia",
               intro="The FP bench is a steel changing-room bench in W1000 or W1500 x D380 x H430 mm, rated for 300 kg. "
                     "Benches link end-to-end for a continuous row in front of a locker bank, and leveller screws take "
                     "out uneven floors.",
               uses="locker rooms, gowning areas, gyms and staff rest areas"),
    "wpk_1": dict(name="Tabletop Cutter", kind="tabletop cutter", h1="Tanko Tabletop Cutter for Packing Stations — Malaysia",
                  intro="The WPK tabletop cutter mounts on a Tanko packing station so wrapping film and paper roll off and "
                        "cut on the bench. WPK-14 suits W1200 benches with rolls up to 900 mm wide; WPK-15 suits W1500 "
                        "benches with rolls up to 1200 mm.",
                  uses="e-commerce packing lines, warehouses and dispatch counters"),
    "wp-9031": dict(name="Monitor Stand", kind="steel monitor stand", h1="Tanko Steel Monitor Stand for Workbenches — Malaysia",
                    intro="The WP-9031 monitor stand lifts a screen to a better viewing angle on a workbench or office desk and "
                          "turns the space underneath into storage, with a document holder, tray and hook built in. It is steel, "
                          "W600 x D240 x H80 mm, with anti-slip feet, in black or white.",
                    uses="ESD and assembly workbenches, QC stations, packing desks and production offices"),
}

FAQ_EXTRA = {
    "fc": [("What do the G and FCP-2 codes mean?", "A G at the end of the model number adds the desktop top panel; '+ FCP-2' adds the cabinet legs. Both can be combined, for example FCB-309G + FCP-2."),
           ("How many pairs of shoes fit?", "Each small (S) compartment takes one pair of work shoes or boots; a large (L) compartment takes about two pairs or a pair of safety boots plus a helmet.")],
    "fd": [("Can one master key open every door?", "Each door ships with its own keys. Ask us when you quote if you need master-keying or spare keys for a whole bank."),
           ("What is the difference between L and S compartments?", "L compartments are full-width doors for helmets, bags and coats; S compartments are one-third width for personal items and shoes. Layouts such as 6 (L*3+S*12) mix both in one unit.")],
    "fe": [("How many phones does the FE locker hold?", "One phone per drawer: 20 drawers on FEA-420 / FEA-420M and 30 drawers on FEA-630 / FEA-630M. Each drawer comes with 2 keys."),
           ("Can it be moved between rooms?", "Yes. The M versions (FEA-420M, FEA-630M) sit on 2-inch PU castors with a 200 kg load capacity.")],
    "fp": [("Can benches be joined?", "Yes, FP benches are linkable so a row can run the full length of a locker bank."),
           ("What load does the bench take?", "300 kg on both the 1000 mm and 1500 mm versions.")],
}


def layer_text(v):
    m = re.match(r"(\d+)\s*\(([^)]*)\)", v or "")
    if not m:
        return v, None
    parts = re.findall(r"([LS])\*(\d+)", m.group(2))
    total = sum(int(n) for _, n in parts)
    desc = " + ".join("%s %s" % (n, "large" if t == "L" else "small") for t, n in parts)
    return "%s layers, %s compartments (%s)" % (m.group(1), total, desc), total


def acc_text(a):
    return {"None": "no top or legs", "Top": "desktop top fitted", "Foot": "cabinet legs (FCP-2) fitted",
            "Top+foot": "desktop top and cabinet legs (FCP-2) fitted"}.get(a, a)


PART_NAME = {"EKC-P07": "Perforated Board for EKC Cart", "WPK-21": "Tray for Packing Station"}
PART_COPY = {
    "EKC-P07": "The EKC-P07 is a black steel perforated panel, W632 x D14 x H455 mm. It fits layer C, the open bottom section of a standard Tanko EKC tilt-out bin cart, so hand tools and hanging bins can hang below the bins. Tanko hooks and hanging bins fit the panel.",
    "WPK-21": "The WPK-21 is a steel tray for the Tanko WKT-5102F1 and WKT-5102W1 packing stations, W450 x D386 x H75 mm, with a 3 kg load capacity. It mounts on the side of the upright, so a label printer or packing slips stay within reach and off the packing surface.",
}


def variant_copy(p, fam_variants):
    f = p["family_slug"]
    a = p.get("attributes") or {}
    dims = p.get("dimensions") or ""
    if p["sku"] in PART_COPY:
        paras = [PART_COPY[p["sku"]]]
    elif f in ("fc", "fd"):
        lt, total = layer_text(a.get("Layer"))
        what = "shoe cabinet" if f == "fc" else "key-lock locker"
        paras = ["The %s is a Tanko %s with %s, %s, measuring %s. %s" % (
            p["sku"], what, lt, acc_text(a.get("Accessories")), dims or "W890 x D350 mm",
            "Every door has its own key lock and a hook inside." if f == "fd" else "Doors close on a magnetic catch and hold open at 90°.")]
        if total:
            paras.append("With %d compartments it serves %d people when each person gets one door — size the bank to your shift headcount and add a second unit side by side when the team grows." % (total, total))
    elif f == "fe":
        paras = ["The %s phone locker has %s key-locked drawers with transparent windows and two keys per drawer, %s. Overall size %s." % (
            p["sku"], a.get("Storage unit", ""), "on 2-inch PU castors (200 kg load capacity)" if a.get("Type") == "Mobile" else "for wall hanging or a tabletop", dims)]
    elif f == "fp":
        paras = ["The %s is a %s steel bench, %s, rated for 300 kg, linkable and fitted with leveller screws." % (p["sku"], a.get("Width", ""), dims)]
    elif f == "wpk_1":
        paras = ["The %s tabletop cutter (%s) fits the Tanko packing station of the same width. It is %s, %s." % (
            p["sku"], a.get("Color", "Gray"), dims, (p.get("material") or "steel").lower())]
    elif f.startswith("san-"):
        paras = ["The %s is the mobile version of the Tanko CNC tool cabinet with door for %s tool holders. It stands on 4-inch PU castors rated for 1000 kg, so the cabinet can roll to the machine at changeover. Size %s." % (
            p["sku"], a.get("Tool Holders", ""), dims)]
    elif f == "sa_k":
        paras = ["The %s is a Tanko Classic workstation storage cabinet with %s, %s. Size %s." % (
            p["sku"], "a perforated panel back" if a.get("Type") == "Panel" else "shelves",
            (a.get("Accessories") or "").replace("Mobile", "mobile on 4-inch PU castors (1000 kg)").replace("+", " and "), dims)]
    elif f == "ekc":
        paras = ["The %s is a Tanko tilt-out bin cart: layers A and B carry %s tilt-out bins and layer C takes a %s. Bins tilt out 50° for picking, and the cart runs on 4-inch PU castors rated for 400 kg." % (
            p["sku"], a.get("Layer A, B", ""), (a.get("Layer C") or "").lower())]
    elif f == "wp-9031":
        paras = ["The %s is a Tanko steel monitor stand in %s, W600 x D240 x H80 mm, with a document holder, tray, hook and anti-slip design. It raises the monitor to a better viewing angle and keeps paperwork and small tools off the work surface." % (
            p["sku"], (a.get("Color") or "").lower())]
    elif f == "haa":
        paras = ["The %s is a Tanko chest of drawers, %s, with a steel cabinet, rubber wood top and leveller screws. Each drawer is rated for 35 kg and comes with Tanko's patented partitions (15 dividers included)." % (
            p["sku"], dims)]
    elif f == "kp-47":
        paras = ["The %s is a steel tray that hangs on a Tanko perforated board, W250 x D100 x H60 mm, holding up to 6 kg. Colour: %s." % (
            p["sku"], a.get("Color", ""))]
    else:
        paras = ["The %s is part of the Tanko %s range, size %s." % (p["sku"], p.get("product_family", ""), dims)]
    paras.append("Supplied by Primaxs Marketing (M) Sdn Bhd, exclusive Tanko distributor in Malaysia since 2006 &mdash; quoted in Ringgit, "
                 "covered for 1 year against manufacturing defects administered from our Selangor office. Free delivery and installation "
                 "in Selangor and Kuala Lumpur; outstation delivery is itemised on the quote.")
    return paras


def short_name(p):
    if p["sku"] in PART_NAME:
        return PART_NAME[p["sku"]]
    a = p.get("attributes") or {}
    f = p["family_slug"]
    if f in ("fc", "fd"):
        lt, total = layer_text(a.get("Layer"))
        base = "%d-Door %s" % (total, "Steel Shoe Cabinet" if f == "fc" else "Key-Lock Steel Locker") if total else FAMILY[f]["name"]
        acc = {"Top": " with Top", "Foot": " with Legs", "Top+foot": " with Top & Legs"}.get(a.get("Accessories"), "")
        return base + acc
    if f == "fe":
        return "%s-Drawer Phone Locker%s" % (a.get("Storage unit", ""), " (Mobile)" if a.get("Type") == "Mobile" else "")
    if f in FAMILY:
        return FAMILY[f]["name"]
    if f.startswith("san-"):
        return "Mobile CNC Tool Cabinet with Door (%s)" % a.get("Tool Holders", "")
    return p.get("product_family") or ""


# ------------------------------------------------------------ templates ---
def first_variant_dir(cat, fam):
    d = os.path.join(DOCS, cat, fam)
    if not os.path.isdir(d):
        return None
    for name in sorted(os.listdir(d)):
        if os.path.exists(os.path.join(d, name, "index.html")):
            return "%s/%s/%s/" % (cat, fam, name)
    return None


LOCKER_TPL = "locker/locker-white/fba-202w/"
TPL_BY_FAM = {"fc": LOCKER_TPL, "fd": LOCKER_TPL, "fe": LOCKER_TPL, "fp": LOCKER_TPL, "wpk_1": "workbench/wp-9_1/wp-9003/", "wp-9031": "workbench/wp-9_1/wp-9003/"}
FAM_TPL = {"locker": "locker/locker-white/", "workbench": "workbench/wp-9_1/"}


def sku_of_page(s):
    return re.search(r'"sku": "([^"]+)"', s).group(1)


def dims_of_page(s):
    m = re.search(r'<span class="k">Dimensions</span>\s*<span class="v">([^<]*)</span>', s)
    return m.group(1) if m else None


def placeholderise(s, tpl_rel):
    """Swap the template's own identifiers for placeholders (before inserting new text)."""
    sku = sku_of_page(s)
    dims = dims_of_page(s)
    famdir = tpl_rel.rsplit("/", 2)[0] + "/"
    s = s.replace(SITE + "/" + tpl_rel, "§URL§").replace("/" + tpl_rel, "§PATH§")
    s = s.replace("/" + famdir, "§FAMPATH§")
    for v in sorted({sku, sku.upper(), sku.lower()}, key=len, reverse=True):
        s = s.replace(v, "§SKU§")
    if dims:
        s = s.replace(dims, "§DIMS§")
        s = s.replace(dims.replace(" ", ""), "§DIMS§")
    return s


def replace_block(s, start_pat, end_tag, new):
    m = re.search(start_pat, s)
    if not m:
        return s, False
    i = m.start()
    depth, j = 0, i
    tag = re.match(r"<(\w+)", s[i:]).group(1)
    for t in re.finditer(r"<(/?)%s\b[^>]*>" % tag, s[i:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            j = i + t.end()
            break
    return s[:i] + new + s[j:], True


def fix_jsonld(s, fn):
    def sub(m):
        d = json.loads(m.group(1))
        d = fn(d)
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    return re.sub(r'<script type="application/ld\+json">([\s\S]*?)</script>', sub, s)


def nodes(d):
    if isinstance(d, list):
        return d
    return d.get("@graph", [d])


def head_meta(s, title, desc, og_img):
    s = re.sub(r"<title>[^<]*</title>", "<title>%s</title>" % esc(title), s)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(desc), s)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(title), s)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + esc(desc), s)
    s = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*', lambda m: m.group(1) + og_img, s)
    return s


def spec_items(p):
    a = p.get("attributes") or {}
    items = []
    if p.get("dimensions"):
        items.append(("Dimensions", p["dimensions"]))
    if p.get("material"):
        items.append(("Material", p["material"]))
    for k, v in a.items():
        if k == "Layer":
            v = layer_text(v)[0]
        elif k == "Accessories" and p["family_slug"] in ("fc", "fd"):
            v = acc_text(v)
        items.append((k, v))
    if p.get("load_capacity"):
        items.append(("Loading", p["load_capacity"]))
    return items


def make_variant(p, fam_variants):
    rel = vpath(p)
    tpl = TPL_BY_FAM.get(p["family_slug"]) or first_variant_dir(p["category_slug"], p["family_slug"])
    s = open(os.path.join(DOCS, tpl, "index.html"), encoding="utf-8").read()
    s = placeholderise(s, tpl)
    sku, dims = p["sku"], p.get("dimensions") or ""
    fam = FAMILY.get(p["family_slug"], {}).get("name") or p.get("product_family")
    cat_label = re.search(r'<a href="/%s/">([^<]*)</a>' % p["category_slug"], s)
    cat_label = cat_label.group(1) if cat_label else p.get("category")
    sname = short_name(p)
    h1 = "%s %s" % (sname, sku)
    title = "%s %s | Tanko Malaysia" % (sku, sname)
    if len(title) > 68:
        title = "%s %s | Primaxs" % (sku, sname.replace(" Steel ", " "))
    if len(title) > 70:
        title = "%s %s" % (sku, sname.replace(" Steel ", " "))
    desc = clip("%s %s by Tanko%s. Supplied in Malaysia by Primaxs, exclusive Tanko distributor since 2006 — request a quote in Ringgit." % (
        sku, sname.lower(), (", " + dims) if dims else ""))
    img = (p.get("image_paths") or [None])[0]
    big = img_url(img) if img else None
    small = img_url(img, True) if img else None
    og = SITE + big if big else SITE + "/assets/primaxs-og-1200x630.png"
    s = head_meta(s, title, desc, og)
    s = re.sub(r'<link rel="preload" as="image"[^>]*>', '<link rel="preload" as="image" href="%s" imagesrcset="%s 800w, %s 1200w" imagesizes="(max-width: 900px) 92vw, 560px" fetchpriority="high" type="image/webp">' % (big, small, big) if big else "", s)
    # --- main blocks
    crumbs = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span class="sep">/</span><a href="/%s/">%s</a>'
              '<span class="sep">/</span><a href="/%s">%s</a><span class="sep">/</span><span class="current">%s</span></nav>') % (
        p["category_slug"], esc(cat_label), fpath(p), esc(fam), esc(sku))
    s, _ = replace_block(s, r'<nav class="crumbs"', "nav", crumbs)
    alt = esc("%s %s — Tanko, supplied in Malaysia by Primaxs" % (sname, sku))
    gallery = ('<div class="variant-gallery"><img src="%s" srcset="%s 800w, %s 1200w" sizes="(max-width: 900px) 92vw, 560px" alt="%s" id="main-img" '
               'width="1200" height="1200" loading="eager" fetchpriority="high" decoding="async"></div>') % (big, small, big, alt)
    s, _ = replace_block(s, r'<div class="variant-gallery"', "div", gallery)
    s = re.sub(r"(<div class=\"variant-title-row\">\s*<h1>)[\s\S]*?(</h1>)", lambda m: m.group(1) + esc(h1) + m.group(2), s)
    s, _ = replace_block(s, r'<div class="sku-line"', "div",
                         '<div class="sku-line">Model No. %s &middot; <a href="/%s">%s</a></div>' % (esc(sku), fpath(p), esc(fam)))
    s, _ = replace_block(s, r'<div class="ref-price"', "div", '<div class="ref-price">Reference price: <strong>Price on request</strong></div>')
    li = "".join('<li><span class="k">%s</span><span class="v">%s</span></li>' % (esc(k), esc(v)) for k, v in spec_items(p))
    tail = re.search(r'<ul class="spec-list">[\s\S]*?(<li>\s*<span class="k">Origin</span>[\s\S]*?)</ul>', s)
    s, _ = replace_block(s, r'<ul class="spec-list"', "ul", '<ul class="spec-list">' + li + (tail.group(1) if tail else "") + "</ul>")
    s = re.sub(r'(<button type="button" class="btn add-to-basket-btn")[^>]*>',
               lambda m: m.group(1) + ' data-sku="%s" data-name="%s" data-image="%s" data-url="%s">' % (
                   esc(sku), esc(h1), esc(img or ""), SITE + "/" + rel), s)
    sib = list({vpath(v): v for v in fam_variants if v["sku"] != sku and (sku != "EKC-P07" or (v.get("attributes") or {}).get("Layer C") == "Perforated Board")}.values())[:10]
    rel_html = ('<section class="related" style="margin-top:2.5rem;"><h2>Related variants in the %s range</h2><ul>%s</ul></section>' % (
        esc(fam), "".join('<li><a href="/%s">%s &middot; %s</a></li>' % (vpath(v), esc(v["sku"]), esc(v.get("dimensions") or short_name(v))) for v in sib)))
    s, ok = replace_block(s, r'<section class="related" style="margin-top:2.5rem;">\s*<h2>Related variants', "section", rel_html)
    body = "".join('<p style="margin-bottom:1rem;">%s</p>' % t for t in variant_copy(p, fam_variants))
    desc_html = ('<section class="product-description" style="margin-top:2.5rem;"><h2>About the %s %s</h2>'
                 '<div class="product-desc-text" style="line-height:1.7;color:var(--ink);max-width:75ch;">%s</div></section>') % (esc(sku), esc(sname), body)
    s, _ = replace_block(s, r'<section class="product-description"', "section", desc_html)

    def ld(d):
        for n in nodes(d):
            t = n.get("@type")
            if t == "Product":
                n["name"] = h1
                n["description"] = desc
                n["category"] = cat_label
                n["image"] = [og]
                n["mpn"] = sku
                n["inProductGroupWithID"] = p["family_slug"]
                n["material"] = p.get("material") or n.get("material")
                n["additionalProperty"] = [{"@type": "PropertyValue", "name": k, "value": v} for k, v in spec_items(p)]
                for k in ("width", "depth", "height"):
                    n.pop(k, None)
                m = re.match(r"W(\d+)\s*x\s*D(\d+)\s*x\s*H(\d+)", dims.replace(" ", ""), re.I)
                if m:
                    for k, v in zip(("width", "depth", "height"), m.groups()):
                        n[k] = {"@type": "QuantitativeValue", "value": int(v), "unitCode": "MMT"}
                o = n.get("offers") or {}
                for k in ("price", "priceValidUntil", "priceSpecification"):
                    o.pop(k, None)
                o["description"] = "Price on request"
            elif t == "BreadcrumbList":
                n["itemListElement"] = [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                    {"@type": "ListItem", "position": 2, "name": cat_label, "item": "%s/%s/" % (SITE, p["category_slug"])},
                    {"@type": "ListItem", "position": 3, "name": fam, "item": SITE + "/" + fpath(p)},
                    {"@type": "ListItem", "position": 4, "name": sku, "item": SITE + "/" + rel}]
        return d
    s = fix_jsonld(s.replace("§URL§", SITE + "/" + rel).replace("§PATH§", "/" + rel).replace("§FAMPATH§", "/" + fpath(p))
                   .replace("§SKU§", sku).replace("§DIMS§", dims or "see specification"), ld)
    return rel, s


# --------------------------------------------------------- family pages ---
def make_family(fam_slug, variants):
    p0 = variants[0]
    cat = p0["category_slug"]
    tpl = FAM_TPL[cat]
    s = open(os.path.join(DOCS, tpl, "index.html"), encoding="utf-8").read()
    s = s.replace(SITE + "/" + tpl, "§URL§").replace("/" + tpl, "§PATH§")
    info = FAMILY[fam_slug]
    rel = fpath(p0)
    cat_label = re.search(r'<a href="/%s/">([^<]*)</a>' % cat, s).group(1)
    title = clip("%s Malaysia — %d Tanko models | Primaxs" % (info["name"], len(variants)), 70).rstrip(".")
    desc = clip("Tanko %s in %d configurations: %s. Supplied in Malaysia by Primaxs, exclusive Tanko distributor — request a quote." % (
        info["kind"], len(variants), info["uses"]))
    img = p0["image_paths"][0]
    big, small = img_url(img), img_url(img, True)
    s = head_meta(s, title, desc, SITE + big)
    s = re.sub(r'<link rel="preload" as="image"[^>]*>', '<link rel="preload" as="image" href="%s" imagesrcset="%s 800w, %s 1200w" imagesizes="(max-width: 900px) 92vw, 560px" fetchpriority="high" type="image/webp">' % (big, small, big), s)
    axes = [k for k in (p0.get("attributes") or {}).keys()]
    rows = "".join("<tr><td><a href=\"/%s\">%s</a></td>%s<td>%s</td></tr>" % (
        vpath(v), esc(v["sku"]), "".join("<td>%s</td>" % esc((layer_text(v["attributes"].get(a))[0] if a == "Layer" else
                                                                   acc_text(v["attributes"].get(a)) if a == "Accessories" else v["attributes"].get(a, "")))
                                         for a in axes), esc(v.get("dimensions") or "")) for v in variants)
    table = ('<div style="overflow-x:auto;"><table class="pf-spec-table" style="width:100%%;border-collapse:collapse;">'
             '<thead><tr><th>Model No.</th>%s<th>Dimensions</th></tr></thead><tbody>%s</tbody></table></div>') % (
        "".join("<th>%s</th>" % esc(a) for a in axes), rows)
    faqs = FAQ_EXTRA.get(fam_slug, [])
    faq_html = "".join('<details style="border:1px solid var(--line);border-radius:4px;padding:.75rem 1rem;margin-bottom:.5rem;"><summary style="cursor:pointer;font-weight:600;">%s</summary><p style="margin-top:.5rem;">%s</p></details>' % (esc(q), esc(a)) for q, a in faqs)
    main = ('<main id="main-content"><div class="container"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span class="sep">/</span>'
            '<a href="/%s/">%s</a><span class="sep">/</span><span class="current">%s</span></nav></div>'
            '<section class="section" style="padding-top:1rem;"><div class="container"><div class="product" id="product" data-base="/" data-family="%s">'
            '<div class="product-media"><div class="stage"><img id="stage-img" src="%s" srcset="%s 800w, %s 1200w" sizes="(max-width: 900px) 92vw, 560px" alt="%s" width="1200" height="1200" loading="eager" fetchpriority="high" decoding="async"></div></div>'
            '<div class="product-info"><div class="eyebrow">%s</div><h1>%s</h1><p>%s</p><p>Typical uses: %s.</p>'
            '<div class="product-cta"><a class="btn" href="/enquiry/">Request a Quote</a> <a class="btn btn-outline" href="https://wa.me/60126163088">WhatsApp us</a></div>'
            '<p style="font-size:.82rem;color:var(--ink-muted);margin-top:1rem;">Manufactured in Taiwan by Tanko &middot; supplied and supported in Malaysia by Primaxs Marketing &middot; nationwide delivery.</p></div></div></div></section>'
            '<section class="section section-alt"><div class="container"><h2>All %d %s models</h2>%s</div></section>'
            '%s</main>') % (
        cat, esc(cat_label), esc(info["name"]), esc(info["name"]), big, small, big, esc(info["h1"]), esc(cat_label), esc(info["h1"]),
        info["intro"], esc(info["uses"]), len(variants), esc(info["name"]), table,
        ('<section class="section"><div class="container"><h2>Frequently asked</h2>%s</div></section>' % faq_html) if faq_html else "")
    s, _ = replace_block(s, r"<main\b", "main", main)
    s = s.replace("§URL§", SITE + "/" + rel).replace("§PATH§", "/" + rel)
    # no translated versions exist for new families: drop zh/ms alternates, point menu at the category
    s = re.sub(r'<link rel="alternate" hreflang="(?:zh-Hans-MY|ms-MY)" href="%s/(?:zh|ms)/%s"\s*/?>\n?' % (re.escape(SITE), re.escape(rel)), "", s)
    s = re.sub(r'href="/(zh|ms)/%s"' % re.escape(rel), lambda m: 'href="/%s/%s/"' % (m.group(1), cat), s)

    def ld(d):
        out = []
        for n in nodes(d):
            t = n.get("@type")
            if t in ("ProductGroup", "Product", "CollectionPage", "ItemList"):
                continue
            if t == "BreadcrumbList":
                n["itemListElement"] = [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                    {"@type": "ListItem", "position": 2, "name": cat_label, "item": "%s/%s/" % (SITE, cat)},
                    {"@type": "ListItem", "position": 3, "name": info["name"], "item": SITE + "/" + rel}]
            if t == "FAQPage":
                if not faqs:
                    continue
                n["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]
            out.append(n)
        out.append({"@type": "ProductGroup", "@id": SITE + "/" + rel + "#productgroup", "name": info["h1"], "description": desc,
                    "url": SITE + "/" + rel, "productGroupID": fam_slug, "brand": {"@type": "Brand", "name": "Tanko"},
                    "image": SITE + big, "variesBy": axes,
                    "hasVariant": [{"@type": "Product", "sku": v["sku"], "name": "%s %s" % (short_name(v), v["sku"]), "url": SITE + "/" + vpath(v)} for v in variants]})
        if isinstance(d, dict) and "@graph" in d:
            d["@graph"] = out
            return d
        return out
    s = fix_jsonld(s, ld)
    # the template's picker script must not run on a page with no picker markup
    return rel, s


# --------------------------------------------- extend existing pickers ---
def extend_picker(fam_rel, new_variants, extra_axis=None):
    path = os.path.join(DOCS, fam_rel, "index.html")
    s = open(path, encoding="utf-8").read()
    m = re.search(r'(<script[^>]*>)(\{"base": "/", "family": [\s\S]*?)(</script>)', s)
    if not m:
        return False
    data = json.loads(m.group(2))
    have = {v["sku"] for v in data["variants"]}
    keys = [a["key"] for a in data["axes"]]
    for p in new_variants:
        if p["sku"] in have:
            continue
        vals = {k: (p.get("attributes") or {}).get(k, "") for k in keys if k != "__model__"}
        if "__model__" in keys:
            vals["__model__"] = p["sku"]
            ax = next(a for a in data["axes"] if a["key"] == "__model__")
            ax["values"].append(p["sku"])
        if extra_axis:
            k, default = extra_axis
            vals[k] = (p.get("attributes") or {}).get(k, default)
        img = (p.get("image_paths") or [""])[0]
        data["variants"].append({"sku": p["sku"], "values": vals, "image": img, "thumbs": [img], "attr_images": {"": [img]},
                                 "dims": p.get("dimensions"), "material": p.get("material"), "color": p.get("color"),
                                 "load": p.get("load_capacity"), "url": vpath(p)})
    if extra_axis:
        k, default = extra_axis
        if k not in keys:
            vals = []
            for v in data["variants"]:
                v["values"].setdefault(k, default)
                if v["values"][k] not in vals:
                    vals.append(v["values"][k])
            data["axes"].append({"key": k, "label": k, "values": vals})
    for a in data["axes"]:
        if a["key"] == "__model__":
            continue
        for v in data["variants"]:
            x = v["values"].get(a["key"])
            if x and x not in a["values"]:
                a["values"].append(x)
    s = s[:m.start(2)] + json.dumps(data, ensure_ascii=False) + s[m.end(2):]
    if not DRY:
        open(path, "w", encoding="utf-8", newline="").write(s)
    return True


# ------------------------------------------------------------- images ---
def make_webp(rel_jpg):
    src = os.path.join(ROOT, rel_jpg)
    stem = os.path.join(DOCS, rel_jpg.rsplit(".", 1)[0])
    if os.path.exists(stem + ".webp") or not os.path.exists(src):
        return
    im = Image.open(src).convert("RGB")
    im.save(stem + ".webp", "WEBP", quality=82, method=4)
    im.thumbnail((800, 800), Image.LANCZOS)
    im.save(stem + "-w800.webp", "WEBP", quality=80, method=4)


# --------------------------------------------------------------- main ---
def main():
    by_fam = {}
    for p in products:
        by_fam.setdefault(p["family_slug"], []).append(p)
    new = [p for p in products if p.get("category_slug") and not exists(vpath(p)) and p.get("image_paths")]
    written = []
    new_fams = sorted({p["family_slug"] for p in new if not exists(fpath(p))})
    for p in new:
        rel, s = make_variant(p, [v for v in by_fam[p["family_slug"]] if v.get("image_paths")])
        written.append(rel)
        if DRY:
            if len(written) == 1:
                out = os.path.join(os.environ.get("TEMP", "."), "variant_preview.html")
                open(out, "w", encoding="utf-8").write(s)
                print("preview ->", out)
            continue
        os.makedirs(os.path.join(DOCS, rel), exist_ok=True)
        open(os.path.join(DOCS, rel, "index.html"), "w", encoding="utf-8", newline="").write(s)
        make_webp(p["image_paths"][0])
    for f in new_fams:
        vs = [v for v in by_fam[f] if v.get("image_paths")]
        rel, s = make_family(f, vs)
        written.append(rel)
        if not DRY:
            os.makedirs(os.path.join(DOCS, rel), exist_ok=True)
            open(os.path.join(DOCS, rel, "index.html"), "w", encoding="utf-8", newline="").write(s)
    ext = {}
    for p in new:
        if p["family_slug"] not in new_fams and p["sku"] not in PART_NAME:   # parts are listed in the table, not the picker
            ext.setdefault(fpath(p), []).append(p)
    for fam_rel, vs in ext.items():
        axis = ("Type", "Stand-alone") if "/san-" in fam_rel else None
        print("picker", fam_rel, extend_picker(fam_rel, vs, axis), len(vs))
    if not DRY:
        info = {vpath(p): p for p in new}
        fam_first = {f: [v for v in by_fam[f] if v.get("image_paths")][0] for f in new_fams}

        def entry(rel, prio, p, label):
            img = SITE + img_url(p["image_paths"][0])
            return ("  <url>\n    <loc>%s/%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n"
                    "    <priority>%s</priority>\n    <image:image>\n      <image:loc>%s</image:loc>\n"
                    "      <image:title>%s</image:title>\n    </image:image>\n  </url>\n") % (
                SITE, html.escape(rel), TODAY, prio, html.escape(img), html.escape(label))
        for fname, rels in (("sitemap-products.xml", [r for r in written if r in info]),
                            ("sitemap-categories.xml", [r for r in written if r not in info])):
            sm = os.path.join(DOCS, fname)
            x = open(sm, encoding="utf-8").read()
            add = ""
            for r in rels:
                if "<loc>%s/%s</loc>" % (SITE, r) in x:
                    continue
                if r in info:
                    add += entry(r, "0.5", info[r], "%s · %s" % (info[r]["sku"], short_name(info[r])))
                else:
                    f = r.strip("/").split("/")[-1]
                    add += entry(r, "0.7", fam_first[f], FAMILY[f]["h1"])
            x = x.replace("</urlset>", add + "</urlset>")
            open(sm, "w", encoding="utf-8", newline="\n").write(x)
            idx = os.path.join(DOCS, "sitemap.xml")
            y = open(idx, encoding="utf-8").read()
            y = re.sub(r"(<loc>%s/%s</loc>\s*<lastmod>)[^<]*" % (re.escape(SITE), re.escape(fname)), lambda m: m.group(1) + TODAY, y)
            open(idx, "w", encoding="utf-8", newline="").write(y)
    print("variant pages", len(new), "family pages", len(new_fams), new_fams)


if __name__ == "__main__":
    main()
