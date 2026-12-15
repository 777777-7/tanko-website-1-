"""Refresh model counts in docs/llms.txt + llms-full.txt and the homepage SKU stat
from products.json (only touches families whose live page exists). Usage: py tools/refresh_llms_counts.py"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "docs")
SITE = "https://www.storagesystem.com.my"
P = json.load(open(os.path.join(ROOT, "products.json"), encoding="utf-8"))
fam = {}
def _slug(x):
    x = re.sub(r"[^\w\s-]", "", (x or "").lower()); return re.sub(r"[\s_]+", "-", x).strip("-")
P = [p for p in P if p.get("category_slug") and os.path.exists(os.path.join(D, p["category_slug"], p["family_slug"], _slug(p["sku"]), "index.html"))]
for p in P:
    fam.setdefault((p["category_slug"], p["family_slug"]), []).append(p)
cat_n = {}
for (c, f), v in fam.items():
    cat_n[c] = cat_n.get(c, 0) + len(v)
rd = lambda n: open(os.path.join(D, n), encoding="utf-8").read()
wr = lambda n, s: open(os.path.join(D, n), "w", encoding="utf-8", newline="").write(s)
# llms.txt
s = rd("llms.txt")
s = re.sub(r"(\]\(%s/([a-z-]+)/\): )\d+ SKUs" % re.escape(SITE), lambda m: "%s%d SKUs" % (m.group(1), cat_n.get(m.group(2), 0)) if m.group(2) in cat_n else m.group(0), s)
s = s.replace("20 SKUs. Staff and wallet lockers.", "%d SKUs. Staff, hostel and wallet lockers, key-lock lockers, shoe cabinets, phone lockers and benches." % cat_n["locker"]) \
     .replace("%d SKUs. Staff and wallet lockers." % cat_n["locker"], "%d SKUs. Staff, hostel and wallet lockers, key-lock lockers, shoe cabinets, phone lockers and benches." % cat_n["locker"])
if "FC shoe cabinet" not in s:
    s = s.replace('- 1 to 18 compartments, full-height staff lockers and small "wallet locker" compartment banks',
                  '- 1 to 18 compartments, full-height staff lockers and small "wallet locker" compartment banks\n'
                  '- FD key-lock lockers and FC shoe cabinets: one W890 x D350 mm frame, 12 layouts from 3 to 27 doors (H412 to H1612 mm), optional top (G) and legs (FCP-2)\n'
                  '- FE cell phone lockers: 20 or 30 key-locked see-through drawers, wall-hung or mobile; FP changing-room benches W1000 / W1500 mm, 300 kg')
wr("llms.txt", s)
# llms-full.txt: refresh "N models (" for every family line, add lines for families not yet listed
s = rd("llms-full.txt")
def fix(m):
    url = m.group(2); k = tuple(url[len(SITE) + 1:].strip("/").split("/"))
    return m.group(1) + ("%d models (" % len(fam[k]) if k in fam else m.group(3))
s = re.sub(r"(\((%s/[a-z-]+/[^/)]+/)\): )(\d+ models \()" % re.escape(SITE), fix, s)
NAMES = {"fc": "Shoe Cabinet", "fd": "Locker (Key Lock)", "fe": "Cell Phone Locker with Drawers", "fp": "Bench", "wpk_1": "Packing Station: Tabletop Cutter", "wp-9031": "Monitor Stand"}
for (c, f), v in fam.items():
    if f not in NAMES or "/%s/%s/" % (c, f) in s: continue
    skus = [x["sku"] for x in v]; sizes = sorted({x["dimensions"] for x in v if x.get("dimensions")})
    line = "- %s — Malaysia (%s/%s/%s/): %d models (%s%s); price on request; sizes: %s" % (
        NAMES[f], SITE, c, f, len(v), ", ".join(skus[:6]), " ..." if len(skus) > 6 else "", "; ".join(sizes[:3]) + (" ..." if len(sizes) > 3 else ""))
    anchor = list(re.finditer(r"^- .*\(%s/%s/[^)]+\).*$" % (re.escape(SITE), c), s, re.M))[-1]
    s = s[:anchor.end()] + "\n" + line + s[anchor.end():]
wr("llms-full.txt", s)
# homepage stat
total = len(P); label = "{:,}".format(total // 100 * 100)
for n in ("index.html", "ms/index.html", "zh/index.html", "guides/industrial-storage-solutions-malaysia/index.html"):
    t = rd(n); t2 = re.sub(r"1,[78]00(<sup>\+</sup>|\+)", lambda m: label + m.group(1), t)
    if t2 != t: wr(n, t2); print("stat", n, label)
print("locker", cat_n["locker"], "total", total)
