"""Trim product photos so the product fills its tile. Writes docs/assets/range/<key>.webp (long side 1000) and <key>-s.webp (480).
Transparent cut-outs stay transparent; white-background photos stay white (tiles blend them with multiply).
Run again after changing SRC."""
import os
from PIL import Image, ImageChops, ImageDraw, ImageFilter
A = 'docs/asset3/'
SRC = {
 # range covers (transparent where a cut-out exists)
 'workbench': 'WB-67W7A-cut.png', 'tool-cabinet': 'EGL-187M(EGL-187M (black))-cut.png', 'workstation': 'RY-04SA-cut.png',
 'cnc-tool': 'SAN-368K-cut.png', 'rack': 'MB-309-cut.png', 'locker': 'FBA-202W-cut.png', 'hanger-rack': 'KM-2240(Gray)-cut.png',
 'parts-cabinet': 'CEA-324-cut.png', 'documents-cabinet': 'A4L-330.webp', 'perforated-board': 'KQ-306A (Black).webp', 'household-items': 'HAA-915W.webp',
 # type covers
 'wb-performance': 'WET-5102W (Black).webp', 'wb-professional': 'WB-67W7A-cut.png', 'wb-heavy-duty': 'WAD-77042F.webp', 'wb-stainless-steel': 'WDT-5203S.webp',
 'wb-hexagonal': 'WHA-882F.webp', 'wb-packing-station': 'WKT-5102F.webp', 'wb-workbench-accessories': 'WP53100 100.webp',
 'tc-standard-tool-cabinet': 'EGM-1703M.webp', 'tc-heavy-duty-tool-cabinet': 'EA-10051.webp', 'tc-trolley': 'EKA-3M(Red).webp', 'tc-tilt-out-bins-cart': 'EKC-110M(Hanging bin (TKI-8305)).webp',
 'ws-professional': 'RY-01SA.webp', 'ws-classic': 'SY-01A.webp',
 'cn-cnc-tool-cabinet': 'EA-10031-11N.webp', 'cn-cnc-trolley': 'ENS-312M.webp', 'cn-cnc-tool-cabinet-with-door': 'SAN-361K.webp',
 'rk-mould-rack': 'MB-206.webp', 'rk-pull-out-rack': 'ME-321(A type).webp',
 'hr-hanger-rack': 'KM-2204.webp', 'hr-display-stand': 'DB-31 (Black).webp',
 'lk-white': 'FBA-204AW.webp', 'lk-gray': 'FBB-306A.webp', 'lk-fd': 'FDA-309G.webp', 'lk-fc': 'FCB-306G.webp', 'lk-fe': 'FEA-630M.webp', 'lk-fp': 'FP-1154G.webp',
 'pc-parts-cabinet': 'TKI-1308.webp', 'pc-parts-bin': 'TKI-8301(Red).webp', 'pc-team-case': 'TC-111.webp',
 'dc-documents-tray': 'TOA-14.webp', 'dc-documents-cabinet': 'A4A-230.webp',
 'pb-perforated-board': 'KQ-306A (Black).webp', 'pb-hooks': 'KP-3108.webp', 'pb-hangers': 'KPQ-4301 (Blue).webp',
 'hh-chest-of-drawers': 'HAA-715W.webp',
}
# rectangles to paint white first, as fractions of the source (dimension labels, colour dots)
WIPE = {'cn-cnc-tool-cabinet': [(0, 0, .335, .47)], 'tc-tilt-out-bins-cart': [(0, .9, .2, 1)]}

# second pass, as fractions of the trimmed photo
WIPE2 = {'tc-heavy-duty-tool-cabinet': [(0, 0, .075, 1)], 'cn-cnc-tool-cabinet': [(0, 0, .3, .55), (0, 0, .112, 1)]}

# white products: the old cut-outs lost patches of the body. Keep the outline, take every pixel inside it from the original photo
SOLID = {'locker': 'FBA-202W.webp'}

def solid(cut, photo):
    a = cut.getchannel('A').point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(9))
    big = Image.new('L', (a.width + 2, a.height + 2), 0); big.paste(a, (1, 1))
    ImageDraw.floodfill(big, (0, 0), 128)
    inside = big.crop((1, 1, a.width + 1, a.height + 1)).point(lambda v: 0 if v == 128 else 255).filter(ImageFilter.MinFilter(11)).filter(ImageFilter.GaussianBlur(.8))
    out = Image.open(A + photo).convert('RGB').resize(cut.size); out.putalpha(inside)
    return out

def runs(flags, gap):
    out, start, last = [], None, None
    for i, f in enumerate(flags):
        if f:
            if start is None: start = i
            last = i
        elif start is not None and i - last > gap:
            out.append((start, last + 1)); start = None
    if start is not None: out.append((start, last + 1))
    return max(out, key=lambda r: r[1] - r[0])

def trim(im):
    if im.mode == 'RGBA':
        m = im.getchannel('A').point(lambda v: 255 if v > 16 else 0)
    else:
        m = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).convert('L').point(lambda v: 255 if v > 10 else 0)
    w, h = m.size
    x0, x1 = runs([m.crop((x, 0, x + 1, h)).getbbox() is not None for x in range(w)], 6)
    m2 = m.crop((x0, 0, x1, h))
    y0, y1 = runs([m2.crop((0, y, x1 - x0, y + 1)).getbbox() is not None for y in range(h)], 14)
    return im.crop((x0, y0, x1, y1))

def main(only=()):
    os.makedirs('docs/assets/range', exist_ok=True)
    for key, f in SRC.items():
        if only and key not in only: continue
        p = A + f
        im = Image.open(p); im = im.convert('RGBA' if p.endswith('-cut.png') else 'RGB')
        if key in SOLID: im = solid(im, SOLID[key])
        d = ImageDraw.Draw(im)
        for a, b, c, e in WIPE.get(key, []): d.rectangle((a * im.width, b * im.height, c * im.width, e * im.height), fill='white')
        im = trim(im)
        if key in WIPE2:
            d = ImageDraw.Draw(im)
            for a, b, c, e in WIPE2[key]: d.rectangle((a * im.width, b * im.height, c * im.width, e * im.height), fill='white')
            im = trim(im)
        for suf, n in (('', 1000), ('-s', 480)):
            o = im.copy(); o.thumbnail((n, n), Image.LANCZOS)
            o.save(f'docs/assets/range/{key}{suf}.webp', quality=84, method=6)
            if not suf: print(key, o.size)
if __name__ == '__main__': import sys; main(sys.argv[1:])
