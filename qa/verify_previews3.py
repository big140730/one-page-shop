"""한장 맞춤 시안 3종(시옷·네일구슬·소소다방) 실측 검증.

- 390 / 1280 두 폭에서 가로 스크롤 0, 콘솔 오류 0, 이미지 깨짐 0
- 가격/메뉴 탭 전환, 예약 칩, 문의 바텀시트 제출까지 실제 클릭으로 확인
- 문서용 스크린샷 저장
사용법: python3 qa/verify_previews3.py [base_url]
"""
import asyncio, json, os, pathlib, sys

os.environ["PLAYWRIGHT_BROWSERS_PATH"] = "/workspace/.pw-browsers"
from playwright.async_api import async_playwright

ROOT = pathlib.Path("/workspace/repos/one-page-shop")
OUT = pathlib.Path(os.environ.get("SHOT_OUT", "/workspace/documents/hanjang_20261213/preview3_shots"))
OUT.mkdir(parents=True, exist_ok=True)
BASE = (sys.argv[1] if len(sys.argv) > 1 else "").rstrip("/")
PAGES = ["siot", "9sseul", "soso"]
KILL = "*,*::before,*::after{transition:none!important;animation:none!important}[data-reveal]{opacity:1!important;transform:none!important}"
TABS = {"siot": 3, "9sseul": 4, "soso": 3}


def url(key):
    return f"{BASE}/preview/{key}/" if BASE else (ROOT / f"preview/{key}/index.html").as_uri()


async def main():
    report = {"base": BASE or "file", "pages": {}}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for key in PAGES:
            res = {"layouts": {}, "interactions": {}, "errors": []}
            # --- 레이아웃/콘솔/이미지
            for label, vp in [("desk", {"width": 1280, "height": 960}), ("mob", {"width": 390, "height": 844})]:
                pg = await b.new_page(viewport=vp)
                errs = []
                pg.on("console", lambda m: errs.append(m.type + ": " + m.text) if m.type == "error" else None)
                pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
                resp = await pg.goto(url(key), wait_until="domcontentloaded", timeout=25000)
                await pg.add_style_tag(content=KILL)
                await pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>{i.loading='eager'})")
                await pg.wait_for_timeout(1500)
                m = await pg.evaluate("""() => {
                    const d = document.documentElement;
                    const imgs = Array.from(document.images).map(i => [i.getAttribute('src').split('/').pop(), i.naturalWidth]);
                    const ed = document.querySelector('[data-day]');
                    return {scroll: [d.scrollWidth, d.clientWidth], height: document.body.scrollHeight,
                            imgs, robots: (document.querySelector('meta[name=robots]')||{}).content,
                            title: document.title};
                }""")
                res["layouts"][label] = m
                res["errors"] += errs
                if resp:
                    res["status_" + label] = resp.status
                await pg.screenshot(path=str(OUT / f"{key}_{label}.png"), full_page=True)
                await pg.close()

            # --- 인터랙션 (데스크톱)
            pg = await b.new_page(viewport={"width": 1280, "height": 960})
            await pg.goto(url(key), wait_until="domcontentloaded", timeout=25000)
            await pg.add_style_tag(content=KILL)
            await pg.wait_for_timeout(800)
            it = {}
            # 탭 전환
            tabs = await pg.locator(".ctab").count()
            ok = 0
            for i in range(tabs):
                await pg.locator(".ctab").nth(i).click()
                await pg.wait_for_timeout(150)
                shown = await pg.evaluate("[...document.querySelectorAll('.cpanel')].filter(x=>!x.hidden).length")
                sel = await pg.locator(".ctab").nth(i).get_attribute("aria-selected")
                if shown == 1 and sel == "true":
                    ok += 1
            it["tabs"] = f"{ok}/{tabs}"
            # 날짜·시간 칩 + 시트 + 제출
            chip_state = await pg.evaluate("""() => {
                const d = document.querySelectorAll('#date-chips .chip:not([disabled])').length;
                const t = document.querySelectorAll('#time-chips .chip:not([disabled])').length;
                return [d, t];
            }""")
            it["chips"] = {"date": chip_state[0], "time": chip_state[1]}
            await pg.locator("#open-sheet").click()
            await pg.wait_for_timeout(500)
            it["sheet_open"] = await pg.evaluate("!document.querySelector('#sheet').hidden")
            await pg.fill("#name", "테스트")
            await pg.fill("#phone", "010-0000-0000")
            await pg.locator("#book-form button[type=submit]").click()
            await pg.wait_for_timeout(400)
            it["sheet_done"] = await pg.evaluate("!document.querySelector('#sheet-done').hidden")
            msg = await pg.evaluate("document.querySelector('#done-msg').textContent")
            it["message"] = msg
            await pg.screenshot(path=str(OUT / f"{key}_sheet.png"))
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(400)
            # FAQ 아코디언
            await pg.locator(".faq details summary").first.click()
            await pg.wait_for_timeout(250)
            it["faq_open"] = await pg.evaluate("document.querySelector('.faq details').open")
            # 데스크톱 섹션 뷰
            await pg.wait_for_timeout(200)
            for sec in ["price", "menu", "book", "order", "visit"]:
                if await pg.locator(f"#{sec}").count():
                    await pg.evaluate(f"document.querySelector('#{sec}').scrollIntoView({{block:'start'}})")
                    await pg.wait_for_timeout(350)
                    await pg.screenshot(path=str(OUT / f"{key}_{sec}.png"))
            res["interactions"] = it
            await pg.close()
            report["pages"][key] = res
            print(key, json.dumps({k: v for k, v in res.items() if k != "interactions"}, ensure_ascii=False))
            print("   it:", json.dumps(it, ensure_ascii=False)[:400])
        # 모바일 뷰 상단
        for key in PAGES:
            pg = await b.new_page(viewport={"width": 390, "height": 844})
            await pg.goto(url(key), wait_until="domcontentloaded", timeout=25000)
            await pg.add_style_tag(content=KILL)
            await pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>{i.loading='eager'})")
            await pg.wait_for_timeout(1200)
            await pg.screenshot(path=str(OUT / f"{key}_mobview.png"))
            await pg.close()
        await b.close()
    (ROOT / "qa" / "preview3_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    print("saved qa/preview3_report.json")


asyncio.run(main())
