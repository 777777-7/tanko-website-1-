# -*- coding: utf-8 -*-
"""Give range pages the same option chooser + Features / Specification / Variant tabs as the older ranges.

  python tools/add_range_tabs.py <blocks.json>      # FC FD FE FP WP-9031 WPK-1 (images already downloaded)
  python tools/add_range_tabs.py <blocks.json> --dry

blocks.json maps a family slug to [{img, t:[text lines], spec:bool, f:"fc/spec1", p:local file}], in Tanko page order.
Safe to re-run: the block is rebuilt from the markers it writes.
"""
import html, json, os, re, sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_new_pages import layer_text, slug  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
DRY = "--dry" in sys.argv
E = lambda s: html.escape(str(s), quote=True)
FIX = {"Magcetic door catch": "Magnetic door catch", "Anit-slip design": "Anti-slip design"}
ACC = {"None": "None", "Top": "Desktop top (G)", "Foot": "Cabinet legs (FCP-2)", "Top+foot": "Desktop top + legs"}
LABEL = {"Layer": "Doors / layout", "Storage unit": "Drawers", "Accessories": "Top / legs", "Type": "Type", "Width": "Width", "Color": "Color"}
EXTRA = {"wp-9031": "Document holder：W210xD74xH150 mm\nTray：W240xD80xH25 mm\nHook：W170xD22xH32 mm"}


def doors_text(v):
    """'2 layers, 3 compartments (3 large)' -> '3 doors, 2 layers (3 large)'"""
    m = re.match(r"(\d+) layers, (\d+) compartments (\(.*\))$", layer_text(v)[0])
    return "%s doors, %s layers %s" % (m.group(2), m.group(1), m.group(3)) if m else v


def save_image(src, rel):
    """asset_content/<rel>.jpg + webp in docs; returns (w, h)."""
    im = Image.open(src).convert("RGBA")
    bg = Image.new("RGBA", im.size, "white")
    bg.alpha_composite(im)
    im = bg.convert("RGB")
    if not DRY:
        for base in (ROOT, DOCS):
            os.makedirs(os.path.dirname(os.path.join(base, "asset_content", rel)), exist_ok=True)
        im.save(os.path.join(ROOT, "asset_content", rel + ".jpg"), quality=90)
        for suffix in ("", "-w800"):
            im.save(os.path.join(DOCS, "asset_content", rel + suffix + ".webp"), "WEBP", quality=84, method=4)
    return im.size


def img_tag(rel, size, alt):
    return ('<div class="pf-img"><img src="/asset_content/%s.webp" alt="%s" width="%d" height="%d" loading="lazy" decoding="async"%s></div>'
            % (rel, E(alt), size[0], size[1], ' style="object-fit:contain;"' if "/spec" in rel else ""))


def spec_li(rel, size, head, text, alt=None):
    return ('<li class="pf-has-spec">%s<div class="pf-body"><h2 class="pf-h">%s</h2><p style="white-space:pre-line;">%s</p></div></li>'
            % (img_tag(rel, size, alt or head + " dimensions"), E(head), E(text)))


def spec_text(b):
    """(heading, text) of one Tanko specification block."""
    t = [FIX.get(x, x) for x in b["t"] if x not in ("Made in Taiwan", "DIY product")]
    m = re.match(r"Model No\.\s*(\S+)", t[0])
    head = m.group(1) if m else t[0]
    out = []
    for x in t[1:]:
        x = re.sub(r"\s*：\s*", "：", x).replace(" xD", "xD")
        if out and "：" not in x and "▸" not in x and not x.startswith("("):
            out[-1] += ", " + x
        elif x.startswith("(") and head.endswith("(G)"):
            base = head[:-3]
            out[-1] += " — %s\n%s with desktop top — %sG" % (base, x.strip("()"), base)
        else:
            out.append(x)
    if head.endswith("(G)"):
        head = "%s / %sG" % (head[:-3], head[:-3])
    return head, "\n".join(out)


def model_drawing(page, rel, p):
    """size drawing on the model's own page, just above the related models"""
    s = open(page, encoding="utf-8", newline="").read()
    s = re.sub(r"<!-- size-drawing -->[\s\S]*?<!-- /size-drawing -->", "", s)
    w, h = Image.open(os.path.join(DOCS, "asset_content", rel + ".webp")).size
    block = ('<!-- size-drawing --><section style="margin-top:2.5rem;"><h2>%s size drawing</h2><p>%s</p>'
             '<img src="/asset_content/%s.webp" alt="%s dimensions drawing, %s" width="%d" height="%d" loading="lazy" decoding="async" '
             'style="max-width:100%%;height:auto;background:#fff;border:1px solid var(--line);border-radius:4px;"></section><!-- /size-drawing -->') % (
        E(p["sku"]), E(p.get("dimensions") or "") + (" (cabinet size, without the FCP-2 legs)" if "FCP-2" in p["sku"] else ""), rel, E(p["sku"]), E(p.get("dimensions") or ""), w, h)
    s, n = re.subn(r'(?=<section class="related")', lambda m: block, s, count=1)
    assert n == 1, page
    if not DRY:
        open(page, "w", encoding="utf-8", newline="").write(s)


def build(fam, blocks, prods):
    cat = prods[0]["category_slug"]
    if "Layer" in prods[0]["attributes"]:      # fewest doors first, then lowest cabinet
        order = ["None", "Top", "Foot", "Top+foot"]
        num = lambda p: [int(x) for x in re.findall(r"\d+", doors_text(p["attributes"]["Layer"]))]
        prods = sorted(prods, key=lambda p: (num(p)[:2], order.index(p["attributes"]["Accessories"])))
    page = os.path.join(DOCS, cat, fam, "index.html")
    s = open(page, encoding="utf-8", newline="").read()
    name = re.search(r'data-family="([^"]*)"', s).group(1)
    feats, specs, draw = [], [], {}
    for b in blocks:
        size = save_image(b["p"], b["f"])
        if b["spec"]:
            head, text = spec_text(b)
            if fam in EXTRA:
                text += "\n" + EXTRA[fam]
            specs.append(spec_li(b["f"], size, head, text))
            for k in re.split(r" / ", head):
                draw[k] = "asset_content/%s.jpg" % b["f"]
        else:
            cap = [FIX.get(x, x) for x in b["t"] if x not in ("Made in Taiwan", "DIY product")]
            cap = cap[0] if cap else "In a changing room"
            feats.append('<li class="">%s<div class="pf-body"><h2 class="pf-h">%s</h2></div></li>' % (img_tag(b["f"], size, "%s — %s" % (html.unescape(name), cap)), E(cap)))

    keys = [k for k in prods[0]["attributes"] if len({p["attributes"].get(k) for p in prods}) > 1]
    model_axis = not keys
    axes, variants = [], []

    def val(p, k):
        v = p["attributes"].get(k, "")
        return doors_text(v) if k == "Layer" else ACC.get(v, v) if k == "Accessories" else v

    for k in keys:
        axes.append({"key": k, "label": LABEL.get(k, k), "values": list(dict.fromkeys(val(p, k) for p in prods))})
    if model_axis:
        axes = [{"key": "__model__", "label": "Model", "values": [p["sku"] for p in prods]}]
    rows = []
    for p in prods:
        img = p["image_paths"][0]
        base = p["sku"].split(" + ")[0].split(" (")[0]
        d = draw.get(base)
        thumbs = [img] + ([d] if d else [])
        url = "%s/%s/%s/" % (cat, fam, slug(p["sku"]))
        assert os.path.exists(os.path.join(DOCS, url, "index.html")), url
        variants.append({"sku": p["sku"], "values": {"__model__": p["sku"]} if model_axis else {k: val(p, k) for k in keys},
                         "image": img, "thumbs": thumbs, "attr_images": {"": thumbs}, "dims": p.get("dimensions"),
                         "material": p.get("material"), "color": None if "Color" in keys else p.get("color"),
                         "load": p.get("load_capacity"), "url": url})
        if d:
            model_drawing(os.path.join(DOCS, url, "index.html"), d[len("asset_content/"):-4], p)
        rows.append("<tr><td><strong>%s</strong></td>%s<td>%s</td><td><a href=\"/%s\">Details &rarr;</a></td></tr>" % (
            E(p["sku"]), "".join("<td>%s</td>" % E(val(p, k)) for k in keys), E(p.get("dimensions") or ""), url))
    missing = [v["sku"] for v in variants if len(v["thumbs"]) < 2]
    p0, img0 = prods[0], prods[0]["image_paths"][0]
    n = html.unescape(name)

    chooser = ('<!-- chooser --><div class="product-model"><span class="lbl">Model No.</span><span class="val" id="model-val">%s</span></div>'
               '<div id="opt-container"></div><ul class="product-specs" id="product-specs"></ul>'
               '<div class="product-cta"><button type="button" class="btn" id="add-to-basket" data-sku="%s" data-name="%s" data-image="%s" data-url="%s">Add to Basket</button> '
               '<a class="btn btn-outline" id="details-link" href="/%s">Full Specs &amp; Details</a></div><!-- /chooser -->') % (
        E(p0["sku"]), E(p0["sku"]), E("%s — %s" % (n, p0["sku"])), E(img0), variants[0]["url"], variants[0]["url"])
    s = re.sub(r"<!-- chooser -->[\s\S]*?<!-- /chooser -->", "", s)
    # chooser straight under the title, intro copy below it (same order as the older ranges)
    s = re.sub(r'<div class="product-cta"><a class="btn" href="/enquiry/">Request a Quote</a>.*?</div>', "", s, count=1)
    s, c1 = re.subn(r"(<h1>[^<]*</h1>)", lambda m: m.group(1) + chooser, s, count=1)
    if 'id="stage-thumbs"' not in s:
        s, c2 = re.subn(r'(<div class="stage"><img id="stage-img"[^>]*></div>)', r'\1<div class="product-thumbs" id="stage-thumbs"></div>', s, count=1)
        assert c2 == 1, fam
    tabs = ('<!-- range-tabs --><section class="section section-alt"><div class="container"><div class="ptabs" role="tablist" aria-label="Product information">'
            '<button class="ptabs-btn" role="tab" aria-selected="true" data-tab="features">Features</button>'
            '<button class="ptabs-btn" role="tab" aria-selected="false" data-tab="spec_blocks">Specification</button>'
            '<button class="ptabs-btn" role="tab" aria-selected="false" data-tab="variants">Variant Comparison</button></div>'
            '<div class="ptab-panel" data-tab="features" data-active="true" role="tabpanel"><ul class="pfeat">%s</ul></div>'
            '<div class="ptab-panel" data-tab="spec_blocks" data-active="false" role="tabpanel"><ul class="pfeat">%s</ul></div>'
            '<div class="ptab-panel" data-tab="variants" data-active="false" role="tabpanel"><h2>All %d %s models</h2><div class="table-scroll"><table class="spec-table">'
            '<thead><tr><th>Model</th>%s<th>Dimensions</th><th></th></tr></thead><tbody>%s</tbody></table></div></div>'
            '</div></section><!-- /range-tabs -->') % ("".join(feats), "".join(specs), len(prods), name,
                                                      "".join("<th>%s</th>" % E(LABEL.get(k, k)) for k in keys), "".join(rows))
    if "<!-- range-tabs -->" in s:
        s = re.sub(r"<!-- range-tabs -->[\s\S]*?<!-- /range-tabs -->", lambda m: tabs, s)
    else:
        s, c3 = re.subn(r'<section class="section section-alt"><div class="container"><h2>All \d+ [\s\S]*?</section>', lambda m: tabs, s, count=1)
        assert c3 == 1, fam
    data = {"base": "/", "family": n, "axes": axes, "variants": variants, "defaultSku": p0["sku"]}
    js = ('<!-- picker --><script type="application/json" id="picker-data">%s</script><script src="/assets/js/picker.js?v=202609091430" defer></script>'
          '<script src="/assets/js/product_tabs.js?v=202609091430" defer></script><!-- /picker -->') % json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    s = re.sub(r"<!-- picker -->[\s\S]*?<!-- /picker -->", "", s)
    s = s.replace("</main>", js + "</main>", 1)
    if not DRY:
        open(page, "w", encoding="utf-8", newline="").write(s)
    print(fam, "features", len(feats), "specs", len(specs), "variants", len(variants), "chooser", c1, "no drawing", missing)


if __name__ == "__main__":
    R = json.load(open(sys.argv[1], encoding="utf-8"))
    P = json.load(open(os.path.join(ROOT, "products.json"), encoding="utf-8"))
    for fam, blocks in R.items():
        build(fam, blocks, [p for p in P if p["family_slug"] == fam])
