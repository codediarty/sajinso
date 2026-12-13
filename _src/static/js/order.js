/* 사진소 접수 화면(/order/): 아임웹 결제를 마치고 돌아오면, 맡겨 둔 사진과 요청사항을 주문번호와 함께 접수 서버로 보낸다 */
(function () {
  'use strict';
  var C = window.SJ, S = window.SJStore, U = window.SJUtil, page = document.getElementById('orderPage');
  if (!C || !S || !U || !page) return;
  var $ = function (id) { return document.getElementById(id); };
  var clean = function (v) { return String(v || '').replace(/[^0-9A-Za-z-]/g, '').slice(0, 40); };
  var q = new URLSearchParams(location.search), no = clean(q.get('no')), code = String(q.get('c') || '').replace(/[^0-9A-Za-z_-]/g, '').slice(0, 60);
  var pp = String(q.get('p') || ''), paid = /^sj-\d+$/.test(pp) && C.tiers[pp.slice(3)] ? Number(pp.slice(3)) : 0;
  var DAY = 864e5, held = null, poll = 0;

  function show(id) { ['oWork', 'oForm', 'oDone'].forEach(function (k) { $(k).hidden = k !== id; }); }
  function svcOf(id) { return C.services[id] || C.services[Object.keys(C.services)[0]]; }
  function priceOf(p) { var s = svcOf(p.svc); return p.pack === 'three' ? s.p3 : s.p1; }
  function hoursOf(p) { var s = svcOf(p.svc); return p.pack === 'three' ? s.h3 : s.h1; }
  function styleName(p) { var s = svcOf(p.svc), x = (s.styles || []).filter(function (y) { return y[0] === p.style; })[0]; return x ? x[1] : ''; }
  function title(p) { return svcOf(p.svc).name + ' ' + (p.pack === 'three' ? 3 : 1) + '장'; }
  function dl(rows) { return rows.filter(function (r) { return r[1]; }).map(function (r) { return '<dt>' + r[0] + '</dt><dd>' + r[1] + '</dd>'; }).join(''); }

  function post(body, redo) {
    var ac = window.AbortController ? new AbortController() : null, t = setTimeout(function () { ac && ac.abort(); }, 345000 + Math.round(body.length / 30000) * 1000);
    return fetch(C.api, { method: 'POST', body: body, signal: ac ? ac.signal : undefined }).then(function (r) { return r.text(); }).then(function (txt) {
      clearTimeout(t);
      txt = String(txt || '').trim();
      if (txt.charAt(0) === '{') { try { var j = JSON.parse(txt); if (j && j.st === 'done' && j.imgs && j.imgs.length) return { ok: true, status: 'done', imgs: j.imgs, redo: j.redo || 0, missing: j.missing || 0 }; } catch (e) {} }
      if (redo) return { ok: false, status: txt };
      var m = /^(ok|dup)(?::(\w+))?$/.exec(txt), st = m ? (m[2] || 'manual') : txt;
      return { ok: !!m && st !== 'canceled', status: st };
    }, function () {
      if (redo) { clearTimeout(t); return { ok: false, status: navigator.onLine === false ? 'offline' : 'unconfirmed' }; }
      clearTimeout(t);
      if (navigator.onLine === false) return { ok: false, status: 'offline' };
      try { fetch(C.api, { method: 'POST', mode: 'no-cors', body: body }).catch(function () {}); } catch (e) {}
      return { ok: true, status: 'unconfirmed' };
    });
  }
  function progress(total) {
    var bar = $('oBar'), t0 = Date.now(), k = 5000 + total / 300, h;
    bar.style.width = '4%';
    h = setInterval(function () { bar.style.width = Math.round(4 + 88 * (1 - Math.exp(-(Date.now() - t0) / k))) + '%'; }, 250);
    return function (ok) { clearInterval(h); bar.style.width = ok ? '100%' : '0'; };
  }
  function send(pend, orderNo, via) {
    return Promise.all((pend.files || []).map(function (f) {
      return U.b64(new Blob([f.buf], { type: f.type || 'application/octet-stream' })).then(function (d) { return { role: 'photo', name: f.name, type: f.type, size: f.size, w: f.w || 0, h: f.h || 0, data: d }; });
    })).then(function (fl) {
      var body = JSON.stringify({
        v: 1, kind: 'sj', receipt: pend.receipt, svc: pend.svc, svcName: svcOf(pend.svc).name, pack: pend.pack, style: pend.style, styleName: styleName(pend),
        price: priceOf(pend), paid: paid, req: pend.req || '', orderNo: orderNo, orderCode: orderNo === no ? code : '',
        files: fl.filter(function (x) { return x.data; }), lost: [], at: pend.at || Date.now(), sent: Date.now(), via: via, page: location.href.split('?')[0]
      });
      return post(body);
    });
  }
  function fail(r) {
    var c = U.esc(C.contact);
    return r.status === 'offline' ? '인터넷 연결이 끊겨 보내지 못했어요. 연결을 확인하고 다시 보내 주세요.'
      : r.status === 'limit' || r.status === 'busy' ? '접수가 몰리고 있어요. 1분 뒤 다시 보내 주세요.'
      : r.status === 'used' ? '이 주문번호로는 이미 다른 사진이 접수됐어요. 주문 하나에 의뢰 하나를 받아요. 착오라면 ' + c + ' 로 주문번호를 알려 주세요.'
      : r.status === 'canceled' ? '취소된 주문이에요. 다시 결제한 뒤 접수해 주세요.'
      : r.status === 'skip' ? '사진이나 접수 정보가 비어 있어요. 아래에서 다시 올려 주세요.'
      : '접수하지 못했어요. 다시 보내 주세요. 계속 안 되면 ' + c + ' 로 주문번호와 사진을 보내 주시면 바로 시작해요.';
  }
  function finish(pend, orderNo, r) {
    var rec = { no: orderNo, receipt: pend.receipt, svc: pend.svc, pack: pend.pack, style: pend.style, n: (pend.files || []).length, status: r.status, at: Date.now() };
    U.ls('sj:pend', null);
    if (r.status === 'done') {
      rec.redo = r.redo; rec.missing = r.missing; rec.imgs = r.imgs.map(b64blob);
      S.set('res', { no: orderNo, receipt: pend.receipt, imgs: rec.imgs, at: Date.now() }).catch(function () {});
      U.ls('sj:sent', JSON.stringify(strip(rec)));
    } else { if (r.status === 'making' || r.status === 'check') rec.pc = 1; U.ls('sj:sent', JSON.stringify(rec)); if (!rec.pc) S.del('pending'); }
    done(rec);
  }
  function strip(rec) { var o = {}; for (var k in rec) if (k !== 'imgs') o[k] = rec[k]; return o; }
  function b64blob(b, type) { var s = atob(b), a = new Uint8Array(s.length); for (var i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return new Blob([a], { type: typeof type === 'string' && type ? type : 'image/jpeg' }); }
  function api(d) {
    return fetch(C.api, { method: 'POST', body: JSON.stringify(d) }).then(function (r) { return r.text(); }).then(function (t) { try { return JSON.parse(t); } catch (e) { return { raw: String(t || '').trim() }; } });
  }
  /* 자동 제작 PC가 만든 사진: 접수 서버에서 한 장씩 받아 온다(서버에는 6시간만 있고, 메일 첨부로도 간다) */
  function pull(rec) {
    return api({ kind: 'sj', action: 'fetch', receipt: rec.receipt, orderNo: rec.no }).then(function (h) {
      if (!h || h.st !== 'done') return null;
      rec.redo = h.redo || 0; rec.missing = h.missing || 0; rec.ver = h.ver || ''; rec.rx = h.rx || 0;
      var list = [], chain = Promise.resolve();
      for (var i = 0; i < (h.n || 0); i++) (function (i) {
        chain = chain.then(function () { return api({ kind: 'sj', action: 'fetch', receipt: rec.receipt, orderNo: rec.no, i: i }); }).then(function (x) { if (x && x.img) list.push(b64blob(x.img, x.type)); });
      })(i);
      return chain.then(function () { return list; });
    }).catch(function () { return null; });
  }
  function load(rec) {
    var mail = '같은 사진을 결제하신 이메일로도 보냈어요(첨부 파일).';
    (rec.pc ? pull(rec) : Promise.resolve(null)).then(function (list) {
      if (list && list.length) { S.set('res', { no: rec.no, receipt: rec.receipt, imgs: list, at: Date.now(), ver: rec.ver || '' }).catch(function () {}); U.ls('sj:sent', JSON.stringify(strip(rec))); return list; }
      return S.get('res').then(function (x) { return x && x.no === rec.no && x.imgs && x.imgs.length && (!rec.ver || !x.ver || x.ver === rec.ver) ? x.imgs : null; }, function () { return null; });
    }).then(function (list) {
      if (cur !== rec) return;
      if (list && list.length) {
        rec.imgs = list; gallery(rec);
        $('oDoneT').textContent = '아래에서 바로 저장하세요. ' + mail + (rec.missing ? ' 나머지 ' + rec.missing + '장은 담당자가 직접 만들어 메일로 보내 드려요.' : '') + (rec.rx ? ' 요청하신 다시 만들기는 담당자가 직접 고쳐 메일로 보내 드릴게요.' : '');
      } else $('oDoneT').textContent = '완성된 사진을 결제하신 이메일로 보냈어요(첨부 파일). 메일이 보이지 않으면 스팸함도 확인해 주세요.';
    });
  }
  var urls = [];
  function gallery(rec) {
    urls.forEach(function (u) { try { URL.revokeObjectURL(u); } catch (e) {} }); urls = [];
    var base = '사진소_' + svcOf(rec.svc).name.replace(/\s+/g, '');
    $('oResGrid').innerHTML = (rec.imgs || []).map(function (b, i) {
      var u = URL.createObjectURL(b); urls.push(u);
      return '<li><img src="' + u + '" alt="완성 사진 ' + (i + 1) + '"><a class="btn btn-ink" href="' + u + '" download="' + base + '_' + (i + 1) + (b.type === 'image/png' ? '.png' : '.jpg') + '">' + (rec.imgs.length > 1 ? (i + 1) + '번 ' : '') + '사진 저장</a></li>';
    }).join('');
    $('oSaveAll').hidden = (rec.imgs || []).length < 2;
    $('oRes').hidden = !(rec.imgs || []).length;
    var left = rec.redo || 0;
    $('oRedo').hidden = !left;
    $('oRedoT').textContent = '고칠 점을 적고 누르면, 처음 고른 메뉴와 분위기 그대로 한 번 더 만들어요(' + left + '번 남음). 사진을 올린 이 기기에서만 할 수 있어요.';
  }
  $('oSaveAll').addEventListener('click', function () {
    Array.prototype.forEach.call($('oResGrid').querySelectorAll('a[download]'), function (a, i) { setTimeout(function () { a.click(); }, i * 600); });
  });
  $('oRedoBtn').addEventListener('click', function () {
    var rec = cur, btn = $('oRedoBtn'), er = $('oRedoErr');
    if (!rec || !(rec.redo > 0)) return;
    er.hidden = true;
    S.get('pending').then(function (pend) {
      if (!pend || !pend.files || !pend.files.length) { er.textContent = '이 기기에 처음 올린 사진이 남아 있지 않아요. 받은 메일에 답장으로 고칠 점을 적어 주시면 사람이 직접 고쳐 드려요.'; er.hidden = false; return; }
      btn.disabled = true; btn.textContent = '다시 만들고 있어요. 1~3분 걸려요';
      Promise.all(pend.files.map(function (f) { return U.b64(new Blob([f.buf], { type: f.type || 'image/jpeg' })).then(function (d) { return { role: 'photo', name: f.name, type: f.type, size: f.size, w: f.w || 0, h: f.h || 0, data: d }; }); })).then(function (fl) {
        return post(JSON.stringify({ v: 1, kind: 'sj', action: 'redo', receipt: rec.receipt, orderNo: rec.no, req: pend.req || '', note: $('oNote').value.trim().slice(0, 500), files: fl }), true);
      }).then(function (r) {
        btn.disabled = false; btn.textContent = '다시 만들기';
        if (r.status === 'ok:making' || r.status === 'dup:making') { rec.status = 'making'; rec.pc = 1; rec.imgs = null; U.ls('sj:sent', JSON.stringify(strip(rec))); done(rec); return; }
        if (r.status === 'done') {
          rec.imgs = r.imgs.map(b64blob); rec.redo = r.redo; rec.missing = r.missing;
          S.set('res', { no: rec.no, receipt: rec.receipt, imgs: rec.imgs, at: Date.now() }).catch(function () {});
          U.ls('sj:sent', JSON.stringify(strip(rec)));
          $('oDoneH').textContent = '다시 만든 사진이에요'; gallery(rec); return;
        }
        er.textContent = r.status === 'noredo' ? '다시 만들기를 이미 썼어요. 받은 메일에 답장으로 고칠 점을 적어 주시면 사람이 직접 고쳐 드려요.'
          : r.status === 'expired' ? '다시 만들 수 있는 기간(받은 뒤 7일)이 지났어요. 메일로 문의해 주세요.'
          : r.status === 'redo-manual' ? '이번에는 자동으로 만들지 못해 담당자에게 넘겼어요. 고칠 점을 반영해 메일로 보내 드릴게요.'
          : r.status === 'unconfirmed' ? '응답이 늦어지고 있어요. 완성되면 메일로 보내 드려요.'
          : r.status === 'off' ? '지금은 자동으로 다시 만들 수 없어요. 받은 메일에 답장으로 고칠 점을 적어 주시면 사람이 직접 고쳐 드려요.'
          : '지금은 다시 만들지 못했어요. 잠시 뒤 다시 눌러 주세요. 계속 안 되면 받은 메일에 답장해 주세요.';
        er.hidden = false;
      });
    });
  });
  var cur = null;

  function done(rec) {
    show('oDone'); cur = rec; $('oRes').hidden = true;
    var st = rec.status, wait = st === 'waiting' || st === 'queued' || st === 'unconfirmed' || st === 'making' || st === 'check', h, t, tl, when = hoursOf(rec) + '시간 안에';
    if (st === 'done') {
      h = '사진이 완성됐어요';
      t = (rec.imgs && rec.imgs.length ? '보내 주신 얼굴 그대로 만들었어요. 아래에서 저장하세요. 같은 사진을 결제하신 이메일로도 보냈어요(첨부 파일).' : '완성된 사진을 결제하신 이메일로 보냈어요(첨부 파일). 메일이 보이지 않으면 스팸함도 확인해 주세요.')
        + (rec.missing ? ' 나머지 ' + rec.missing + '장은 사람이 직접 만들어 ' + when + ' 메일로 보내 드려요.' : '');
      tl = [['결제 완료', '', 1], ['사진 접수', '', 1], ['자동 제작', '보내 주신 얼굴을 그대로 두고 장면을 만들었어요.', 1], ['받기', '이 화면에서 저장하고, 메일로도 받아요. 결과물은 생성형 AI로 만든 이미지예요.', 1]];
      if (rec.pc) { tl[2] = ['만들기', '보내 주신 사진의 얼굴과 모습은 그대로 두고 다듬었어요.', 1]; tl[3] = ['받기', '이 화면에서 저장하고, 메일로도 받아요.', 1]; if (!(rec.imgs && rec.imgs.length)) t = '완성된 사진을 불러오고 있어요. 잠시만 기다려 주세요.'; }
      if (rec.imgs && rec.imgs.length) gallery(rec);
      else load(rec);
    } else if (st === 'check') {
      h = '담당자가 마지막으로 확인하고 있어요'; t = '사진은 만들어졌어요. 담당자가 원본과 나란히 놓고 확인한 뒤 이 화면과 결제하신 이메일로 보내 드려요. 창을 닫아도 메일로 받을 수 있어요.';
      tl = [['결제 완료', '', 1], ['사진 접수', '', 1], ['만들기', '얼굴과 모습은 그대로 두고 배경과 빛을 다듬었어요.', 1], ['담당자 확인', '늦어도 ' + when + ' 보내 드려요.', 2], ['받기', '', 0]];
    } else if (st === 'unconfirmed' || st === 'making') {
      h = '사진을 만들고 있어요'; t = '보내 주신 사진은 접수됐어요. 완성되면 이 화면과 결제하신 이메일로 보내 드려요. 창을 닫아도 메일로 받을 수 있어요.';
      tl = [['결제 완료', '', 1], ['사진 접수', '', 1], ['자동 제작', '보통 1~3분 걸려요.', 2], ['받기', '', 0]];
    } else if (st === 'sent') {
      h = '접수됐어요'; t = '결제를 확인했고, 결제하신 이메일로 접수 확인 메일을 보냈어요. 이제 사진 작업을 시작해요. 메일이 보이지 않으면 스팸함도 확인해 주세요.';
      tl = [['결제 완료', '', 1], ['사진 접수', '보내 주신 사진과 요청사항이 담당자에게 전달됐어요.', 1], ['만들고 다듬기', '장면을 만들고, 얼굴과 손, 옷을 사람이 원본에 맞춰 확인해요.', 2], ['이메일로 받기', '결제 확인 후 ' + when + ' 보내 드려요. 받은 뒤 7일 안에 1번 무료로 고쳐 드려요.', 0]];
    } else if (st === 'waiting') {
      h = '입금을 기다리고 있어요'; t = '사진은 접수됐어요. 입금이 확인되면 바로 작업을 시작하고, 결제하신 이메일로 접수 확인 메일을 보내 드려요. 이 창은 닫아도 돼요.';
      tl = [['사진 접수', '보내 주신 사진과 요청사항을 받았어요.', 1], ['입금 확인', '입금이 확인되면 바로 시작해요.', 2], ['만들고 다듬기', '', 0], ['이메일로 받기', '입금 확인 후 ' + when + ' 보내 드려요.', 0]];
    } else {
      h = st === 'queued' ? '결제를 확인하고 있어요' : '사진이 접수됐어요';
      t = st === 'queued' ? '사진은 접수됐어요. 결제가 확인되면 몇 분 안에 결제하신 이메일로 접수 확인 메일을 보내 드려요. 이 창은 닫아도 돼요.' : '담당자가 결제를 확인한 뒤 결제하신 이메일로 접수 안내를 보내 드려요. 확인되는 대로 바로 작업을 시작해요.';
      tl = [['사진 접수', '보내 주신 사진과 요청사항을 받았어요.', 1], ['결제 확인', '', 2], ['만들고 다듬기', '', 0], ['이메일로 받기', '결제 확인 후 ' + when + ' 보내 드려요.', 0]];
    }
    $('oDoneH').textContent = h;
    $('oDoneT').textContent = t;
    $('oDoneSum').innerHTML = dl([['주문번호', U.esc(rec.no || '입력 없음')], ['메뉴', U.esc(title(rec) + ', ' + U.won(priceOf(rec)))], ['분위기', U.esc(styleName(rec))], ['사진', rec.n ? rec.n + '장' : ''], ['접수번호', U.esc(rec.receipt)]]);
    $('oTl').innerHTML = tl.map(function (x) { return '<li class="' + (x[2] === 1 ? 'done' : x[2] === 2 ? 'now' : '') + '"><b>' + U.esc(x[0]) + '</b>' + (x[1] ? U.esc(x[1]) : '') + '</li>'; }).join('');
    try { $('oDone').focus(); } catch (e) {}
    clearInterval(poll);
    if (wait && rec.no) {
      var n = 0;
      poll = setInterval(function () {
        if (++n > 240) { clearInterval(poll); return; }
        fetch(C.api + '?s=' + encodeURIComponent(rec.no) + '&r=' + encodeURIComponent(rec.receipt)).then(function (r) { return r.text(); }).then(function (x) {
          var m = /^st:(\w+)/.exec(String(x || ''));
          if (m && m[1] !== rec.status && (m[1] === 'sent' || m[1] === 'manual' || m[1] === 'done' || m[1] === 'check')) { if (m[1] === 'check' || rec.status === 'making' || rec.status === 'check') rec.pc = 1; rec.status = m[1]; U.ls('sj:sent', JSON.stringify(strip(rec))); done(rec); }
        }).catch(function () {});
      }, st === 'making' ? 5000 : st === 'unconfirmed' ? 10000 : st === 'check' ? 30000 : 20000);
    }
  }

  function working(pend, orderNo, head) {
    show('oWork');
    $('oWorkH').textContent = head;
    $('oWorkSum').innerHTML = dl([['주문번호', U.esc(orderNo || '')], ['메뉴', U.esc(title(pend))], ['분위기', U.esc(styleName(pend))], ['사진', (pend.files || []).length + '장']]);
    $('oErr').hidden = true; $('oRetryBox').hidden = true; $('oAsk').hidden = true;
  }
  function go(pend, orderNo, via) {
    working(pend, orderNo, '사진을 보내고 있어요');
    $('oMsg').textContent = '사진 ' + (pend.files || []).length + '장을 올리고 있어요. 창을 닫지 말고 잠시만 기다려 주세요.';
    $('oMsg').hidden = false; $('oBarBox').hidden = false;
    var bytes = (pend.files || []).reduce(function (n, f) { return n + (f.size || 0); }, 0), stop = progress(bytes * 1.35 + 4e7);
    var stage = !C.auto ? 0 : setTimeout(function () {   // 자동 제작을 켰을 때만 '만들고 있어요' 안내
      $('oWorkH').textContent = '사진을 만들고 있어요';
      $('oMsg').textContent = '사진이 잘 올라갔어요. 결제가 확인되면 보내 주신 얼굴 그대로 사진을 만들어요. 보통 1~3분 걸리니 창을 닫지 말고 기다려 주세요. 사람이 만드는 메뉴라면 바로 접수 화면으로 넘어가요.';
    }, Math.min(25000, 3000 + bytes / 400));
    send(pend, orderNo, via).then(function (r) {
      clearTimeout(stage);
      stop(r.ok);
      if (!r.ok) { $('oErr').innerHTML = fail(r); $('oErr').hidden = false; $('oRetryBox').hidden = r.status === 'used' || r.status === 'canceled'; $('oMsg').hidden = true; return; }
      finish(pend, orderNo, r);
    });
  }
  function ask(pend) {
    working(pend, '', '결제를 마치셨나요?');
    $('oBarBox').hidden = true;
    $('oMsg').textContent = '올려 두신 사진이 이 브라우저에 남아 있어요. 결제를 마쳤다면 주문번호를 적어 주세요. 바로 접수돼요.';
    $('oMsg').hidden = false; $('oAsk').hidden = false;
  }
  $('oAskSend').addEventListener('click', function () {
    var v = clean($('oAskNo').value);
    if (v.length < 6) { $('oErr').textContent = '결제 완료 화면이나 주문 확인 메일, 문자에 있는 주문번호를 적어 주세요.'; $('oErr').hidden = false; $('oAskNo').focus(); return; }
    go(held, v, 'ask');
  });
  $('oAskNew').addEventListener('click', function () { S.del('pending'); U.ls('sj:pend', null); location.href = C.base + '/#make'; });
  $('oRetry').addEventListener('click', function () { go(held, no || clean($('oAskNo').value), 'retry'); });

  /* 다른 기기에서 결제했거나 사진이 남아 있지 않을 때: 여기서 바로 올려 접수 */
  var fx = [], fbusy = 0, frm = $('oForm');
  function frender() {
    $('fThumbs').innerHTML = fx.map(function (f, i) { return '<li>' + (f.url ? '<img src="' + f.url + '" alt="">' : '<span class="file">' + U.esc(f.name) + '</span>') + (f.busy ? '<span class="busy">줄이는 중</span>' : '') + '<button type="button" data-frm="' + i + '" aria-label="빼기">×</button></li>'; }).join('');
    $('fCount').textContent = fx.length + '장';
  }
  $('fAdd').addEventListener('click', function () { $('fInput').click(); });
  $('fInput').addEventListener('change', function () {
    Array.prototype.forEach.call($('fInput').files, function (file) {
      if (!file.size || fx.length >= 12) return;
      var it = { name: file.name, size: file.size, busy: true, url: '' };
      try { it.url = URL.createObjectURL(file); } catch (e) {}
      fx.push(it); fbusy++;
      U.prep(file).then(function (r) { it.blob = r.blob; it.name = r.name; it.type = r.type; it.size = r.size; it.w = r.w; it.h = r.h; if (r.raw && !/^image\/(jpe?g|png|webp|gif)$/i.test(r.type || '')) it.url = ''; }).then(function () { it.busy = false; fbusy--; frender(); });
    });
    $('fInput').value = ''; frender();
  });
  frm.addEventListener('click', function (e) { var b = e.target.closest('[data-frm]'); if (!b) return; fx.splice(+b.getAttribute('data-frm'), 1); frender(); });
  frm.addEventListener('submit', function (e) {
    e.preventDefault();
    var er = $('oFormErr'), v = clean($('oNo').value), sid = $('oSvc').value, pk = (frm.querySelector('input[name=fpack]:checked') || {}).value || 'one';
    var msg = v.length < 6 ? '주문번호를 적어 주세요. 결제 완료 화면이나 주문 확인 메일에 있는 번호예요.'
      : fbusy ? '사진을 정리하고 있어요. 잠시 뒤 다시 눌러 주세요.'
      : !fx.length ? '사진을 한 장 이상 올려 주세요.' : '';
    er.textContent = msg; er.hidden = !msg;
    if (msg) return;
    Promise.all(fx.map(function (f) { return (f.blob.arrayBuffer ? f.blob.arrayBuffer() : new Response(f.blob).arrayBuffer()).then(function (buf) { return { role: 'photo', name: f.name, type: f.type, size: f.size, w: f.w || 0, h: f.h || 0, buf: buf }; }); })).then(function (list) {
      held = { v: 1, receipt: U.receipt(), svc: sid, pack: pk, style: svcOf(sid).styles[0][0], req: $('oReq').value.trim().slice(0, 2000), files: list, at: Date.now() };
      go(held, v, 'form');
    });
  });
  function form(meta) {
    show('oForm');
    if (no) $('oNo').value = no;
    if (meta && meta.svc && C.services[meta.svc]) $('oSvc').value = meta.svc;
    var pk = (meta && meta.pack) || 'one', r = frm.querySelector('input[name=fpack][value="' + pk + '"]');
    if (r) r.checked = true;
    if (meta && meta.req) $('oReq').value = meta.req;
  }

  /* 시작 */
  var sent = null, meta = null;
  try { sent = JSON.parse(U.ls('sj:sent') || 'null'); } catch (e) {}
  try { meta = JSON.parse(U.ls('sj:pend') || 'null'); } catch (e) {}
  S.get('res').then(function (x) { if (x && Date.now() - (x.at || 0) > 7 * DAY) S.del('res'); }).catch(function () {});
  S.get('pending').then(function (pend) {
    if (pend && Date.now() - (pend.at || 0) > 7 * DAY) { S.del('pending'); pend = null; }
    var fresh = pend && pend.files && pend.files.length && Date.now() - (pend.at || 0) < 3 * DAY ? pend : null;
    var old = sent && sent.no && Date.now() - (sent.at || 0) < 7 * DAY && (!no || sent.no === no) && (!fresh || (sent.at || 0) > fresh.at) ? sent : null;
    if (old) return done(old);
    if (fresh) { held = fresh; return no ? go(fresh, no, 'auto') : ask(fresh); }
    form(meta);
  }, function () { form(meta); });
})();
