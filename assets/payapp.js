/*!
 * 한장 — 페이앱(PayApp) 직접결제 스위치
 * ---------------------------------------------------------------
 * 고칠 곳은 아래 두 군데뿐입니다. 페이앱 가입·심사가 끝나면
 *   1) PAYAPP_LIVE: false → true
 *   2) PAYAPP_LINKS 의 세 칸에 페이앱에서 받은 결제 링크를 붙여넣기
 *
 * - PAYAPP_LIVE 가 false 이거나 링크가 비어 있으면 사이트에 결제 버튼이
 *   전혀 나오지 않습니다(깨진 버튼·빈 링크 없음).
 * - 링크가 비어 있는 상품만 버튼에서 빠지고, 셋 다 비면 블록 전체가 숨습니다.
 * - https 주소만 결제 링크로 인정합니다.
 */
window.HANJANG_PAYAPP = {
  PAYAPP_LIVE: true,
  PAYAPP_LINKS: {
    basic: "https://www.payapp.kr/L/z4qeR9",      /* 베이직 39,000원 — 페이앱 결제 링크 */
    standard: "https://www.payapp.kr/L/z4qeSF",   /* 스탠다드 69,000원 — 페이앱 결제 링크 */
    premium: "https://www.payapp.kr/L/z4qeTD"     /* 프리미엄 119,000원 — 페이앱 결제 링크 */
  }
};

(function () {
  "use strict";

  var PLAN_LABEL = { basic: "베이직", standard: "스탠다드", premium: "프리미엄" };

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
    var hint = document.getElementById("payapp-hint");
    var ready = box.querySelectorAll("[data-payapp][data-ready]");

    function syncGate() {
      var on = !!(agree && agree.checked);
      Array.prototype.forEach.call(ready, function (btn) {
        btn.classList.toggle("is-off", !on);
        btn.setAttribute("aria-disabled", on ? "false" : "true");
      });
      if (on && hint) { hint.hidden = true; hint.textContent = ""; }
    }

    box.addEventListener("click", function (e) {
      var btn = e.target.closest ? e.target.closest("[data-payapp]") : null;
      if (!btn) return;
      if (agree && !agree.checked) {
        e.preventDefault();
        if (hint) {
          hint.textContent = "결제를 진행하려면 아래 ‘이용약관·개인정보처리방침 동의’에 먼저 체크해 주세요.";
          hint.hidden = false;
        }
        agree.focus();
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
