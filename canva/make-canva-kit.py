"""
Qwick Gig · Canva template kit generator

Produces, for four social sizes:
  backgrounds/pattern-pink-*.png    full-bleed pink + #XXX queue-number pattern
  backgrounds/pattern-alpha-*.png   pattern only, transparent (recolour in Canva)
  previews/example-*.png            what the finished layout looks like
  canva-pdf/*.pdf                   IMPORT THESE INTO CANVA - text stays editable
  logo/*.png|svg                    transparent mark + lockups

Run:  cd /projects/sandbox/canva && python3 make-canva-kit.py
"""
import asyncio, os, random, json
from playwright.async_api import async_playwright

ROOT = "/projects/sandbox/canva"
SRC = f"{ROOT}/src"
for d in ("src", "backgrounds", "previews", "canva-pdf", "logo"):
    os.makedirs(f"{ROOT}/{d}", exist_ok=True)

PINK  = "#FB2E7C"
LIME  = "#D4FF3D"
INK   = "#000000"
BLUE  = "#5B6BF7"
PATTERN_INK = "rgba(0,0,0,.13)"

# name, width, height, pattern font px, headline font px, headline line-height
SIZES = [
    ("og-1200x630",              1200,  630, 30,  94, .98),
    ("instagram-post-1080x1080", 1080, 1080, 28,  86, .98),
    ("instagram-story-1080x1920",1080, 1920, 28,  96, .98),
    ("x-post-1600x900",          1600,  900, 38, 124, .98),
]

HEADLINE = ("the list closes", "when we open.")

FONTS = ("<link href='https://fonts.googleapis.com/css2?"
         "family=Archivo+Black&family=JetBrains+Mono:wght@700&display=swap' rel='stylesheet'>")

# ---------------------------------------------------------------- the mark
# Blue bowl with a REAL cut-out doorway (evenodd), pink tail drawn last so it
# sits over the bowl exactly like the finalised artwork.
CIRCLE = "M182 441 A288 288 0 1 1 758 441 A288 288 0 1 1 182 441 Z"
DOOR = ("M340 555 L340 350 A130 130 0 0 1 600 350 L600 555 "
        "C600 588 578 606 540 610 L420 618 C372 618 340 592 340 555 Z")
TAIL = ("M470 598 C540 566 620 540 700 542 C758 544 796 578 798 636 "
        "C800 700 766 782 700 828 C660 856 606 850 580 808 "
        "C560 776 562 730 536 686 C516 652 490 626 470 598 Z")

def mark_svg(w=None, h=None, xmlns=False):
    attrs = f"viewBox='160 130 660 750'"
    if w: attrs += f" width='{w}' height='{h}'"
    if xmlns: attrs += " xmlns='http://www.w3.org/2000/svg'"
    return f"""<svg {attrs}>
  <path fill="{BLUE}" fill-rule="evenodd" d="{CIRCLE} {DOOR}"/>
  <g fill="none" stroke="{INK}" stroke-width="20" stroke-linejoin="round" stroke-linecap="round">
    <path d="{CIRCLE}"/><path d="{DOOR}"/>
  </g>
  <path fill="{PINK}" stroke="{INK}" stroke-width="20" stroke-linejoin="round" d="{TAIL}"/>
</svg>"""

# ---------------------------------------------------------------- pattern
def pattern_spans(w, h, fs, seed=7):
    """Staggered rows of #XXXnn tokens, bleeding off every edge."""
    random.seed(seed)
    rowH = fs * 2.35
    colW = fs * 5.3
    out = []
    y = -rowH
    row = 0
    while y < h + rowH:
        x = -colW * (0.55 if row % 2 else 0.05) - colW * random.random() * 0.4
        while x < w + colW:
            tok = f"#XXX{random.randint(0, 99):02d}"
            out.append(f"<span style='left:{x:.1f}px;top:{y:.1f}px'>{tok}</span>")
            x += colW * random.uniform(.92, 1.08)
        y += rowH
        row += 1
    return "\n".join(out)

def page_shell(w, h, body, bg, extra_css=""):
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}
<style>
  @page {{ size:{w}px {h}px; margin:0 }}
  *{{margin:0;padding:0;box-sizing:border-box}}
  html,body{{width:{w}px;height:{h}px;background:{bg}}}
  .frame{{position:relative;width:{w}px;height:{h}px;overflow:hidden;background:{bg}}}
  .pat span{{
    position:absolute;font-family:'JetBrains Mono',monospace;font-weight:700;
    color:{PATTERN_INK};letter-spacing:.08em;white-space:nowrap;
  }}
  {extra_css}
</style></head><body>{body}</body></html>"""

def pattern_only(w, h, fs, bg):
    body = f"<div class='frame'><div class='pat' style='font-size:{fs}px'>{pattern_spans(w,h,fs)}</div></div>"
    return page_shell(w, h, body, bg, f".pat span{{font-size:{fs}px}}")

# ---------------------------------------------------------------- layout
def layout(w, h, fs, hfs, lh, bg_img=None, for_pdf=False):
    """The finished composition. bg_img -> pattern comes in as ONE image layer
    (what we want for Canva); otherwise the pattern is live spans."""
    pad = round(w * .06)
    fpad = round(w * .045)
    mark = round(hfs * .30)
    wm = round(hfs * .225)
    url = max(13, round(hfs * .16))

    if bg_img:
        bg_layer = (f"<img class='bgimg' src='{bg_img}' width='{w}' height='{h}' alt=''>")
    else:
        bg_layer = f"<div class='pat' style='font-size:{fs}px'>{pattern_spans(w,h,fs)}</div>"

    extra = f"""
  .bgimg{{position:absolute;left:0;top:0;width:{w}px;height:{h}px;display:block}}
  .wrap{{position:absolute;left:{pad}px;right:{pad}px;top:0;height:{h}px;
        display:flex;flex-direction:column;justify-content:center}}
  .hl{{font-family:'Archivo Black',sans-serif;font-size:{hfs}px;line-height:{lh};
       letter-spacing:-{hfs*.035:.1f}px;color:{INK};text-transform:lowercase}}
  .hl .mark{{background:{LIME};box-decoration-break:clone;
             -webkit-box-decoration-break:clone;padding:.02em .07em .06em .05em}}
  .foot{{position:absolute;left:{fpad}px;right:{fpad}px;bottom:{fpad}px;
         display:flex;align-items:center;justify-content:space-between}}
  .lock{{display:flex;align-items:center;gap:{round(mark*.42)}px}}
  .lock svg{{display:block;width:{round(mark*.88)}px;height:{mark}px}}
  .lock b{{font-family:'Archivo Black',sans-serif;font-size:{wm}px;
           letter-spacing:-.02em;color:{INK}}}
  .url{{font-family:'JetBrains Mono',monospace;font-weight:700;font-size:{url}px;
        letter-spacing:.22em;color:rgba(0,0,0,.62)}}
"""
    body = f"""<div class="frame">
  {bg_layer}
  <div class="wrap">
    <div class="hl">{HEADLINE[0]}<br><span class="mark">{HEADLINE[1]}</span></div>
  </div>
  <div class="foot">
    <div class="lock">{mark_svg()}<b>Qwick Gig</b></div>
    <div class="url">QWICKGIG.COM</div>
  </div>
</div>"""
    return page_shell(w, h, body, PINK, extra)

# ---------------------------------------------------------------- build
async def main():
    report = []
    async with async_playwright() as p:
        b = await p.chromium.launch()

        for name, w, h, fs, hfs, lh in SIZES:
            pg = await b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)

            # 1 · pattern on pink
            f = f"{SRC}/{name}-pattern-pink.html"
            open(f, "w").write(pattern_only(w, h, fs, PINK))
            await pg.goto("file://" + f)
            await pg.wait_for_function("document.fonts.status==='loaded'", timeout=30000)
            await pg.wait_for_timeout(600)
            pink_png = f"{ROOT}/backgrounds/pattern-pink-{name}.png"
            await (await pg.query_selector(".frame")).screenshot(path=pink_png)

            # 2 · pattern transparent
            f = f"{SRC}/{name}-pattern-alpha.html"
            open(f, "w").write(pattern_only(w, h, fs, "transparent"))
            await pg.goto("file://" + f)
            await pg.wait_for_function("document.fonts.status==='loaded'", timeout=30000)
            await pg.wait_for_timeout(400)
            alpha_png = f"{ROOT}/backgrounds/pattern-alpha-{name}.png"
            await (await pg.query_selector(".frame")).screenshot(path=alpha_png, omit_background=True)

            # 3 · finished preview
            f = f"{SRC}/{name}-example.html"
            open(f, "w").write(layout(w, h, fs, hfs, lh))
            await pg.goto("file://" + f)
            await pg.wait_for_function("document.fonts.status==='loaded'", timeout=30000)
            await pg.wait_for_timeout(600)
            ex_png = f"{ROOT}/previews/example-{name}.png"
            await (await pg.query_selector(".frame")).screenshot(path=ex_png)

            # 4 · Canva-importable PDF: pattern as one image, text stays live
            f = f"{SRC}/{name}-print.html"
            open(f, "w").write(layout(w, h, fs, hfs, lh, bg_img="file://" + pink_png, for_pdf=True))
            await pg.goto("file://" + f)
            await pg.wait_for_function("document.fonts.status==='loaded'", timeout=30000)
            await pg.wait_for_timeout(700)
            pdf = f"{ROOT}/canva-pdf/{name}.pdf"
            await pg.pdf(path=pdf, width=f"{w}px", height=f"{h}px",
                         print_background=True,
                         margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})

            report.append({"name": name, "w": w, "h": h,
                           "pink": pink_png, "alpha": alpha_png,
                           "example": ex_png, "pdf": pdf})
            await pg.close()

        # ---------------- logo assets (3x, transparent) ----------------
        pg = await b.new_page(viewport={"width": 900, "height": 400}, device_scale_factor=3)
        for fname, colour in (("lockup-black", INK), ("lockup-white", "#FFFFFF")):
            html = page_shell(900, 400, f"""
              <div class='frame' style='background:transparent'>
                <div id='L' style="display:inline-flex;align-items:center;gap:26px;padding:10px">
                  {mark_svg(62, 70)}
                  <b style="font-family:'Archivo Black',sans-serif;font-size:58px;
                            letter-spacing:-1.6px;color:{colour}">Qwick Gig</b>
                </div>
              </div>""", "transparent")
            f = f"{SRC}/logo-{fname}.html"
            open(f, "w").write(html)
            await pg.goto("file://" + f)
            await pg.wait_for_function("document.fonts.status==='loaded'", timeout=30000)
            await pg.wait_for_timeout(500)
            await (await pg.query_selector("#L")).screenshot(
                path=f"{ROOT}/logo/{fname}.png", omit_background=True)

        html = page_shell(900, 400, f"<div class='frame' style='background:transparent'>"
                                    f"<div id='M' style='display:inline-block;padding:8px'>"
                                    f"{mark_svg(300, 341)}</div></div>", "transparent")
        f = f"{SRC}/logo-mark.html"
        open(f, "w").write(html)
        await pg.goto("file://" + f)
        await pg.wait_for_timeout(400)
        await (await pg.query_selector("#M")).screenshot(
            path=f"{ROOT}/logo/mark.png", omit_background=True)
        open(f"{ROOT}/logo/mark.svg", "w").write(mark_svg(660, 750, xmlns=True))

        await b.close()

    open(f"{ROOT}/build-report.json", "w").write(json.dumps(report, indent=2))
    for r in report:
        print(f"{r['name']:<28} {r['w']}x{r['h']}  pink+alpha+example+pdf")
    print("\nlogo: mark.png, mark.svg, lockup-black.png, lockup-white.png")

asyncio.run(main())
