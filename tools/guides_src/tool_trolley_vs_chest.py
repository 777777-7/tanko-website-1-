# -*- coding: utf-8 -*-
# Targets (SEOmator, MY monthly, KD 0, 3 Oct 2026): tool cabinet 260, tool trolley 210,
# tool chest trolley 110, tool chest with drawers 110, trolley tool box 110, tool box drawer 110,
# roller cabinet 90, heavy duty tool cabinet 70. GSC: ~1,300 impr on this cluster at pos 35-75.
# PAA (Google MY): how many drawers should a tool trolley have; best tool trolley.
# All model data and prices are from docs/tool-cabinet/ (guide prices, base configuration).

GUIDE = dict(
    slug='tool-trolley-vs-tool-chest-vs-tool-cabinet-malaysia',
    title='Tool Cabinet vs Tool Chest vs Tool Trolley: Drawers & Prices',
    description=('Tool trolley, tool chest or tool cabinet? Compare drawer loads, mobility, locks '
                 'and Ringgit prices from RM1,024, with a decision table for Malaysian workshops.'),
    h1='Tool Trolley vs Tool Chest vs Tool Cabinet: Which Does Your Workshop Need?',
    crumb='Tool Trolley vs Tool Chest vs Tool Cabinet',
    tag='Comparison Guide',
    published='2026-10-03',
    image='/asset3/EGM-1703MA.webp',
    og_image='/feed-img/asset3__EGM-1703MA.jpg',
    image_alt='Tanko EGM-1703MA mobile tool cabinet with lockable drawers, side tray and perforated panel on PU castors',
    caption='A mobile tool cabinet (roller cabinet): drawers of a tool chest, wheels of a trolley, lock of a cabinet.',
    lead=('Walk into any tool shop in Malaysia and the same steel box is sold as a tool trolley, a tool chest, '
          'a roller cabinet and a tool cabinet. The names overlap, but the jobs do not. Which one you need '
          'comes down to three questions: does the work move or stay put, how heavy is the heaviest drawer, '
          'and is the floor shared.'),
    faqs=[
        ('What is the difference between a tool chest and a tool cabinet?',
         'A tool chest is a box of shallow drawers that sits on a bench or on top of another unit. A tool '
         'cabinet is a floor-standing drawer unit, either fixed or on castors. On Tanko cabinets the chest is '
         'an optional top unit that adds drawers at eye level without taking more floor space.'),
        ('Is a tool trolley the same as a roller cabinet?',
         'Not quite. A tool trolley is usually open shelving on castors, sometimes with one or two drawers, '
         'built to carry tools and parts to the job. A roller cabinet is a full drawer cabinet on castors, '
         'with a central lock. Tanko sells both: the EKA-3M and EKB-3M trolleys, and the EGA-2M, EGM-1, EGL-1, '
         'ELA-1, ELS-2 and EA-7M mobile tool cabinets.'),
        ('How many drawers should a tool trolley or tool cabinet have?',
         'Specify by drawer height, not drawer count. Spanners, sockets and screwdrivers belong in shallow '
         'drawers in a single layer; power tools in medium drawers; bulky items in deep drawers. Lay the tools '
         'out, group them by height, then pick the cabinet whose drawer mix matches. Tanko heavy-duty drawers '
         'come from 50mm to 400mm tall.'),
        ('How much does a tool cabinet cost in Malaysia?',
         'Tanko guide prices start from RM1,024.25 for the EKA-3M trolley, RM1,602.65 for the EGA-1 fixed '
         'tool cabinet, RM1,662.90 for the EGA-2M mobile cabinet and RM2,651.00 for the EA-7 heavy-duty '
         'cabinet, before drawer and accessory options. Delivery and installation are free in Selangor and '
         'Kuala Lumpur.'),
        ('Which is best for a home garage?',
         'For occasional home use, a light marketplace tool chest or three-tier service cart is usually enough. '
         'Tanko cabinets are built for workshops and factories where drawers are loaded and opened every '
         'shift, castors cross rough floors, and tools are shared between people.'),
        ('Can I put a perforated board on a tool trolley?',
         'Yes. The panels on the EKA-3M, EKB-3M, EGM-1, EGL-1, ELA-1 and ELS-2 accept standard Tanko '
         'perforated-board hooks, so the most-used tools can hang in view on the trolley itself.'),
        ('What is a tool box cabinet?',
         'A tool box cabinet is a floor-standing steel cabinet of drawers that does the job of several portable tool boxes, with one central lock. Tanko makes them fixed (EGA-1 from RM1,602.65, EA-7 heavy duty from RM2,651.00) and mobile on castors (EGA-2M from RM1,662.90). Delivery and installation are free in Selangor and Kuala Lumpur.'),
        ('How much weight can a tool drawer hold?',
         "It depends on the slide. Tanko standard tool cabinet drawers are rated 45kg (50kg on the ELA-1), heavy-duty EA drawers 100kg, and the EA T drawer 200kg at full extension. Weigh the heaviest drawer's contents and choose a rating with margin to spare."),
        ('How much does a tool trolley cost in Malaysia?',
         'A Tanko tool trolley starts from RM1,024.25 for an open 3-shelf EKA-3M and RM1,060.40 for the EKB-3M with drawers. Roller cabinets with a central lock start from RM1,662.90 (EGA-2M), and the heavy-duty EA-7M with 100kg drawers from RM3,627.05. Light trolleys on marketplaces cost less but carry less per shelf and castor.'),
    ],
    ranges=[
        ('/tool-cabinet/trolley/', 'Tool trolleys', 'EKA-3M open trolley, EKB-3M drawer trolley, EKA-3MS stainless trolley'),
        ('/tool-cabinet/standard-tool-cabinet/', 'Standard tool cabinets', 'EGA-1 fixed, plus the EGA-2M, EGM-1, EGL-1, ELA-1 and ELS-2 mobile cabinets'),
        ('/tool-cabinet/heavy-duty-tool-cabinet/', 'Heavy-duty tool cabinets', 'EA-7, EA-10, EA-12 and the mobile EA-7M, with 100kg and 200kg drawers'),
        ('/tool-cabinet/tilt-out-bins-cart/', 'Tilt out bins cart', 'EKC, for picking small parts on the move'),
        ('/perforated-board/', 'Perforated boards and hooks', 'for the panels on trolleys and cabinets'),
    ],
    sources=[
        'Manufacturer catalogue: <a href="https://www.tanko.com.tw/en/" rel="noopener nofollow" target="_blank">Tanko Enterprise Co., Ltd. (tanko.com.tw)</a>',
        'Workplace safety enforcement: <a href="https://www.dosh.gov.my/" rel="noopener nofollow" target="_blank">DOSH / JKKP Malaysia (dosh.gov.my)</a>',
        'Related: <a href="/guides/tool-cabinet-buying-guide-automotive-workshop-malaysia/">Tool cabinet &amp; roller cabinet buying guide</a> and <a href="/guides/tool-cabinet-maintenance-longevity-malaysia/">tool cabinet maintenance guide</a>',
    ],
    body='''
<div class="callout"><p><strong>Direct answer:</strong> Buy a <strong>tool trolley</strong> when tools and parts travel to the job and loads are light. Add a <strong>tool chest</strong> when you need many shallow drawers in a small footprint. Choose a <strong>tool cabinet</strong> when drawers are heavy, tools are shared, or security matters. Put it on castors (a roller cabinet) if it has to move bay to bay.</p></div>

<h2>The three formats in one line each</h2>
<ul>
  <li><strong>Tool trolley</strong> — a mobile frame of shelves, sometimes with a drawer or two, that carries tools and parts to where the work is. Also sold as a service cart or trolley tool box.</li>
  <li><strong>Tool chest</strong> — a box of shallow drawers that sits on a bench or on top of a cabinet. In the trade, a <em>top chest</em> sits on a roller cabinet to make a tool chest and trolley combination.</li>
  <li><strong><a href="/tool-cabinet/">Tool cabinet</a></strong> — a floor-standing drawer cabinet. Fixed versions stand on leveller screws; mobile versions (roller cabinets) run on castors. Either way, the defining features are rated drawer slides and a central lock.</li>
</ul>

<h2>Side-by-side comparison</h2>
<table>
  <thead><tr><th></th><th>Tool trolley</th><th>Tool chest (top chest)</th><th>Mobile tool cabinet</th><th>Fixed tool cabinet</th></tr></thead>
  <tbody>
    <tr><td>Best for</td><td>Carrying tools and parts to the job</td><td>Dense small tools at eye level</td><td>A full tool set that follows the technician</td><td>Heavy or shared tooling at one point</td></tr>
    <tr><td>Moves?</td><td>Yes, on castors</td><td>Moves with the cabinet below it</td><td>Yes, on castors</td><td>No, leveller screws</td></tr>
    <tr><td>Drawer load (Tanko)</td><td>Open shelves; drawers 35kg on EKB-3M and EKA-3MS</td><td>Matches the cabinet line</td><td>45kg (EGA-2M, EGM-1, EGL-1) to 100kg (EA-7M)</td><td>45kg (EGA-1) to 200kg T drawers (EA range)</td></tr>
    <tr><td>Security</td><td>Mostly open</td><td>Locks with the cabinet</td><td>Central lock</td><td>Central lock</td></tr>
    <tr><td>Tanko guide price</td><td>from RM1,024.25 (EKA-3M)</td><td>Option on EGM-1, EGL-1 and EA cabinets</td><td>from RM1,662.90 (EGA-2M)</td><td>from RM1,602.65 (EGA-1)</td></tr>
  </tbody>
</table>
<p>Prices are guide prices in Ringgit for the base configuration of each line. Drawer layouts, top chests, panels and division boxes are quoted on top.</p>

<h2>When a tool trolley is the right call</h2>
<p>A trolley earns its place when the job moves and the tools have to go with it: assembly cells, line-side maintenance, a technician working round a vehicle or a machine. Tanko makes three:</p>
<ul>
  <li><strong>EKA-3M</strong> — open trolley, W900 × D485 × H850mm, three adjustable shelves with PVC mats, a side tray, and a panel that takes perforated-board hooks. From RM1,024.25.</li>
  <li><strong>EKB-3M</strong> — the same format with drawers added, for a mix of open shelf and enclosed small parts. 15 variants, from RM1,060.40.</li>
  <li><strong>EKA-3MS</strong> — #304 stainless steel, with a 100%-extension drawer rated 35kg on a silent buffer slide. Built for washdown areas, food and pharmaceutical sites. From RM1,674.95.</li>
</ul>
<p>All three run on 4-inch PU castors rated to 400kg, so load capacity is rarely the deciding factor. The choice is between open shelves, which are fast to grab from, and drawers, which keep dust and loose parts contained.</p>
<p>Three-tier service carts sell for under RM100 on Malaysian marketplaces and are fine for a home garage. In a production area, three things separate a working trolley from a disposable one: the castor rating, whether a shelf takes a point load without bowing, and whether the panel and accessories outlast the first year.</p>

<h2>Tool trolley and roller cabinet prices in Malaysia</h2>
<p>Tool trolleys and roller cabinets are sold from about RM100 to over RM5,000 here, which makes prices hard to compare. The price follows how much each drawer and castor carries. These are Tanko guide prices by type.</p>
<div style="overflow-x:auto;-webkit-overflow-scrolling:touch;"><table>
  <thead><tr><th>Budget</th><th>What you get</th><th>Tanko model</th><th>Guide price</th></tr></thead>
  <tbody>
    <tr><td>About RM1,000</td><td>Open 3-shelf trolley, 400kg castors</td><td><a href="/tool-cabinet/eka-3m/">EKA-3M</a></td><td>from RM1,024.25</td></tr>
    <tr><td>RM1,000 to RM2,300</td><td>Trolley with shelves and drawers</td><td><a href="/tool-cabinet/ekb-3m/">EKB-3M</a></td><td>from RM1,060.40</td></tr>
    <tr><td>RM1,600 to RM1,900</td><td>Roller cabinet with 45kg drawers and central lock</td><td><a href="/tool-cabinet/ega-2m/">EGA-2M</a></td><td>from RM1,662.90</td></tr>
    <tr><td>From RM1,675</td><td>Stainless steel trolley for food and pharma</td><td><a href="/tool-cabinet/eka-3ms/">EKA-3MS</a></td><td>from RM1,674.95</td></tr>
    <tr><td>RM2,400 to RM3,600</td><td>Roller cabinet with side tray and tool panel</td><td><a href="/tool-cabinet/egl-1/">EGL-1</a>, <a href="/tool-cabinet/egm-1/">EGM-1</a></td><td>from RM2,410.00</td></tr>
    <tr><td>From RM3,600</td><td>Heavy-duty roller cabinet, 100kg drawers, 1,000kg castors</td><td><a href="/tool-cabinet/ea-7m/">EA-7M</a></td><td>from RM3,627.05</td></tr>
  </tbody>
</table></div>
<p>These are empty units without tools. Delivery and installation are free in Selangor and Kuala Lumpur; outstation delivery is itemised on the quotation.</p>

<h2>When a tool chest makes sense</h2>
<p>A tool chest solves a space problem. Sockets, spanners, pliers, measuring tools and bits are small and flat, and they are easiest to find one layer deep in shallow drawers. A chest puts a stack of those drawers at eye level, on a bench or on top of a cabinet, without using more floor.</p>
<p>On Tanko's range the chest is not a separate loose box. It is an optional <strong>top chest</strong> on the EGM-1 and EGL-1 mobile cabinets and the EA-7, EA-10 and EA-12 heavy-duty cabinets. It is specified and quoted with the cabinet, not bought later as a box balanced on a lid.</p>

<h2>When you need a tool cabinet</h2>
<p>A cabinet is the answer once drawers get heavy or tools are shared. Two specifications decide whether it keeps working: the drawer slide and the lock.</p>
<table>
  <thead><tr><th>Tanko line</th><th>Type</th><th>Drawer rating</th><th>Base</th><th>Guide price</th></tr></thead>
  <tbody>
    <tr><td>EGA-1</td><td>Fixed, standard</td><td>45kg, 95% extension</td><td>Leveller screws</td><td>from RM1,602.65</td></tr>
    <tr><td>EGA-2M</td><td>Mobile, standard</td><td>45kg, 95% extension</td><td>4" PU castors, 400kg</td><td>from RM1,662.90</td></tr>
    <tr><td>EGL-1</td><td>Mobile, standard, side tray and panel</td><td>45kg, 95% extension</td><td>5" × 2" PU castors, 400kg</td><td>from RM2,410.00</td></tr>
    <tr><td>ELA-1</td><td>Mobile, standard</td><td>50kg, 90% extension</td><td>5" × 2" PU castors, 400kg</td><td>from RM2,626.90</td></tr>
    <tr><td>EA-7 / EA-10 / EA-12</td><td>Fixed, heavy duty (H700 / H1000 / H1200)</td><td>100kg standard, 200kg T drawer at 100% extension</td><td>Leveller screws</td><td>from RM2,651.00 / RM3,313.75 / RM3,482.45</td></tr>
    <tr><td>EGM-1</td><td>Mobile, standard, side tray and panel</td><td>45kg, 95% extension</td><td>4" PU castors, 400kg</td><td>from RM2,711.25</td></tr>
    <tr><td>ELS-2</td><td>Mobile, drawers plus shelved cupboard</td><td>60kg per shelf</td><td>4" PU castors, 400kg</td><td>from RM2,819.70</td></tr>
    <tr><td>EA-7M</td><td>Mobile, heavy duty</td><td>100kg, 90% extension</td><td>4" × 2" PU castors, 1,000kg</td><td>from RM3,627.05</td></tr>
  </tbody>
</table>
<p>The pattern is simple. The standard lines (EGA, EGM, EGL, ELA) suit hand tools and power tools. The heavy-duty EA range is for gauges, fixtures, dies and dense tooling that would overload a lighter slide. Every line carries a central lock, which matters most on a cabinet that moves: an unlocked cabinet on wheels is how tooling leaves a workshop.</p>

<h2>How many drawers should a tool trolley or cabinet have?</h2>
<p>This is the question people ask most, and drawer count is the wrong way to answer it. Seven drawers sized for the catalogue photo will still waste half their volume. Size by height instead:</p>
<ol>
  <li><strong>Lay the tool set out</strong> and sort it into height bands.</li>
  <li><strong>Shallow drawers</strong> for spanners, sockets, screwdrivers and measuring tools, one layer deep. Tanko's 50mm and 75mm heavy-duty drawers give 35mm and 57mm of usable height.</li>
  <li><strong>Medium drawers</strong> (100–150mm, 82–132mm usable) for power tools and larger hand tools.</li>
  <li><strong>Deep drawers</strong> (200–400mm, 182–382mm usable) for impact guns, cases and consumables.</li>
  <li><strong>Leave one drawer spare</strong> for growth. Tool sets only get bigger.</li>
</ol>
<p>Then check the weight of the heaviest drawer against the slide rating. If it is close to 45kg, step up to a 100kg heavy-duty drawer rather than relying on the margin.</p>

<h2>Tool drawers and tool box cabinets: what to check</h2>
<p>"Tool box cabinet" and "tool drawer cabinet" are the names many buyers use for the same thing: a steel cabinet of drawers that replaces a stack of loose tool boxes. Whatever it is called, four things decide whether the drawers still work in five years.</p>
<ul>
  <li><strong>Load rating per drawer</strong>, not per cabinet. Tanko standard drawers are rated 45kg (50kg on the ELA-1), heavy-duty EA drawers 100kg, and the EA T drawer 200kg.</li>
  <li><strong>Extension.</strong> The further a drawer opens, the less you lift tools over the front to reach the back. Tanko standard lines open 90–95%; the EA T drawer opens fully.</li>
  <li><strong>Inside the drawer.</strong> Loose tools sliding to the back make a drawer feel full when it is half empty. On the EA heavy-duty cabinets the first drawer takes division boxes at 50–100mm high, 3 × 3 dividers at 150mm and 2 × 2 dividers at 200mm.</li>
  <li><strong>One lock for every drawer.</strong> A central lock secures the whole stack with one key, so no single drawer is left open by mistake.</li>
</ul>
<p>If the drawers need to sit under a work surface rather than stand on their own, drawer cabinets are also built into Tanko <a href="/workbench/heavy-duty/">heavy-duty workbenches</a>.</p>

<h2>Five questions that settle it</h2>
<ol>
  <li><strong>Does the work move, or the worker?</strong> Moving work: trolley or roller cabinet. Fixed work: fixed cabinet.</li>
  <li><strong>What does the heaviest drawer weigh?</strong> Under 45kg: standard line. Over that: heavy-duty EA.</li>
  <li><strong>Are the tools shared?</strong> If so, choose a cabinet with a central lock rather than an open trolley.</li>
  <li><strong>What is the floor like?</strong> Smooth epoxy suits 4-inch castors. Rough concrete, expansion joints and ramps favour the 5" × 2" castors on the EGL-1 and ELA-1.</li>
  <li><strong>Is it wet?</strong> Washdown, food and pharmaceutical areas need stainless: the EKA-3MS trolley.</li>
</ol>

<h2>Combinations that work in Malaysian workshops</h2>
<ul>
  <li><strong>Automotive service bay:</strong> a roller cabinet with top chest per technician, plus one fixed heavy-duty cabinet for shared specialist tools. See <a href="/industries/automotive-workshop/">automotive workshops</a>.</li>
  <li><strong>Production cell:</strong> an EKB-3M drawer trolley per cell, with a <a href="/guides/perforated-board-shadow-board-tool-control-malaysia/">shadow board</a> on the wall for the tools that never leave the station.</li>
  <li><strong>Maintenance store or tool room:</strong> EA-10 or EA-12 heavy-duty cabinets with 200kg T drawers for gauges and fixtures. See <a href="/industries/cnc-machining-tool-room/">CNC machining and tool rooms</a>.</li>
  <li><strong>Food, beverage and pharma:</strong> the EKA-3MS stainless trolley. See <a href="/industries/food-beverage-processing/">food and beverage</a>.</li>
  <li><strong>Packing line:</strong> the EKK-1M packing cart (W1300 × D700 × H1800mm) with a roll holder, tabletop cutter and hook panel.</li>
</ul>

<div class="callout"><p><strong>Pricing note:</strong> The prices above are guide prices for each line's base configuration. Delivery and installation are free in Selangor and Kuala Lumpur; outstation delivery is itemised on the quote. Send us your tool list and floor type and we will <a href="/enquiry/">recommend a configuration and quote it</a>.</p></div>

<p>For the detail on slide ratings, drawer layout and locks, read the <a href="/guides/tool-cabinet-buying-guide-automotive-workshop-malaysia/">tool cabinet and roller cabinet buying guide</a>. To keep a cabinet running for ten years or more in Malaysian humidity, see the <a href="/guides/tool-cabinet-maintenance-longevity-malaysia/">maintenance guide</a>.</p>
''',
)
