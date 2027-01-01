#!/usr/bin/env python3
"""한장 — 브라우저 실측 검증 (Playwright).

qa/check.py 가 HTML을 정적으로 검사하는 것과 별개로, 실제 브라우저에서
  · HTTP 200 / 필수 페이지·자산 응답
  · 390px · 1280px 가로 스크롤 없음
  · 콘솔 오류 · 페이지 오류 0
  · 주요 인터랙션(랜딩 CTA·FAQ·모바일 메뉴·스티키 CTA·추천 코드, 업종 데모·맞춤 시안의 필터·문의 시트·주소 복사) 동작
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
    ("qr", "/qr/", "qr/index.html"),
] + [(f"pv-{k}", f"/preview/{k}/", f"preview/{k}/index.html") for k in PREVIEWS]

ASSETS = ["/assets/og.png", "/assets/img/salon-hero-800.webp", "/assets/img/pilates-hero-800.webp",
          "/assets/img/cafe-hero-800.webp", "/sitemap.xml", "/robots.txt",
          "/google1dc6e9bbed2558d9.html", "/salon.html", "/cafe.html", "/pilates.html",
          "/salon/", "/pilates/", "/cafe/",
          "/notice/", "/menu/", "/reply/", "/bio/", "/qr/", "/assets/qr/qrcode.min.js"] \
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
            # 랜딩은 2026-12-28 '1초 명확성 다이어트' 리디자인(527996d)에서 업종 전환 미리보기
            # (.preview-switch)·검색 시뮬레이터(.sim)·견적 시뮬레이터(#q-total)가 제거됐다.
            # 낡은 셀렉터 대신 지금 랜딩의 실제 전환 요소를 검사한다.
            land = pages["landing"]
            cta = await land.get_attribute('.hero-cta a.btn', 'href') or ''
            tools = await land.eval_on_selector_all('.hero-tools a', 'els => els.map(e => e.getAttribute("href"))')
            ok("메인: 히어로 무료 시안 CTA·무료 도구 5종 링크",
               'docs.google.com/forms' in cta and tools == ['notice/', 'menu/', 'reply/', 'bio/', 'qr/'],
               f"{cta[:70]} · {tools}")

            faq = land.locator('.faq-list details').first
            await faq.locator('summary').click()
            await land.wait_for_timeout(150)
            faq_open = await faq.evaluate('e => e.open')
            await faq.locator('summary').click()
            await land.wait_for_timeout(100)
            faq_closed = await faq.evaluate('e => !e.open')
            ok("메인: FAQ 접기/펼치기", faq_open and faq_closed, f"open={faq_open} closed={faq_closed}")

            # 모바일 390: 햄버거 메뉴·스티키 CTA
            mob = await browser.new_page(viewport={"width": 390, "height": 844})
            await mob.goto(url("/") if USE_HTTP else url("index.html"), wait_until="load")
            await mob.wait_for_timeout(250)
            await mob.click('.nav-toggle')
            await mob.wait_for_timeout(150)
            m_open = await mob.eval_on_selector('#mnav', 'e => e.classList.contains("open")')
            m_aria = await mob.get_attribute('.nav-toggle', 'aria-expanded')
            ok("메인(390): 햄버거 메뉴 열기", m_open and m_aria == 'true', f"open={m_open} aria={m_aria}")
            await mob.click('#mnav a[href="#price"]')
            await mob.wait_for_timeout(300)
            m_closed = await mob.eval_on_selector('#mnav', 'e => !e.classList.contains("open")')
            ok("메인(390): 메뉴 링크 클릭 시 닫힘", m_closed, f"closed={m_closed}")
            await mob.evaluate("window.scrollTo(0, document.body.scrollHeight * 0.45)")
            await mob.wait_for_timeout(500)
            sticky_shown = await mob.eval_on_selector('#sticky-cta', 'e => !e.classList.contains("hide")')
            await mob.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await mob.wait_for_timeout(500)
            sticky_hidden = await mob.eval_on_selector('#sticky-cta', 'e => e.classList.contains("hide")')
            ok("메인(390): 스티키 CTA 표시→최종 CTA에서 숨김", sticky_shown and sticky_hidden,
               f"mid_visible={sticky_shown} end_hidden={sticky_hidden}")
            await mob.close()

            # 추천 코드 ?ref=LJJ — 배너·코드·CTA 링크 전달·복사 버튼
            ref = await browser.new_page(viewport={"width": 390, "height": 844})
            ref_url = (BASE + "/?ref=LJJ") if USE_HTTP else (ROOT / "index.html").as_uri() + "?ref=LJJ"
            await ref.goto(ref_url, wait_until="load")
            await ref.wait_for_timeout(300)
            ref_hidden = await ref.get_attribute('#refbar', 'hidden')
            ref_code = (await ref.text_content('#refbar-code') or '').strip()
            ref_cta = await ref.eval_on_selector_all(
                'a[href*="open.kakao.com"], a[href*="docs.google.com/forms"]',
                'els => els.length > 0 && els.every(e => e.getAttribute("data-ref") === "LJJ")')
            ok("메인: 추천 코드 ?ref=LJJ 배너·코드·CTA 전달",
               ref_hidden is None and ref_code == 'LJJ' and ref_cta,
               f"hidden={ref_hidden} code={ref_code} cta={ref_cta}")
            await ref.click('#refbar-copy')
            await ref.wait_for_timeout(350)
            copy_txt = (await ref.text_content('#refbar-copy') or '').strip()
            ok("메인: 추천 코드 복사 버튼", '복사됨' in copy_txt, copy_txt)
            await ref.close()

            salon = pages["salon"]
            await salon.click('.tab[data-filter="perm"]')
            await salon.wait_for_timeout(250)
            cats = await salon.eval_on_selector_all('.mrow:not(.hide)', 'els => els.map(e => e.dataset.cat)')
            ok("살롱: 시술 카테고리 필터", cats == ['perm', 'perm'], cats)
            # 시간대에 따라 '오늘' 칸은 30분 이내 시간이 비활성화되어 남은 시간이 1개 이하일 수 있다.
            # 시간 칸이 2개 이상 남은 첫 날짜를 골라 잡는다(영업 종료 직전 저녁에도 같은 검증이 되도록).
            date_chips = salon.locator('#date-chips .chip:not([disabled])')
            n_dates = await date_chips.count()
            for i in range(n_dates):
                await date_chips.nth(i).click()
                await salon.wait_for_timeout(200)
                if await salon.locator('#time-chips .chip:not([disabled])').count() >= 2:
                    break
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
                    # 날짜·시간을 먼저 골라야 문의 시트가 열리는 시안은 시간 칸이 있는 날짜를 골라 둔다(오늘은 영업 종료 뒤 전부 비활성).
                    dchips = pv.locator("#date-chips .chip:not([disabled])")
                    for di in range(await dchips.count()):
                        await dchips.nth(di).click()
                        await pv.wait_for_timeout(180)
                        if await pv.locator("#time-chips .chip:not([disabled])").count() > 0:
                            break
                    tchips = pv.locator("#time-chips .chip:not([disabled])")
                    if await tchips.count() > 0:
                        await tchips.first.click()
                        await pv.wait_for_timeout(180)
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
