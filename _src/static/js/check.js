/* 운영자 확인 화면(/check/): 검수 메일의 주소(#작업번호.열쇠)로 들어와 시안을 보고, 승인하거나 보류한다.
   열쇠는 주소의 # 뒤에만 있어 서버 기록이나 다른 사이트로 넘어가지 않는다. 버튼을 눌러야만 결정이 전달된다. */
(function () {
  'use strict';
  var C = window.SJ || window.PF, site = window.SJ ? 'sajinso' : 'petflix', box = document.getElementById('checkPage');
  if (!C || !box) return;
  var $ = function (id) { return document.getElementById(id); };
  var m = /^#?([0-9A-Za-z_-]{6,40})\.([0-9a-f]{32})$/.exec(location.hash || ''), id = m && m[1], key = m && m[2], timer = 0;
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  function api(a, extra) {
    var d = { kind: 'st', site: site, a: a, id: id, k: key }, x;
    for (x in (extra || {})) d[x] = extra[x];
    return fetch(C.api, { method: 'POST', body: JSON.stringify(d) }).then(function (r) { return r.text(); })
      .then(function (t) { try { return JSON.parse(t); } catch (e) { return { ok: false, err: 'net' }; } }, function () { return { ok: false, err: 'net' }; });
  }
  function blobUrl(b64, type) { var s = atob(b64), a = new Uint8Array(s.length), i; for (i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return URL.createObjectURL(new Blob([a], { type: type || 'image/jpeg' })); }
  function say(t, bad) { var e = $('cMsg'); e.textContent = t || ''; e.hidden = !t; e.style.color = bad ? '#B3261E' : ''; }
  function photos(ul, head, n, field, label) {
    if (!n) return;
    head.hidden = false;
    var i, chain = Promise.resolve();
    for (i = 0; i < n; i++) (function (i) {
      var li = document.createElement('li');
      li.style.cssText = 'list-style:none;margin:0;min-height:120px;border-radius:12px;overflow:hidden;background:rgba(0,0,0,.06);display:flex;align-items:center;justify-content:center;font-size:13px';
      li.textContent = label + ' ' + (i + 1) + ' 불러오는 중';
      ul.appendChild(li);
      chain = chain.then(function () { var q = {}; q[field] = i; return api('peek', q); }).then(function (r) {
        if (!r || !r.img) { li.textContent = label + ' ' + (i + 1) + ': 서버 보관 시간(6시간)이 지났어요. 메일 첨부로 확인해 주세요.'; return; }
        var u = blobUrl(r.img, r.type);
        li.innerHTML = '<a href="' + u + '" target="_blank" rel="noopener" title="원본 크기로 열기" style="display:block;width:100%"><img src="' + u + '" alt="' + label + ' ' + (i + 1) + '" style="display:block;width:100%;height:auto;background:repeating-conic-gradient(#ddd 0 25%,#fff 0 50%) 0 0/20px 20px"></a>';
      });
    })(i);
  }
  function status(h) {
    clearTimeout(timer);
    var st = h.st, act = $('cAct');
    act.hidden = st !== 'check' && st !== 'off';
    if (st === 'check') return say('');
    if (st === 'off') return say('지금은 자동 제작을 꺼 두어서 승인해도 고객에게 보내지 않아요. 직접 만들 주문이면 보류를 눌러 주세요.', true);
    if (st === 'approved') {
      say(h.online ? '승인했어요. PC가 고객에게 보내고 있어요. 1분쯤 걸려요.' : '승인했어요. 지금은 PC가 꺼져 있어요. PC에서 자동제작을 켜면 바로 고객에게 전달돼요.');
      timer = setTimeout(function () { api('peek').then(function (x) { if (x && x.ok) status(x); }); }, 6000);
    } else if (st === 'done') say('고객에게 전달했어요. 메일 첨부와 접수 화면으로 받았어요.');
    else if (st === 'fallback') say(h.rej ? '보류했어요. 직접 고친 파일을 검수 메일(또는 방금 온 접수 메일)에 답장으로 붙여 보내면 고객에게 가요.' : '이 주문은 사람이 직접 만드는 흐름으로 넘어갔어요. 접수 메일을 확인해 주세요.');
    else say('이 주문은 지금 확인할 수 없는 상태예요(' + st + ').');
  }
  if (!id) { say('검수 메일에 있는 확인 화면 주소로 들어와 주세요.', true); return; }
  say('불러오고 있어요.');
  api('peek').then(function (h) {
    if (!h || !h.ok) { say(h && h.err === 'key' ? '주소가 맞지 않거나 오래된 주문이에요. 검수 메일의 주소를 다시 눌러 주세요.' : '불러오지 못했어요. 잠시 뒤 새로 고쳐 주세요.', true); return; }
    var rows = [['주문번호', h.no], ['메뉴', h.title + (h.style ? ' (' + h.style + ')' : '') + (h.redo ? ' · 다시 만들기' : '')], ['고객', h.who], ['전달 기한', h.due + '까지'],
      ['확인할 점', (h.why || []).join(' / ')], ['만들지 못한 것', (h.held || []).map(function (x) { return x.label + ': ' + x.why; }).concat(h.manual || []).join(' / ')], ['요청사항', h.req || '(없음)']];
    $('cSum').innerHTML = rows.filter(function (r) { return r[1]; }).map(function (r) { return '<dt>' + r[0] + '</dt><dd style="white-space:pre-wrap">' + esc(r[1]) + '</dd>'; }).join('');
    $('cLead').textContent = h.brand + ' 자동 제작 프로그램이 만든 시안이에요. 고객에게는 아직 보내지 않았어요.';
    photos($('cDrafts'), $('cDraftH'), h.n, 'i', '시안');
    photos($('cOrigs'), $('cOrigH'), h.orig, 'o', '원본');
    if (!h.n && h.st === 'check') $('cLead').textContent += ' 시안 미리보기는 서버 보관 시간(6시간)이 지나 메일 첨부로 확인해 주세요.';
    status(h);
  });
  function decide(a, extra, ask) {
    if (ask && !window.confirm(ask)) return;
    $('cOk').disabled = $('cNo').disabled = true; say('보내고 있어요.');
    api(a, extra).then(function (r) {
      $('cOk').disabled = $('cNo').disabled = false;
      if (!r || !r.ok) { say('전달하지 못했어요. 다시 눌러 주세요.', true); return; }
      status(r);
    });
  }
  $('cOk').addEventListener('click', function () { decide('approve', null, ''); });
  $('cNo').addEventListener('click', function () { decide('reject', { note: $('cNote').value.trim().slice(0, 200) }, '이 시안을 보류하고 직접 만들까요? 고객에게는 사람이 만들어 보내는 일정으로 안내돼 있어요.'); });
})();
