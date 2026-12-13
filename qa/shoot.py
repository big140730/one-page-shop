import asyncio, pathlib
from playwright.async_api import async_playwright

ROOT = pathlib.Path('.').resolve()
OUT = pathlib.Path('../../browser'); OUT.mkdir(exist_ok=True)
JOBS = [
    ('demo/salon/index.html','salon'),
    ('demo/pilates/index.html','pilates'),
    ('demo/cafe/index.html','cafe'),
    ('index.html','landing'),
]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for rel, name in JOBS:
            for label, vp, full in [('desk',{'width':1280,'height':960},True),
                                    ('deskview',{'width':1280,'height':960},False),
                                    ('mob',{'width':390,'height':844},True),
                                    ('mobview',{'width':390,'height':844},False)]:
                pg = await b.new_page(viewport=vp, device_scale_factor=1)
                await pg.goto((ROOT/rel).as_uri(), wait_until='load')
                await pg.wait_for_timeout(400)
                await pg.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await pg.wait_for_timeout(900)
                await pg.evaluate("window.scrollTo(0,0)")
                await pg.wait_for_timeout(400)
                f = OUT/f"{name}_{label}.png"
                await pg.screenshot(path=str(f), full_page=full)
                print(f.name)
                await pg.close()
        await b.close()
asyncio.run(main())
