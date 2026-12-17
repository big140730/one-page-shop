/* 미리보기 시안 — 한국어/영어 전환 보조 스크립트
   pv.js 뒤에 로드되어 다음 세 가지를 처리한다.
   1) 상태 칩을 매장 현지 시간과 무관한 고정 문구로 표시
   2) 오늘 남은 예약 시간이 없으면 다음 날짜를 자동 선택
   3) [data-en] 속성을 이용한 한국어/영어 전환 (날짜·시간 칩 포함)
*/
(function () {
  var btn = document.getElementById('lang-toggle');

  /* 1) 상태 문구 고정 */
  var stt = document.getElementById('status-text');
  if (stt && stt.getAttribute('data-status-ko')) {
    stt.textContent = stt.getAttribute('data-status-ko');
    var se = document.getElementById('status');
    if (se) {
      se.className = se.className.replace(/\bclosed\b/, '').replace(/\bneutral\b/, '').trim() + ' neutral';
    }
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

  function toEn(t) {
    t = t.split('오늘 ').join('Today ')
         .split('내일 ').join('Tomorrow ')
         .split('전화 문의').join('call');
    for (var k in DAY) { t = t.split('(' + k + ')').join('(' + DAY[k] + ')'); }
    return t;
  }

  function localizeDynamic(en) {
    var chips = document.querySelectorAll('#date-chips .chip');
    for (var i = 0; i < chips.length; i++) {
      var c = chips[i];
      if (c.getAttribute('data-ko') === null) c.setAttribute('data-ko', c.textContent);
      c.textContent = en ? toEn(c.getAttribute('data-ko')) : c.getAttribute('data-ko');
    }
    var sum = document.getElementById('booking-summary');
    if (sum) {
      if (!en) {
        if (sum.getAttribute('data-ko') !== null) sum.innerHTML = sum.getAttribute('data-ko');
        return;
      }
      sum.setAttribute('data-ko', sum.innerHTML);
      var h = sum.innerHTML
        .split('시간을 골라 주세요').join('choose a time')
        .split('월 ').join('/')
        .split('일 (').join(' (');
      for (var k in DAY) { h = h.split('(' + k + ')').join('(' + DAY[k] + ')'); }
      sum.innerHTML = h;
    }
  }

  function apply(en) {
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
    localizeDynamic(en);
  }

  var en = false;
  btn.addEventListener('click', function () { en = !en; apply(en); });

  /* pv.js가 날짜·시간을 다시 그리면 영어 모드일 때 한 번 더 번역 */
  var obs = new MutationObserver(function () { if (en) localizeDynamic(true); });
  ['booking-summary', 'date-chips'].forEach(function (id) {
    var el = document.getElementById(id);
    if (el) obs.observe(el, { childList: true, subtree: true, characterData: true });
  });
})();
