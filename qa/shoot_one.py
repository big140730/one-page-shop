import asyncio, pathlib, sys
from playwright.async_api import async_playwright
ROOT = pathlib.Path('.').resolve(); OUT = pathlib.Path('../../browser')
name = sys.argv[1]; rel = sys.argv[2]
KILL_REVEAL = "*,*::before,*::after{transition:none!important;animation:none!important}[data-reveal]{opacity:1!important;transform:none!important}"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for label, vp, full in [('desk',{'width':1280,'height':960},True),
                                ('deskview',{'width':1280,'height':960},False),
                                ('mob',{'width':390,'height':844},True),
                                ('mobview',{'width':390,'height':844},False)]:
            pg = await b.new_page(viewport=vp)
            await pg.goto((ROOT/rel).as_uri(), wait_until='load')
            await pg.add_style_tag(content=KILL_REVEAL)
            await pg.evaluate("Promise.all(Array.from(document.images).map(i=>i.decode().catch(()=>0)))")
            await pg.wait_for_timeout(700)
            await pg.screenshot(path=str(OUT/f"{name}_v4_{label}.png"), full_page=full)
            print(label,'ok', await pg.evaluate("Array.from(document.images).map(i=>i.naturalWidth)"))
            await pg.close()
        await b.close()
asyncio.run(main())
