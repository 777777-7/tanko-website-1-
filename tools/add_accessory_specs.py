# -*- coding: utf-8 -*-
"""Append accessory specifications that Tanko lists but our Specification tabs lacked (22 Dec 2026).
  python tools/add_accessory_specs.py <folder with the downloaded drawings>
Re-runnable: everything sits between <!-- acc-specs --> markers."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1]
sys.argv = sys.argv[:1]
from add_range_tabs import DOCS, save_image, spec_li  # noqa: E402

BOX = [("TK-8711", "TK-8711 / TK-8712 / TK-8713", "ABS division boxes for a 50 mm first drawer\nTK-8711：W74xD74xH26 mm\nTK-8712：W148xD74xH26 mm\nTK-8713：W148xD148xH26 mm\nBlack (PP / anti-static) is optional"),
       ("TK-8721", "TK-8721 / TK-8722 / TK-8723", "ABS division boxes for a 75 mm first drawer\nTK-8721：W74xD74xH45 mm\nTK-8722：W148xD74xH45 mm\nTK-8723：W148xD148xH45 mm\nBlack (PP / anti-static) is optional"),
       ("TK-8731", "TK-8731 / TK-8732 / TK-8733", "ABS division boxes for a 100 mm first drawer\nTK-8731：W74xD74xH70 mm\nTK-8732：W148xD74xH70 mm\nTK-8733：W148xD148xH70 mm\nBlack (PP / anti-static) is optional")]
TOWER = [("W746", "Power tower", "Dimensions：W746xD646xH250mm\nIncluded per side：Universal socket 110V~220V x 2 sets, air coupling (1 hole) x 1 set\nPower plugs not included")]
TB = [("TB-1016", "TB-1016", "Outer dimensions：W160xD450xH117mm\nInner dimensions：W120xD385xH98mm\nMaterial：PP, PS\nItems included：Colored label, divider\nLoading：10kg per drawer")]
ACC = {
    "ea-7": BOX, "ea-7m": BOX, "ea-12": BOX, "wha-882": TOWER, "whb-88": TOWER, "whb-881": TOWER, "whb-882": TOWER, "rfa_rfb": TB, "sca": TB,
    "ekc": [("EKC-P02", "EKC-P02 / EKC-P07", "Shelf EKC-P02：W630xD230xH40mm, steel, 50kg load capacity\nPerforated board EKC-P07：W632xD14xH455mm, steel")],
    "ra-5": [("W146xD3", "RA-1016", "Outer dimensions：W168xD415xH115mm\nInner dimensions：W146xD374xH95mm\nMaterial：Drawer ▸ ABS, front window ▸ PS\nItems included：Colored label, divider\nLoading：10 kg")],
    "ra-9091": [("RPB-92", "RPB-92 / RPB-91", "Pull-out shelf RPB-92：W733xD444mm, steel, 45kg load capacity\nDrawer set RPB-91：W865xD425xH312mm, steel, 45kg load capacity")],
    "dd-3": [("W1000xD", "DD-31 / DD-32 shelf", "Dimensions：W1000xD448xH216 mm\nLoading：50kg load capacity")],
}
for fam, items in ACC.items():
    page = [x for x in glob.glob(os.path.join(DOCS, "*", fam, "index.html"))][0]
    s = open(page, encoding="utf-8", newline="").read()
    s = re.sub(r"<!-- acc-specs -->[\s\S]*?<!-- /acc-specs -->", "", s)
    if fam == "ra-9091":   # shelf and drawer set were merged under RPB-91
        s = re.sub(r'<div class="pspec-block">\s*<div class="pspec-image"><img src="/asset_content/ra-9091/exp3_spec4\.webp"[\s\S]*?</ul>\s*</div>\s*</div>\s*', "", s)
    lis = ""
    for key, head, text in items:
        src = glob.glob(os.path.join(SRC, "%s_%s_before.*" % (fam, key[:7])))[0]
        rel = "%s/spec_acc_%s" % (fam, re.sub(r"[^a-z0-9]", "", key.lower()))
        lis += spec_li(rel, save_image(src, rel), head, text, alt=head + " — Tanko accessory")
    a = s.index('class="ptab-panel" data-tab="spec_blocks"')
    b = s.index('<div class="ptab-panel"', a) if '<div class="ptab-panel"' in s[a:] else s.index("</section>", a)
    k = s.rindex("</div>", a, b)
    if '<div class="ptab-panel"' not in s[a:]:          # spec tab is the last panel
        for _ in range(2):
            k = s.rindex("</div>", a, k)
    s = s[:k] + '<!-- acc-specs --><ul class="pfeat" style="margin-top:16px;">%s</ul><!-- /acc-specs -->' % lis + s[k:]
    open(page, "w", encoding="utf-8", newline="").write(s)
    print(fam, len(items), "last-panel" if '<div class="ptab-panel"' not in s[a:] else "")
