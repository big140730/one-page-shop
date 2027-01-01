/* ============================================================
   한장 공통 계측 · 추천코드 모듈  (assets/track.js)  v2026-12-29
   - 모든 페이지(/, /notice/, /menu/, /bio/, /reply/, /check/, /manage/, /invite/)에서 한 번만 불러 씁니다.
   - 개인정보(PII) 수집 없음: 입력칸 내용·이름·전화번호·쿼리문자열은 절대 보내지 않습니다.
   - Do Not Track / Global Privacy Control 이 켜져 있으면 계측(저장·전송)을 전혀 하지 않습니다.
   - GA4·Cloudflare 는 아래 두 줄 중 하나에 ID/토큰을 넣기 전까지 아무 곳에도 요청하지 않습니다.
   ============================================================ */
window.HANJANG_GA4_ID   = window.HANJANG_GA4_ID   || "";   /* ← 여기 따옴표 안에 GA4 측정 ID 한 줄만: "G-XXXXXXXXXX" */
window.HANJANG_CF_TOKEN = window.HANJANG_CF_TOKEN || "";   /* ← (선택) Cloudflare Web Analytics 토큰 */

(function(){
  "use strict";

  var gaId    = String(window.HANJANG_GA4_ID || "").trim();
  var cfToken = String(window.HANJANG_CF_TOKEN || "").trim();
  var dnt = (navigator.doNotTrack === "1" || window.doNotTrack === "1" ||
             navigator.msDoNotTrack === "1" || navigator.globalPrivacyControl === true);

  /* ---------- 1) 추천 코드 (?ref=CODE) — 랜딩과 같은 키, 30일 유지 ---------- */
  var REF_KEY = "hanjang_ref", REF_TS = "hanjang_ref_ts", REF_TTL = 30 * 24 * 60 * 60 * 1000;
  function cleanRef(s){
    s = String(s || "").replace(/[^A-Za-z0-9_-]/g, "").slice(0, 16);
    return s.length >= 2 ? s.toUpperCase() : "";
  }
  var refFromUrl = "";
  try { refFromUrl = cleanRef(new URLSearchParams(window.location.search).get("ref")); } catch(e){}
  var store = null;
  try { store = window.localStorage; } catch(e){ store = null; }
  var ref = refFromUrl, refSource = refFromUrl ? "url" : "";
  if (refFromUrl && store){
    try { store.setItem(REF_KEY, refFromUrl); store.setItem(REF_TS, String(Date.now())); } catch(e){}
  }
  if (!ref && store){
    try {
      var saved = cleanRef(store.getItem(REF_KEY));
      var ts = parseInt(store.getItem(REF_TS) || "0", 10) || 0;
      if (saved && ts && (Date.now() - ts) < REF_TTL) { ref = saved; refSource = "stored"; }
      else if (saved) { store.removeItem(REF_KEY); store.removeItem(REF_TS); }
    } catch(e){}
  }

  var BENEFITS = {
    MANGO: { tag:"first-order-10", clip:"검은망고 혜택코드: MANGO", chip:"검은망고 혜택코드 MANGO 적용됨" }
  };
  var ben = ref ? (BENEFITS[ref] || null) : null;
  var clipText = ben ? ben.clip : ref;

  if (ref && document.documentElement){
    document.documentElement.setAttribute("data-ref", ref);
    if (ben) document.documentElement.setAttribute("data-ref-benefit", ben.tag);
  }

  /* ---------- 2) 페이지·도구 구분 (경로만 사용, 쿼리 없음) ---------- */
  function normPath(p){
    p = String(p || "/");
    p = p.replace(/\/index\.html$/i, "/");
    if (p.charAt(p.length - 1) !== "/" && p.indexOf(".") === -1) p += "/";
    return p || "/";
  }
  var PAGE = normPath(window.location.pathname);
  var PAGE_NAMES = { "/":"home", "/notice/":"notice", "/menu/":"menu", "/bio/":"bio", "/reply/":"reply", "/qr/":"qr", "/links/":"links",
                     "/check/":"check", "/manage/":"manage", "/invite/":"invite" };
  var TOOL = PAGE_NAMES[PAGE] || "other";

  /* ---------- 3) 추천코드 링크 처리 (기능: 계측 아님) ---------- */
  var CTA_SEL = 'a[data-hj-cta], a[href*="open.kakao.com"], a[href*="docs.google.com/forms"], a[href*="kmong.com"], a[href*="ctee.kr"]';
  var hasOwnRefBar = !!document.getElementById("refbar");   /* 랜딩은 자체 스크립트가 복사·배너를 담당 */
  var refCopied = false, autoCopyTried = false;

  function fallbackCopy(text){
    try {
      var ta = document.createElement("textarea");
      ta.value = text; ta.setAttribute("readonly", "");
      ta.style.position = "fixed"; ta.style.left = "-9999px"; ta.style.top = "0";
      document.body.appendChild(ta); ta.select();
      var ok = document.execCommand && document.execCommand("copy");
      document.body.removeChild(ta);
      return !!ok;
    } catch(e){ return false; }
  }
  function copyRefOnce(){
    if (refCopied || !clipText) return;
    refCopied = true;
    var mark = function(){ autoCopyTried = true; };
    try {
      if (navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(clipText).then(mark, function(){ fallbackCopy(clipText); mark(); });
      } else { fallbackCopy(clipText); mark(); }
    } catch(e){ mark(); }
  }

  function decorateRef(){
    if (!ref) return;
    var links = document.querySelectorAll(CTA_SEL);
    for (var i = 0; i < links.length; i++){
      links[i].setAttribute("data-ref", ref);
      if (ben) links[i].setAttribute("data-ref-benefit", ben.tag);
    }
    var chips = document.querySelectorAll("[data-hj-ref-chip]");
    for (var j = 0; j < chips.length; j++){
      chips[j].textContent = ben ? ben.chip : ("추천 코드 " + ref + " 적용됨");
      chips[j].hidden = false;
    }
  }

  /* 같은 사이트의 다른 디렉터리 페이지 링크에 ?ref=CODE 를 붙여 둠 (localStorage 가 막혀도 코드가 이어짐) */
  function propagateRef(){
    if (!ref) return;
    var links = document.querySelectorAll("a[href]");
    for (var i = 0; i < links.length; i++){
      var a = links[i], href = a.getAttribute("href") || "";
      if (!href || href.charAt(0) === "#") continue;
      if (/^(mailto:|tel:|javascript:|sms:)/i.test(href)) continue;
      var u; try { u = new URL(href, window.location.href); } catch(e){ continue; }
      if (u.origin !== window.location.origin) continue;
      if (u.pathname.indexOf("/assets/") === 0 || u.pathname.indexOf("/downloads/") === 0) continue;
      if (u.pathname.charAt(u.pathname.length - 1) !== "/") continue;   /* 디렉터리 페이지 링크만 */
      if (normPath(u.pathname) === PAGE) continue;                       /* 현재 페이지 제외 */
      if (u.searchParams.get("ref") === ref) continue;
      u.searchParams.set("ref", ref);
      a.setAttribute("href", u.pathname + "?" + u.searchParams.toString() + u.hash);
    }
  }

  function inferCta(link){
    var href = link.getAttribute("href") || "";
    if (/^tel:/i.test(href)) return "tel";
    if (href.indexOf("open.kakao.com") !== -1) return "kakao";
    if (href.indexOf("docs.google.com/forms") !== -1) return "form";
    if (href.indexOf("kmong.com") !== -1) return "kmong";
    if (href.indexOf("ctee.kr") !== -1) return "ctee";
    return "link";
  }

  /* ---------- 4) Do Not Track 이면 계측 없이 종료 ---------- */
  if (dnt){
    decorateRef(); propagateRef();
    document.addEventListener("click", function(e){
      var t = e.target && e.target.closest ? e.target.closest(CTA_SEL) : null;
      if (!t) return;
      if (!hasOwnRefBar && ref && !refCopied) copyRefOnce();
    }, false);
    var off = function(){ return false; };
    off.disabled = true; off.reason = "dnt";
    off.ref = ref; off.refSource = refSource; off.benefit = ben;
    off.tool = TOOL; off.page = PAGE;
    off.counts = function(){ return {}; };
    off.getLog = function(){ return []; };
    off.decorate = function(){ decorateRef(); propagateRef(); };
    off.debug = function(){};
    window.hanjangTrack = off;
    return;
  }

  /* ---------- 5) 로컬 카운터 (sessionStorage, PII 없음) + GA4/CF ---------- */
  var C_KEY = "hanjang_ev_counts", L_KEY = "hanjang_ev_log", LOG_MAX = 80;
  var EVENTS = { page_view:1, tool_generate:1, tool_copy:1, cta_click:1, ref_landing:1 };
  var PARAM_KEYS = ["tool", "copy_kind", "cta", "dest", "page", "ref", "source", "location"];
  var debugOn = /[?&]hj_debug=1\b/.test(window.location.search);

  function ssGet(k){ try { return window.sessionStorage.getItem(k); } catch(e){ return null; } }
  function ssSet(k, v){ try { window.sessionStorage.setItem(k, v); } catch(e){} }
  function readCounts(){ try { var o = JSON.parse(ssGet(C_KEY) || "{}"); return (o && typeof o === "object") ? o : {}; } catch(e){ return {}; } }
  function readLog(){ try { var a = JSON.parse(ssGet(L_KEY) || "[]"); return Array.isArray(a) ? a : []; } catch(e){ return []; } }

  function initGA(){
    if (!/^G-[A-Z0-9]{4,}$/i.test(gaId)) return;
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function(){ window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", gaId, { anonymize_ip: true, send_page_view: false });
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(gaId);
    document.head.appendChild(s);
  }
  function initCF(){
    if (!/^[A-Za-z0-9_-]{16,}$/.test(cfToken)) return;
    var s = document.createElement("script");
    s.defer = true;
    s.src = "https://static.cloudflareinsights.com/beacon.min.js";
    s.setAttribute("data-cf-beacon", JSON.stringify({ token: cfToken }));
    document.head.appendChild(s);
  }

  function sanitize(params){
    var out = {}, src = params || {};
    for (var i = 0; i < PARAM_KEYS.length; i++){
      var k = PARAM_KEYS[i];
      if (src[k] == null || src[k] === "") continue;
      var v = String(src[k]).slice(0, 64).replace(/[^A-Za-z0-9_:/.\-가-힣 ]/g, "");
      if (k === "ref") v = cleanRef(v);
      if (v) out[k] = v;
    }
    return out;
  }

  function track(name, params){
    if (typeof name !== "string" || !EVENTS[name]) return false;
    var p = sanitize(params);
    if (!p.page) p.page = PAGE;
    if (!p.ref && ref) p.ref = ref;
    var entry = { e: name, t: Date.now(), p: p };

    var counts = readCounts();
    counts[name] = (counts[name] || 0) + 1;
    ssSet(C_KEY, JSON.stringify(counts));
    var log = readLog();
    log.push(entry);
    if (log.length > LOG_MAX) log = log.slice(log.length - LOG_MAX);
    ssSet(L_KEY, JSON.stringify(log));

    if (debugOn && window.console && console.debug) console.debug("[hanjang]", name, p);
    if (gaId && window.gtag){ try { window.gtag("event", name, p); } catch(e){} }
    return true;
  }

  /* ---------- 6) 이벤트 자동 연결 ---------- */
  function onReady(){
    decorateRef();
    propagateRef();
    initGA();
    initCF();

    track("page_view", { page: PAGE, tool: TOOL });
    if (ref) track("ref_landing", { ref: ref, source: refSource || "stored", page: PAGE });

    document.addEventListener("click", function(e){
      var t = e.target && e.target.closest ? e.target.closest(CTA_SEL + ', a[href^="tel:"]') : null;
      if (!t) return;
      var href = t.getAttribute("href") || "";
      var dest = inferCta(t);
      var cta = t.getAttribute("data-hj-cta") || ("page_" + dest);
      var inResult = !!(t.closest && t.closest(".mk-out, .result-card, .fix-cta, [data-hj-cta-bar]"));
      track("cta_click", { cta: cta, dest: dest, page: PAGE, location: inResult ? "result" : "page" });
      if (!hasOwnRefBar && ref && !refCopied) copyRefOnce();
    }, false);
  }

  var api = function(name, params){ return track(name, params); };
  api.version = "2026-12-29";
  api.disabled = false;
  api.ref = ref; api.refSource = refSource; api.benefit = ben;
  api.tool = TOOL; api.page = PAGE;
  api.counts = readCounts;
  api.getLog = readLog;
  api.decorate = function(){ decorateRef(); propagateRef(); };   /* 결과 카드처럼 나중에 그려지는 DOM에 data-ref·칩을 다시 붙일 때 */
  api.reset = function(){ try { window.sessionStorage.removeItem(C_KEY); window.sessionStorage.removeItem(L_KEY); } catch(e){} };
  api.debug = function(){
    if (window.console){
      var c = readCounts();
      if (console.table) console.table(c); else console.log(c);
      var l = readLog();
      if (console.table) console.table(l.map(function(x){ return { event: x.e, page: x.p.page, tool: x.p.tool || "", cta: x.p.cta || "", copy_kind: x.p.copy_kind || "", ref: x.p.ref || "" }; }));
      else console.log(l);
    }
    return readCounts();
  };
  window.hanjangTrack = api;

  if (document.readyState === "loading"){
    document.addEventListener("DOMContentLoaded", onReady, { once: true });
  } else {
    onReady();
  }
})();
