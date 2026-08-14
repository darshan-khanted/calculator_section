"""Pixel-probe the traced Q mark inside og-walked-out.png to confirm structure."""
from PIL import Image
from collections import Counter

IM = Image.open("/projects/sandbox/og/og-walked-out.png").convert("RGB")

# .bigq is placed at left:24 top:122 width:352 height:400
# symbol viewBox is "160 130 660 750" and the aspect ratios match, so mapping is linear.
BX, BY, BW, BH = 24, 122, 352, 400
VX, VY, VW, VH = 160, 130, 660, 750

def sym(x, y):
    return (round(BX + (x - VX) / VW * BW), round(BY + (y - VY) / VH * BH))

TARGETS = {
    "paper":  (235, 225, 204),
    "ink":    (27, 27, 27),
    "blue":   (91, 107, 247),
    "pink":   (251, 46, 124),
}

def classify(px):
    best, bd = None, 1e9
    for name, c in TARGETS.items():
        d = sum((a - b) ** 2 for a, b in zip(px, c))
        if d < bd:
            best, bd = name, d
    return best if bd < 2400 else f"other{px}"

PROBES = [
    ("aperture / the doorway", 470, 450, "paper"),
    ("blue bowl, left side",   215, 441, "blue"),
    ("blue bowl, right side",  725, 441, "blue"),
    ("blue bowl, top",         470, 175, "blue"),
    ("ink outline, top edge",  470, 155, "ink"),
    ("pink tail lobe",         700, 700, "pink"),
    ("pink tail, upper sweep", 640, 570, "pink"),
    ("outside the mark",       200, 830, "paper"),
]

print(f"{'probe':<26}{'symbol':<14}{'frame':<14}{'got':<10}{'want':<8}ok")
allok = True
for label, sx, sy, want in PROBES:
    fx, fy = sym(sx, sy)
    got = classify(IM.getpixel((fx, fy)))
    ok = got == want
    allok &= ok
    print(f"{label:<26}{f'({sx},{sy})':<14}{f'({fx},{fy})':<14}{got:<10}{want:<8}{'yes' if ok else 'NO'}")

region = IM.crop((BX, BY, BX + BW, BY + BH))
counts = Counter(classify(p) for p in region.getdata())
total = sum(counts.values())
print("\ncolour mix inside the mark's box:")
for name in ("blue", "pink", "ink", "paper"):
    print(f"  {name:<7}{counts[name] / total * 100:5.1f}%")
other = sum(v for k, v in counts.items() if k.startswith("other"))
print(f"  other  {other / total * 100:5.1f}%  (anti-aliasing)")

print("\nMARK TRACE:", "structurally correct" if allok else "MISPLACED - review")
