/*!
 * 초대장 한 장 — 페이앱(PayApp) 직접결제 스위치
 * ---------------------------------------------------------------
 * 2026-12-23 임시 비활성화: 페이앱 SGI 보증보험 심사 통과 확인 전까지
 * PAYAPP_LIVE = false 로 꺼 둡니다(링크·코드는 그대로 보존).
 * 다시 켤 때는 PAYAPP_LIVE: false → true 로 바꾸고, invite/index.html 안의
 * 주석 처리된 PAYAPP 블록을 되살리면 됩니다.
 *
 * - PAYAPP_LIVE 가 false 이거나 링크가 비어 있으면 결제 버튼(#payapp-basic 등)은
 *   숨겨 두고, 대신 안내 문구(#payapp-placeholder)만 보입니다.
 * - https 주소만 결제 링크로 인정합니다.
 * - 버튼 id 는 다음 단계에서 그대로 쓸 수 있게 고정해 두었습니다:
 *     #payapp-basic / #payapp-standard / #payapp-premium
 */
window.HANJANG_INVITE_PAYAPP = {
  PAYAPP_LIVE: false, /* 2026-12-23 임시 비활성화 · 재개 시 true */
  PAYAPP_LINKS: {
    basic: "https://www.payapp.kr/L/z4qjw1",      /* 베이직 29,000원 — 페이앱 결제 링크 */
    standard: "https://www.payapp.kr/L/z4qjxE",   /* 스탠다드 39,000원 — 페이앱 결제 링크 */
    premium: "https://www.payapp.kr/L/z4qjyB"     /* 프리미엄 59,000원 — 페이앱 결제 링크 */
  }
};

(function () {
  "use strict";

  function isHttps(url) {
    return typeof url === "string" && /^https:\/\/[^\s"'<>]+$/i.test(url.trim());
  }

  function init() {
    var box = document.getElementById("payapp");
    if (!box) return;

    var cfg = window.HANJANG_INVITE_PAYAPP || {};
    var links = cfg.PAYAPP_LINKS || {};
    var live = cfg.PAYAPP_LIVE === true;
    var buttons = box.querySelectorAll("[data-payapp]");
    var usable = 0;

    Array.prototype.forEach.call(buttons, function (btn) {
      var plan = btn.getAttribute("data-payapp");
      var url = links[plan];
      if (live && isHttps(url)) {
        btn.setAttribute("href", url.trim());
        btn.setAttribute("target", "_blank");
        btn.setAttribute("rel", "noopener noreferrer");
        btn.hidden = false;
        btn.setAttribute("data-ready", "1");
        usable++;
      } else {
        btn.hidden = true;
      }
    });

    var placeholder = document.getElementById("payapp-placeholder");
    if (usable > 0) {
      if (placeholder) placeholder.hidden = true;
      box.setAttribute("data-ready", "1");
    } else if (placeholder) {
      placeholder.hidden = false;
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
