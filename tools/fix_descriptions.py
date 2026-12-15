"""Rewrite meta descriptions that are cut mid-word (or over 165 chars) so every
Google snippet ends cleanly and carries the facts buyers scan for: model, size,
material, reference price and the free KL / Selangor delivery offer.
Updates <meta name=description>, og:description and the matching JSON-LD
"description" values. Idempotent: clean descriptions are left alone.
Usage: py tools/fix_descriptions.py [--dry]
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "docs")
DRY = "--dry" in sys.argv
MAX = 155
P = json.load(open(os.path.join(ROOT, "products.json"), encoding="utf-8"))


def slug(s):
    s = re.sub(r"[^\w\s-]", "", (s or "").lower())
    return re.sub(r"[\s_]+", "-", s).strip("-") or "x"


BY_URL = {"/%s/%s/%s/" % (p["category_slug"], p["family_slug"], slug(p["sku"])): p for p in P if p.get("category_slug")}
SKIP_ATTR = {"Dimensions", "Color", "Colour", "Material", "Application", "Quantity"}
DELIVERY = "Free delivery and installation in KL and Selangor."
DELIVERY_MS = "Penghantaran dan pemasangan percuma di KL dan Selangor."
DELIVERY_ZH = "吉隆坡及雪兰莪免费送货安装。"


def needs_fix(d):
    return len(d) > 165 or (len(d) >= 150 and re.search(r"\w$", d)) or "exclusive Tanko distributor since 2006 —" in d or re.search(r"Layer \d+ \([LS]\*|Accessories None|Supplied in Malaysia by Primaxs, exclusive Tanko distributor\.$", d)


def fit(parts):
    out = ""
    for p in parts:
        if not p:
            continue
        cand = (out + " " + p).strip()
        if len(cand) <= MAX:
            out = cand
        elif not out:
            out = p[:MAX].rsplit(" ", 1)[0].rstrip(" ,;:-—·") + "."
    return out


def variant_desc(p, price):
    details = []
    if p.get("dimensions"):
        details.append(p["dimensions"])
    if p.get("material"):
        details.append(p["material"].lower() if p["material"] in ("Steel", "Stainless steel") else p["material"])
    for k, v in (p.get("attributes") or {}).items():
        if k in SKIP_ATTR or not v or v == "None" or len(details) >= 4:
            continue
        lm = re.match(r"(\d+)\s*\(([^)]*)\)", v) if k == "Layer" else None
        if lm:
            parts = re.findall(r"([LS])\*(\d+)", lm.group(2))
            details.append("%d doors (%s)" % (sum(int(n) for _, n in parts), " + ".join("%s %s" % (n, "large" if t == "L" else "small") for t, n in parts)))
            continue
        if k == "Accessories" and p["family_slug"] in ("fc", "fd"):
            details.append({"Top": "with top", "Foot": "with legs", "Top+foot": "with top and legs"}.get(v, v))
            continue
        if len(v) > 28:
            continue
        details.append("%s %s" % (k, v) if not v.lower().startswith(k.lower()) else v)
    if p.get("load_capacity") and len(details) < 4:
        details.append("load %s" % p["load_capacity"])
    s1 = "%s %s%s." % (p["sku"], p.get("product_family") or "", (", " + ", ".join(details)) if details else "")
    s2 = ("Reference price RM%s." % price) if price else "Price on request."
    return fit([s1, s2, DELIVERY, "Tanko, made in Taiwan.", "Quote from Primaxs."])


def generic_desc(d, lang):
    d = html.unescape(d).strip()
    cut = d[:MAX]
    ends = [m.end() for m in re.finditer(r"[.!?。](\s|$)", cut)]
    if ends and ends[-1] >= 70:
        base = cut[: ends[-1]].strip()
    else:
        seps = [m.start() for m in re.finditer(r" [·—–|] |, ", cut)]
        base = (cut[: seps[-1]] if seps and seps[-1] >= 60 else cut.rsplit(" ", 1)[0]).rstrip(" ,;:-—·") + "."
    extra = DELIVERY_MS if lang == "ms" else DELIVERY_ZH if lang == "zh" else DELIVERY
    return fit([base, extra])


changed = 0
for r, _, fs in os.walk(D):
    if "index.html" not in fs:
        continue
    f = os.path.join(r, "index.html")
    url = "/" + os.path.relpath(r, D).replace("\\", "/") + "/"
    url = "/" if url == "/./" else url
    s = open(f, encoding="utf-8").read()
    m = re.search(r'<meta name="description" content="([^"]*)"', s)
    if not m or not needs_fix(html.unescape(m.group(1))):
        continue
    old_attr = m.group(1)
    old = html.unescape(old_attr)
    lang = "ms" if url.startswith("/ms/") or url.startswith("/loker") else "zh" if url.startswith("/zh/") else "en"
    p = BY_URL.get(url)
    if p and lang == "en":
        pm = re.search(r'<div class="ref-price">Reference price: <strong>RM\s?([\d,]+(?:\.\d+)?)</strong>', s)
        new = variant_desc(p, pm.group(1) if pm else None)
    else:
        new = generic_desc(old_attr, lang)
    new_attr = html.escape(new, quote=True)
    s = s.replace('content="%s"' % old_attr, 'content="%s"' % new_attr)
    s = s.replace('"description": %s' % json.dumps(old, ensure_ascii=False), '"description": %s' % json.dumps(new, ensure_ascii=False))
    changed += 1
    if changed <= 6 or DRY and changed <= 15:
        print(url, "\n   ", new, len(new))
    if not DRY:
        open(f, "w", encoding="utf-8", newline="").write(s)
print("changed", changed)
