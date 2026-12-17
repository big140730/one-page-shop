/* 미리보기 시안 — 한국어/영어 전환 보조 스크립트 (pv.js 뒤에 로드)
   1) 상태 칩을 매장 현지 시간과 무관한 고정 문구로 표시
   2) 오늘 남은 예약 시간이 없으면 다음 날짜를 자동 선택
   3) [data-en] 속성 기반 한국어/영어 전환 + 날짜 칩·예약 요약 번역
   ※ MutationObserver를 쓰지 않는다. 날짜/시간 칩을 누를 때만 한 번씩 다시 번역한다.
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
  var busy = false;

  function toEn(t) {
    t = t.split('오늘 ').join('Today ')
         .split('내일 ').join('Tomorrow ')
         .split('전화 문의').join('call');
    for (var k in DAY) t = t.split('(' + k + ')').join('(' + DAY[k] + ')');
    return t;
  }

  function localizeDynamic() {
    if (busy) return;
    busy = true;
    var chips = document.querySelectorAll('#date-chips .chip');
    for (var i = 0; i < chips.length; i++) {
      var c = chips[i];
      if (c.getAttribute('data-ko') === null) c.setAttribute('data-ko', c.textContent);
      var next = en ? toEn(c.getAttribute('data-ko')) : c.getAttribute('data-ko');
      if (c.textContent !== next) c.textContent = next;
    }
    var tchips = document.querySelectorAll('#time-chips .chip');
    for (var j = 0; j < tchips.length; j++) {
      var t = tchips[j];
      if (t.getAttribute('data-ko') === null) t.setAttribute('data-ko', t.textContent);
      var tv = t.getAttribute('data-ko');
      var nv = tv;
      if (en) {
        if (tv === '오전') nv = 'Morning';
        else if (tv === '오후') nv = 'Afternoon';
        else if (tv === '저녁') nv = 'Evening';
      }
      if (t.textContent !== nv) t.textContent = nv;
    }
    var sum = document.getElementById('booking-summary');
    if (sum) {
      if (!en) {
        var back = sum.getAttribute('data-ko');
        if (back !== null && sum.innerHTML !== back) sum.innerHTML = back;
      } else {
        var cur = sum.innerHTML;
        var conv = cur.split('시간을 골라 주세요').join('choose a time')
                      .split('월 ').join('/')
                      .split('일 (').join(' (');
        for (var k2 in DAY) conv = conv.split('(' + k2 + ')').join('(' + DAY[k2] + ')');
        if (conv !== cur) sum.innerHTML = conv;
      }
    }
    busy = false;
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

  btn.addEventListener('click', function () {
    var sum = document.getElementById('booking-summary');
    if (!en && sum) sum.setAttribute('data-ko', sum.innerHTML);
    en = !en;
    apply();
    localizeDynamic();
  });

  /* 날짜·시간을 고르면 pv.js가 목록을 다시 그린다 → 그때 한 번만 다시 번역 */
  ['date-chips', 'time-chips'].forEach(function (id) {
    var box = document.getElementById(id);
    if (!box) return;
    box.addEventListener('click', function () {
      if (!en) return;
      window.setTimeout(localizeDynamic, 0);
    });
  });
})();
