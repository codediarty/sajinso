/* 사진소: 결제하러 가는 동안 사진과 요청사항을 이 브라우저(IndexedDB)에 맡겨 둔다 */
(function () {
  'use strict';
  var DB = 'sajinso', ST = 'kv', dbp = null, mem = {};
  function open() {
    if (dbp) return dbp;
    dbp = new Promise(function (res, rej) {
      try {
        if (!window.indexedDB) return rej(new Error('no-idb'));
        var r = indexedDB.open(DB, 1);
        r.onupgradeneeded = function () { r.result.createObjectStore(ST); };
        r.onsuccess = function () { res(r.result); };
        r.onerror = function () { rej(r.error || new Error('idb')); };
        r.onblocked = function () { rej(new Error('idb-blocked')); };
      } catch (e) { rej(e); }
    });
    dbp.catch(function () { dbp = null; });
    return dbp;
  }
  function run(mode, fn) {
    return open().then(function (db) {
      return new Promise(function (res, rej) {
        var tx = db.transaction(ST, mode), s = tx.objectStore(ST), out;
        var q = fn(s);
        if (q) q.onsuccess = function () { out = q.result; };
        tx.oncomplete = function () { res(out); };
        tx.onerror = tx.onabort = function () { rej(tx.error || new Error('tx')); };
      });
    });
  }
  window.SJStore = {
    get: function (k) { return run('readonly', function (s) { return s.get(k); }).catch(function () { return mem[k]; }); },
    set: function (k, v) { mem[k] = v; return run('readwrite', function (s) { s.put(v, k); }).then(function () { return true; }); },
    del: function (k) { delete mem[k]; return run('readwrite', function (s) { s['delete'](k); }).catch(function () {}); }
  };
  window.SJUtil = {
    esc: function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    won: function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '원'; },
    size: function (n) { return n >= 1048576 ? (Math.round(n / 104857.6) / 10) + 'MB' : Math.max(1, Math.round(n / 1024)) + 'KB'; },
    receipt: function () {
      var d = new Date(Date.now() + 9 * 36e5), p = function (x) { return (x < 10 ? '0' : '') + x; }, h = '';
      for (var i = 0; i < 4; i++) h += '0123456789ABCDEF'.charAt(Math.floor(Math.random() * 16));
      return 'SJ-' + String(d.getUTCFullYear()).slice(2) + p(d.getUTCMonth() + 1) + p(d.getUTCDate()) + '-' + h;
    },
    ls: function (k, v) {
      try {
        if (arguments.length === 1) return localStorage.getItem(k);
        if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v);
      } catch (e) { return null; }
    },
    /* 사진 줄이기: 긴 변 2400px JPEG. 읽을 수 없는 형식(HEIC 등)은 원본 그대로 */
    prep: function (file) {
      var MAX = 2400;
      function keep() { return Promise.resolve({ blob: file, name: file.name || 'photo', type: file.type || 'application/octet-stream', size: file.size, w: 0, h: 0, raw: true }); }
      if (!window.createImageBitmap) return keep();
      return createImageBitmap(file, { imageOrientation: 'from-image' }).catch(function () { return createImageBitmap(file); }).then(function (bmp) {
        var w = bmp.width, h = bmp.height, k = Math.min(1, MAX / Math.max(w, h));
        if (k === 1 && /jpe?g/i.test(file.type) && file.size <= 3 * 1048576) { bmp.close && bmp.close(); return { blob: file, name: file.name, type: 'image/jpeg', size: file.size, w: w, h: h }; }
        var cw = Math.round(w * k), ch = Math.round(h * k), cv = document.createElement('canvas');
        cv.width = cw; cv.height = ch;
        var cx = cv.getContext('2d');
        cx.fillStyle = '#fff'; cx.fillRect(0, 0, cw, ch);
        cx.drawImage(bmp, 0, 0, cw, ch);
        bmp.close && bmp.close();
        return new Promise(function (res) {
          cv.toBlob(function (b) {
            if (!b) return res(null);
            var base = String(file.name || 'photo').replace(/\.[^.]+$/, '');
            res({ blob: b, name: base + '.jpg', type: 'image/jpeg', size: b.size, w: cw, h: ch });
          }, 'image/jpeg', 0.9);
        }).then(function (r) { return r || keep(); });
      }, keep);
    },
    b64: function (blob) {
      return new Promise(function (res) {
        try {
          var r = new FileReader();
          r.onload = function () { res(String(r.result).split(',')[1] || ''); };
          r.onerror = function () { res(''); };
          r.readAsDataURL(blob instanceof Blob ? blob : new Blob([blob]));
        } catch (e) { res(''); }
      });
    }
  };
})();
