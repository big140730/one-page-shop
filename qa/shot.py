import asyncio, pathlib
from playwright.async_api import async_playwright

async def main():
    root = pathlib.Path('.').resolve()
    pages = [('salon','demo/salon/index.html'),('pilates','demo/pilates/index.html'),('cafe','demo/cafe/index.html')]
    out = pathlib.Path('../../browser'); out.mkdir(exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, rel in pages:
            for label, vp in [('desk',{'width':1280,'height':900}),('mob',{'width':390,'height':844})]:
                pg = await b.new_page(viewport=vp, device_scale_factor=1)
                await pg.goto((root/rel).as_uri())
                await pg.wait_for_timeout(500)
                await pg.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await pg.wait_for_timeout(800)
                await pg.evaluate("window.scrollTo(0,0)")
                await pg.wait_for_timeout(300)
                f = out/f"demo_{name}_{label}.png"
                await pg.screenshot(path=str(f), full_page=(label=='desk'))
                print(f)
                await pg.close()
        await b.close()
asyncio.run(main())
