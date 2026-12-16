# -*- coding: utf-8 -*-
"""한장 30차 시안 정적 검증 (브라우저 미사용)"""
import re, sys, pathlib, json
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[1]
SLUGS = ["gongamatelier", "umtm", "coneleather", "nunoworkroom", "gunghanbok",
         "himnaeba", "hisobean", "sinnongfood", "lulakimchicheese", "permqueen"]
REQ_IDS = ["status", "status-text", "date-chips", "time-chips", "booking-summary",
           "open-sheet", "sheet", "sum-box", "book-form", "sheet-done", "done-msg",
           "copy-msg", "sms-link", "toast", "progress"]
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "param", "source", "track", "wbr"}


class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.errors = []
        self.ids = {}

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if "id" in d:
            self.ids[d["id"]] = self.ids.get(d["id"], 0) + 1
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f"extra </{tag}>")
            return
        if self.stack[-1] == tag:
            self.stack.pop()
        else:
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.errors.append(f"unclosed <{self.stack.pop()}> before </{tag}>")
                if self.stack:
                    self.stack.pop()
            else:
                self.errors.append(f"stray </{tag}>")


fails = 0
for s in SLUGS:
    p = ROOT / "preview" / s / "index.html"
    t = p.read_text(encoding="utf-8")
    c = Check(); c.feed(t)
    issues = list(c.errors)
    if c.stack:
        issues.append("unclosed at end: " + ",".join(c.stack))
    for i in REQ_IDS:
        if i not in c.ids:
            issues.append(f"missing id #{i}")
    if "noindex,nofollow" not in t:
        issues.append("noindex missing")
    if t.count("kmong.com/gig/913871") < 1:
        issues.append("kmong link missing")
    if t.count("<h1") != 1:
        issues.append("h1 count %d" % t.count("<h1"))
    plain = re.sub(r"<[^>]+>", " ", t)
    if "None" in plain:
        issues.append("literal None text")
    if "실제 매장 사진 아님" not in t:
        issues.append("image disclaimer missing")
    for bad in ["{c[", "nan", "undefined", "000-00-00000", "I'm a Paragraph", "010-1234-5678"]:
        if bad in t:
            issues.append(f"template leftover {bad}")
    for m in re.finditer(r'(?:src|srcset|href)="([^"]*assets/img/[^" ]+)"', t):
        rel = m.group(1).lstrip("./")
        fp = ROOT / rel.replace("../../", "")
        if not fp.exists():
            issues.append("missing asset " + rel)
    ntabs = len(re.findall(r'class="ctab"', t))
    npan = len(re.findall(r'class="cpanel"', t))
    if ntabs != npan or ntabs == 0:
        issues.append(f"tabs {ntabs} != panels {npan}")
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
    if m:
        try:
            json.loads(m.group(1))
        except Exception as e:
            issues.append("ld+json invalid: %s" % e)
    else:
        issues.append("ld+json missing")
    m = re.search(r'window.__PV = (\{.*?\});', t, re.S)
    if not m:
        issues.append("__PV missing")
    else:
        try:
            cfg = json.loads(m.group(1))
            for k in ["name", "msgTitle", "tel", "statusText"]:
                if not cfg.get(k):
                    issues.append(f"__PV.{k} empty")
        except Exception as e:
            issues.append("__PV invalid json: %s" % e)
    status = "OK" if not issues else "FAIL"
    if issues:
        fails += 1
    print(f"[{status}] {s}  ({len(t):,} bytes)  tabs={ntabs} ids={len(c.ids)}")
    for i in issues[:8]:
        print("   -", i)
print("FAILS", fails)
sys.exit(1 if fails else 0)
