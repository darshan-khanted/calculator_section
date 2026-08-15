"""Verify the Canva kit: dimensions, real transparency, brand colours,
and - the important one - that PDF text is live text while the pattern is a
single flattened image (so Canva imports 3 clean layers, not 200 text boxes)."""
import json, os
from PIL import Image
from pypdf import PdfReader

ROOT = "/projects/sandbox/canva"
REPORT = json.load(open(f"{ROOT}/build-report.json"))

TARGET = {"pink": (251, 46, 124), "lime": (212, 255, 61), "ink": (0, 0, 0)}

def near(px, name, tol=30):
    return all(abs(a - b) <= tol for a, b in zip(px[:3], TARGET[name]))

def has_colour(im, name, tol=26, min_frac=.0008):
    px = im.convert("RGB").getdata()
    hits = sum(1 for p in px if all(abs(a - b) <= tol for a, b in zip(p, TARGET[name])))
    return hits / len(px) >= min_frac, hits / len(px) * 100

ok = True
for r in REPORT:
    name, w, h = r["name"], r["w"], r["h"]
    print(f"\n=== {name} ({w}x{h}) ===")

    # ---- pattern on pink
    im = Image.open(r["pink"])
    good = im.size == (w, h)
    pinkish, pct = has_colour(im, "pink", min_frac=.2)
    darker = sum(1 for p in im.convert("RGB").getdata() if p[0] < 235 and p[1] < 60)
    print(f"  pattern-pink   {im.size}  pink {pct:4.1f}%  "
          f"pattern px {darker/(w*h)*100:4.1f}%  {'ok' if good and pinkish and darker else 'FAIL'}")
    ok &= good and pinkish and bool(darker)

    # ---- pattern transparent
    im = Image.open(r["alpha"])
    a = im.convert("RGBA").getchannel("A")
    lo, hi = a.getextrema()
    trans_ok = im.size == (w, h) and lo == 0 and hi > 0
    clear = sum(1 for v in a.getdata() if v == 0) / (w * h) * 100
    print(f"  pattern-alpha  {im.size}  alpha range {lo}-{hi}  "
          f"see-through {clear:4.1f}%  {'ok' if trans_ok else 'FAIL'}")
    ok &= trans_ok

    # ---- finished preview
    im = Image.open(r["example"])
    l_ok, l_pct = has_colour(im, "lime")
    i_ok, i_pct = has_colour(im, "ink")
    p_ok, p_pct = has_colour(im, "pink", min_frac=.15)
    size_ok = im.size == (w, h)
    print(f"  example        {im.size}  pink {p_pct:4.1f}%  lime {l_pct:4.1f}%  "
          f"ink {i_pct:4.1f}%  {'ok' if all((size_ok,l_ok,i_ok,p_ok)) else 'FAIL'}")
    ok &= size_ok and l_ok and i_ok and p_ok

    # ---- PDF: live text + flattened pattern
    rd = PdfReader(r["pdf"])
    pg = rd.pages[0]
    box = (float(pg.mediabox.width), float(pg.mediabox.height))
    want = (w * .75, h * .75)          # 96dpi css px -> 72dpi points
    box_ok = all(abs(a - b) <= 1 for a, b in zip(box, want))
    box = tuple(round(v) for v in box)
    want = tuple(round(v) for v in want)
    txt = pg.extract_text()
    needed = ["the list closes", "when we open.", "Qwick Gig", "QWICKGIG.COM"]
    missing = [t for t in needed if t not in txt]
    tokens = txt.count("#XXX")
    images = len(pg.images)
    pdf_ok = box_ok and not missing and tokens == 0 and images >= 1
    print(f"  pdf            {box}pt (want ~{want})  live text {len(needed)-len(missing)}/{len(needed)}"
          f"  #XXX as text {tokens}  images {images}  {'ok' if pdf_ok else 'FAIL'}")
    if missing:
        print(f"     missing text: {missing}")
    ok &= pdf_ok

# ---- logo assets
print("\n=== logo ===")
for f in ("mark.png", "lockup-black.png", "lockup-white.png"):
    p = f"{ROOT}/logo/{f}"
    im = Image.open(p).convert("RGBA")
    lo, hi = im.getchannel("A").getextrema()
    t = lo == 0 and hi == 255
    print(f"  {f:<20}{im.size}  transparent {'yes' if t else 'NO'}  "
          f"{os.path.getsize(p):,} bytes")
    ok &= t
svg = open(f"{ROOT}/logo/mark.svg").read()
sv = "xmlns" in svg and "evenodd" in svg
print(f"  mark.svg{'':<12}valid svg + cut-out doorway {'yes' if sv else 'NO'}")
ok &= sv

print("\nKIT:", "all checks passed" if ok else "ISSUES FOUND")
