/*!
 * 한장 — 페이앱(PayApp) 직접결제 스위치
 * ---------------------------------------------------------------
 * 2026-12-23 임시 비활성화: 페이앱 SGI 보증보험 심사 통과 확인 전까지
 * PAYAPP_LIVE = false 로 꺼 둡니다(링크·코드는 그대로 보존).
 * 다시 켤 때는 PAYAPP_LIVE: false → true 로 바꾸고, index.html 안의
 * 주석 처리된 PAYAPP 블록·직접결제 버튼을 되살리면 됩니다.
 *
 * - PAYAPP_LIVE 가 false 이거나 링크가 비어 있으면 사이트에 결제 버튼이
 *   전혀 나오지 않습니다(깨진 버튼·빈 링크 없음).
 * - 링크가 비어 있는 상품만 버튼에서 빠지고, 셋 다 비면 블록 전체가 숨습니다.
 * - https 주소만 결제 링크로 인정합니다.
 */
window.HANJANG_PAYAPP = {
  PAYAPP_LIVE: false, /* 2026-12-23 임시 비활성화 · 재개 시 true */
  PAYAPP_LINKS: {
    bundle: "https://www.payapp.kr/L/z4qjs9",     /* 홈페이지 + 홍보 릴스 1편 묶음 89,000원 — 페이앱 결제 링크 */
    basic: "https://www.payapp.kr/L/z4qeR9",      /* 베이직 39,000원 — 페이앱 결제 링크 */
    standard: "https://www.payapp.kr/L/z4qeSF",   /* 스탠다드 69,000원 — 페이앱 결제 링크 */
    premium: "https://www.payapp.kr/L/z4qeTD"     /* 프리미엄 119,000원 — 페이앱 결제 링크 */
  }
};

(function () {
  "use strict";

  var PLAN_LABEL = { bundle: "홈페이지+릴스 묶음", basic: "베이직", standard: "스탠다드", premium: "프리미엄" };

  function isHttps(url) {
    return typeof url === "string" && /^https:\/\/[^\s"'<>]+$/i.test(url.trim());
  }

  function init() {
    var box = document.getElementById("payapp");
    if (!box) return;

    var cfg = window.HANJANG_PAYAPP || {};
    var links = cfg.PAYAPP_LINKS || {};
    var live = cfg.PAYAPP_LIVE === true;
    var buttons = box.querySelectorAll("[data-payapp]");
    var usable = 0;

    Array.prototype.forEach.call(buttons, function (btn) {
      var plan = btn.getAttribute("data-payapp");
      var url = links[plan];
      if (live && isHttps(url)) {
        var href = url.trim();
        btn.setAttribute("href", href);
        btn.setAttribute("target", "_blank");
        btn.setAttribute("rel", "noopener noreferrer");
        btn.setAttribute("data-ready", "1");
        usable++;
      } else {
        btn.parentNode.removeChild(btn);
      }
    });

    /* 페이앱 준비 전에는 블록을 그대로 숨겨 둡니다. */
    if (!usable) return;

    var agree = document.getElementById("payapp-agree");
    var agreeLabel = document.getElementById("payapp-agree-label");
    var hint = document.getElementById("payapp-hint");
    var ready = box.querySelectorAll("[data-payapp][data-ready]");

    /* 동의 전에도 결제 버튼은 살아 있는 모습 그대로 둔다.
       (죽은 회색 버튼은 누를 수 있는지조차 판단되지 않아 전환을 막는다.)
       누르는 순간에만 약관 체크박스를 강조하고 안내한다. */
    function syncGate() {
      var on = !!(agree && agree.checked);
      Array.prototype.forEach.call(ready, function (btn) {
        if (on) btn.removeAttribute("data-gated");
        else btn.setAttribute("data-gated", "1");
      });
      if (on && hint) { hint.hidden = true; hint.textContent = ""; }
      if (on && agreeLabel) agreeLabel.classList.remove("is-alert");
    }

    box.addEventListener("click", function (e) {
      var btn = e.target.closest ? e.target.closest("[data-payapp]") : null;
      if (!btn) return;
      if (agree && !agree.checked) {
        e.preventDefault();
        if (hint) {
          hint.textContent = "먼저 위 약관 동의에 체크해 주세요.";
          hint.hidden = false;
        }
        if (agreeLabel) {
          agreeLabel.classList.add("is-alert");
          agreeLabel.scrollIntoView({ block: "center", behavior: "smooth" });
        }
        try { agree.focus({ preventScroll: true }); } catch (err) { agree.focus(); }
      }
    });

    if (agree) agree.addEventListener("change", syncGate);

    box.hidden = false;
    syncGate();

    var methods = document.getElementById("pay-methods");
    if (methods) methods.textContent = "카드·간편결제, 크몽 또는 계좌이체";
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
