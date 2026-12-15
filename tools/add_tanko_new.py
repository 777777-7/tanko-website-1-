"""Add Tanko models that are on tanko.com.tw but missing from products.json.

Usage: py tools/add_tanko_new.py <site.json> <image_dir> [--dry]
  site.json  - output of tanko-quotation/tools/tanko_scrape.js
  image_dir  - folder holding each model's photo named by SKU (any of
               .png/.jpg, spaces/brackets as underscores), e.g.
               ../tanko-quotation/assets/product
Photos are saved as asset3/<SKU>.jpg (white background, max 1200px); the
build turns them into .webp. Also points the old locker-white/locker-gray
families at Tanko's current FBA/FBB pages.
"""
import json, os, re, sys
from PIL import Image

site_file, image_dir = sys.argv[1], sys.argv[2]
DRY = "--dry" in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRODUCTS = os.path.join(ROOT, "products.json")

site = json.load(open(site_file, encoding="utf-8"))
products = json.load(open(PRODUCTS, encoding="utf-8"))


def norm(s):
    return re.sub(r"[\s()]", "", str(s).upper())


have = {norm(p["sku"]) for p in products}
by_sku = {norm(p["sku"]): p for p in products}
first_of_fam = {}
for p in products:
    first_of_fam.setdefault(p.get("family_slug"), p)
cat_name = {p["category_slug"]: p["category"] for p in products if p.get("category_slug")}

# tanko.com.tw category -> our category slug
CAT = {"For Home": "household-items", "Rack": "rack", "Household Items": "household-items", "Parts Cabinet": "parts-cabinet", "Documents Cabinet": "documents-cabinet", "Storage Cabinet": "locker", "Tool Cabinet": "tool-cabinet", "CNC Tool Cabinet": "cnc-tool",
       "Workstation": "workstation", "Workbench": "workbench", "Perforated Board": "perforated-board"}


def clean(s):
    return re.sub(r"\s*[：:]\s*", ": ", re.sub(r"\s+", " ", s)).strip()


def value_at(body, i):
    m = re.match(r"^[^：:]+[：:]\s*(.*)$", body[i])
    if m and m.group(1).strip():
        return m.group(1).strip()
    return body[i + 1].strip() if i + 1 < len(body) else ""


def find_specs(f, model):
    body = f["body"]
    base = model.split("+")[0].strip()
    nb = norm(base)
    cands = {nb, re.sub(r"G$", "", nb), re.sub(r"G$", "", nb) + "G"}
    hit = lambda t: norm(t) in cands
    at = next((k for k, t in enumerate(body) if hit(t) or hit(t + (body[k + 1] if k + 1 < len(body) else ""))), -1)
    if at < 0 and nb.endswith("M"):
        spec_i = body.index("Specification") if "Specification" in body else 0
        at = next((k for k, t in enumerate(body) if k > spec_i and re.search("mobile", t, re.I)), -1)
    if at < 0:
        at = body.index("Specification") if "Specification" in body else 0
    out = {"dimension": "", "material": "", "loading": [], "items": []}
    for k in range(at + 1, min(len(body), at + 40)):
        t = body[k]
        if t == "Model No." and k > at + 1 and out["dimension"]:
            break
        if re.match(r"^Dimensions?\s*[：:]", t, re.I) and not out["dimension"]:
            out["dimension"] = re.sub(r"\s+", "", value_at(body, k))
        elif re.match(r"^Material\s*[：:]", t, re.I) and not out["material"]:
            out["material"] = value_at(body, k)
        elif re.match(r"^Load(ing)?\s*[：:]", t, re.I):
            out["loading"].append(clean(value_at(body, k)))
        elif re.match(r"^Items included\s*[：:]", t, re.I):
            out["items"].append(clean(value_at(body, k)))
    return out


def find_image(sku):
    key = re.sub(r"[^A-Za-z0-9.+-]", "_", sku.replace(" + ", " + "))
    for cand in (key, sku.replace(" ", "_")):
        for ext in (".png", ".jpg", ".jpeg"):
            p = os.path.join(image_dir, cand + ext)
            if os.path.exists(p):
                return p
    return None


def save_jpg(src, dst):
    im = Image.open(src)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im)
    im = im.convert("RGB")
    im.thumbnail((1200, 1200), Image.LANCZOS)
    im.save(dst, "JPEG", quality=85, optimize=True, progressive=True)


added, no_img = [], []
for f in site:
    cslug = CAT.get(f["category"])
    if not cslug:
        print("skip family (unknown category)", f["slug"], f["category"])
        continue
    ref = first_of_fam.get(f["slug"])
    for c in f["combos"]:
        note = c["note"]
        if "Model No." not in note:
            continue
        model = " ".join(note[note.index("Model No.") + 1:]).strip()
        sku = re.sub(r"\s*\+\s*", " + ", model)
        if not sku or norm(sku) in have:
            continue
        sp = find_specs(f, model)
        base = by_sku.get(norm(model.split("+")[0]))
        if base and not sp["dimension"]:
            sp["dimension"] = base.get("dimensions") or ""
            sp["material"] = sp["material"] or base.get("material") or ""
            if base.get("load_capacity") and not sp["loading"]:
                sp["loading"] = [base["load_capacity"]]
        attrs = {}
        for lab, val in zip(f["levelLabels"], c["labels"]):
            if not lab or not val:
                continue
            if re.match(r"^dimensions?$", lab, re.I):
                sp["dimension"] = sp["dimension"] or val
                continue
            attrs[lab] = val
        img = find_image(sku)
        rel = None
        if img:
            rel = "asset3/" + sku + ".jpg"
            if not DRY:
                save_jpg(img, os.path.join(ROOT, rel))
        else:
            no_img.append(sku)
        spec_lines = []
        if sp["material"]:
            spec_lines.append("Material: " + sp["material"])
        spec_lines += ["Loading: " + l for l in sp["loading"]]
        spec_lines += ["Items included: " + i for i in sp["items"]]
        p = {
            "sku": sku,
            "product_family": (ref or {}).get("product_family") or f["familyName"],
            "family_slug": f["slug"],
            "category": cat_name.get(cslug, f["category"]),
            "category_slug": cslug,
            "subcategory": (ref or {}).get("subcategory") or f["subcategory"],
            "color": attrs.get("Color"),
            "dimensions": sp["dimension"],
            "material": sp["material"] or None,
            "load_capacity": "; ".join(sp["loading"]) or None,
            "attributes": attrs,
            "image_paths": [rel] if rel else [],
            "tanko_url": f["url"],
            "evidence": {"tanko": True, "pdf": False, "image": bool(rel)},
            "distinct_title": (ref or {}).get("distinct_title") or (f["levelLabels"][0] if f["levelLabels"] else None),
            "product_type": "mother_product",
        }
        if spec_lines:
            p["specification"] = "\n".join(spec_lines)
        products.append(p)
        have.add(norm(sku))
        added.append(p)

# Tanko retired /locker-white/ and /locker-gray/; the same FBA/FBB models now live on /fba/ and /fbb/.
relinked = 0
for p in products:
    if p.get("family_slug") in ("locker-white", "locker-gray") and "/locker-" in (p.get("tanko_url") or ""):
        fam = "fba" if p["sku"].upper().startswith("FBA") else "fbb"
        p["tanko_url"] = "https://www.tanko.com.tw/en/products-detail/%s/" % fam
        relinked += 1

by_fam = {}
for p in added:
    by_fam[p["family_slug"]] = by_fam.get(p["family_slug"], 0) + 1
print("added", len(added), by_fam, "| no image:", no_img, "| relinked lockers:", relinked)
if DRY:
    for p in added[:6]:
        print(json.dumps(p, ensure_ascii=False)[:400])
else:
    # Edit the file as text so existing entries keep their exact formatting
    # (the file mixes \u escapes and raw characters; re-dumping would touch every line).
    text = open(PRODUCTS, encoding="utf-8").read()
    text = re.sub(
        r'("sku": "(FB[AB])[^"]*"(?:(?!"sku": ).)*?"tanko_url": "https://www\.tanko\.com\.tw/en/products-detail/)locker-(?:white|gray)/"',
        lambda m: m.group(1) + m.group(2).lower() + '/"', text, flags=re.S)
    body = ",\n".join("  " + json.dumps(p, ensure_ascii=False, indent=2).replace("\n", "\n  ") for p in added)
    end = text.rstrip().rfind("]")
    head = text[:end].rstrip()
    text = head + (",\n" + body if added else "") + "\n]" + ("\n" if text.endswith("\n") else "")
    open(PRODUCTS, "w", encoding="utf-8", newline="").write(text)
    json.load(open(PRODUCTS, encoding="utf-8"))  # must still parse
