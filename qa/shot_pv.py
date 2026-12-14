import asyncio, pathlib, sys, os
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = "/workspace/.pw-browsers"
from playwright.async_api import async_playwright
ROOT = pathlib.Path('/workspace/repos/one-page-shop')
name = sys.argv[1]
rel = sys.argv[2] if len(sys.argv) > 2 else f"preview/{name}/index.html"
OUT = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else pathlib.Path('/workspace/browser')
KILL = "*,*::before,*::after{transition:none!important;animation:none!important}[data-reveal]{opacity:1!important;transform:none!important}"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for label, vp, full in [('desk', {'width': 1280, 'height': 960}, True),
                                ('mob', {'width': 390, 'height': 844}, True)]:
            pg = await b.new_page(viewport=vp)
            errs = []
            pg.on('console', lambda m: errs.append(m.type + ':' + m.text) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
            await pg.goto((ROOT / rel).as_uri(), wait_until='domcontentloaded', timeout=20000)
            await pg.add_style_tag(content=KILL)
            await pg.wait_for_timeout(1200)
            dims = await pg.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth, document.body.scrollHeight]")
            imgs = await pg.evaluate("Array.from(document.images).map(i=>i.naturalWidth)")
            await pg.screenshot(path=str(OUT / f"{name}_{label}.png"), full_page=full)
            print(label, 'scroll', dims, 'imgs', imgs, 'errs', errs, flush=True)
            await pg.close()
        await b.close()
asyncio.run(main())
