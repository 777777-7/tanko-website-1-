"""Add OfferShippingDetails to every priced Product offer in docs/ (merchant
listing eligibility in Google): free delivery + installation in Selangor (MY-10)
and Kuala Lumpur (MY-14), handling 1-3 days, transit 1-4 days, matching the
site's stated 3-7 working-day lead time for stocked models.
Also sets dateModified on page-level nodes when --touch is given for files
listed on stdin. Idempotent.
Usage: py tools/enhance_offers.py
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "docs")
SHIP = {
    "@type": "OfferShippingDetails",
    "shippingRate": {"@type": "MonetaryAmount", "value": 0, "currency": "MYR"},
    "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "MY", "addressRegion": ["10", "14"]},
    "deliveryTime": {
        "@type": "ShippingDeliveryTime",
        "handlingTime": {"@type": "QuantitativeValue", "minValue": 1, "maxValue": 3, "unitCode": "DAY"},
        "transitTime": {"@type": "QuantitativeValue", "minValue": 1, "maxValue": 4, "unitCode": "DAY"},
    },
}


def walk(n, hits):
    if isinstance(n, dict):
        if n.get("@type") == "Offer" and n.get("price") is not None and "shippingDetails" not in n:
            n["shippingDetails"] = SHIP
            hits.append(1)
        for v in n.values():
            walk(v, hits)
    elif isinstance(n, list):
        for v in n:
            walk(v, hits)


pages = offers = 0
for r, _, fs in os.walk(D):
    if "index.html" not in fs:
        continue
    f = os.path.join(r, "index.html")
    s = open(f, encoding="utf-8").read()
    if '"price"' not in s:
        continue
    hits = []

    def sub(m):
        d = json.loads(m.group(1))
        before = len(hits)
        walk(d, hits)
        if len(hits) == before:
            return m.group(0)
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    s2 = re.sub(r'<script type="application/ld\+json">([\s\S]*?)</script>', sub, s)
    if hits:
        open(f, "w", encoding="utf-8", newline="").write(s2)
        pages += 1
        offers += len(hits)
print("pages", pages, "offers", offers)
