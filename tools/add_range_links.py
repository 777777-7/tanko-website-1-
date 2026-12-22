# -*- coding: utf-8 -*-
"""Link every range page to its sub-category page and the buying guides that fit it.
155 of 159 range pages had no guide link at all (22 Dec 2026).
  python tools/add_range_links.py [--dry]     # re-runnable, rebuilds <!-- range-links --> blocks
Pages that already link to a guide by hand (locker/fc, fd, fe, fp) are left alone."""
import collections, glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
G = {  # key: (guide slug, link text)
    "tt": ("tool-trolley-vs-tool-chest-vs-tool-cabinet-malaysia", "Tool cabinet vs tool chest vs trolley: which to buy"),
    "ta": ("tool-cabinet-buying-guide-automotive-workshop-malaysia", "Tool cabinet buying guide for workshops"),
    "tm": ("tool-cabinet-maintenance-longevity-malaysia", "How to maintain a tool cabinet"),
    "wb": ("how-to-choose-a-workbench-malaysia", "How to choose a workbench"),
    "hd": ("heavy-duty-workbench-fabrication-welding-malaysia", "Heavy duty workbench guide: loads and tops"),
    "top": ("workbench-top-material-guide-malaysia", "Workbench top materials compared"),
    "ht": ("workbench-height-ergonomics-malaysia", "How high should a workbench be?"),
    "ss": ("stainless-steel-workbench-food-pharma-malaysia", "Stainless steel benches for food, pharma and labs"),
    "esd": ("esd-anti-static-workbench-malaysia", "ESD and anti-static workbench guide"),
    "es": ("esd-storage-anti-static-bins-drawers-malaysia", "ESD storage: anti-static drawers and bins"),
    "cnc": ("cnc-tool-storage-management-malaysia", "CNC tool storage guide: BT, HSK and ISO"),
    "ws": ("modular-workstations-5s-workplace-organisation-malaysia", "Modular workstations and 5S layout"),
    "hr": ("hanger-rack-louvre-panel-bin-storage-malaysia", "Hanger racks and louvre panels for bins"),
    "pb": ("parts-bin-document-storage-spares-room-malaysia", "Parts, bin and document storage for spares rooms"),
    "doc": ("document-cabinet-a4-filing-production-office-malaysia", "Steel document cabinets for production offices"),
    "sh": ("perforated-board-shadow-board-tool-control-malaysia", "Shadow boards and tool control"),
    "mp": ("metal-pegboard-malaysia", "Metal pegboard: sizes, hooks and prices"),
    "dw": ("pegboard-display-wall-shop-showroom-malaysia", "Pegboard display walls for shops"),
    "rk": ("warehouse-racking-mould-rack-shelving-malaysia", "Warehouse racking, mould racks and shelving guide"),
    "lk": ("steel-locker-buying-guide-malaysia", "Steel locker buying guide"),
    "ph": ("phone-locker-malaysia", "Phone lockers: sizes and price per phone"),
    "st": ("industrial-storage-solutions-malaysia", "Industrial storage systems in Malaysia: types and prices"),
}
SUB = {
    "tool-cabinet/heavy-duty-tool-cabinet": ("Heavy duty tool cabinets: sizes and prices", "tt tm"),
    "tool-cabinet/standard-tool-cabinet": ("Standard tool cabinets compared", "tt ta tm"),
    "tool-cabinet/trolley": ("Tool trolleys compared", "tt ta"),
    "tool-cabinet/tilt-out-bins-cart": ("Tilt out bin carts", "tt pb"),
    "workbench/heavy-duty": ("Heavy duty workbenches compared", "hd wb top"),
    "workbench/stainless-steel": ("Stainless steel workbenches compared", "ss top"),
    "workbench/professional": ("Professional workbenches compared", "wb top ht"),
    "workbench/performance": ("Performance workbenches compared", "wb esd es ht"),
    "workbench/hexagonal": ("Hexagonal workbenches", "wb hd"),
    "workbench/packing-station": ("Packing station workbenches", "wb ht"),
    "workbench/workbench-accessories": ("Workbench accessories", "wb hd"),
    "workstation/professional": ("Professional workstations compared", "ws esd es ht"),
    "workstation/classic": ("Classic workstations compared", "ws esd es"),
    "cnc-tool/cnc-tool-cabinet": ("CNC tool cabinets compared", "cnc"),
    "cnc-tool/cnc-tool-cabinet-with-door": ("CNC tool cabinets with doors", "cnc"),
    "cnc-tool/cnc-trolley": ("CNC tool trolleys", "cnc"),
    "documents-cabinet/documents-cabinet": ("Document cabinets compared", "doc pb"),
    "documents-cabinet/documents-tray": ("Document trays", "doc"),
    "hanger-rack/hanger-rack": ("Hanger racks compared", "hr es st"),
    "hanger-rack/display-stand": ("Display stands", "dw hr"),
    "parts-cabinet/parts-cabinet": ("Parts cabinets compared", "pb es st"),
    "parts-cabinet/parts-bin": ("Parts bins compared", "pb es"),
    "parts-cabinet/team-case": ("Tilt out bins and team cases", "pb"),
    "perforated-board/perforated-board": ("Perforated boards compared", "mp sh dw"),
    "perforated-board/hangers": ("Pegboard hangers", "mp sh"),
    "perforated-board/hooks": ("Pegboard hooks", "mp sh"),
    "rack/mould-rack": ("Mould racks compared", "rk st"),
    "rack/pull-out-rack": ("Pull-out racks", "rk st"),
}
EXTRA = {"tool-cabinet/ekk-1m": ["tool-cabinet/trolley"], "perforated-board/kp-47": ["perforated-board/hangers"],
         "workbench/wp-9031": ["workbench/workbench-accessories"], "workbench/wpk_1": ["workbench/packing-station"]}
CAT = {"locker": "lk ph st", "household-items": "lk"}


def main_of(s):
    return s[s.find("<main"):s.find("</main>")]


def run():
    dry = "--dry" in sys.argv
    P = json.load(open(os.path.join(ROOT, "products.json"), encoding="utf-8"))
    fam = sorted({p["category_slug"] + "/" + p["family_slug"] for p in P})
    subs = collections.defaultdict(list)
    for sub in SUB:
        m = main_of(open(os.path.join(DOCS, sub, "index.html"), encoding="utf-8").read())
        for x in set(re.findall(r'href="/([a-z-]+/[^"/]+)/"', m)):
            if x in fam:
                subs[x].append(sub)
    for k, v in EXTRA.items():
        subs[k] += [x for x in v if x not in subs[k]]
    n = links = 0
    for f in fam:
        page = os.path.join(DOCS, f, "index.html")
        s = o = open(page, encoding="utf-8", newline="").read()
        s = re.sub(r"<!-- range-links -->[\s\S]*?<!-- /range-links -->", "", s)
        if re.search(r'href="/guides/[a-z]', main_of(s)):
            continue
        ss = sorted(subs[f], key=lambda x: list(SUB).index(x))
        if f.startswith("workbench/") and re.search(r"(s|ms)$", f) and "workbench/stainless-steel" in ss:
            ss = ["workbench/stainless-steel"]
        keys = []
        for x in ss:
            keys += [k for k in SUB[x][1].split() if k not in keys]
        if not ss:
            keys = CAT.get(f.split("/")[0], "").split()
        assert keys, f
        li = ['<li><a href="/%s/">%s</a></li>' % (x, SUB[x][0]) for x in ss]
        li += ['<li><a href="/guides/%s/">%s</a></li>' % G[k] for k in keys[:4]]
        block = ('<!-- range-links --><section class="section" style="padding-top:0;"><div class="container"><h2>Compare and choose</h2>'
                 '<ul>%s</ul></div></section><!-- /range-links -->') % "".join(li)
        i, a = s.find("</main>"), s.find("<main")
        for mark in ("<!-- picker -->", '<script type="application/json" id="picker-data"'):
            j = s.find(mark, a, i)
            if j > 0:
                i = j
                break
        before = s[a:i].rstrip()
        assert before.endswith(("</section>", "-->", "</div>")), (f, before[-60:])
        assert before.count("<section") == before.count("</section>"), f
        s = s[:i] + block + s[i:]
        n += 1
        links += len(li)
        if s != o and not dry:
            open(page, "w", encoding="utf-8", newline="").write(s)
    for slug, _ in G.values():
        assert os.path.exists(os.path.join(DOCS, "guides", slug, "index.html")), slug
    print("pages", n, "links", links)


run()
