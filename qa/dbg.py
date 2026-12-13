import asyncio, pathlib
from playwright.async_api import async_playwright
ROOT=pathlib.Path('.').resolve()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':960})
        fails=[]
        pg.on('requestfailed', lambda r: fails.append((r.url, r.failure)))
        await pg.goto((ROOT/'index.html').as_uri(), wait_until='load')
        await pg.wait_for_timeout(1200)
        print('img state:', await pg.evaluate("Array.from(document.images).map(i=>[i.src.split('/').pop(), i.naturalWidth, i.complete, getComputedStyle(i.parentElement).opacity])"))
        print('fails:', fails)
        el = await pg.query_selector('.phone')
        await el.screenshot(path='../../browser/dbg_phone.png')
        await b.close()
asyncio.run(main())
