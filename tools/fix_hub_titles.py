"""Hand-tuned titles/descriptions for range pages where generated text reads
badly. Idempotent. Usage: py tools/fix_hub_titles.py"""
import html, json, os, re
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
DL = "Free delivery and installation in KL and Selangor."
FIX = {
 "locker/locker-gray": ("Steel Locker FBB (Grey) Malaysia — from RM2,110 | Primaxs",
     "Tanko FBB grey steel lockers in Malaysia: 16 models, W900 mm, 2 to 15 compartments, key or combination lock. From RM2,110. " + DL),
 "locker/locker-white": ("Steel Locker FBA (White) Malaysia — from RM1,615 | Primaxs",
     "Tanko FBA white steel lockers with rubber wood top: 4 models, W900 mm, 2 or 4 compartments, key or combination lock. From RM1,615. " + DL),
 "locker/fd": ("Key-Lock Steel Locker Malaysia — 3 to 27 Doors | Primaxs",
     "Tanko FD key-lock steel lockers: 48 models, W890 x D350 mm, 3 to 27 doors, each with its own key. For factories, hostels and schools. " + DL),
 "locker/fc": ("Steel Shoe Cabinet Malaysia — 3 to 27 Doors | Primaxs",
     "Tanko FC steel shoe cabinets: 48 models, W890 x D350 mm, 3 to 27 doors with magnetic catch. For factories, cleanrooms, schools and surau. " + DL),
 "locker/fe": ("Phone Locker Malaysia — 20 or 30 Locking Drawers | Primaxs",
     "Tanko FE phone lockers: 20 or 30 key-locked drawers with see-through fronts, wall-hung or on castors. For production floors, cleanrooms and exam halls."),
 "locker/fp": ("Steel Changing Room Bench Malaysia — Tanko FP | Primaxs",
     "Tanko FP steel changing-room bench, W1000 or W1500 x D380 x H430 mm, 300 kg, linkable, with levellers. For locker rooms and gowning areas. " + DL),
 "workbench/wpk_1": ("Packing Station Tabletop Cutter Malaysia — Tanko WPK | Primaxs",
     "Tanko WPK tabletop cutter for packing stations: WPK-14 for W1200 benches (rolls to 900 mm), WPK-15 for W1500 (rolls to 1200 mm). " + DL),
 "workbench/wp-9031": ("Steel Monitor Stand Malaysia — Tanko WP-9031 | Primaxs",
     "Tanko WP-9031 steel monitor stand, W600 x D240 x H80 mm, black or white, with document holder, tray and hook. For workbenches and desks. " + DL),
 "workbench/wp-9_1": ("Ultra Thin LED Workbench Light Malaysia — from RM253 | Primaxs",
     "Tanko ultra thin LED lights for workbenches, WP-9003 and WP-9004, from RM253. Bright, even light over the work surface. " + DL),
 "tool-cabinet/ekc": ("Tilt-Out Bin Cart EKC Malaysia — from RM3,133 | Primaxs",
     "Tanko EKC tilt-out bin carts: 28 models, bins tilt 50° for picking, 4-inch castors rated 400 kg. Reference prices from RM3,133. " + DL),
}
def set_meta(s, title, desc):
    ot = re.search(r"<title>([^<]*)</title>", s).group(1); od = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
    s = s.replace("<title>%s</title>" % ot, "<title>%s</title>" % html.escape(title)).replace('property="og:title" content="%s"' % ot, 'property="og:title" content="%s"' % html.escape(title))
    s = s.replace('content="%s"' % od, 'content="%s"' % html.escape(desc))
    return s.replace('"description": %s' % json.dumps(html.unescape(od), ensure_ascii=False), '"description": %s' % json.dumps(desc, ensure_ascii=False))
for rel, (t, d) in FIX.items():
    p = os.path.join(D, rel, "index.html"); s = open(p, encoding="utf-8").read()
    d = d if len(d) <= 158 else d.replace(" " + DL, "")
    assert len(d) <= 158, (rel, len(d)); s2 = set_meta(s, t, d)
    if s2 != s: open(p, "w", encoding="utf-8", newline="").write(s2); print("fixed", rel, len(t), len(d))
# wording cleanups across range pages
import glob
for p in glob.glob(os.path.join(D, "*", "*", "index.html")):
    s = open(p, encoding="utf-8").read()
    s2 = s.replace("Choose layer a, b, layer c.", "Choose the bin layout.").replace("Tanko cnc tool", "Tanko CNC tool").replace("Choose top / material", "Choose top material")
    if s2 != s: open(p, "w", encoding="utf-8", newline="").write(s2)
