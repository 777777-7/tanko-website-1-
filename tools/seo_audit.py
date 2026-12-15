"""Sitewide SEO audit of docs/ (the live site). Read-only.
Usage: py tools/seo_audit.py [--json out.json]
Reports counts plus examples for each issue type.
"""
import json, os, re, sys, urllib.parse
from collections import defaultdict
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "docs")
SITE = "https://www.storagesystem.com.my"
TODAY = date.today().isoformat()
issues = defaultdict(list)
titles, descs = defaultdict(list), defaultdict(list)
pages = {}

for r, dirs, fs in os.walk(D):
    if "index.html" in fs:
        rel = os.path.relpath(os.path.join(r, "index.html"), D).replace("\\", "/")
        pages["/" + rel[:-10]] = os.path.join(r, "index.html")


def exists(path):
    p = urllib.parse.unquote(path.split("#")[0].split("?")[0]).lstrip("/")
    t = os.path.join(D, p)
    return os.path.isfile(t) or os.path.isfile(os.path.join(t, "index.html"))


sm_urls = set()
for f in os.listdir(D):
    if f.startswith("sitemap") and f.endswith(".xml"):
        sm_urls |= set(re.findall(r"<loc>%s(/[^<]*)</loc>" % re.escape(SITE), open(os.path.join(D, f), encoding="utf-8").read()))

for url, f in pages.items():
    s = open(f, encoding="utf-8", errors="replace").read()
    head = s[: s.find("</head>")]
    if re.search(r'<meta name="robots" content="[^"]*noindex', head):
        continue
    if "�" in s:
        issues["mojibake U+FFFD"].append(url)
    t = re.search(r"<title>([^<]*)</title>", head)
    if not t:
        issues["no title"].append(url)
    else:
        tt = t.group(1).strip()
        titles[tt].append(url)
        if len(tt) > 70:
            issues["title > 70 chars"].append("%s (%d)" % (url, len(tt)))
        if len(tt) < 25:
            issues["title < 25 chars"].append("%s: %s" % (url, tt))
    d = re.search(r'<meta name="description" content="([^"]*)"', head)
    if not d or not d.group(1).strip():
        issues["no meta description"].append(url)
    else:
        dd = d.group(1)
        descs[dd].append(url)
        if len(dd) > 165:
            issues["description > 165"].append("%s (%d)" % (url, len(dd)))
        if len(dd) < 70:
            issues["description < 70"].append(url)
        if re.search(r"\w$", dd) and len(dd) >= 150:
            issues["description cut mid-word"].append(url)
    c = re.search(r'<link rel="canonical" href="([^"]*)"', head)
    if not c:
        issues["no canonical"].append(url)
    elif c.group(1) != SITE + url:
        issues["canonical != url"].append("%s -> %s" % (url, c.group(1)))
    if not re.search(r'property="og:image"', head):
        issues["no og:image"].append(url)
    h1 = len(re.findall(r"<h1\b", s))
    if h1 != 1:
        issues["h1 count %d" % h1].append(url)
    for m in re.finditer(r'<script type="application/ld\+json">([\s\S]*?)</script>', s):
        try:
            data = json.loads(m.group(1))
            js = m.group(1)
            for pv in re.findall(r'"priceValidUntil": "([^"]+)"', js):
                if pv < TODAY:
                    issues["priceValidUntil in past"].append(url)
                    break
        except Exception as e:
            issues["bad JSON-LD"].append("%s: %s" % (url, str(e)[:60]))
    for img in re.findall(r"<img\b[^>]*>", s):
        if not re.search(r'\balt="[^"]+"', img) and 'aria-hidden="true"' not in img and 'alt=""' not in img:
            issues["img without alt"].append(url)
            break
    for h in set(re.findall(r'href="(/[^"#?]*)"', s)):
        if h.startswith("//") or h.startswith("/cdn-cgi/"):
            continue
        if not exists(h):
            issues["broken internal link"].append("%s -> %s" % (url, h))
    for h in set(re.findall(r'<link rel="alternate" hreflang="[^"]+" href="%s(/[^"]*)"' % re.escape(SITE), head)):
        if not exists(h):
            issues["hreflang target missing"].append("%s -> %s" % (url, h))
    if url not in sm_urls and url != "/" and not url.startswith("/404"):
        issues["not in any sitemap"].append(url)
    for y in re.findall(r"(?:Updated|updated|Last reviewed|as of|As of)\s*:?\s*(?:\w+\s)?(20(?:2[0-5]))\b", s):
        issues["stale 'updated' year"].append("%s (%s)" % (url, y))
        break

for u in sm_urls:
    if not exists(u):
        issues["sitemap URL 404"].append(u)
for t, us in titles.items():
    if len(us) > 1:
        issues["duplicate title"].append("%d× %s" % (len(us), t[:70]))
for t, us in descs.items():
    if len(us) > 1:
        issues["duplicate description"].append("%d× %s" % (len(us), us[0]))

print("pages", len(pages), "sitemap urls", len(sm_urls))
for k in sorted(issues, key=lambda k: -len(issues[k])):
    v = issues[k]
    print("\n## %s: %d" % (k, len(v)))
    for x in v[:6]:
        print("   ", x)
if "--json" in sys.argv:
    json.dump(issues, open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8"), indent=1)
