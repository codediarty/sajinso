/* 사진소 사진 접수 창: 메뉴 -> 사진 -> 분위기 -> 장수 -> 결제(아임웹)
   결제하러 가기 전에 사진과 요청사항을 이 브라우저에 맡겨 두고, 결제가 끝나 /order/ 로 돌아오면 거기서 접수한다. */
(function () {
  'use strict';
  var C = window.SJ, S = window.SJStore, U = window.SJUtil, form = document.getElementById('maker');
  if (!C || !S || !U || !form) return;
  var $ = function (sel, el) { return (el || document).querySelector(sel); };
  var $$ = function (sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); };
  var files = [], busy = 0, seq = 0;
  var errBox = $('#mkErr'), payBtn = $('#mkPay'), req = $('#mkReq'), drop = $('#upDrop'), input = $('#upInput');

  function svcId() { var r = $('input[name=svc]:checked', form); return r && C.services[r.value] ? r.value : Object.keys(C.services)[0]; }
  function svc() { return C.services[svcId()]; }
  function pack() { var r = $('input[name=pack]:checked', form); return r ? r.value : 'one'; }
  function price() { var s = svc(); return pack() === 'three' ? s.p3 : s.p1; }
  function hours() { var s = svc(); return pack() === 'three' ? s.h3 : s.h1; }
  function max() { return svc().photo[2]; }
  function bytes() { return files.reduce(function (n, f) { return n + (f.size || 0); }, 0); }
  function err(msg, focusEl) {
    errBox.textContent = msg || '';
    errBox.hidden = !msg;
    if (msg && focusEl) { try { focusEl.scrollIntoView({ block: 'center', behavior: 'smooth' }); } catch (e) {} }
  }

  /* 사진 */
  function render() {
    var ul = $('#upThumbs');
    ul.innerHTML = files.map(function (f, i) {
      return '<li>' + (f.url ? '<img src="' + f.url + '" alt="' + U.esc(f.name) + '">' : '<span class="file">' + U.esc(f.name) + '</span>') +
        (f.busy ? '<span class="busy">줄이는 중</span>' : '') +
        '<button type="button" data-rm="' + i + '" aria-label="' + U.esc(f.name) + ' 빼기">×</button></li>';
    }).join('');
    $('#upCount').textContent = files.length + '/' + max();
    $('#upAdd').textContent = files.length ? '사진 더 올리기' : '사진 고르기';
    drop.classList.remove('bad');
    update();
  }
  function add(list) {
    err('');
    var room = max() - files.length, over = false;
    Array.prototype.forEach.call(list || [], function (file) {
      if (!file || !file.size) return;
      if (!/^image\//.test(file.type || '') && !/\.(heic|heif|jpe?g|png|webp)$/i.test(file.name || '')) { err('사진 파일(JPG, PNG, HEIC 등)만 올릴 수 있어요.'); return; }
      if (room <= 0) { over = true; return; }
      if (file.size > 30 * 1048576) { err('사진 한 장은 30MB까지 올릴 수 있어요.'); return; }
      if (files.some(function (f) { return f.src === file.name + ':' + file.size; })) return;
      room--;
      var it = { id: ++seq, src: file.name + ':' + file.size, name: file.name || 'photo', size: file.size, type: file.type, busy: true, url: '' };
      try { it.url = URL.createObjectURL(file); } catch (e) {}
      files.push(it);
      busy++;
      U.prep(file).then(function (r) {
        it.blob = r.blob; it.name = r.name; it.type = r.type; it.size = r.size; it.w = r.w; it.h = r.h;
        if (r.blob !== file) { try { URL.revokeObjectURL(it.url); it.url = URL.createObjectURL(r.blob); } catch (e) {} }
        if (r.raw && !/^image\/(jpe?g|png|webp|gif)$/i.test(r.type || '')) it.url = '';
      }).then(function () {
        it.busy = false; busy--; render();
        if (it.w && Math.max(it.w, it.h) < 700) err('작은 사진이 있어요(' + it.w + 'x' + it.h + '). 메신저로 받은 사진이라면 원본을 올리면 더 잘 나와요.');
        if (bytes() > C.maxBytes) err('사진이 모두 합쳐 ' + Math.round(C.maxBytes / 1048576) + 'MB를 넘었어요. 몇 장을 빼 주세요.');
      });
    });
    if (over) err(svc().name + '은(는) 사진을 ' + max() + '장까지 올릴 수 있어요. 더 보낼 사진은 접수 확인 메일에 답장으로 보내 주세요.');
    render();
  }
  $('#upAdd').addEventListener('click', function () { input.click(); });
  input.addEventListener('change', function () { add(input.files); input.value = ''; });
  ['dragenter', 'dragover'].forEach(function (ev) { drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.add('over'); }); });
  ['dragleave', 'dragend', 'drop'].forEach(function (ev) { drop.addEventListener(ev, function () { drop.classList.remove('over'); }); });
  drop.addEventListener('drop', function (e) { e.preventDefault(); if (e.dataTransfer) add(e.dataTransfer.files); });
  form.addEventListener('click', function (e) {
    var b = e.target.closest('[data-rm]');
    if (!b) return;
    var i = +b.getAttribute('data-rm'), f = files[i];
    if (f) { try { URL.revokeObjectURL(f.url); } catch (x) {} files.splice(i, 1); render(); }
  });

  /* 메뉴를 바꾸면: 사진 안내, 분위기, 빠른 요청, 가격이 바뀐다 */
  function paintService(keepStyle) {
    var s = svc(), prev = ($('input[name=style]:checked', form) || {}).value;
    $('#upH').textContent = s.photo[0] + ' 올리기';
    $('#upHint').textContent = s.photo[1];
    req.setAttribute('placeholder', s.ph || '');
    $('#styleBox').innerHTML = s.styles.map(function (x, i) {
      var on = keepStyle && prev ? x[0] === prev : i === 0;
      return '<label class="style"><input type="radio" name="style" value="' + U.esc(x[0]) + '"' + (on ? ' checked' : '') + '><span><b>' + U.esc(x[1]) + '</b><small>' + U.esc(x[2]) + '</small></span></label>';
    }).join('');
    if (!$('input[name=style]:checked', form)) { var first = $('input[name=style]', form); if (first) first.checked = true; }
    $('#chipBox').innerHTML = s.chips.map(function (c) { return '<button type="button" data-chip="' + U.esc(c) + '">' + U.esc(c) + '</button>'; }).join('');
    $('[data-price=one]', form).textContent = U.won(s.p1);
    $('[data-price=three]', form).textContent = U.won(s.p3);
    $('[data-hours=one]', form).textContent = s.h1 + '시간 안에';
    $('[data-hours=three]', form).textContent = s.h3 + '시간 안에';
    $('#packHint').textContent = s.unit ? '3장은 사진 3장을 ' + s.unit + '해요. 사진마다 고칠 곳을 요청사항에 번호로 적어 주세요.' : '3장은 같은 분위기에서 자세와 구도를 바꿔 만들어요. 분위기를 섞고 싶으면 요청사항에 적어 주세요.';
    render();
  }
  $$('input[name=svc]', form).forEach(function (r) { r.addEventListener('change', function () { err(''); paintService(false); }); });
  $$('input[name=pack]', form).forEach(function (r) { r.addEventListener('change', update); });
  form.addEventListener('click', function (e) {
    var b = e.target.closest('[data-chip]');
    if (!b) return;
    var t = b.getAttribute('data-chip'), v = req.value.replace(/\s+$/, '');
    req.value = (v ? v + (/[.!?요]$/.test(v) ? ' ' : ', ') : '') + t;
    req.focus();
  });
  // 가격 카드의 '1장으로 맡기기', '3장으로 맡기기'
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-pack-go]');
    if (!b) return;
    var r = $('input[name=pack][value="' + b.getAttribute('data-pack-go') + '"]', form);
    if (r) { r.checked = true; update(); }
  });

  function update() {
    var s = svc(), p = price(), n = pack() === 'three' ? 3 : 1;
    $('#sumLine').textContent = s.name + ' ' + n + '장, ' + hours() + '시간 안에 이메일로';
    $('#sumPrice').textContent = U.won(p);
    payBtn.textContent = U.won(p) + ' 결제하고 접수하기';
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var s = svc(), sid = svcId(), p = price(), idx = C.tiers[String(p)], st = ($('input[name=style]:checked', form) || {}).value || s.styles[0][0];
    if (busy) { err('사진을 정리하고 있어요. 잠시 뒤 다시 눌러 주세요.'); return; }
    if (!files.length) { drop.classList.add('bad'); err(s.photo[0] + '을(를) 한 장 이상 올려 주세요.', drop); return; }
    if (files.length > max()) { err(s.name + '은(는) 사진을 ' + max() + '장까지 올릴 수 있어요. 몇 장을 빼 주세요.', drop); return; }
    if (bytes() > C.maxBytes) { err('사진이 모두 합쳐 ' + Math.round(C.maxBytes / 1048576) + 'MB를 넘었어요. 몇 장을 빼 주세요.'); return; }
    if (!idx) { err('결제 준비가 아직 끝나지 않았어요. ' + C.contact + ' 로 문의해 주세요.'); return; }
    err('');
    payBtn.disabled = true; payBtn.textContent = '사진을 보관하고 결제로 이동해요';
    Promise.all(files.map(function (f) {
      var b = f.blob;
      return (b && b.arrayBuffer ? b.arrayBuffer() : new Response(b).arrayBuffer()).then(function (buf) { return { role: 'photo', name: f.name, type: f.type, size: f.size, w: f.w || 0, h: f.h || 0, buf: buf }; });
    })).then(function (list) {
      var pend = { v: 1, receipt: U.receipt(), svc: sid, pack: pack(), style: st, price: p, req: req.value.trim().slice(0, 2000), files: list, at: Date.now(), page: location.pathname };
      U.ls('sj:pend', JSON.stringify({ receipt: pend.receipt, svc: sid, pack: pend.pack, style: st, req: pend.req, n: list.length, at: pend.at }));
      return S.set('pending', pend).then(function () { return true; }, function () { return false; });
    }).then(function (saved) {
      var go = function () { location.href = C.shop + idx; };
      if (saved) return go();
      payBtn.disabled = false; update();
      err('이 브라우저에서는 사진을 잠시 보관할 수 없어요(사생활 보호 모드 등). 결제 후 접수 화면에서 사진을 한 번 더 올려 주시면 돼요.');
      var again = document.createElement('button');
      again.type = 'button'; again.className = 'btn btn-ink'; again.textContent = '알겠어요, 결제하러 가기';
      again.addEventListener('click', go);
      errBox.appendChild(document.createElement('br')); errBox.appendChild(again);
    }).catch(function () {
      payBtn.disabled = false; update();
      err('사진을 보관하지 못했어요. 다시 눌러 주세요. 계속 안 되면 ' + C.contact + ' 로 알려 주세요.');
    });
  });

  // 처음 상태: 주소(?svc=, ?pack=) > 페이지 기본값
  var q = new URLSearchParams(location.search), qs = q.get('svc'), qp = q.get('pack');
  if (qs && C.services[qs]) { var r = $('input[name=svc][value="' + qs + '"]', form); if (r) r.checked = true; }
  if (qp === 'one' || qp === 'three') { var rp = $('input[name=pack][value="' + qp + '"]', form); if (rp) rp.checked = true; }
  paintService(true);
  if ((qs || qp) && location.hash !== '#make') { try { setTimeout(function () { document.getElementById('make').scrollIntoView(); }, 50); } catch (e) {} }
})();
