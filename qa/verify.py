#!/usr/bin/env python3
"""한장 — 브라우저 실측 검증 (Playwright).

qa/check.py 가 HTML을 정적으로 검사하는 것과 별개로, 실제 브라우저에서
  · HTTP 200 / 필수 페이지·자산 응답
  · 390px · 1280px 가로 스크롤 없음
  · 콘솔 오류 · 페이지 오류 0
  · 주요 인터랙션(업종 전환·검색 시뮬레이터·견적 계산·메뉴 필터·예약 시트) 동작
을 확인하고 qa/live_report.json 에 기록한다.

사용법:
  BASE_URL=https://hanjangpage.kr python3 qa/verify.py
  (BASE_URL 을 주지 않으면 로컬 파일(file://)로 검사)
"""
import asyncio, json, os, pathlib, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = os.environ.get("BASE_URL", "").rstrip("/")
USE_HTTP = bool(BASE)
REPORT = ROOT / "qa" / "live_report.json"
SHOT_DIR = pathlib.Path(os.environ.get("SHOT_DIR", ROOT / "qa" / "shots")).resolve()
SHOT_DIR.mkdir(parents=True, exist_ok=True)

PREVIEWS = ["soricha", "obong", "hairkwang", "muet", "jasanamu", "dasal", "somad"]

PAGES = [
    ("landing", "/", "index.html"),
    ("salon", "/demo/salon/", "demo/salon/index.html"),
    ("pilates", "/demo/pilates/", "demo/pilates/index.html"),
    ("cafe", "/demo/cafe/", "demo/cafe/index.html"),
    ("guide", "/guide/", "guide/index.html"),
] + [(f"pv-{k}", f"/preview/{k}/", f"preview/{k}/index.html") for k in PREVIEWS]

ASSETS = ["/assets/og.png", "/assets/img/salon-hero-800.webp", "/assets/img/pilates-hero-800.webp",
          "/assets/img/cafe-hero-800.webp", "/sitemap.xml", "/robots.txt",
          "/google1dc6e9bbed2558d9.html", "/salon.html", "/cafe.html", "/pilates.html",
          "/salon/", "/pilates/", "/cafe/"] \
    + [f"/assets/img/pv-{k}-800.webp" for k in PREVIEWS] \
    + [f"/assets/img/pv-{k}-detail-900.webp" for k in PREVIEWS] \
    + ["/assets/img/pv-somad-collection-900.webp"]

CHECK_TIMEOUT = 30000


def url(rel):
    if USE_HTTP:
        return BASE + rel
    return (ROOT / rel).as_uri()


async def page_checks(browser, name, rel_url, rel_file, width):
    page = await browser.new_page(viewport={"width": width, "height": 900 if width > 500 else 844})
    errors, failed = [], []
    page.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    page.on("requestfailed", lambda r: failed.append(r.url + " :: " + str(r.failure)))
    target = url(rel_url) if USE_HTTP else url(rel_file)
    resp = await page.goto(target, wait_until="load", timeout=CHECK_TIMEOUT)
    status = resp.status if resp else None
    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    await page.wait_for_timeout(900)
    # 지연 로딩 이미지가 모두 도착할 때까지 기다린다(콜드 캐시에서 깨진 이미지로 오인하지 않도록)
    try:
        await page.wait_for_function("() => [...document.images].every(i => i.complete)", timeout=15000)
    except Exception:
        pass
    await page.evaluate("window.scrollTo(0,0)")
    await page.wait_for_timeout(300)
    metrics = await page.evaluate("""() => ({
        sw: document.documentElement.scrollWidth,
        cw: document.documentElement.clientWidth,
        h1: document.querySelectorAll('h1').length,
        imgs: [...document.images].filter(i => i.getBoundingClientRect().width > 0).map(i => ({src: i.currentSrc || i.src, ok: i.complete && i.naturalWidth > 0})),
        links: document.querySelectorAll('a[href]').length
    })""")
    shots = []
    if width == 390:
        suffix = "mobile"
    else:
        suffix = "desktop"
    shot = SHOT_DIR / f"{name}_{suffix}.png"
    await page.screenshot(path=str(shot), full_page=True)
    shots.append(str(shot))
    result = {
        "name": name, "url": target, "status": status, "viewport": width,
        "scrollWidth": metrics["sw"], "clientWidth": metrics["cw"],
        "horizontalScroll": metrics["sw"] > metrics["cw"] + 1,
        "h1": metrics["h1"],
        "brokenImages": [i["src"] for i in metrics["imgs"] if not i["ok"]],
        "consoleErrors": errors, "failedRequests": failed,
        "screenshot": str(shot),
    }
    return page, result


async def run():
    report = {"tool": "hanjang-browser-verify", "base": BASE or "file://", "pages": [], "assets": [], "interactions": []}
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        pages = {}
        for name, rel_url, rel_file in PAGES:
            for width in (390, 1280):
                page, res = await page_checks(browser, name, rel_url, rel_file, width)
                report["pages"].append(res)
                if width == 1280:
                    pages[name] = page
                else:
                    await page.close()

        # ---- interactions -------------------------------------------------
        def ok(label, passed, detail=""):
            report["interactions"].append({"check": label, "pass": bool(passed), "detail": str(detail)})

        try:
            land = pages["landing"]
            await land.click('.preview-switch button[data-industry="pilates"]')
            await land.wait_for_timeout(350)
            name_txt = await land.text_content('#mini-name')
            href = await land.get_attribute('#mini-link', 'href')
            ok("메인: 업종 전환 미리보기", name_txt.strip() == '밸런스 스튜디오' and 'pilates' in href, f"{name_txt} · {href}")

            await land.click('.sim .engine-switch button[data-engine="google"]')
            await land.click('.sim .state-switch button[data-state="after"]')
            await land.wait_for_timeout(350)
            web = (await land.text_content('#place-web')).strip()
            vis = await land.is_visible('#serp-organic')
            ok("메인: 검색 시뮬레이터(구글·적용 후)", 'hanjangpage.kr/salon' in web and vis, web)

            for box in ['#opt-search', '#opt-booking', '#opt-global']:
                if await land.is_checked(box):
                    await land.uncheck(box)
            await land.check('#opt-search')
            await land.check('#opt-booking')
            await land.wait_for_timeout(150)
            total = (await land.text_content('#q-total')).strip()
            plan = (await land.text_content('#q-plan')).strip()
            ok("메인: 견적 시뮬레이터(검색+예약)", total == '69,000' and plan == '스탠다드', f"{total} · {plan}")
            await land.check('#opt-global')
            await land.wait_for_timeout(150)
            total2 = (await land.text_content('#q-total')).strip()
            plan2 = (await land.text_content('#q-plan')).strip()
            ok("메인: 견적 시뮬레이터(전체)", total2 == '119,000' and plan2 == '프리미엄', f"{total2} · {plan2}")

            salon = pages["salon"]
            await salon.click('.tab[data-filter="perm"]')
            await salon.wait_for_timeout(250)
            cats = await salon.eval_on_selector_all('.mrow:not(.hide)', 'els => els.map(e => e.dataset.cat)')
            ok("살롱: 시술 카테고리 필터", cats == ['perm', 'perm'], cats)
            await salon.locator('#date-chips .chip:not([disabled])').first.click()
            await salon.wait_for_timeout(200)
            await salon.locator('#time-chips .chip:not([disabled])').nth(1).click()
            await salon.wait_for_timeout(200)
            await salon.click('#open-sheet')
            await salon.wait_for_timeout(400)
            sheet_open = await salon.is_visible('#sheet .sheet-panel')
            await salon.fill('#name', '검증')
            await salon.fill('#phone', '010-0000-0000')
            await salon.click('#book-form button[type=submit]')
            await salon.wait_for_timeout(250)
            ready = await salon.is_visible('#done-msg')
            ok("살롱: 예약 시트 열기·문의 생성", sheet_open and ready, f"sheet={sheet_open} done={ready}")
            shot = SHOT_DIR / "salon_booking_sheet.png"
            await salon.screenshot(path=str(shot))
            await salon.keyboard.press('Escape')
            await salon.wait_for_timeout(350)

            pil = pages["pilates"]
            days = await pil.eval_on_selector_all('.day', 'els => els.length')
            await pil.click('.day:nth-child(6)')
            await pil.wait_for_timeout(250)
            slots = await pil.eval_on_selector_all('.slot', 'els => els.length')
            await pil.click('.ptab[data-cat="private"]')
            await pil.wait_for_timeout(200)
            cards = await pil.eval_on_selector_all('.pcard:not(.hide)', 'els => els.length')
            await pil.click('.price-toggle button[data-times="3"]')
            await pil.wait_for_timeout(150)
            price = (await pil.text_content('#group-price')).strip()
            ok("필라테스: 요일 탭·수업 필터·수강료 전환", days == 6 and slots >= 1 and cards == 1 and price == '240,000', f"days={days} slots={slots} cards={cards} price={price}")

            cafe = pages["cafe"]
            await cafe.click('.tab[data-cat="dessert"]')
            await cafe.wait_for_timeout(200)
            items = await cafe.eval_on_selector_all('.item:not(.hide)', 'els => els.map(e=>e.dataset.cat)')
            ok("카페: 메뉴 카테고리 필터", items == ['dessert', 'dessert', 'dessert'], items)
            await cafe.click('#plus')
            await cafe.wait_for_timeout(120)
            ppl = (await cafe.text_content('#ppl')).strip()
            await cafe.click('#open-sheet')
            await cafe.wait_for_timeout(400)
            gopen = await cafe.is_visible('#sheet .panel')
            ok("카페: 인원 조절·단체석 시트", ppl == '5명' and gopen, f"ppl={ppl} sheet={gopen}")
            await cafe.keyboard.press('Escape')
            await cafe.wait_for_timeout(300)
            # ---- 맞춤 시안 6곳: 예약/문의 시트 + 필터 + 주소 복사 ----
            for key in PREVIEWS:
                pv = pages[f"pv-{key}"]
                try:
                    if await pv.is_visible("#sheet .sheet-panel"):
                        await pv.keyboard.press("Escape")
                        await pv.wait_for_timeout(250)
                    await pv.locator("#open-sheet").click()
                    await pv.wait_for_timeout(450)
                    sheet_open = await pv.is_visible("#sheet .sheet-panel")
                    await pv.fill("#name", "검증")
                    await pv.fill("#phone", "010-0000-0000")
                    await pv.fill("#memo", "시안 검증")
                    await pv.click("#book-form button[type=submit]")
                    await pv.wait_for_timeout(300)
                    msg = (await pv.text_content("#done-msg") or "").strip()
                    sms = await pv.get_attribute("#sms-link", "href") if await pv.query_selector("#sms-link") else None
                    ok(f"시안 {key}: 문의 바텀시트", sheet_open and msg.startswith("[") and "검증" in msg,
                       f"sheet={sheet_open} sms={'Y' if sms else 'N'} msg={msg.splitlines()[0] if msg else ''}")
                    if await pv.is_visible("#sheet .sheet-panel"):
                        await pv.keyboard.press("Escape")
                        await pv.wait_for_timeout(280)
                    tabs_pv = await pv.query_selector_all(".tab[data-filter]")
                    if tabs_pv:
                        await tabs_pv[1].click()
                        await pv.wait_for_timeout(280)
                        shown = await pv.eval_on_selector_all(
                            "[data-cat]", "els => els.filter(e => !e.classList.contains('hide')).map(e => e.dataset.cat)")
                        ok(f"시안 {key}: 분류 필터", len(shown) > 0 and len(set(shown)) == 1, shown)
                        await tabs_pv[0].click()
                    copy_btn = await pv.query_selector("[data-copy]")
                    if copy_btn:
                        await copy_btn.click()
                        await pv.wait_for_timeout(250)
                        toast = (await pv.text_content("#toast") or "").strip()
                        ok(f"시안 {key}: 주소 복사", "복사" in toast, toast)
                    await pv.wait_for_timeout(100)
                except Exception as e:
                    ok(f"시안 {key}: 실행", False, "예외: " + repr(e))
        except Exception as e:
            ok("interaction script", False, "예외: " + repr(e))

        # ---- assets / http status ----------------------------------------
        ctx = await browser.new_context()
        req = ctx.request
        for rel in ASSETS:
            if USE_HTTP:
                target = BASE + rel
                try:
                    resp = await req.get(target, timeout=CHECK_TIMEOUT)
                    report["assets"].append({"url": target, "status": resp.status, "ok": resp.ok})
                except Exception as e:
                    report["assets"].append({"url": target, "status": None, "ok": False, "error": repr(e)})
            else:
                path = ROOT / rel.lstrip("/")
                report["assets"].append({"url": str(path), "status": 200 if path.exists() else None, "ok": path.exists()})
        await ctx.close()
        await browser.close()

    bad = [p for p in report["pages"] if p["horizontalScroll"] or p["consoleErrors"] or p["brokenImages"] or (p["status"] not in (200, None))]
    bad += [a for a in report["assets"] if not a["ok"]]
    bad += [i for i in report["interactions"] if not i["pass"]]
    report["summary"] = {
        "pages": len(report["pages"]),
        "interactions": len(report["interactions"]),
        "failed": len(bad),
        "pass": len(bad) == 0,
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    for p in report["pages"]:
        print(f"{p['name']:8} {p['viewport']:>5}px  status={p['status']}  hscroll={p['horizontalScroll']}  "
              f"errors={len(p['consoleErrors'])}  brokenImg={len(p['brokenImages'])}")
    for i in report["interactions"]:
        print(("PASS " if i["pass"] else "FAIL ") + i["check"] + "  — " + i["detail"])
    print(f"\nassets {sum(1 for a in report['assets'] if a['ok'])}/{len(report['assets'])} ok · failed checks {len(bad)}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(run()))
