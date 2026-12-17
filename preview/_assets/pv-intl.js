/* 미리보기 시안 — 한국어/영어 전환 보조 스크립트 (pv.js 뒤에 로드)
   1) 상태 칩을 매장 현지 시간과 무관한 고정 문구로 표시
   2) 오늘 남은 예약 시간이 없으면 다음 날짜를 자동 선택
   3) [data-en] 속성 기반 한국어/영어 전환 (날짜 칩·예약 요약 포함)
*/
(function () {
  var btn = document.getElementById('lang-toggle');

  /* 1) 상태 문구 고정 */
  var stt = document.getElementById('status-text');
  if (stt && stt.getAttribute('data-status-ko')) {
    stt.textContent = stt.getAttribute('data-status-ko');
    var se = document.getElementById('status');
    if (se) se.className = 'status neutral';
  }

  /* 2) 오늘 남은 시간이 없으면 다음 날짜 자동 선택 */
  window.setTimeout(function () {
    var chips = document.querySelectorAll('#time-chips .chip');
    var avail = document.querySelectorAll('#time-chips .chip:not([disabled])');
    if (chips.length && !avail.length) {
      var ds = document.querySelectorAll('#date-chips .chip:not([disabled])');
      if (ds[1]) ds[1].click();
    }
  }, 160);

  if (!btn) return;

  var DAY = { '일': 'Sun', '월': 'Mon', '화': 'Tue', '수': 'Wed', '목': 'Thu', '금': 'Fri', '토': 'Sat' };
  var en = false;
  var obs = null;

  function toEn(t) {
    t = t.split('오늘 ').join('Today ')
         .split('내일 ').join('Tomorrow ')
         .split('전화 문의').join('call');
    for (var k in DAY) t = t.split('(' + k + ')').join('(' + DAY[k] + ')');
    return t;
  }

  function localizeDynamic() {
    var chips = document.querySelectorAll('#date-chips .chip');
    for (var i = 0; i < chips.length; i++) {
      var c = chips[i];
      if (c.getAttribute('data-ko') === null) c.setAttribute('data-ko', c.textContent);
      var next = en ? toEn(c.getAttribute('data-ko')) : c.getAttribute('data-ko');
      if (c.textContent !== next) c.textContent = next;   /* 같은 값이면 쓰지 않는다(무한 반복 방지) */
    }
    var sum = document.getElementById('booking-summary');
    if (!sum) return;
    if (!en) {
      var back = sum.getAttribute('data-ko');
      if (back !== null && sum.innerHTML !== back) sum.innerHTML = back;
      return;
    }
    var cur = sum.innerHTML;
    if (!cur || cur.indexOf('한국어') > -1) return;
    var conv = cur.split('시간을 골라 주세요').join('choose a time')
                  .split('월 ').join('/')
                  .split('일 (').join(' (');
    for (var k in DAY) conv = conv.split('(' + k + ')').join('(' + DAY[k] + ')');
    if (conv !== cur && sum.innerHTML === cur) sum.innerHTML = conv;
  }

  function arm() {
    if (obs) return;
    obs = new MutationObserver(function () {
      if (!en || !obs) return;
      obs.disconnect();
      obs = null;
      window.setTimeout(function () { localizeDynamic(); arm(); }, 0);
    });
    ['booking-summary', 'date-chips'].forEach(function (id) {
      var el = document.getElementById(id);
      if (el) obs.observe(el, { childList: true, subtree: true, characterData: true });
    });
  }

  function apply() {
    var nodes = document.querySelectorAll('[data-en]');
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      if (el.getAttribute('data-ko') === null) el.setAttribute('data-ko', el.innerHTML);
      el.innerHTML = en ? el.getAttribute('data-en') : el.getAttribute('data-ko');
    }
    var phs = document.querySelectorAll('[data-en-ph]');
    for (var j = 0; j < phs.length; j++) {
      var p = phs[j];
      if (p.getAttribute('data-ko-ph') === null) p.setAttribute('data-ko-ph', p.getAttribute('placeholder') || '');
      p.setAttribute('placeholder', en ? p.getAttribute('data-en-ph') : p.getAttribute('data-ko-ph'));
    }
    document.documentElement.lang = en ? 'en' : 'ko';
    if (document.body) document.body.classList.toggle('lang-en', en);
    btn.textContent = en ? 'KO' : 'EN';
    btn.setAttribute('aria-pressed', en ? 'true' : 'false');
  }

  /* 예약 요약은 pv.js가 innerHTML을 다시 쓰므로, 전환 직전 값을 보관한다 */
  var sumEl = document.getElementById('booking-summary');
  btn.addEventListener('click', function () {
    if (!en && sumEl) sumEl.setAttribute('data-ko', sumEl.innerHTML);
    en = !en;
    apply();
    localizeDynamic();
    if (en) arm(); else if (obs) { obs.disconnect(); obs = null; }
  });
})();
