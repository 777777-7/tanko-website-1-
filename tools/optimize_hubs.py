"""Rewrite template titles/descriptions on family (picker) pages and
subcategory pages with real data: search noun + "Malaysia", model count,
width range, lowest reference price and the free KL/Selangor delivery offer.
Keyword choice comes from Search Console queries (Dec 2026): buyers search
"<product> malaysia", "heavy duty", "with drawers", "on wheels".
Updates <title>, og:title, meta/og description and matching JSON-LD text.
Usage: py tools/optimize_hubs.py [--dry]
"""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "docs")
DRY = "--dry" in sys.argv
CATS = {"workbench": "Workbench", "tool-cabinet": "Tool Cabinet", "cnc-tool": "CNC Tool Cabinet", "workstation": "Workstation",
        "locker": "Locker", "parts-cabinet": "Parts Cabinet", "perforated-board": "Perforated Board", "hanger-rack": "Hanger Rack",
        "documents-cabinet": "Document Cabinet", "rack": "Rack", "household-items": "Drawer Cabinet"}
NOUNS = {"workbench": r"work ?bench|benchwork|packing station", "tool-cabinet": r"cabinet|trolley|cart|chest",
         "cnc-tool": r"cnc", "workstation": r"workstation|station", "locker": r"locker|cabinet|bench",
         "parts-cabinet": r"cabinet|bin|case|rack|drawer", "perforated-board": r"board|hook|hanger|tray|holder|bin",
         "hanger-rack": r"rack|panel", "documents-cabinet": r"cabinet|tray|document", "rack": r"rack",
         "household-items": r"drawer|cabinet|chest"}
DELIV = "Free delivery and installation in KL and Selangor."
esc = lambda s: html.escape(s, quote=True)


def price_of(page):
    s = open(page, encoding="utf-8").read()
    m = re.search(r'<div class="ref-price">Reference price: <strong>RM\s?([\d,]+(?:\.\d+)?)</strong>', s)
    return float(m.group(1).replace(",", "")) if m else None


def fam_stats(fam_dir):
    prices, widths, n = [], [], 0
    for v in glob.glob(os.path.join(fam_dir, "*", "index.html")):
        n += 1
        p = price_of(v)
        if p:
            prices.append(p)
    return n, (min(prices) if prices else None)


def rm(x):
    return "RM{:,.0f}".format(x) if x >= 100 else "RM{:,.2f}".format(x)


def fit(parts, n=155):
    out = ""
    for p in parts:
        if not p:
            continue
        c = (out + " " + p).strip()
        if len(c) <= n:
            out = c
    return out


def clean_name(name):
    name = html.unescape(name)
    name = re.sub(r"\s*\((?=[A-Z0-9\- ]*\d)[A-Z0-9\- +]+\)\s*$", "", name)   # trailing (SKU)
    name = re.sub(r"\s+—\s+(Workbenches|Tool Cabinets|Lockers)$", "", name)
    name = name.replace("Benchwork — ", "Fitter's Workbench ").replace(" — ", " ")
    return re.sub(r"\s+", " ", name).strip()


def set_meta(s, title, desc):
    old_t = re.search(r"<title>([^<]*)</title>", s).group(1)
    old_d = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
    s = s.replace("<title>%s</title>" % old_t, "<title>%s</title>" % esc(title))
    s = s.replace('property="og:title" content="%s"' % old_t, 'property="og:title" content="%s"' % esc(title))
    s = s.replace('content="%s"' % old_d, 'content="%s"' % esc(desc))
    od = html.unescape(old_d)
    s = s.replace('"description": %s' % json.dumps(od, ensure_ascii=False), '"description": %s' % json.dumps(desc, ensure_ascii=False))
    return s


changed = 0
for cat, noun in CATS.items():
    for f in sorted(glob.glob(os.path.join(D, cat, "*", "index.html"))):
        s = open(f, encoding="utf-8").read()
        d = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))
        fam_dir = os.path.dirname(f)
        if 'id="picker-data"' in s and "variants with side-by-side" in d:
            data = json.loads(re.search(r'<script[^>]*id="picker-data"[^>]*>([\s\S]*?)</script>', s).group(1))
            n, low = fam_stats(fam_dir)
            name = clean_name(data.get("family") or "")
            if not re.search(NOUNS[cat], name, re.I):
                name = "%s %s" % (name, noun)
            ws = sorted({int(m) for v in data["variants"] for m in re.findall(r"W(\d{3,4})", v.get("dims") or "")})
            wtxt = ("W%d mm" % ws[0]) if len(ws) == 1 else ("W%d–%d mm" % (ws[0], ws[-1])) if ws else ""
            code = os.path.basename(fam_dir).upper().replace("_", "-")
            if code.replace("-", "") in name.upper().replace("-", "").replace(" ", ""):
                code = ""
            label = ("%s %s" % (name, code)).strip()
            title = "%s Malaysia — %s" % (label, ("from " + rm(low)) if low else "%d models" % n)
            if len(title) > 60:
                title = "%s — %s" % (label, ("from " + rm(low)) if low else "%d models" % n)
            if len(title + " | Primaxs") <= 68:
                title += " | Primaxs"
            axes = [a["label"] for a in data.get("axes", []) if a.get("key") != "__model__" and len(a["values"]) > 1]
            loads = sorted({v.get("load") for v in data["variants"] if v.get("load")}, key=len)
            desc = fit(["Tanko %s in Malaysia: %d model%s%s%s." % (label, n, "s" if n != 1 else "", (", " + wtxt) if wtxt else "",
                                                                      (", load " + loads[0]) if loads and len(loads[0]) < 25 else ""),
                        ("Reference prices from %s." % rm(low)) if low else "Price on request.",
                        ("Choose %s." % ", ".join(x.lower() for x in axes[:3])) if axes else "", DELIV, "Ringgit quote from Primaxs."])
        elif "range within our" in d:
            fams = sorted(set(re.findall(r'href="/%s/([a-z0-9_\-]+)/"' % cat, re.search(r"<main\b[\s\S]*?</main>", s).group(0))))
            fams = [x for x in fams if os.path.isdir(os.path.join(D, cat, x)) and x != os.path.basename(fam_dir)]
            lows = [fam_stats(os.path.join(D, cat, x))[1] for x in fams]
            lows = [x for x in lows if x]
            sub = html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>([\s\S]*?)</h1>", s).group(1))).split("—")[0].strip()
            title = "%s Malaysia%s | Primaxs" % (sub, (" — from " + rm(min(lows))) if lows else "")
            desc = fit(["Tanko %s in Malaysia: %d model lines, compared side by side with sizes and specifications." % (sub.lower(), len(fams)),
                        ("Prices from %s." % rm(min(lows))) if lows else "", DELIV, "Exclusive distributor Primaxs."])
        else:
            continue
        s2 = set_meta(s, title, desc)
        if s2 != s:
            changed += 1
            if changed <= 8 or DRY and changed <= 25:
                print(os.path.relpath(f, D), "\n   T:", title, len(title), "\n   D:", desc, len(desc))
            if not DRY:
                open(f, "w", encoding="utf-8", newline="").write(s2)
print("changed", changed)
