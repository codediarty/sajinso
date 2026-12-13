/* 사진소 공통: 메뉴, 휴대폰 아래 고정 단추, 첫 화면 예시 바꾸기, 전후 비교 */
(function () {
  'use strict';
  var $$ = function (sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); };
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 메뉴 (휴대폰: 펼치기, 데스크톱: 누르면 열고 바깥을 누르면 닫기)
  var btn = document.querySelector('.menu-btn'), nav = document.getElementById('nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.setAttribute('aria-label', open ? '메뉴 닫기' : '메뉴 열기');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) { nav.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); }
    });
  }
  $$('.nav-btn').forEach(function (b) {
    b.addEventListener('click', function () {
      var g = b.parentNode, open = !g.classList.contains('open');
      $$('.nav-grp.open').forEach(function (x) { x.classList.remove('open'); x.querySelector('.nav-btn').setAttribute('aria-expanded', 'false'); });
      g.classList.toggle('open', open);
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });
  document.addEventListener('click', function (e) {
    if (e.target.closest('.nav-grp')) return;
    $$('.nav-grp.open').forEach(function (x) { x.classList.remove('open'); x.querySelector('.nav-btn').setAttribute('aria-expanded', 'false'); });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    $$('.nav-grp.open').forEach(function (x) { x.classList.remove('open'); });
    if (nav && nav.classList.contains('open')) { nav.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); btn.focus(); }
  });

  // 휴대폰 아래 고정 단추: 첫 화면과 접수 창이 보일 때는 숨긴다
  var sticky = document.querySelector('.sticky-cta'), make = document.getElementById('make');
  if (sticky) {
    document.body.classList.add('has-sticky');
    if ('IntersectionObserver' in window) {
      var hero = document.querySelector('.hero, .page-head'), seen = { make: false, hero: true };
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (en) { seen[en.target === make ? 'make' : 'hero'] = en.isIntersecting; });
        sticky.classList.toggle('hide', seen.make || seen.hero);
        document.body.classList.toggle('sticky-on', !(seen.make || seen.hero));   // 아래 단추가 보이는 동안 머리글 단추는 쉰다
      }, { threshold: 0 });
      if (make) io.observe(make);
      if (hero) io.observe(hero);
    }
  }

  // 첫 화면: 휴대폰 사진 -> 사진소 사진 예시를 천천히 바꾸고, 단추로 고를 수 있다
  $$('[data-show]').forEach(function (show) {
    var groups = $$('[data-group]', show), tabs = $$('[data-i]', show), cur = 0, n = tabs.length, timer = null, hold = false;
    function go(i) {
      cur = (i + n) % n;
      groups.forEach(function (g) {
        Array.prototype.forEach.call(g.children, function (c, k) {
          var on = k === cur;
          c.classList.toggle('on', on);
          c.setAttribute('aria-hidden', on ? 'false' : 'true');
          if (c.tagName === 'A') c.setAttribute('tabindex', on ? '0' : '-1');
        });
      });
      tabs.forEach(function (t, k) { t.setAttribute('aria-pressed', k === cur ? 'true' : 'false'); });
    }
    if (!still && n > 1) timer = setInterval(function () { if (!hold && !document.hidden) go(cur + 1); }, 5200);
    show.addEventListener('mouseenter', function () { hold = true; });
    show.addEventListener('mouseleave', function () { hold = false; });
    show.addEventListener('focusin', function () { hold = true; });
    show.addEventListener('focusout', function () { hold = false; });
    tabs.forEach(function (t) { t.addEventListener('click', function () { clearInterval(timer); timer = null; go(Number(t.getAttribute('data-i'))); }); });
  });

  // 전후 비교: 막대를 밀어 비교. 처음 보일 때 한 번만 좌우로 살짝 움직여 쓰는 법을 보여 준다
  $$('[data-cmp]').forEach(function (el) {
    var r = el.querySelector('.cmp-range'), touched = false;
    function set(v) { el.style.setProperty('--pos', v + '%'); r.value = v; }
    r.addEventListener('input', function () { touched = true; set(Number(r.value)); });
    if (still || !('IntersectionObserver' in window)) return;
    var io2 = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) return;
      io2.disconnect();
      var t0 = null;
      function step(t) {
        if (touched) return;
        if (t0 === null) t0 = t;
        var k = Math.min(1, (t - t0) / 2200), v = 50 + 26 * Math.sin(k * Math.PI * 2) * (1 - k * 0.25);
        set(k >= 1 ? 50 : Math.round(v * 10) / 10);
        if (k < 1) requestAnimationFrame(step);
      }
      setTimeout(function () { requestAnimationFrame(step); }, 400);
    }, { threshold: 0.6 });
    io2.observe(el);
  });
})();
