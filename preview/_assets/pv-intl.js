/* 미리보기 시안 보조 스크립트 (pv.js 뒤에 로드)
   1) 상태 칩 문구를 매장 현지 시간과 무관하게 고정 표시
   2) 오늘 남은 예약 시간이 없으면 다음 날짜를 자동 선택
   3) 영어 페이지에서 pv.js가 만든 날짜 칩 라벨을 영어로 바꾼다
   ※ innerHTML 전체 치환·옵저버는 쓰지 않는다. (페이지 멈춤 방지)
*/
(function () {
  /* 1) 상태 문구 고정 — pv.js가 로컬 시각으로 덮어쓴 뒤 우리 문구로 되돌린다 */
  var stt = document.getElementById('status-text');
  if (stt && stt.getAttribute('data-status-ko')) {
    stt.textContent = stt.getAttribute('data-status-ko');
    var se = document.getElementById('status');
    if (se) se.className = 'status neutral';
  }

  var isEn = document.documentElement.lang === 'en';
  var DAY = { '일': 'Sun', '월': 'Mon', '화': 'Tue', '수': 'Wed', '목': 'Thu', '금': 'Fri', '토': 'Sat' };

  function enLabel(t) {
    t = t.split('오늘 ').join('Today ')
         .split('내일 ').join('Tomorrow ')
         .split('전화 문의').join('call');
    for (var k in DAY) t = t.split('(' + k + ')').join('(' + DAY[k] + ')');
    return t;
  }

  /* 3) 영어 페이지: 날짜 칩 라벨만 영어로 (시간 칩은 HH:MM 그대로) */
  function relabelDates() {
    if (!isEn) return;
    var chips = document.querySelectorAll('#date-chips .chip');
    for (var i = 0; i < chips.length; i++) {
      var c = chips[i];
      var raw = c.getAttribute('data-ko-label');
      if (raw === null) { raw = c.textContent; c.setAttribute('data-ko-label', raw); }
      var next = enLabel(raw);
      if (c.textContent !== next) c.textContent = next;
    }
  }
  relabelDates();

  /* 예약 요약(12월 18일 (금) · 10:00)도 영어로 */
  function relabelSummary() {
    if (!isEn) return;
    var sum = document.getElementById('booking-summary');
    if (!sum) return;
    var cur = sum.innerHTML;
    var conv = cur.split('시간을 골라 주세요').join('choose a time')
                  .split('월 ').join('/')
                  .split('일 (').join(' (');
    for (var k in DAY) conv = conv.split('(' + k + ')').join('(' + DAY[k] + ')');
    if (conv !== cur) sum.innerHTML = conv;
  }
  relabelSummary();
  ['date-chips', 'time-chips'].forEach(function (id) {
    var box = document.getElementById(id);
    if (box) box.addEventListener('click', function () { window.setTimeout(function () { relabelDates(); relabelSummary(); }, 0); });
  });

  /* 2) 오늘 남은 시간이 없으면 다음 날짜 자동 선택 */
  window.setTimeout(function () {
    var chips = document.querySelectorAll('#time-chips .chip');
    var avail = document.querySelectorAll('#time-chips .chip:not([disabled])');
    if (chips.length && !avail.length) {
      var ds = document.querySelectorAll('#date-chips .chip:not([disabled])');
      if (ds[1]) ds[1].click();
    }
    relabelDates();
    relabelSummary();
  }, 180);
})();
