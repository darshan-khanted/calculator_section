import asyncio, os
from playwright.async_api import async_playwright

NAMES = {
 "d1":"og-task-card",
 "d2":"og-group-chat",
 "d3":"og-big-type",
 "d4":"og-receipt",
 "d5":"og-upi",
 "d6":"og-waitlist",
}

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width":1280,"height":900}, device_scale_factor=1)
        await pg.goto("file:///projects/sandbox/og/designs.html")
        # wait for webfonts
        await pg.wait_for_function("document.fonts.status === 'loaded'", timeout=30000)
        await pg.wait_for_timeout(1200)
        for sel, name in NAMES.items():
            el = await pg.query_selector("#"+sel)
            box = await el.bounding_box()
            out = f"/projects/sandbox/og/{name}.png"
            await el.screenshot(path=out)
            print(f"{name}.png  rendered from {int(box['width'])}x{int(box['height'])}")
        await b.close()

asyncio.run(main())
