# -*- coding: utf-8 -*-
"""Build docs/locations/negeri-sembilan/ from the Melaka page's shell.

Only the head fields, JSON-LD (breadcrumb + FAQ) and the article text are new; header, footer,
company data and the "Storage by industry" box come from the live Melaka page.

Run:  python tools/make_location_ns.py
"""
import html, io, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://www.storagesystem.com.my'
SRC = os.path.join(ROOT, 'docs', 'locations', 'melaka', 'index.html')
OUT = os.path.join(ROOT, 'docs', 'locations', 'negeri-sembilan', 'index.html')
URL = SITE + '/locations/negeri-sembilan/'
TITLE = 'Industrial Storage & Workbenches Negeri Sembilan | Primaxs'
DESC = ('Tanko workbenches, tool cabinets and steel lockers for factories in Nilai, Seremban, Senawang, '
        'Sendayan and Port Dickson. Ringgit prices, local warranty.')
H1 = 'Industrial Storage, Workbenches and Lockers in Negeri Sembilan'
IMG = SITE + '/feed-img/asset3__WA-57F.jpg'
ALT = 'Tanko WA-57F heavy duty industrial workbench'
MIDA = 'https://www.mida.gov.my/mida-news/new-industrial-areas-to-spur-growth/'
EDGE = 'https://www.edgeprop.my/content/1916439/secondary-town-boomtown-industrial-rise-seremban%E2%80%93nilai-corridor'

FAQS = [
    ('Do you deliver industrial storage to Negeri Sembilan?',
     'Yes. We deliver to Nilai, Bandar Enstek, Seremban, Senawang, Sendayan, Port Dickson and the rest of the state '
     'from our warehouse in Seri Kembangan, Selangor. Delivery is charged by location and shown as its own line in the '
     'quotation.'),
    ('How long does delivery to Seremban or Nilai take?',
     'Stocked models normally take 3 to 7 working days. Configured or bulk orders take 2 to 4 weeks, and we confirm the '
     'date in the quotation.'),
    ('Can you supply staff lockers for a factory in Negeri Sembilan?',
     'Yes. The range has 122 models, from full-height lockers for overalls to 27-door units for phones and wallets. Tell '
     'us the headcount for each shift and we will plan the number of units and the wall length.'),
    ('Can I see the products before ordering?',
     'Yes. Visit us at 39, Jalan Balakong Jaya 4, Taman Industri Balakong Jaya, Seri Kembangan, Monday to Friday, '
     '9:00 am to 6:00 pm. No appointment is needed to look at stock.'),
]

ARTICLE = '''
<p class="lead">Primaxs supplies Tanko workbenches, tool cabinets, lockers and racking to factories and workshops across Negeri Sembilan. Our warehouse is in Seri Kembangan, Selangor, the next state up, so you can come and look at a bench or a locker before you order it.</p>

<h2>Where we deliver in Negeri Sembilan</h2>
<p>The state had more than 50 industrial areas in January 2025, and more are being opened, <a href="%(mida)s" target="_blank" rel="noopener">according to a report published by MIDA</a>. We deliver to all of them, including:</p>
<ul>
  <li><strong>Nilai and Bandar Enstek:</strong> Nilai Industrial Park and Techpark@Enstek</li>
  <li><strong>Seremban, Senawang and Sungai Gadut:</strong> Senawang Industrial Estate, Oakland Industrial Park and nearby estates</li>
  <li><strong>Sendayan and Labu:</strong> Sendayan TechValley and nearby parks</li>
  <li><strong>Port Dickson:</strong> Springhill Industrial Park and the town</li>
  <li><strong>Other districts:</strong> Rembau, Tampin, Kuala Pilah, Jempol and Jelebu</li>
</ul>

<h2>What to buy first, by type of plant</h2>
<p><a href="%(edge)s" target="_blank" rel="noopener">EdgeProp lists</a> semiconductor, electrical and electronics, automotive, aerospace, pharmaceutical and halal food processing among the state&rsquo;s main industries. Each one needs a different bench.</p>
<table>
<thead><tr><th>Type of plant</th><th>Start with</th><th>Guide price from</th></tr></thead>
<tbody>
<tr><td>Food, halal and pharmaceutical</td><td><a href="/guides/stainless-steel-workbench-food-pharma-malaysia/">304 stainless steel workbenches</a></td><td>RM3,072.75</td></tr>
<tr><td>Electronics and semiconductor</td><td><a href="/guides/esd-anti-static-workbench-malaysia/">Benches with ESD tops</a>, quoted for each project, and <a href="/guides/esd-storage-anti-static-bins-drawers-malaysia/">anti-static drawers</a></td><td>RM325.35 (drawers)</td></tr>
<tr><td>Automotive and machining</td><td><a href="/workbench/wa-57/">2,000 kg workbenches</a> and <a href="/cnc-tool/">CNC tool storage</a></td><td>RM2,385.90 (bench)</td></tr>
<tr><td>Maintenance rooms, any plant</td><td><a href="/tool-cabinet/">Tool cabinets</a> and <a href="/perforated-board/">perforated boards</a></td><td>RM1,025 (cabinet)</td></tr>
<tr><td>Changing rooms, any plant</td><td><a href="/locker/">Steel lockers</a></td><td>RM614.55</td></tr>
</tbody>
</table>

<h2>Setting up a new factory</h2>
<p>If you are moving into a new unit, order storage in the same sequence as the fit-out: lockers and maintenance first, production benches next, spares and racking last. The <a href="/guides/new-factory-storage-fit-out-checklist-malaysia/">new factory checklist</a> gives quantities for each area. One delivery for the whole site usually costs less than several small ones.</p>

<h2>Lockers for factory staff</h2>
<p>The number of lockers depends on headcount and what people store. A 60-person shift needs 20 full-height units, or 3 units with small doors. The <a href="/guides/factory-locker-supplier-malaysia/">factory locker guide</a> shows the units, wall length and cost for 30, 60, 100 and 200 staff.</p>

<h2>Delivery, installation and warranty</h2>
<ul>
  <li><strong>Delivery:</strong> charged by location and shown as its own line in the quotation. Free delivery covers Selangor and Kuala Lumpur only.</li>
  <li><strong>Installation:</strong> tell us the floor and the access, and we will include it in the quotation.</li>
  <li><strong>Lead time:</strong> 3 to 7 working days for stocked models, 2 to 4 weeks for configured or bulk orders.</li>
  <li><strong>Warranty:</strong> 1 year against manufacturing defects, handled from our Selangor office.</li>
</ul>

<div class="callout"><p><strong>Factory or workshop in Negeri Sembilan?</strong> <a href="/enquiry/">Request a quote</a> with your product list, quantities and address. Comparing suppliers? Use our <a href="/guides/workbench-suppliers-malaysia/">workbench supplier checklist</a>.</p></div>
''' % dict(mida=MIDA, edge=EDGE)


def esc(s):
    return html.escape(s, quote=True)


def main():
    h = io.open(SRC, encoding='utf-8', newline='').read().replace('\r\n', '\n')

    def sub(pat, rep, s, n=1):
        new, k = re.subn(pat, lambda m: rep, s, flags=re.S)
        if k != n:
            raise SystemExit('%s: %d matches, expected %d' % (pat, k, n))
        return new
    h = sub(r'<title>.*?</title>', '<title>%s</title>' % esc(TITLE), h)
    h = sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(DESC), h)
    h = sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % esc(TITLE), h)
    h = sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(DESC), h)
    for k in ('property="og:image"', 'name="twitter:image"'):
        h = sub(r'<meta %s content="[^"]*">' % k, '<meta %s content="%s">' % (k, IMG), h)
    for k in ('property="og:image:alt"', 'name="twitter:image:alt"'):
        h = sub(r'<meta %s content="[^"]*">' % k, '<meta %s content="%s">' % (k, ALT), h)
    h = h.replace(SITE + '/locations/melaka/', URL)
    # the language picker is page-specific: tools/add_lang_picker.py adds the right one afterwards
    h = re.sub(r'\n\s*<li class="lang-pick">.*?</li>', '', h, flags=re.S)

    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
    d = json.loads(m.group(1))
    for n in d['@graph']:
        if n.get('@type') == 'BreadcrumbList':
            n['itemListElement'][-1].update(name='Negeri Sembilan', item=URL)
        elif n.get('@type') == 'FAQPage':
            n['mainEntity'] = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQS]
        elif n.get('@type') == 'WebPage':
            for k, v in (('name', TITLE), ('description', DESC), ('url', URL), ('@id', URL + '#webpage'),
                         ('datePublished', '2026-12-22'), ('dateModified', '2026-12-22'), ('image', IMG)):
                if isinstance(n.get(k), str):
                    n[k] = v
        elif n.get('@type') not in ('Organization', 'LocalBusiness'):
            raise SystemExit('unexpected JSON-LD node %s' % n.get('@type'))
    h = h.replace(m.group(0), '<script type="application/ld+json">%s</script>' % json.dumps(d, ensure_ascii=False))

    h = sub(r'<span class="current">[^<]*</span>', '<span class="current">Negeri Sembilan</span>', h)
    h = sub(r'<h1>.*?</h1>', '<h1>%s</h1>' % H1, h)
    h = sub(r'Updated August 2026', 'Updated December 2026', h)
    faq = '\n'.join('        <details><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(a)) for q, a in FAQS)
    art = re.sub(r'(<table>.*?</table>)', r'<div style="overflow-x:auto;-webkit-overflow-scrolling:touch;">\1</div>', ARTICLE, flags=re.S)
    h = sub(r'\n<p class="lead">.*?</details>\n      </div>',
            art + '\n\n      <div class="faq">\n        <h2>Frequently asked questions</h2>\n' + faq + '\n      </div>', h)
    left = [x for x in re.findall(r'[^\n]*[Mm]elaka[^\n]*', h) if '"areaServed"' not in x]
    if left:
        print('still mentions Melaka:', [x.strip()[:160] for x in left])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    io.open(OUT, 'w', encoding='utf-8', newline='').write(h)
    print('wrote', os.path.relpath(OUT, ROOT))


if __name__ == '__main__':
    main()
