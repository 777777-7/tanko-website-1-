"""Add a 'New from Tanko' block (new ranges + guides) above the quote CTA on the
EN and BM homepages. Idempotent. Usage: py tools/patch_home_new.py"""
import os, re
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
MARK = "<!-- new-from-tanko -->"
ITEMS = [("/locker/fd/", "FDC-30312", ("Key-lock lockers (FD)", "Loker kunci (FD)"), ("12 layouts, 3 to 27 doors", "12 susunan, 3 hingga 27 pintu")),
         ("/locker/fc/", "FCD-30918", ("Steel shoe cabinets (FC)", "Kabinet kasut besi (FC)"), ("For factories, cleanrooms & surau", "Untuk kilang, bilik bersih & surau")),
         ("/locker/fe/", "FEA-630M", ("Phone lockers (FE)", "Loker telefon (FE)"), ("20 or 30 key-locked drawers", "20 atau 30 laci berkunci")),
         ("/workbench/wp-9031/", "WP-9031 (Black)", ("Monitor stand WP-9031", "Dirian monitor WP-9031"), ("Steel, with document holder & tray", "Keluli, dengan pemegang dokumen"))]
for rel, bm in (("index.html", False), ("ms/index.html", True)):
    p = os.path.join(D, rel); s = open(p, encoding="utf-8").read()
    if MARK in s: print("skip", rel); continue
    k = 1 if bm else 0
    cards = "".join('<li class="fam-card"><a href="%s"><div class="fam-thumb"><img src="/asset3/%s.webp" srcset="/asset3/%s-w800.webp 800w, /asset3/%s.webp 1200w" sizes="(max-width: 700px) 45vw, 280px" alt="%s" width="1200" height="1200" loading="lazy" decoding="async"></div><div class="fam-body"><div class="name">%s</div><div class="meta">%s</div></div></a></li>' % (
        u, i.replace(" ", "%20"), i.replace(" ", "%20"), i.replace(" ", "%20"), n[k], n[k], m[k]) for u, i, n, m in ITEMS)
    guides = ('<p style="margin-top:1rem;">%s <a href="/guides/%s/">%s</a> &middot; <a href="/guides/%s/">%s</a></p>') % (
        ("Panduan:", "kabinet-kasut-besi-loker-telefon-malaysia", "Kabinet kasut besi &amp; loker telefon", "loker-besi-malaysia", "Loker besi") if bm else
        ("Buying guides:", "steel-shoe-cabinet-malaysia", "Steel shoe cabinets", "phone-locker-malaysia", "Phone lockers"))
    block = '%s<section class="section"><div class="container"><h2>%s</h2><p style="color:var(--ink-muted);max-width:60ch;">%s</p><ul class="fam-grid">%s</ul>%s</div></section>' % (
        MARK, "Baharu daripada Tanko" if bm else "New from Tanko",
        "Siri terkini Tanko kini tersedia di Malaysia melalui Primaxs &mdash; minta sebut harga dalam Ringgit." if bm else
        "The latest Tanko ranges, now available in Malaysia through Primaxs &mdash; ask for a Ringgit quotation.", cards, guides)
    m = re.search(r'<section[^>]*>(?:(?!<section).)*?id="cta-h"', s, re.S)
    if not m: print("no cta anchor", rel); continue
    s = s[:m.start()] + block + s[m.start():]
    open(p, "w", encoding="utf-8", newline="").write(s); print("patched", rel)
