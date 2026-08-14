import asyncio, os, json
from playwright.async_api import async_playwright

FRAMES = {
    "a1": "og-type-anything",
    "a2": "og-walked-out",
}

CHECK_JS = """
(id) => {
  const f = document.getElementById(id);
  const fr = f.getBoundingClientRect();
  const out = {size:[Math.round(fr.width), Math.round(fr.height)],
               overflow:[], overlaps:[], clipped:[]};

  const els = [...f.querySelectorAll('.chk')];
  const rects = els.map(e => ({n: e.dataset.n || e.className, r: e.getBoundingClientRect()}));

  for (const {n, r} of rects) {
    if (r.left < fr.left - 1 || r.top < fr.top - 1 ||
        r.right > fr.right + 1 || r.bottom > fr.bottom + 1) {
      out.overflow.push([n, Math.round(r.left-fr.left), Math.round(r.top-fr.top),
                            Math.round(r.right-fr.left), Math.round(r.bottom-fr.top)]);
    }
  }

  for (let i = 0; i < rects.length; i++) {
    for (let j = i + 1; j < rects.length; j++) {
      const a = rects[i].r, b = rects[j].r;
      const ix = Math.min(a.right, b.right) - Math.max(a.left, b.left);
      const iy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (ix > 2 && iy > 2) out.overlaps.push([rects[i].n, rects[j].n, Math.round(ix), Math.round(iy)]);
    }
  }

  for (const e of f.querySelectorAll('.nowrapchk')) {
    if (e.scrollWidth - e.clientWidth > 1)
      out.clipped.push([e.dataset.n || e.className, e.scrollWidth, e.clientWidth]);
  }
  return out;
}
"""

# does this element's text render with the intended family, or did it fall back?
GLYPH_JS = """
() => {
  const c = document.createElement('canvas').getContext('2d');
  const probe = (txt, font) => { c.font = font; return c.measureText(txt).width; };
  const bad = [];
  const combos = [
    ["\\u20b9300", "700 34px 'Space Grotesk'"],
    ["\\u20b9250", "700 54px 'Space Grotesk'"],
    ["\\u20b90 commission", "700 16px 'JetBrains Mono'"],
    ["qwickgig.com", "28px 'Archivo Black'"],
    ["\\u00b7", "700 16px 'JetBrains Mono'"],
  ];
  for (const [txt, font] of combos) {
    const w = probe(txt, font);
    const fb = probe(txt, font.replace(/'[^']+'/, 'monospace'));
    if (!w) bad.push([txt, font, 'zero width']);
    if (Math.abs(w - fb) < 0.01) bad.push([txt, font, 'possible fallback']);
  }
  return bad;
}
"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1300, "height": 900}, device_scale_factor=1)
        await pg.goto("file:///projects/sandbox/og/final.html")
        await pg.wait_for_function("document.fonts.status === 'loaded'", timeout=30000)
        await pg.wait_for_timeout(1500)

        loaded = await pg.evaluate("[...document.fonts].map(f=>f.family+':'+f.weight+':'+f.status)")
        print("fonts:")
        for f in sorted(set(loaded)):
            print("   ", f)

        glyphs = await pg.evaluate(GLYPH_JS)
        print("\nglyph probe:", "clean" if not glyphs else json.dumps(glyphs))

        ok = True
        for fid, name in FRAMES.items():
            res = await pg.evaluate(CHECK_JS, fid)
            out = f"/projects/sandbox/og/{name}.png"
            await (await pg.query_selector("#" + fid)).screenshot(path=out)
            size = os.path.getsize(out)

            print(f"\n=== {name}.png ===")
            print(f"  frame      : {res['size'][0]}x{res['size'][1]}")
            print(f"  file       : {size:,} bytes")
            print(f"  overflow   : {'none' if not res['overflow'] else res['overflow']}")
            print(f"  overlaps   : {'none' if not res['overlaps'] else res['overlaps']}")
            print(f"  text clip  : {'none' if not res['clipped'] else res['clipped']}")

            if res["size"] != [1200, 630] or res["overflow"] or res["overlaps"] or res["clipped"]:
                ok = False

        print("\nRESULT:", "all checks passed" if ok and not glyphs else "ISSUES FOUND")
        await b.close()

asyncio.run(main())
