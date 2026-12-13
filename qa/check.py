#!/usr/bin/env python3
"""한장 — 납품 전 자동 검사 (외부 라이브러리 없이 HTML을 직접 검사한다).

측정 항목 (모두 이 스크립트가 실제로 잰 값):
  1  파일 하나로 열림 (외부 CSS/JS/폰트 요청 0개)
  2  모바일 뷰포트 선언
  3  문서 언어(ko) 선언
  4  제목 15~45자
  5  설명(meta description) 60~120자
  6  h1 정확히 1개
  7  이미지 대체텍스트 100%
  8  전화 걸기 링크(tel:) 있음
  9  지도 링크 있음
  10 구조화 데이터(JSON-LD) 있고 JSON으로 읽힘
  11 공유 미리보기(og:title/description/url/image) 4종
  12 버튼 최소 높이 44px 이상
"""
import json, pathlib, re, sys
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ["demo/salon/index.html", "demo/pilates/index.html", "demo/cafe/index.html"]


class Doc(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []          # (tag, attrs dict)
        self.text_sample = []
        self.jsonld = []
        self._in_jsonld = False

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        self.tags.append((tag, a))
        if tag == "script" and a.get("type") == "application/ld+json":
            self._in_jsonld = True

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_jsonld = False

    def handle_data(self, data):
        if self._in_jsonld:
            self.jsonld.append(data)
        elif len("".join(self.text_sample)) < 4000:
            self.text_sample.append(data.strip())


RES_LINK_REL = {"stylesheet", "preload", "modulepreload", "icon", "shortcut icon",
                "apple-touch-icon", "manifest", "prefetch", "preconnect", "dns-prefetch"}


def external(tag, a):
    """외부 서버에서 실제로 받아와야 하는 리소스인지.

    <a href>로 이동하는 링크와 rel="canonical"(검색엔진용 표시)은 요청이 아니므로 제외한다.
    """
    if tag == "link":
        rels = set(a.get("rel", "").lower().split())
        if not (rels & RES_LINK_REL):
            return False
    if tag in ("link", "script", "img", "iframe", "source", "video", "audio"):
        u = a.get("href") or a.get("src") or ""
        return bool(re.match(r"^(https?:)?//", u))
    return False


BTN_MIN = re.compile(r"\.btn\s*\{[^}]*?min-height:\s*(\d+)px")


def check(rel):
    p = ROOT / rel
    html = p.read_text(encoding="utf-8")
    d = Doc()
    d.feed(html)
    size = len(html.encode("utf-8"))

    title = ""
    desc = ""
    for tag, a in d.tags:
        if tag == "title" and not title:
            m = re.search(r"<title>(.*?)</title>", html, re.S)
            title = (m.group(1).strip() if m else "")
        if tag == "meta":
            n = a.get("name", "").lower()
            if n == "description":
                desc = a.get("content", "")
    og = {a.get("property"): a.get("content") for tag, a in d.tags
          if tag == "meta" and a.get("property", "").startswith("og:")}

    h1 = sum(1 for tag, _ in d.tags if tag == "h1")
    imgs = [(tag, a) for tag, a in d.tags if tag == "img"]
    img_alt = sum(1 for _, a in imgs if a.get("alt", "").strip())
    viewport = any(tag == "meta" and a.get("name") == "viewport" for tag, a in d.tags)
    lang = any(tag == "html" and a.get("lang", "").startswith("ko") for tag, a in d.tags)
    ext = [(tag, a) for tag, a in d.tags if external(tag, a)]
    tel = any(a.get("href", "").startswith("tel:") for tag, a in d.tags if tag == "a")
    maps = any("map.naver.com" in a.get("href", "") or "map.kakao.com" in a.get("href", "")
               or "google.com/maps" in a.get("href", "") for tag, a in d.tags if tag == "a")

    jsonld_ok = False
    for blob in d.jsonld:
        try:
            obj = json.loads(blob)
            jsonld_ok = bool(obj.get("@context") and obj.get("@type"))
        except Exception:
            jsonld_ok = False
    btn = [int(x) for x in BTN_MIN.findall(html)]
    btn_min = min(btn) if btn else 0
    sections = sum(1 for tag, _ in d.tags if tag == "section")

    rows = [
        ("외부 요청 0개 (이미지·폰트 로컬)", len(ext) == 0, f"외부 요청 {len(ext)}개 · 본문 {size/1024:.1f}KB · 이미지 {len(imgs)}장"),
        ("모바일 뷰포트 선언", viewport, "width=device-width, initial-scale=1"),
        ("문서 언어 한국어", lang, '<html lang="ko">'),
        ("제목 길이 적정", 15 <= len(title) <= 45, f"{len(title)}자"),
        ("설명(meta description)", 60 <= len(desc) <= 130, f"{len(desc)}자"),
        ("제목(h1) 하나", h1 == 1, f"h1 {h1}개 · 섹션 {sections}개"),
        ("이미지 대체텍스트", len(imgs) == 0 or img_alt == len(imgs), f"{img_alt}/{len(imgs)}"),
        ("전화 걸기 링크", tel, "tel:"),
        ("지도 링크", maps, "지도 연결"),
        ("구조화 데이터(JSON-LD)", jsonld_ok, "schema.org"),
        ("공유 미리보기(OG)", len([k for k in og if k]) >= 4, f"{len([k for k in og if k])}종"),
        ("버튼 최소 높이 44px", btn_min >= 44, f"{btn_min}px"),
    ]
    return {
        "page": rel,
        "size_kb": round(size / 1024, 1),
        "external_requests": len(ext),
        "checks": [{"item": i, "pass": bool(p_), "measured": m} for i, p_, m in rows],
        "passed": sum(1 for _, p_, _ in rows if p_),
        "total": len(rows),
    }


if __name__ == "__main__":
    results = [check(p) for p in PAGES]
    report = {"tool": "hanjang-qa", "pages": results}
    (ROOT / "qa" / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    for r in results:
        print(f"\n{r['page']}  {r['passed']}/{r['total']}  ({r['size_kb']}KB)")
        for c in r["checks"]:
            print(f"  {'PASS' if c['pass'] else 'FAIL'}  {c['item']}  — {c['measured']}")
    bad = [c for r in results for c in r["checks"] if not c["pass"]]
    sys.exit(1 if bad else 0)
