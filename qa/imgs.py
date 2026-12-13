import asyncio, pathlib
from playwright.async_api import async_playwright
ROOT=pathlib.Path('.').resolve()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page()
        msgs=[]
        pg.on('console', lambda m: msgs.append(m.text))
        await pg.goto((ROOT/'index.html').as_uri())
        await pg.wait_for_timeout(800)
        info=await pg.evaluate("Array.from(document.images).map(i=>[i.getAttribute('src'), i.naturalWidth, i.complete])")
        print(info)
        print(await pg.evaluate("getComputedStyle(document.querySelector('h1')).fontSize"))
        await b.close()
asyncio.run(main())
