/* 한장 — 맞춤 시안 공통 스크립트 (window.__PV 설정을 읽어 동작) */
(function(){
  "use strict";
  var CFG = window.__PV || {};
  if(!CFG.sms){ Array.prototype.slice.call(document.querySelectorAll('#sms-link')).forEach(function(e){ e.hidden = true; }); }
  if(!CFG.tel){ Array.prototype.slice.call(document.querySelectorAll('[data-tel]')).forEach(function(e){ e.hidden = true; }); }
  var $ = function(s,c){ return (c||document).querySelector(s); };
  var $$ = function(s,c){ return Array.prototype.slice.call((c||document).querySelectorAll(s)); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var DAYNAME = ['일','월','화','수','목','금','토'];
  function pad(n){ return (n<10?'0':'')+n; }
  function minutes(t){ var p = String(t).split(':'); return (+p[0])*60 + (+p[1]); }

  /* 진행 바 */
  var bar = $('#progress');
  if(bar){
    var onScroll = function(){
      var h = document.documentElement;
      var max = h.scrollHeight - h.clientHeight;
      bar.style.width = (max > 0 ? (h.scrollTop / max) * 100 : 0) + '%';
    };
    window.addEventListener('scroll', onScroll, {passive:true});
    onScroll();
  }

  /* 등장 */
  var els = $$('[data-reveal]');
  if(reduce || !('IntersectionObserver' in window)){ els.forEach(function(e){ e.classList.add('in'); }); }
  else {
    var io = new IntersectionObserver(function(en){
      en.forEach(function(x){ if(x.isIntersecting){ x.target.classList.add('in'); io.unobserve(x.target); } });
    }, {rootMargin:'0px 0px -6% 0px'});
    els.forEach(function(e){ io.observe(e); });
  }

  /* 영업 상태 */
  (function status(){
    var el = $('#status'), txt = $('#status-text');
    if(!el || !txt) return;
    if(!CFG.hours || !Object.keys(CFG.hours).length){
      el.classList.add('neutral');
      txt.textContent = CFG.statusText || '예약제 운영 · 전화로 확인';
      return;
    }
    var now = new Date(), d = now.getDay(), cur = now.getHours()*60 + now.getMinutes();
    var t = CFG.hours[d];
    if(!t){ el.classList.add('closed'); txt.textContent = '오늘은 예약 문의' + (CFG.closedNote ? ' · ' + CFG.closedNote : ''); return; }
    if(cur < minutes(t[0])){ el.classList.add('closed'); txt.textContent = '오늘 ' + t[0] + '에 엽니다'; }
    else if(cur >= minutes(t[1])){ el.classList.add('closed'); txt.textContent = '오늘 영업 종료 · ' + t[1]; }
    else { txt.textContent = '지금 영업 중 · ' + t[1] + '까지'; }
  })();

  /* 오늘 강조 */
  (function today(){
    var today = new Date().getDay();
    $$('[data-day]').forEach(function(el){
      var days = el.getAttribute('data-day').split(',').map(Number);
      if(days.indexOf(today) > -1) el.classList.add('today');
    });
  })();

  /* 클래스 선택 */
  var ctabs = $$('.ctab[data-course]');
  var cpanels = $$('.cpanel[data-course]');
  function showCourse(k){
    ctabs.forEach(function(t){ t.setAttribute('aria-selected', t.dataset.course === k ? 'true' : 'false'); });
    cpanels.forEach(function(p){ p.hidden = p.dataset.course !== k; });
  }
  ctabs.forEach(function(t){ t.addEventListener('click', function(){ showCourse(t.dataset.course); }); });

  /* 작품 필터 */
  var tabs = $$('.tab[data-filter]');
  var rows = $$('[data-cat]');
  function filter(cat){
    tabs.forEach(function(t){ t.setAttribute('aria-selected', t.dataset.filter === cat ? 'true' : 'false'); });
    rows.forEach(function(r){ r.classList.add('hide'); });
    var show = rows.filter(function(r){ return cat === 'all' || r.dataset.cat === cat; });
    if(!show.length){ show = rows; }
    show.forEach(function(r, i){
      r.classList.remove('hide');
      if(!reduce){
        r.classList.add('enter');
        window.setTimeout(function(){ r.classList.remove('enter'); }, 20 + i*30);
      }
    });
  }
  tabs.forEach(function(t){ t.addEventListener('click', function(){ if(t.getAttribute('aria-selected') !== 'true') filter(t.dataset.filter); }); });
  filter('all');

  /* 예약 칩 */
  var dateChips = $('#date-chips'), timeChips = $('#time-chips'), summary = $('#booking-summary');
  var state = {date:null, dateObj:null, time:null, dow:null};
  var HOURS = CFG.hours || {};
  var HAS_HOURS = Object.keys(HOURS).length > 0;
  function closedDay(dow){ return HAS_HOURS ? !HOURS[dow] : false; }
  function buildDates(){
    if(!dateChips) return;
    dateChips.innerHTML = '';
    var base = new Date();
    for(var i=0;i<7;i++){
      var d = new Date(base.getFullYear(), base.getMonth(), base.getDate()+i);
      var dow = d.getDay();
      var closed = closedDay(dow);
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'chip'; b.disabled = closed;
      b.setAttribute('aria-pressed','false');
      var label = (i===0?'오늘 ':i===1?'내일 ':'') + (d.getMonth()+1) + '/' + d.getDate() + ' (' + DAYNAME[dow] + ')';
      b.textContent = label + (closed ? ' 전화 문의' : '');
      b.dataset.date = d.getFullYear() + '-' + pad(d.getMonth()+1) + '-' + pad(d.getDate());
      b.dataset.dow = String(dow);
      (function(btn, date){
        btn.addEventListener('click', function(){ selectDate(btn, date); });
      })(b, d);
      dateChips.appendChild(b);
      if(!closed && !state.date){ selectDate(b, d); }
    }
  }
  function selectDate(btn, d){
    state.date = btn.dataset.date; state.dateObj = d; state.dow = +btn.dataset.dow; state.time = null;
    $$('#date-chips .chip').forEach(function(c){ c.setAttribute('aria-pressed', c === btn ? 'true' : 'false'); });
    buildTimes();
    updateSummary();
  }
  function buildTimes(){
    if(!timeChips) return;
    timeChips.innerHTML = '';
    var labels = [];
    if(HAS_HOURS && state.dow !== null && HOURS[state.dow]){
      var t = HOURS[state.dow];
      var start = minutes(t[0]), end = minutes(t[1]), step = CFG.step || 60;
      for(var m=start; m<=end-30; m+=step){ labels.push(pad(Math.floor(m/60)) + ':' + pad(m%60)); }
    } else {
      labels = (CFG.slots || ['오전','오후','저녁']).slice();
    }
    var now = new Date();
    var isToday = state.dateObj && now.toDateString() === state.dateObj.toDateString();
    var nowMin = now.getHours()*60 + now.getMinutes();
    var picked = false;
    labels.forEach(function(label){
      var b = document.createElement('button');
      b.type='button'; b.className='chip'; b.textContent = label;
      b.setAttribute('aria-pressed','false');
      b.dataset.time = label;
      if(HAS_HOURS && isToday && label.indexOf(':') > -1 && minutes(label) <= nowMin + 30){ b.disabled = true; }
      if(!b.disabled && !picked && !state.time){
        state.time = label; b.setAttribute('aria-pressed','true'); picked = true;
      }
      b.addEventListener('click', function(){
        state.time = this.dataset.time;
        $$('#time-chips .chip').forEach(function(c){ c.setAttribute('aria-pressed', c === this ? 'true':'false'); }, this);
        updateSummary();
      });
      timeChips.appendChild(b);
    });
    if(!picked){ state.time = null; }
  }
  function dateLabel(){
    var d = state.dateObj;
    if(!d) return null;
    return (d.getMonth()+1) + '월 ' + d.getDate() + '일 (' + DAYNAME[state.dow] + ')';
  }
  /* 추가 선택 그룹 (.chips[data-group]) — 인원·제거유무·사이즈 등 */
  var extraGroups = $$('.chips[data-group]');
  var extras = {};
  var extraLabel = {};
  extraGroups.forEach(function(box){
    var g = box.dataset.group;
    extraLabel[g] = box.dataset.label || g;
    var btns = $$('.chip', box);
    btns.forEach(function(b){
      if(!b.disabled && !(g in extras)){
        extras[g] = b.textContent.trim();
        b.setAttribute('aria-pressed','true');
      }
      b.addEventListener('click', function(){
        extras[g] = b.textContent.trim();
        btns.forEach(function(o){ o.setAttribute('aria-pressed', o === b ? 'true':'false'); });
        updateSummary();
      });
    });
  });
  function extraText(){
    var out = [];
    Object.keys(extras).forEach(function(g){ out.push(extras[g]); });
    return out;
  }
  function updateSummary(){
    if(!summary) return;
    var dl = dateLabel();
    if(!dl){ summary.textContent = ''; return; }
    var ex = extraText();
    summary.innerHTML = '<b>' + dl + '</b>' + (state.time ? ' · <b>' + state.time + '</b>' : ' · 시간을 골라 주세요') + (ex.length ? ' · <b>' + ex.join(' · ') + '</b>' : '');
  }
  buildDates();
  updateSummary();

  /* 바텀시트 */
  var sheet = $('#sheet'), lastFocus = null;
  function topicText(){
    var s = $('#topic-sheet');
    if(s && s.dataset.touched === '1') return s.value;
    var t = $('#topic');
    return t ? t.value : '';
  }
  function summaryRows(){
    var rows = [['문의', topicText()], ['날짜', dateLabel() || '미정'], ['시간', state.time || '미정']];
    Object.keys(extras).forEach(function(g){ rows.push([extraLabel[g], extras[g]]); });
    return rows;
  }
  function openSheet(){
    lastFocus = document.activeElement;
    var box = $('#sum-box');
    if(box){
      box.innerHTML = summaryRows().map(function(r){
        return '<div class="row"><span>' + r[0] + '</span><b>' + r[1] + '</b></div>';
      }).join('');
    }
    var sel = $('#topic-sheet');
    if(sel) sel.value = topicText();
    $('#sheet-form-view').hidden = false;
    $('#sheet-done').hidden = true;
    sheet.hidden = false;
    document.body.style.overflow = 'hidden';
    requestAnimationFrame(function(){ sheet.classList.add('open'); });
    window.setTimeout(function(){ var n = $('#name'); if(n) n.focus(); }, 130);
  }
  function closeSheet(){
    sheet.classList.remove('open');
    document.body.style.overflow = '';
    window.setTimeout(function(){ sheet.hidden = true; if(lastFocus) lastFocus.focus(); }, reduce ? 0 : 280);
  }
  var openBtn = $('#open-sheet');
  if(openBtn){
    openBtn.addEventListener('click', function(){
      if(!state.date && dateChips){ dateChips.scrollIntoView({behavior: reduce ? 'auto':'smooth', block:'center'}); showToast('날짜를 먼저 골라 주세요'); return; }
      if(!state.time && timeChips){ timeChips.scrollIntoView({behavior: reduce ? 'auto':'smooth', block:'center'}); showToast('시간을 골라 주세요'); return; }
      openSheet();
    });
  }
  $$('[data-close]').forEach(function(el){ el.addEventListener('click', closeSheet); });
  $$('[data-open-sheet]').forEach(function(el){ el.addEventListener('click', function(e){ e.preventDefault(); openSheet(); }); });
  document.addEventListener('keydown', function(e){
    if(!sheet) return;
    if(e.key === 'Escape' && !sheet.hidden){ closeSheet(); }
    if(e.key === 'Tab' && !sheet.hidden){
      var f = $$('button, [href], input, select, textarea', sheet).filter(function(x){ return !x.disabled && x.offsetParent !== null; });
      if(!f.length) return;
      var first = f[0], last = f[f.length-1];
      if(e.shiftKey && document.activeElement === first){ e.preventDefault(); last.focus(); }
      else if(!e.shiftKey && document.activeElement === last){ e.preventDefault(); first.focus(); }
    }
  });
  var selSheet = $('#topic-sheet');
  if(selSheet){ selSheet.addEventListener('change', function(){ selSheet.dataset.touched = '1'; }); }
  var form = $('#book-form');
  if(form){
    form.addEventListener('submit', function(e){
      e.preventDefault();
      var name = ($('#name').value || '').trim() || '고객';
      var phone = ($('#phone').value || '').trim();
      var memo = ($('#memo').value || '').trim();
      var lines = ['[' + CFG.name + ' ' + (CFG.msgTitle || '문의') + ']'];
      lines.push('문의: ' + topicText());
      lines.push('희망: ' + (dateLabel() || '미정') + ' ' + (state.time || '미정'));
      Object.keys(extras).forEach(function(g){ lines.push(extraLabel[g] + ': ' + extras[g]); });
      lines.push('성함: ' + name);
      lines.push('연락처: ' + phone);
      if(memo) lines.push('요청: ' + memo);
      var msg = lines.join('\n');
      $('#done-msg').textContent = msg;
      var sms = $('#sms-link');
      if(sms && CFG.sms){ sms.href = 'sms:' + CFG.sms + '?&body=' + encodeURIComponent(msg); }
      $('#sheet-form-view').hidden = true;
      $('#sheet-done').hidden = false;
    });
  }
  var copyMsg = $('#copy-msg');
  if(copyMsg){ copyMsg.addEventListener('click', function(){ copyText($('#done-msg').textContent, '문의 내용을 복사했습니다'); }); }

  /* 복사 */
  function copyText(text, ok){
    function fallback(){
      var ta = document.createElement('textarea');
      ta.value = text; ta.setAttribute('readonly',''); ta.style.position='fixed'; ta.style.opacity='0';
      document.body.appendChild(ta); ta.select();
      try{ document.execCommand('copy'); showToast(ok); }catch(e){ showToast('복사가 안 되면 길게 눌러 선택해 주세요'); }
      document.body.removeChild(ta);
    }
    if(navigator.clipboard && navigator.clipboard.writeText){
      navigator.clipboard.writeText(text).then(function(){ showToast(ok); }, fallback);
    } else { fallback(); }
  }
  $$('[data-copy]').forEach(function(el){
    el.addEventListener('click', function(){ copyText(el.getAttribute('data-copy'), el.getAttribute('data-copy-msg') || '복사했습니다'); });
  });

  var toastTimer;
  function showToast(msg){
    var t = $('#toast'); if(!t) return;
    t.textContent = msg; t.classList.add('on');
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function(){ t.classList.remove('on'); }, 2400);
  }

  /* FAQ 단일 열기 */
  $$('.faq details').forEach(function(d){
    d.addEventListener('toggle', function(){
      if(d.open){ $$('.faq details').forEach(function(o){ if(o !== d) o.open = false; }); }
    });
  });
})();
