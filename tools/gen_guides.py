"""Create buying guides for the Tanko FC shoe cabinet / FD key-lock locker / FE
phone locker ranges by cloning a live guide (header, byline, author box, schema
shape) and swapping in new article content. Also lists them on /guides/, in
sitemap-guides.xml and llms.txt, and links them from the range pages.
Idempotent. Usage: py tools/gen_guides.py
"""
import html, json, os, re
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "docs")
SITE = "https://www.storagesystem.com.my"
TODAY = date.today()
ISO = TODAY.isoformat()
EN_DATE = "%d %s %d" % (TODAY.day, TODAY.strftime("%B"), TODAY.year)
BM_MONTHS = ["Januari", "Februari", "Mac", "April", "Mei", "Jun", "Julai", "Ogos", "September", "Oktober", "November", "Disember"]
BM_DATE = "%d %s %d" % (TODAY.day, BM_MONTHS[TODAY.month - 1], TODAY.year)
P = json.load(open(os.path.join(ROOT, "products.json"), encoding="utf-8"))
esc = lambda s: html.escape(s, quote=True)


def slug(s):
    s = re.sub(r"[^\w\s-]", "", (s or "").lower())
    return re.sub(r"[\s_]+", "-", s).strip("-")


def vurl(p):
    return "/%s/%s/%s/" % (p["category_slug"], p["family_slug"], slug(p["sku"]))


def img(sku, alt, cap):
    stem = "/asset3/" + sku.replace(" ", "%20")
    return ('<figure class="guide-figure"><picture><source srcset="%s-w800.webp 800w, %s.webp 1200w" sizes="(max-width: 780px) 100vw, 720px" type="image/webp">'
            '<img src="%s.webp" alt="%s" width="1200" height="1200" loading="lazy" decoding="async" class="guide-img"></picture><figcaption>%s</figcaption></figure>') % (
        stem, stem, stem, esc(alt), cap)


# ---- layout table from the product data (base models, no top/legs) --------
def layer(v):
    m = re.match(r"(\d+)\s*\(([^)]*)\)", v or "")
    parts = re.findall(r"([LS])\*(\d+)", m.group(2)) if m else []
    return int(m.group(1)), sum(int(n) for _, n in parts), " + ".join("%s %s" % (n, t) for t, n in parts)


def height(p):
    return int(re.search(r"H(\d+)", p["dimensions"]).group(1))


rows = {}
for p in P:
    if p["family_slug"] in ("fc", "fd") and (p.get("attributes") or {}).get("Accessories") == "None":
        n_l, tot, mix = layer(p["attributes"]["Layer"])
        r = rows.setdefault(p["attributes"]["Layer"], {"l": n_l, "t": tot, "mix": mix, "h": height(p)})
        r[p["family_slug"]] = p
ROWS = sorted(rows.values(), key=lambda r: (r["t"], r["h"]))


def layout_table(bm=False):
    head = ("Pintu", "Lapisan", "Susunan (L = besar, S = kecil)", "Tinggi asas / dengan top (G)", "Kabinet kasut FC", "Loker kunci FD") if bm else \
           ("Doors", "Layers", "Mix (L = large, S = small)", "Height / with top (G)", "Shoe cabinet FC", "Key-lock locker FD")
    body = "".join("<tr><td>%d</td><td>%d</td><td>%s</td><td>%d / %d mm</td><td><a href=\"%s\">%s</a></td><td><a href=\"%s\">%s</a></td></tr>" % (
        r["t"], r["l"], r["mix"], r["h"], r["h"] + 18, vurl(r["fc"]), r["fc"]["sku"], vurl(r["fd"]), r["fd"]["sku"]) for r in ROWS)
    return "<div style=\"overflow-x:auto;\"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>" % (
        "".join("<th>%s</th>" % h for h in head), body)


FE = {p["sku"]: p for p in P if p["family_slug"] == "fe"}


def fe_table(bm=False):
    head = ("Model", "Laci", "Pemasangan", "Saiz") if bm else ("Model", "Drawers", "Mounting", "Size")
    mount = lambda p: ("Beroda 2 inci (200 kg)" if bm else "Mobile, 2-inch PU castors (200 kg)") if p["sku"].endswith("M") else \
        ("Dinding atau atas meja" if bm else "Wall-hung or tabletop")
    body = "".join("<tr><td><a href=\"%s\">%s</a></td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
        vurl(p), p["sku"], p["attributes"]["Storage unit"], mount(p), p["dimensions"]) for p in FE.values())
    return "<div style=\"overflow-x:auto;\"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>" % (
        "".join("<th>%s</th>" % h for h in head), body)


def faq_html(faqs, title):
    return "<h2>%s</h2><div class=\"faq\">%s</div>" % (title, "".join(
        "<details><summary>%s</summary><p>%s</p></details>" % (esc(q), esc(a)) for q, a in faqs))


def sources(bm=False):
    t = "Sumber" if bm else "Sources"
    return ('<aside class="article-sources" style="margin-top:2.5rem;"><h3>%s</h3><ul>'
            '<li>Tanko FC Shoe Cabinet specifications: <a href="https://www.tanko.com.tw/en/products-detail/fc/" rel="noopener" target="_blank">tanko.com.tw</a></li>'
            '<li>Tanko FD Locker (Key Lock) specifications: <a href="https://www.tanko.com.tw/en/products-detail/fd/" rel="noopener" target="_blank">tanko.com.tw</a></li>'
            '<li>Tanko FE Cell Phone Locker specifications: <a href="https://www.tanko.com.tw/en/products-detail/fe/" rel="noopener" target="_blank">tanko.com.tw</a></li>'
            '</ul><p style="font-size:.85rem;">%s</p></aside>') % (t, "Spesifikasi disemak dengan laman Tanko pada " + BM_DATE + "." if bm else "Specifications checked against Tanko's product pages on " + EN_DATE + ".")


CTA_EN = ('<div class="callout" style="margin-top:2.5rem;"><p><strong>Need a layout for your site?</strong> Send us your headcount per shift and the wall length '
          'you have &mdash; we reply with a Tanko layout and a Ringgit quotation. <a href="/enquiry/">Request a quote</a> or '
          '<a href="https://wa.me/60126163088">WhatsApp us</a>. Free delivery and installation in KL and Selangor.</p></div>')
CTA_BM = ('<div class="callout" style="margin-top:2.5rem;"><p><strong>Perlukan susun atur untuk premis anda?</strong> Hantar bilangan pekerja setiap syif dan '
          'panjang dinding &mdash; kami balas dengan susun atur Tanko dan sebut harga dalam Ringgit. <a href="/enquiry/">Minta sebut harga</a> atau '
          '<a href="https://wa.me/60126163088">WhatsApp kami</a>. Penghantaran dan pemasangan percuma di KL dan Selangor.</p></div>')

GUIDES = []

# ------------------------------------------------------------ guide 1 ------
F1 = [("What sizes do Tanko steel shoe cabinets come in?",
       "Every FC layout is W890 x D350 mm. Heights run from 412 mm (3 large or 6 small doors) to 1,612 mm (27 small doors); the desktop top version (G) adds 18 mm."),
      ("How many doors do I need?",
       "One door per person on the largest shift, plus about 10% spare for visitors and new staff. 50 people on a shift is two 27-door FCD-30918 units."),
      ("Can shoe cabinet doors be locked?",
       "The FC shoe cabinet doors close on a magnetic catch and do not lock. If staff need to lock their compartment, choose the FD series: the same frame and layouts with a key lock on every door."),
      ("Is a steel shoe cabinet suitable for a surau or mosque?",
       "Yes. Steel does not rot or attract termites, wipes clean, and the low 2- or 3-layer units (H412 to H572 mm) double as a bench-height shelf at the entrance. Low units can also stand on FCP-2 cabinet legs so the floor underneath can be mopped.")]
GUIDES.append(dict(
    slug="steel-shoe-cabinet-malaysia", lang="en", tpl="steel-locker-buying-guide-malaysia",
    title="Steel Shoe Cabinets for Factories, Cleanrooms & Surau in Malaysia",
    desc="Size a steel shoe cabinet for a Malaysian factory, cleanroom or surau: 12 Tanko FC layouts, 3 to 27 doors, H412 to H1,612 mm, and when to pick key-lock FD.",
    tag="Buyer&#39;s Guide", img="FCD-30918",
    card="Door count, height and lock or no lock — sizing Tanko FC shoe cabinets and FD key-lock lockers for factories, cleanrooms, schools and surau.",
    faqs=F1,
    body=lambda: (
        '<p class="lead">A shoe cabinet decides how fast people get through an entrance and how clean the floor behind it stays. This guide sizes one for a Malaysian factory, cleanroom gowning room, school or surau using Tanko&rsquo;s FC series &mdash; and shows when the key-lock FD version is the better buy.</p>'
        + img("FCD-30918", "Tanko FCD-30918 27-door steel shoe cabinet", "FCD-30918: 27 small doors in a W890 mm footprint, the highest-capacity FC layout.")
        + '<div class="callout"><p><strong>Direct answer:</strong> Count one door per person on your biggest shift and add about 10%. Choose FC (magnetic catch, no lock) where shoes are the only thing stored; choose FD (key lock on every door) where people also leave phones, wallets or keys.</p></div>'
        '<h2>One frame, twelve layouts</h2>'
        '<p>Every FC and FD unit is <strong>W890 x D350 mm</strong>. What changes is the door layout: large (L) doors are the full width of a column for boots, helmets or bags; small (S) doors are one third of that width for a pair of shoes. Doors close on a magnetic catch and hold open at 90&deg;, each has a colour label slot, and FC units come with a tip-over restraint for wall fixing.</p>'
        + layout_table() +
        '<p>Add a desktop top (model suffix <strong>G</strong>, +18 mm) to use a low unit as a seat-height shelf, and cabinet legs (<strong>+ FCP-2</strong>) to lift it off a floor that gets mopped or hosed.</p>'
        '<h2>How to size it for your headcount</h2>'
        '<ul><li><strong>Factory changing area:</strong> one small door per worker on the largest shift. 80 workers = three FCD-30918 (81 doors).</li>'
        '<li><strong>Cleanroom or food-plant gowning:</strong> put the cabinet on the &ldquo;dirty&rdquo; side of the step-over bench so outdoor shoes never cross the line. Pair it with an <a href="/locker/fp/">FP steel bench</a> (W1000 or W1500 mm, 300 kg).</li>'
        '<li><strong>Surau, school or office entrance:</strong> use low 2&ndash;3 layer units (H412&ndash;H572 mm) along the wall so the top doubles as a shelf; mixed L+S layouts such as FCC-30303 hold both shoes and helmets.</li></ul>'
        '<h2>Shoe cabinet or locker? FC vs FD</h2>'
        '<table><thead><tr><th></th><th>FC shoe cabinet</th><th>FD key-lock locker</th></tr></thead><tbody>'
        '<tr><td>Door closure</td><td>Magnetic catch</td><td>Key lock on every door</td></tr>'
        '<tr><td>Best for</td><td>Shoes only, high turnover</td><td>Shoes plus phone, wallet, keys</td></tr>'
        '<tr><td>Layouts and size</td><td colspan="2">Identical: 12 layouts, W890 x D350 mm</td></tr></tbody></table>'
        '<p>Because the frames match, a row can mix both &mdash; FC for visitors at one end, FD for permanent staff at the other. For phones alone, the <a href="/guides/phone-locker-malaysia/">FE phone locker</a> fits 20 or 30 phones in under a metre of wall.</p>'
        + faq_html(F1, "Frequently asked questions") + CTA_EN + sources())))

# ------------------------------------------------------------ guide 2 ------
F2 = [("How many phones does a Tanko phone locker hold?",
       "One phone per drawer: 20 drawers on FEA-420 / FEA-420M (W550 mm) and 30 drawers on FEA-630 / FEA-630M (W800 mm)."),
      ("Will a large phone fit in the drawer?",
       "Each drawer is W107 x D194 x H66 mm inside, which takes a current large-screen phone in a normal case, plus earbuds or a key card."),
      ("Can the phone locker be moved?",
       "Yes. FEA-420M and FEA-630M stand on 2-inch PU castors with a 200 kg load capacity. The non-mobile versions hang on a wall or sit on a table."),
      ("How are the drawers secured?",
       "Every drawer has its own key lock and comes with two keys, and a drawer stop stops it from being pulled all the way out.")]
GUIDES.append(dict(
    slug="phone-locker-malaysia", lang="en", tpl="steel-locker-buying-guide-malaysia",
    title="Phone Lockers for Factories, Cleanrooms & Exam Halls in Malaysia",
    desc="Tanko FE phone lockers hold 20 or 30 phones in key-locked, see-through drawers, wall-hung or mobile. How to size and place them on a Malaysian site.",
    tag="Buyer&#39;s Guide", img="FEA-630M",
    card="20 or 30 key-locked drawers with see-through fronts — where phone lockers work, how to size them, and wall-hung vs mobile.",
    faqs=F2,
    body=lambda: (
        '<p class="lead">More Malaysian sites now keep phones off the floor &mdash; on production lines near moving machinery, in cleanrooms, in R&amp;D areas where photos are not allowed, and in exam halls. A phone locker makes that rule easy to follow: people lock their phone at the door and can see it is safe.</p>'
        + img("FEA-630M", "Tanko FEA-630M mobile 30-drawer phone locker", "FEA-630M: 30 key-locked drawers with see-through fronts, on castors.")
        + '<div class="callout"><p><strong>Direct answer:</strong> Plan one drawer per person on the shift. 20 people &rarr; FEA-420; 30 people &rarr; FEA-630; more &rarr; several units side by side. Pick the M (mobile) version if the locker has to follow a team between rooms.</p></div>'
        '<h2>The four Tanko FE models</h2>' + fe_table() +
        '<p>Every drawer is ABS with a clear PS front window, <strong>W107 x D194 x H66 mm</strong> inside, rated for 10 kg, with its own key lock (two keys) and a coloured label. A drawer stop keeps drawers from being pulled out by accident.</p>'
        '<h2>Where to put it</h2>'
        '<ul><li><strong>At the line or cleanroom entrance</strong>, next to the shoe cabinet, so phones are dropped in the same step as shoes. See the <a href="/guides/steel-shoe-cabinet-malaysia/">shoe cabinet guide</a>.</li>'
        '<li><strong>Wall-hung at eye level</strong> where floor space is tight &mdash; the 241 mm depth keeps it clear of walkways.</li>'
        '<li><strong>On castors (M versions)</strong> for exam halls, training rooms and meetings, where the locker is wheeled in and out with the group.</li></ul>'
        '<h2>Phone locker or small-door locker?</h2>'
        '<p>If people also need to lock away wallets, keys or a lunch box, a <a href="/locker/fd/">key-lock FD locker</a> with small doors (up to 27 per unit, W890 mm) does both jobs. The FE wins when the only item is a phone: 30 drawers in 800 mm of wall, and a see-through front so the owner can check at a glance.</p>'
        + faq_html(F2, "Frequently asked questions") + CTA_EN + sources())))

# ------------------------------------------------------------ guide 3 ------
F3 = [("Apakah saiz kabinet kasut besi Tanko?",
       "Semua susunan FC berukuran W890 x D350 mm. Ketinggian dari 412 mm (3 pintu besar atau 6 pintu kecil) hingga 1,612 mm (27 pintu kecil); versi top meja (G) menambah 18 mm."),
      ("Berapa pintu yang saya perlukan?",
       "Satu pintu untuk setiap orang dalam syif terbesar, tambah kira-kira 10% untuk pelawat. 50 orang = dua unit FCD-30918 (27 pintu setiap satu)."),
      ("Sesuaikah kabinet kasut besi untuk surau atau masjid?",
       "Sesuai. Besi tidak reput atau dimakan anai-anai, mudah dilap, dan unit rendah 2 atau 3 lapisan boleh dijadikan rak di pintu masuk. Kaki kabinet FCP-2 mengangkat unit supaya lantai di bawah mudah dimop."),
      ("Berapa telefon muat dalam loker telefon FE?",
       "Satu telefon setiap laci: 20 laci (FEA-420 / FEA-420M) atau 30 laci (FEA-630 / FEA-630M). Setiap laci berkunci dengan 2 kunci, saiz dalam W107 x D194 x H66 mm.")]
GUIDES.append(dict(
    slug="kabinet-kasut-besi-loker-telefon-malaysia", lang="ms", tpl="loker-besi-malaysia",
    title="Kabinet Kasut Besi & Loker Telefon untuk Kilang, Surau & Sekolah",
    desc="Panduan memilih kabinet kasut besi Tanko FC (3 hingga 27 pintu) dan loker telefon FE (20 atau 30 laci berkunci) untuk kilang, surau dan sekolah di Malaysia.",
    tag="Panduan", img="FCC-30312",
    card="Bilangan pintu, ketinggian dan pilihan berkunci — kabinet kasut besi FC, loker kunci FD dan loker telefon FE untuk kilang, surau dan sekolah.",
    faqs=F3,
    body=lambda: (
        '<p class="lead">Kabinet kasut menentukan berapa cepat orang melalui pintu masuk dan berapa bersih lantai di dalam. Panduan ini membantu memilih kabinet kasut besi Tanko FC, loker kunci FD dan loker telefon FE untuk kilang, bilik bersih, sekolah dan surau di Malaysia.</p>'
        + img("FCC-30312", "Kabinet kasut besi Tanko FCC-30312", "FCC-30312: 15 pintu (3 besar + 12 kecil) dalam satu rangka W890 mm.")
        + '<div class="callout"><p><strong>Jawapan ringkas:</strong> Kira satu pintu bagi setiap orang dalam syif terbesar dan tambah 10%. Pilih FC (penangkap magnet, tanpa kunci) jika hanya kasut disimpan; pilih FD (kunci pada setiap pintu) jika telefon, dompet atau kunci turut disimpan.</p></div>'
        '<h2>Satu rangka, dua belas susunan</h2>'
        '<p>Setiap unit FC dan FD berukuran <strong>W890 x D350 mm</strong>. Pintu besar (L) selebar satu lajur untuk but, topi keselamatan atau beg; pintu kecil (S) satu pertiga lebar untuk sepasang kasut. Pintu ditutup dengan penangkap magnet, boleh dibuka tetap pada 90&deg; dan mempunyai slot label warna.</p>'
        + layout_table(True) +
        '<h2>Loker telefon FE</h2>'
        '<p>Untuk lantai pengeluaran, bilik bersih dan dewan peperiksaan yang melarang telefon, loker FE menyimpan 20 atau 30 telefon dalam laci berkunci dengan muka lutsinar.</p>'
        + fe_table(True) +
        '<h2>Cadangan mengikut premis</h2>'
        '<ul><li><strong>Kilang:</strong> FCD-30918 (27 pintu) untuk pekerja syif, dengan <a href="/locker/fp/">bangku keluli FP</a> di hadapan.</li>'
        '<li><strong>Surau dan masjid:</strong> unit rendah 2&ndash;3 lapisan (H412&ndash;H572 mm) di sepanjang dinding, dengan kaki FCP-2 supaya lantai mudah dimop.</li>'
        '<li><strong>Sekolah dan asrama:</strong> loker kunci FD supaya murid boleh mengunci kasut dan barang peribadi.</li></ul>'
        + faq_html(F3, "Soalan lazim") + CTA_BM + sources(True))))


# ------------------------------------------------------------- build -------
def build(g):
    tpl_url = "/guides/%s/" % g["tpl"]
    url = "/guides/%s/" % g["slug"]
    s = open(os.path.join(D, "guides", g["tpl"], "index.html"), encoding="utf-8").read()
    old_title = re.search(r"<title>([^<]*)</title>", s).group(1)
    old_desc = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
    s = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n?', "", s)
    s = s.replace('<link rel="canonical"', '<link rel="alternate" hreflang="%s" href="%s%s">\n<link rel="alternate" hreflang="x-default" href="%s%s">\n<link rel="canonical"' % (
        "ms-MY" if g["lang"] == "ms" else "en-MY", SITE, url, SITE, url), 1)
    s = s.replace(SITE + tpl_url, SITE + url).replace('href="%s"' % tpl_url, 'href="%s"' % url)
    s = s.replace("<title>%s</title>" % old_title, "<title>%s</title>" % esc(g["title"]))
    s = s.replace('content="%s"' % old_title, 'content="%s"' % esc(g["title"]))
    s = s.replace('content="%s"' % old_desc, 'content="%s"' % esc(g["desc"]))
    og = "%s/asset3/%s.webp" % (SITE, g["img"])
    s = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*', lambda m: m.group(1) + og, s)
    s = re.sub(r'(<meta (?:property="og:image:alt"|name="twitter:image:alt") content=")[^"]*', lambda m: m.group(1) + esc(g["title"]), s)
    # article
    a = re.search(r'<article class="article">[\s\S]*?</article>', s).group(0)
    meta = re.search(r'<div class="article-meta">[\s\S]*?</div>', a).group(0)
    meta = re.sub(r"(Published|Diterbitkan) <time datetime=\"[^\"]*\">[^<]*</time>", lambda m: '%s <time datetime="%s">%s</time>' % (
        m.group(1), ISO, BM_DATE if m.group(1) == "Diterbitkan" else EN_DATE), meta)
    meta = re.sub(r"\s*&middot;\s*(Updated|Dikemas kini) <time[^>]*>[^<]*</time>", "", meta)
    author = re.search(r'<aside class="author-box">[\s\S]*?</aside>', a)
    new_a = ('<article class="article"><div class="tag" style="color:var(--accent);font-weight:700;text-transform:uppercase;letter-spacing:.06em;font-size:.72rem;">%s</div>'
             '<h1>%s</h1>%s%s%s</article>') % (g["tag"], esc(g["title"]), meta, g["body"](), author.group(0) if author else "")
    s = s.replace(a, new_a)
    s = re.sub(r'<span class="current">[^<]*</span>', '<span class="current">%s</span>' % esc(g["title"]), s, count=1)

    def ld(m):
        d = json.loads(m.group(1))
        nodes = d.get("@graph", [d]) if isinstance(d, dict) else d
        for n in nodes:
            t = n.get("@type")
            if t == "Article":
                n.update({"headline": g["title"], "description": g["desc"], "mainEntityOfPage": SITE + url, "datePublished": ISO,
                          "dateModified": ISO, "image": og, "inLanguage": "ms-MY" if g["lang"] == "ms" else "en-MY",
                          "about": "Steel shoe cabinets, key-lock lockers and phone lockers in Malaysia"})
            elif t == "BreadcrumbList" and len(n["itemListElement"]) >= 3:
                n["itemListElement"][-1].update({"name": g["title"], "item": SITE + url})
            elif t == "FAQPage":
                n["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a_}} for q, a_ in g["faqs"]]
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    s = re.sub(r'<script type="application/ld\+json">([\s\S]*?)</script>', ld, s)
    os.makedirs(os.path.join(D, "guides", g["slug"]), exist_ok=True)
    open(os.path.join(D, "guides", g["slug"], "index.html"), "w", encoding="utf-8", newline="").write(s)
    return url


def register(g, url):
    # guides index: card + ItemList
    p = os.path.join(D, "guides", "index.html")
    s = open(p, encoding="utf-8").read()
    if url not in s:
        card = ('<li class="guide-card"><div class="tag">%s</div><h2 class="guide-card-h"><a href="%s">%s</a></h2><p>%s</p>'
                '<a href="%s">Read guide &rarr;</a></li>') % (g["tag"], url, esc(g["title"]), esc(g["card"]), url)
        i = s.find('<li class="guide-card">')
        s = s[:i] + card + s[i:]

        def ld(m):
            d = json.loads(m.group(1))
            for n in (d.get("@graph", [d]) if isinstance(d, dict) else d):
                if n.get("@type") == "CollectionPage" and isinstance(n.get("mainEntity"), dict):
                    it = n["mainEntity"]["itemListElement"]
                    it.append({"@type": "ListItem", "position": len(it) + 1, "url": SITE + url})
                    n["mainEntity"]["numberOfItems"] = len(it)
            return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
        s = re.sub(r'<script type="application/ld\+json">([\s\S]*?)</script>', ld, s)
        open(p, "w", encoding="utf-8", newline="").write(s)
    # sitemap
    p = os.path.join(D, "sitemap-guides.xml")
    s = open(p, encoding="utf-8").read()
    if SITE + url not in s:
        s = s.replace("</urlset>", ("  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n"
                                    "    <image:image>\n      <image:loc>%s/asset3/%s.webp</image:loc>\n      <image:title>%s</image:title>\n    </image:image>\n  </url>\n</urlset>") % (
            SITE, url, ISO, SITE, g["img"], esc(g["title"])))
        open(p, "w", encoding="utf-8", newline="\n").write(s)
        idx = os.path.join(D, "sitemap.xml")
        y = open(idx, encoding="utf-8").read()
        y = re.sub(r"(<loc>%s/sitemap-guides.xml</loc>\s*<lastmod>)[^<]*" % re.escape(SITE), lambda m: m.group(1) + ISO, y)
        open(idx, "w", encoding="utf-8", newline="").write(y)
    # llms.txt
    p = os.path.join(D, "llms.txt")
    s = open(p, encoding="utf-8").read()
    if SITE + url not in s:
        s = s.replace("## Buying guides\n", "## Buying guides\n- [%s](%s%s)\n" % (g["title"], SITE, url), 1)
        open(p, "w", encoding="utf-8", newline="").write(s)


LINKS = {"locker/fc/": ["steel-shoe-cabinet-malaysia"], "locker/fd/": ["steel-shoe-cabinet-malaysia", "phone-locker-malaysia"],
         "locker/fe/": ["phone-locker-malaysia"], "locker/fp/": ["steel-shoe-cabinet-malaysia"],
         "locker/": ["steel-shoe-cabinet-malaysia", "phone-locker-malaysia"], "loker-besi/": ["kabinet-kasut-besi-loker-telefon-malaysia"]}


def link_from_ranges(titles):
    for rel, slugs in LINKS.items():
        p = os.path.join(D, rel, "index.html")
        s = open(p, encoding="utf-8").read()
        if "<!-- guide-links -->" in s:
            continue
        bm = rel.startswith("loker")
        items = "".join('<li><a href="/guides/%s/">%s</a></li>' % (sl, esc(titles[sl])) for sl in slugs)
        block = ('<!-- guide-links --><section class="section" style="padding-top:0;"><div class="container"><h2>%s</h2><ul>%s</ul></div></section>') % (
            "Panduan berkaitan" if bm else "Buying guides", items)
        s = s.replace("</main>", block + "</main>", 1)
        open(p, "w", encoding="utf-8", newline="").write(s)


titles = {}
for g in GUIDES:
    u = build(g)
    register(g, u)
    titles[g["slug"]] = g["title"]
    print("guide", u)
link_from_ranges(titles)
