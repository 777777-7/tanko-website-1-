# -*- coding: utf-8 -*-
"""Additive sections + FAQs for searches and AI answers where we were weak (22 Dec 2026).
  python tools/add_demand_sections.py [--dry]    # safe to re-run: skips anything already on the page
Titles, URLs and descriptions are never touched."""
import html, json, os, re, sys
DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
DRY = "--dry" in sys.argv


def table(head, rows):
    return ('<div style="overflow-x:auto;-webkit-overflow-scrolling:touch;"><table>\n  <thead><tr>%s</tr></thead>\n  <tbody>\n%s\n  </tbody>\n</table></div>'
            % ("".join("<th>%s</th>" % h for h in head),
               "\n".join("    <tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows)))


L = lambda u, t: '<a href="%s">%s</a>' % (u, t)
FREE = "Delivery and installation are free in Selangor and Kuala Lumpur; outstation delivery is itemised on the quotation."
OUT = "Outstation delivery is itemised on the quotation."

J = {}
J["locations/penang"] = dict(before="<h2>Storage racks and parts bins in Penang</h2>", sec="""<h2>Workbench, ESD storage and tool cabinet prices for Penang factories</h2>
<p>Primaxs supplies Penang electronics, semiconductor and precision engineering plants from its Selangor warehouse. These are the Tanko ranges they ask about most, with Ringgit guide prices, so you can budget before you send an enquiry.</p>
""" + table(["Area of the plant", "Tanko range", "Guide price"], [
    ["Assembly and test benches", L("/workbench/we1200/", "WE1200 bench, W1200mm") + "; " + L("/workbench/wb-57/", "WB-57 bench, W1500mm"), "from RM903.75; from RM1,277.30"],
    ["Component store (ESD)", L("/parts-cabinet/tki-2/", "TKI-2 cabinets with black anti-static drawers") + ", 10^4 to 10^6 ohm", "RM325.35 (20 drawers) to RM1,156.80 (75)"],
    ["Maintenance and equipment engineering", L("/tool-cabinet/ea-7/", "EA-7 tool cabinet") + ", 100kg drawers; " + L("/tool-cabinet/ea-7m/", "EA-7M on castors"), "from RM2,651.00; from RM3,627.05"],
    ["Machine shop and tool room", L("/cnc-tool/san-33/", "SAN-33 CNC tool cabinet with door") + "; " + L("/workbench/wa-57/", "WA-57 heavy-duty bench"), "from RM2,024.40; from RM2,385.90"],
    ["Cleanroom or line entrance", L("/locker/fe/", "FE phone lockers") + "; " + L("/locker/fc/", "FC shoe cabinets"), "RM1,024.25 for 20 phones; from RM578.40"],
]) + """
<p>For ESD benches, the top material and the grounding set are quoted for each project, so tell us the resistance range in your ESD control plan. """ + OUT + """</p>

<h2>New plants and expansions in Bayan Lepas, Batu Kawan and Bandar Cassia</h2>
<p>If you are fitting out a new building, send the floor plan or a list of areas with headcount per shift. You get one Ringgit quotation covering benches, tool storage, parts cabinets and lockers. Confirm the counts six to eight weeks before start-up: stocked models take 3 to 7 working days and configured or bulk orders 2 to 4 weeks. The """ + L("/guides/new-factory-storage-fit-out-checklist-malaysia/", "new factory storage checklist") + """ lists what each area needs.</p>

""", faq=[
    ("Who supplies ESD workbenches and tool cabinets to electronics factories in Penang?", "Primaxs Marketing (M) Sdn Bhd, the exclusive Malaysia distributor for Tanko, supplies workbenches (from RM903.75), anti-static drawer cabinets (from RM325.35) and heavy-duty tool cabinets (from RM2,651.00) to factories in Bayan Lepas, Batu Kawan and Seberang Perai from its Selangor warehouse. ESD tops and grounding are quoted per project."),
    ("Can you quote a whole new factory in Penang at once?", "Yes. Send the floor plan or a list of areas with headcount, and we return one Ringgit quotation for benches, tool cabinets, parts storage, racks and lockers, with the lead time for each line and delivery to Penang itemised."),
])
J["locations/johor"] = dict(before="<h2>Delivery across Johor</h2>", sec="""<h2>Workbench, tool cabinet and mould rack prices for Johor factories</h2>
<p>Many suppliers in Johor list products without a price. These are Tanko guide prices in Ringgit for the ranges Johor workshops and plants ask about most.</p>
""" + table(["What you need", "Tanko range", "Guide price"], [
    ["Workbench for assembly or repair", L("/workbench/wb-57/", "WB-57, W1500mm") + "; " + L("/workbench/wb-67/", "WB-67"), "from RM1,277.30; from RM1,458.05"],
    ["Heavy-duty workbench for fabrication", L("/workbench/wa-57/", "WA-57, W1500mm") + "; " + L("/workbench/wa-67/", "WA-67"), "from RM2,385.90; from RM2,747.40"],
    ["Mobile tool cabinet for mechanics", L("/tool-cabinet/ega-2m/", "EGA-2M") + "; " + L("/tool-cabinet/egl-1/", "EGL-1"), "from RM1,662.90; from RM2,410.00"],
    ["Heavy-duty tool cabinet, 100kg drawers", L("/tool-cabinet/ea-7/", "EA-7") + "; " + L("/tool-cabinet/ea-10/", "EA-10"), "from RM2,651.00; from RM3,313.75"],
    ["Mould rack for injection moulding", L("/rack/mb-2/", "MB-2, 2 columns") + "; " + L("/rack/mb-3/", "MB-3, 3 columns, 1,000kg levels"), "from RM9,471.30; from RM13,857.50"],
    ["Lockers for shift workers", L("/locker/fd/", "FD key-lock lockers"), "from RM614.55"],
]) + """
<p>We supply storage for tools, parts and moulds. We do not supply pallet racking or run warehouse services. """ + OUT + """ Prefer Malay? See """ + L("/meja-kerja/", "meja kerja") + """ and """ + L("/kabinet-alat/", "kabinet alat") + """.</p>

""", faq=[
    ("How much do workbenches and tool cabinets cost in Johor?", "Tanko workbenches start from RM903.75, heavy-duty benches from RM2,385.90, mobile tool cabinets from RM1,662.90 and heavy-duty tool cabinets with 100kg drawers from RM2,651.00. These are guide prices; delivery to Johor is itemised on the quotation."),
    ("Do you supply mould racks to injection moulding factories in Johor?", "Yes. Tanko pull-out mould racks are supplied across Johor: MB-2 with two columns from RM9,471.30 and MB-3 with three columns from RM13,857.50, with levels rated to 1,000kg on the MB-3 and an optional hoist rail."),
])
J["locations/kuala-lumpur-selangor"] = dict(before="<h2>Delivery across the Klang Valley</h2>", sec="""<h2>Fitting out a new factory in Selangor</h2>
<p>New plants are going up across Selangor, from Banting and Kota Seri Langat to Rawang, Serendah and Petaling Jaya. Benches, tool storage and lockers are usually the last items ordered, and the first ones missed when production starts. Here is what a typical fit-out covers, with Ringgit guide prices.</p>
""" + table(["Area", "What it usually needs", "Guide price"], [
    ["Production and assembly", L("/workbench/", "Workbenches") + " and " + L("/workstation/", "workstations"), "from RM903.75; from RM927.85"],
    ["Maintenance and tool room", L("/tool-cabinet/heavy-duty-tool-cabinet/", "Heavy-duty tool cabinets") + ", " + L("/perforated-board/", "shadow boards"), "cabinets from RM2,651.00"],
    ["Spares and component store", L("/parts-cabinet/", "Parts cabinets") + ", with anti-static drawers for electronics", "from RM289.20; anti-static from RM325.35"],
    ["Moulding shop", L("/rack/mould-rack/", "Mould racks") + " with pull-out levels", "from RM9,471.30"],
    ["Changing room and entrance", L("/locker/", "Lockers") + ", shoe cabinets and " + L("/guides/phone-locker-malaysia/", "phone lockers"), "from RM614.55; phone lockers from RM1,024.25"],
]) + """
<p>Send the floor plan or a list of areas with headcount per shift, and you get one quotation for everything. Delivery and installation are free in Selangor and Kuala Lumpur. Confirm the counts six to eight weeks before start-up; the """ + L("/guides/new-factory-storage-fit-out-checklist-malaysia/", "new factory storage checklist") + """ shows the order sequence.</p>

""", faq=[
    ("Who can fit out a new factory in Selangor with workbenches, tool cabinets and lockers?", "Primaxs Marketing (M) Sdn Bhd in Balakong supplies and installs Tanko workbenches, tool cabinets, parts storage, mould racks and lockers for new plants across Selangor, with one quotation for the whole site. Delivery and installation are free in Selangor and Kuala Lumpur. Stocked models take 3 to 7 working days and configured or bulk orders 2 to 4 weeks."),
], sub=[("Setia Alam, Rawang, Sungai Buloh and Petaling Jaya. Delivery cost is confirmed in your quotation.",
         "Setia Alam, Rawang, Sungai Buloh and Petaling Jaya. Delivery and installation are free in Selangor and Kuala Lumpur.")])
J["guides/phone-locker-malaysia"] = dict(before="<h2>Phone locker or small-door locker?</h2>", sec="""<h2>Phone locker price in Malaysia: what you pay per phone</h2>
<p>Compare phone lockers by the cost of each compartment, not by the cabinet. On guide prices, the 20-drawer FEA-420 works out at about RM51 per phone and the 30-drawer FEA-630 at about RM49 per phone. Castors add RM72 to RM84 per unit.</p>
""" + table(["Staff on one shift", "Suggested set", "Guide price", "Per phone"], [
    ["Up to 20", "1 x FEA-420", "RM1,024.25", "about RM51"],
    ["Up to 30", "1 x FEA-630", "RM1,482.15", "about RM49"],
    ["Up to 60", "2 x FEA-630", "RM2,964.30", "about RM49"],
    ["Up to 90", "3 x FEA-630", "RM4,446.45", "about RM49"],
]) + """
<p>General steel lockers with 12 to 30 compartments can cost less per cabinet. They are built for bags and clothes, so check three things before using one for phones: how deep it is against the wall, whether you can see that a compartment is empty without opening it, and whether each door has its own key. """ + FREE + """</p>
""", faq=[
    ("How much does a phone locker cost in Malaysia?", "Tanko phone lockers from Primaxs are RM1,024.25 for 20 drawers (FEA-420) and RM1,482.15 for 30 drawers (FEA-630), about RM49 to RM51 per phone. Versions on castors are RM1,096.55 and RM1,566.50. Delivery and installation are free in Selangor and Kuala Lumpur."),
    ("Where can I buy a phone locker for factory employees in Malaysia?", "Primaxs Marketing (M) Sdn Bhd in Balakong, Selangor, supplies Tanko phone lockers with 20 or 30 individually key-locked drawers for production lines, cleanrooms, exam halls and offices. Send your headcount per shift for a layout and a Ringgit quotation."),
])
J["guides/tool-trolley-vs-tool-chest-vs-tool-cabinet-malaysia"] = dict(before="<h2>When a tool chest makes sense</h2>", sec="""<h2>Tool trolley and roller cabinet prices in Malaysia</h2>
<p>Tool trolleys and roller cabinets are sold from about RM100 to over RM5,000 here, which makes prices hard to compare. The price follows how much each drawer and castor carries. These are Tanko guide prices by type.</p>
""" + table(["Budget", "What you get", "Tanko model", "Guide price"], [
    ["About RM1,000", "Open 3-shelf trolley, 400kg castors", L("/tool-cabinet/eka-3m/", "EKA-3M"), "from RM1,024.25"],
    ["RM1,000 to RM2,300", "Trolley with shelves and drawers", L("/tool-cabinet/ekb-3m/", "EKB-3M"), "from RM1,060.40"],
    ["RM1,600 to RM1,900", "Roller cabinet with 45kg drawers and central lock", L("/tool-cabinet/ega-2m/", "EGA-2M"), "from RM1,662.90"],
    ["From RM1,675", "Stainless steel trolley for food and pharma", L("/tool-cabinet/eka-3ms/", "EKA-3MS"), "from RM1,674.95"],
    ["RM2,400 to RM3,600", "Roller cabinet with side tray and tool panel", L("/tool-cabinet/egl-1/", "EGL-1") + ", " + L("/tool-cabinet/egm-1/", "EGM-1"), "from RM2,410.00"],
    ["From RM3,600", "Heavy-duty roller cabinet, 100kg drawers, 1,000kg castors", L("/tool-cabinet/ea-7m/", "EA-7M"), "from RM3,627.05"],
]) + """
<p>These are empty units without tools. """ + FREE + """</p>

""", faq=[
    ("How much does a tool trolley cost in Malaysia?", "A Tanko tool trolley starts from RM1,024.25 for an open 3-shelf EKA-3M and RM1,060.40 for the EKB-3M with drawers. Roller cabinets with a central lock start from RM1,662.90 (EGA-2M), and the heavy-duty EA-7M with 100kg drawers from RM3,627.05. Light trolleys on marketplaces cost less but carry less per shelf and castor."),
], src="tool_trolley_vs_chest.py")
J["guides/esd-storage-anti-static-bins-drawers-malaysia"] = dict(before="<h2>Setting it up so it works</h2>", sec="""<h2>ESD bin, anti-static box or ESD cabinet: which one to buy</h2>
<p>Buyers use these names for different products. Match the container to the job first, then compare prices.</p>
""" + table(["Name", "What it is for", "Do we supply it?"], [
    ["ESD bin", "Small parts picked by hand at the bench; hangs on a panel", "Yes: black anti-static " + L("/parts-cabinet/tki-83/", "TKI-83 hanging bins") + ", five sizes, quoted on request"],
    ["ESD drawer cabinet", "Sorted components in a store or beside the line", "Yes: " + L("/parts-cabinet/tki-2/", "TKI-2") + " with 20, 40 or 75 anti-static drawers, from RM325.35"],
    ["Lockable ESD cabinet", "High-value parts that need a door and a lock", "Yes: TKI-2515D-9, RM2,578.70"],
    ["Anti-static box or container with a lid", "Moving parts between sites or processes", "No: ask a packaging supplier for conductive boxes"],
    ["Conductive tote or PCB magazine rack", "Moving boards through the line", "No: ask an SMT equipment supplier"],
]) + """
<p>We list what we do not sell so your shortlist is quick. Many plants buy totes from a packaging supplier and the bench, bins and drawer cabinets from us.</p>

""", faq=[
    ("Where can I buy ESD bins and anti-static drawers in Malaysia?", "Primaxs Marketing (M) Sdn Bhd in Balakong, Selangor, supplies Tanko anti-static storage: TKI-2 cabinets with 20 to 75 black drawers listed at 10^4 to 10^6 ohm (RM325.35 to RM1,156.80) and TKI-83 anti-static hanging bins in five sizes, quoted on request. Delivery and installation are free in Selangor and Kuala Lumpur."),
], src="esd_storage.py")
J["meja-kerja"] = dict(faq=[("Adakah anda menghantar meja kerja bengkel ke Johor, Pulau Pinang dan negeri lain?", "Ya. Kami menghantar dari gudang Selangor ke seluruh Malaysia. Penghantaran dan pemasangan percuma di Selangor dan Kuala Lumpur; kos penghantaran ke Johor, Pulau Pinang dan negeri lain dinyatakan dalam sebut harga. Harga panduan meja kerja bermula dari RM903.75, dan meja kerja tugas berat WA-57 dari RM2,385.90.")])
J["kabinet-alat"] = dict(faq=[("Adakah anda membekalkan kabinet alat ke Johor, Pulau Pinang dan negeri lain?", "Ya. Kami menghantar dari gudang Selangor ke seluruh Malaysia. Penghantaran dan pemasangan percuma di Selangor dan Kuala Lumpur; kos ke negeri lain dinyatakan dalam sebut harga. Harga panduan: kabinet mudah alih EGA-2M dari RM1,662.90 dan kabinet tugas berat EA-7 dengan laci 100kg dari RM2,651.00.")])


def faqpage(o):
    if isinstance(o, dict):
        if o.get("@type") == "FAQPage":
            return o
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            r = faqpage(x)
            if r:
                return r


for slug, j in J.items():
    f = os.path.join(DOCS, *slug.split("/"), "index.html")
    s = o = open(f, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    did = []
    for a, b in j.get("sub", []):
        if b not in s:
            assert s.count(a) == 1, (slug, a[:40]); s = s.replace(a, b); did.append("fix")
    if j.get("sec") and re.match(r"<h2>.*?</h2>", j["sec"]).group(0) not in s:
        assert s.count(j["before"]) == 1, (slug, s.count(j["before"]))
        s = s.replace(j["before"], j["sec"].replace("\n", nl) + j["before"]); did.append("section")
    new = [(q, a) for q, a in j["faq"] if "<summary>%s</summary>" % q not in s]
    if new:
        m0, m1 = s.find("<main"), s.find("</main>")
        k = s.rfind("</details>", m0, m1) + len("</details>")
        assert "<summary>" in s[m0:k]
        s = s[:k] + "".join(nl + "        <details><summary>%s</summary><p>%s</p></details>" % (html.escape(q, False), html.escape(a, False)) for q, a in new) + s[k:]
        hit = 0
        for m in re.finditer(r'(<script type="application/ld\+json">)(.*?)(</script>)', s, re.S):
            d = json.loads(m.group(2)); fp = faqpage(d)
            if fp:
                fp["mainEntity"] += [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in new]
                s = s[:m.start(2)] + json.dumps(d, ensure_ascii=False) + s[m.end(2):]; hit = 1; break
        assert hit, slug + " no FAQPage"
        did.append("%d faq" % len(new))
    if s != o:
        s = re.sub(r'("dateModified": ?")[^"]*', r"\g<1>2026-12-22", s)
        s = re.sub(r"Updated (August|September|October|November) 2026", "Updated December 2026", s)
        if not DRY:
            open(f, "w", encoding="utf-8", newline="").write(s)
    print(slug, did or "nothing to do", "| source to mirror: " + j["src"] if j.get("src") and did else "")
