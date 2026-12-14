"""한장 맞춤 시안 5차 3곳(칠링네일·네일무다·꼼꼼하개) 실측 검증.

- 390 / 1280 두 폭에서 가로 스크롤 0, 콘솔 오류 0, 이미지 깨짐 0
- 가격 탭 전환, 예약 칩, 문의 바텀시트 제출까지 실제 클릭으로 확인
- noindex,nofollow / 크몽 안전결제 링크 / placeholder 표시 존재 확인
- 문서용 스크린샷 저장
사용법: python3 qa/verify_previews5.py [base_url]
"""
import asyncio, json, os, pathlib, sys

os.environ["PLAYWRIGHT_BROWSERS_PATH"] = "/workspace/.pw-browsers"
from playwright.async_api import async_playwright

ROOT = pathlib.Path("/workspace/repos/one-page-shop")
OUT = pathlib.Path(os.environ.get("SHOT_OUT", "/workspace/documents/hanjang_20261214/preview5_shots"))
OUT.mkdir(parents=True, exist_ok=True)
BASE = (sys.argv[1] if len(sys.argv) > 1 else "").rstrip("/")
PAGES = ["chilling", "nailmuda", "kkomkkom"]
KILL = "*,*::before,*::after{transition:none!important;animation:none!important}[data-reveal]{opacity:1!important;transform:none!important}"
SECTIONS = {
    "chilling": ["price", "benefit", "book", "visit"],
    "nailmuda": ["price", "art", "rules", "book", "visit"],
    "kkomkkom": ["care", "class", "price", "book", "visit"],
}


def url(key):
    return f"{BASE}/preview/{key}/" if BASE else (ROOT / f"preview/{key}/index.html").as_uri()


async def main():
    report = {"base": BASE or "file", "pages": {}}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for key in PAGES:
            res = {"layouts": {}, "interactions": {}, "errors": []}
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
                    const links = Array.from(document.querySelectorAll('a[href^="http"]')).map(a=>a.href);
                    return {scroll: [d.scrollWidth, d.clientWidth], height: document.body.scrollHeight,
                            imgs, robots: (document.querySelector('meta[name=robots]')||{}).content,
                            title: document.title,
                            status: (document.querySelector('#status-text')||{}).textContent,
                            kmong: links.filter(h=>h.includes('kmong.com/gig/913871')).length,
                            faith: document.body.innerHTML.split('사장님 확인 후 입력').length - 1,
                            ext: links.length,
                            h1: document.querySelectorAll('h1').length};
                }""")
                res["layouts"][label] = m
                res["errors"] += errs
                if resp:
                    res["status_" + label] = resp.status
                await pg.screenshot(path=str(OUT / f"{key}_{label}.png"), full_page=True)
                await pg.close()

            pg = await b.new_page(viewport={"width": 1280, "height": 960})
            await pg.goto(url(key), wait_until="domcontentloaded", timeout=25000)
            await pg.add_style_tag(content=KILL)
            await pg.wait_for_timeout(800)
            it = {}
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
            it["message"] = await pg.evaluate("document.querySelector('#done-msg').textContent")
            await pg.screenshot(path=str(OUT / f"{key}_sheet.png"))
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(400)
            await pg.locator(".faq details summary").first.click()
            await pg.wait_for_timeout(250)
            it["faq_open"] = await pg.evaluate("document.querySelector('.faq details').open")
            copy_btn = pg.locator("[data-copy]").first
            await copy_btn.click()
            await pg.wait_for_timeout(250)
            it["toast"] = await pg.evaluate("document.querySelector('#toast').classList.contains('on')")
            for sec in SECTIONS[key]:
                await pg.evaluate(f"document.querySelector('#{sec}').scrollIntoView({{block:'start'}})")
                await pg.wait_for_timeout(350)
                await pg.screenshot(path=str(OUT / f"{key}_{sec}.png"))
            res["interactions"] = it
            await pg.close()
            report["pages"][key] = res
            print(key, json.dumps({k: v for k, v in res.items() if k not in ("interactions",)}, ensure_ascii=False))
            for lbl, m in res["layouts"].items():
                print("  ", lbl, "scroll", m["scroll"], "h1", m["h1"], "imgs", m["imgs"], "faith", m["faith"], "kmong", m["kmong"], "robots", m["robots"], "status", m["status"])
            print("   it:", json.dumps(it, ensure_ascii=False)[:520])
        await b.close()
    (ROOT / "qa" / "preview5_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    print("saved qa/preview5_report.json")


asyncio.run(main())
