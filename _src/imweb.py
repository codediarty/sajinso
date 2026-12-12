# -*- coding: utf-8 -*-
"""아임웹(성균관컨설팅) 사진소 결제 상품 자료: 가격대별 상품명, 요약, SEO, 상세 설명 HTML(products.json), 주문 안내 이미지(guide.png), 결제 완료 연결 코드
사용: python3 imweb.py [출력 폴더]   (기본 dist)"""
import os, sys, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import SERVICES, TIERS, SITE, OPERATOR, REVISIONS, REVISE_DAYS, KEEP_DAYS

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'dist'))
SHOPDIR = os.path.join(OUT, 'assets', 'img', 'shop')
os.makedirs(SHOPDIR, exist_ok=True)
E = lambda s: html.escape(str(s), quote=True)
F = "font-family:'Pretendard','Apple SD Gothic Neo','Malgun Gothic',sans-serif;"
INK, INK2, SAND, PAPER, MUTED = '#222222', '#47413B', '#B89B7B', '#F4EEE5', '#75695E'
IMG_V = '1212'


def won(n):
    return f'{n:,}원'


def h2(t):
    return f'<h3 style="margin:36px 0 12px;font-size:21px;line-height:1.45;font-weight:800;color:{INK};letter-spacing:-.03em;">{E(t)}</h3>'


def p(t, extra=''):
    return f'<p style="margin:0 0 10px;font-size:16px;line-height:1.75;color:{INK2};{extra}">{t}</p>'


def menus(price):
    out = [(s, '1장', s['hours']) for s in SERVICES if s['price1'] == price]
    out += [(s, '3장', s['hours3']) for s in SERVICES if s['price3'] == price]
    return out


def product(price):
    ms = menus(price)
    names = ', '.join(f"{s['name']} {n}" for s, n, _ in ms)
    hs = sorted({h for _, _, h in ms})
    hours = f'{hs[0]}시간' if len(hs) == 1 else f'{hs[0]}~{hs[-1]}시간'
    img = f'{SITE}/assets/img/shop/{price}.jpg?v={IMG_V}'
    rows = ''.join(f'<li style="margin:0 0 8px;"><b style="color:{INK};">{E(s["name"])} {n}</b>, 결제 확인 후 {h}시간 안에 · <a href="{SITE}/{s["id"]}/" style="color:{INK2};">자세히 보기</a></li>' for s, n, h in ms)
    steps = [
        ('사진소에서 사진 올리기', f'<a href="{SITE}/#make" style="color:{INK};font-weight:700;">사진소</a>에서 메뉴를 고르고 사진을 올린 뒤 분위기와 장수를 골라요. 함께 찍은 사진이 없어도 돼요.'),
        ('이 화면에서 결제', '이름과 이메일은 주문서에서 한 번만 적어요. 카드, 계좌이체, 간편결제를 쓸 수 있어요.'),
        ('자동 접수', '결제가 끝나면 사진소로 돌아가 올려 둔 사진이 주문번호와 함께 자동으로 접수되고, 접수 확인 메일이 가요.'),
        ('사람이 다듬어 완성', '생성형 AI로 장면을 만들고, 사람이 원본과 나란히 놓고 얼굴과 손, 옷을 확인해 다듬어요. 보정과 복원은 사람이 직접 한 곳씩 고쳐요.'),
        ('이메일로 받기', f'메뉴에 따라 결제 확인 후 {hours} 안에 주문서의 이메일로 보내 드려요. 받은 뒤 {REVISE_DAYS}일 안에 {REVISIONS}번 무료로 고쳐 드려요.'),
    ]
    step_html = ''.join(
        f'<li style="margin:0 0 14px;padding:16px 18px;background:{PAPER};border-radius:14px;list-style:none;">'
        f'<b style="display:block;font-size:16.5px;color:{INK};margin-bottom:4px;">{i + 1}. {E(a)}</b><span style="font-size:15.5px;line-height:1.7;color:{INK2};">{b}</span></li>'
        for i, (a, b) in enumerate(steps))
    notes = [
        ('가격', f'{won(price)}(부가세 포함). 사람 수와 관계없이 메뉴와 장수로만 정해요.'),
        ('전달', f'결제가 확인된 때부터 {hours} 안에 이메일로 보내 드려요. 가상계좌는 입금이 확인된 때부터 셉니다. 사진 상태 때문에 추가 사진이 필요하면 먼저 연락드려요.'),
        ('수정', f'받은 날부터 {REVISE_DAYS}일 안에 {REVISIONS}번 무료로 고쳐 드려요. 받은 메일에 답장으로 고칠 곳을 적어 주세요.'),
        ('환불', f'제작 시작 전에는 전액, 제작 시작 후 전달 전에는 결제 금액의 50%를 환불해 드리고, 결과물을 보낸 뒤에는 환불되지 않아요. 고객 사진과 요청에 맞춰 개별 제작하는 용역이라 「전자상거래법」 제17조 제2항 제5호에 따라 청약철회가 제한돼요(<a href="{SITE}/refund/" style="color:{INK2};">환불 정책</a>).'),
        ('결과물', '생성형 AI로 장면을 만들고 사람이 보정한 이미지예요(보정, 복원은 사람이 보정한 이미지). 파일 정보에 AI 생성 표시가 들어가요. 개인 소장, SNS, 선물, 인화, 청첩장, 이력서에 자유롭게 쓰실 수 있어요.'),
        ('사진 보호', f'보내 주신 사진은 제작에만 쓰고 결과물을 보낸 뒤 {KEEP_DAYS}일이 지나면 지워요. 동의 없이 예시나 광고에 쓰지 않아요(<a href="{SITE}/privacy/" style="color:{INK2};">개인정보처리방침</a>). 본인과 가족, 동의를 받은 분의 사진만 올려 주세요.'),
    ]
    note_html = ''.join(f'<li style="margin:0 0 10px;"><b style="color:{INK};">{E(a)}:</b> {b}</li>' for a, b in notes)
    body = (
        f'<div style="max-width:780px;margin:0 auto;padding:8px 4px 28px;{F}font-size:16px;line-height:1.75;color:{INK2};word-break:keep-all;">'
        f'<img src="{img}" alt="사진소 맞춤 사진 제작 {won(price)}: {E(names)}" style="display:block;width:100%;max-width:560px;height:auto;margin:0 auto 30px;border-radius:20px;">'
        f'<h2 style="margin:0 0 12px;font-size:27px;line-height:1.4;font-weight:800;color:{INK};letter-spacing:-.035em;">사진관에 가지 않아도, 특별한 한 장</h2>'
        + p(f'사진소에서 고른 사진 제작을 결제하는 상품이에요. 이 상품({won(price)})으로 맡길 수 있는 메뉴는 아래와 같아요.')
        + f'<ul style="margin:6px 0 0;padding-left:20px;font-size:16px;line-height:1.7;color:{INK2};">{rows}</ul>'
        + h2('이렇게 진행돼요')
        + f'<ol style="margin:0;padding:0;">{step_html}</ol>'
        + f'<div style="margin:26px 0 0;padding:20px 22px;background:{INK};border-radius:16px;color:#F4EEE5;">'
          f'<b style="display:block;font-size:17px;color:{SAND};margin-bottom:6px;">사진을 아직 올리지 않았다면</b>'
          f'<span style="font-size:15.5px;line-height:1.7;">먼저 <a href="{SITE}/#make" style="color:#fff;font-weight:700;">사진소에서 사진 올리기</a>를 눌러 메뉴와 사진을 골라 주세요. 이 화면에서 바로 결제했다면 결제 뒤 <a href="{SITE}/order/" style="color:#fff;font-weight:700;">사진소 접수 화면</a>에서 주문번호와 사진을 보내 주시면 돼요.</span></div>'
        + h2('알아 두세요')
        + f'<ul style="margin:0;padding-left:20px;font-size:15.5px;line-height:1.75;color:{INK2};">{note_html}</ul>'
        + p('결제하면 사진소 <a href="' + SITE + '/terms/" style="color:' + INK2 + ';">이용약관</a>과 환불 정책에 동의한 것으로 봅니다.', 'margin-top:14px;font-size:14.5px;')
        + h2('결제 페이지가 성균관컨설팅인 까닭')
        + p(f'사진소 SAJINSO({SITE.replace("https://", "")})는 {OPERATOR["name"]}이 운영하는 온라인 사진관이에요. 결제, 영수증, 카드 명세서에는 {OPERATOR["name"]} 이름이 표시돼요.')
        + p(f'{OPERATOR["name"]} | 사업자등록번호 {OPERATOR["bizNo"]} | 통신판매업 신고 {OPERATOR["mailOrderNo"].replace(" ", "")} | {OPERATOR["email"]}', f'font-size:13.5px;color:{MUTED};')
        + '</div>')
    summary = f'사진소 맞춤 사진 제작 | {won(price)} | {names} | 사람이 직접 보정 | 결제 후 {hours} 안에 이메일 전달 | 무료 수정 {REVISIONS}회'
    seo_title = f'사진소 맞춤 사진 제작 {won(price)} | ' + ', '.join(dict.fromkeys(s['name'] for s, _, _ in ms))
    seo_desc = f'사진소에서 고른 {names} 제작을 결제하는 상품이에요. 사진을 올리고 결제하면 자동으로 접수되고, 사람이 다듬어 {hours} 안에 이메일로 보내 드려요. 무료 수정 {REVISIONS}회.'
    return {'id': str(price), 'idx': TIERS[price], 'name': f'[사진소] 맞춤 사진 제작 {won(price)}', 'price': price, 'brand': '사진소',
            'summary': summary, 'seoTitle': seo_title, 'seoDesc': seo_desc, 'img': f'{SITE}/assets/img/shop/{price}.jpg', 'guide': f'{SITE}/assets/img/shop/guide.png', 'html': body}


GUIDE_HTML = '''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:P;src:url(file://%(font)s/Pretendard-Regular.otf);font-weight:400}
@font-face{font-family:P;src:url(file://%(font)s/Pretendard-SemiBold.otf);font-weight:600}
@font-face{font-family:P;src:url(file://%(font)s/Pretendard-ExtraBold.otf);font-weight:800}
*{box-sizing:border-box}body{margin:0;width:1080px;background:#F4EEE5;font-family:P;color:#222;word-break:keep-all}
.w{padding:80px 84px 70px}
.logo{display:flex;align-items:center;gap:16px;font-weight:800;font-size:38px;letter-spacing:-1px}.logo small{font-size:20px;letter-spacing:4px;color:#75695E;font-weight:600}
h1{font-weight:800;font-size:64px;line-height:1.28;margin:64px 0 22px;letter-spacing:-2px}
.sub{font-size:26px;color:#75695E;margin:0 0 44px}
.c{display:flex;gap:28px;background:#fff;border-radius:26px;padding:32px 34px;margin-bottom:20px}
.n{flex:none;width:68px;height:68px;border-radius:50%%;background:#222;color:#F7F3ED;display:grid;place-items:center;font-weight:800;font-size:30px}
.c b{display:block;font-size:31px;font-weight:800;margin:4px 0 8px}.c span{font-size:24px;line-height:1.6;color:#47413B}
.box{background:#222;color:#E9E1D6;border-radius:26px;padding:34px 36px;margin-top:30px;font-size:24px;line-height:1.65}
.box b{display:block;color:#B89B7B;font-size:28px;margin-bottom:8px}
.f{font-size:20px;color:#75695E;margin-top:30px}
</style></head><body><div class="w">
<div class="logo">%(mark)s 사진소 <small>SAJINSO</small></div>
<h1>결제해 주셔서 고마워요.<br>이렇게 진행돼요</h1>
<p class="sub">이 파일은 주문 안내예요. 완성 사진은 결제할 때 적은 이메일로 보내 드려요.</p>
<div class="c"><div class="n">1</div><div><b>결제 완료</b><span>결제를 마치면 사진소 접수 화면으로 자동으로 돌아가요.</span></div></div>
<div class="c"><div class="n">2</div><div><b>사진 자동 접수</b><span>결제 전에 올려 둔 사진과 메뉴, 요청사항이 주문번호와 함께 접수돼요. 다른 기기에서 결제했다면 접수 화면에서 사진을 한 번 더 올려 주세요.</span></div></div>
<div class="c"><div class="n">3</div><div><b>접수 확인 메일</b><span>결제할 때 적은 이메일로 접수 확인 메일이 가요. 더 보낼 사진은 그 메일에 답장으로 보내 주세요.</span></div></div>
<div class="c"><div class="n">4</div><div><b>사람이 다듬어 완성</b><span>장면을 만들고, 얼굴과 손, 옷을 사람이 원본 사진과 나란히 놓고 확인해 다듬어요.</span></div></div>
<div class="c"><div class="n">5</div><div><b>이메일로 받기</b><span>증명사진과 사진 보정은 24시간, 나머지는 48시간 안에 받아요(3장은 하루 더). 받은 뒤 7일 안에 1번 무료로 고쳐 드려요.</span></div></div>
<div class="box"><b>사진을 아직 보내지 않았다면</b>%(site)s/order 에서 주문번호와 사진을 보내 주세요. 문의는 contact@skkc.co.kr</div>
<p class="f">사진소 SAJINSO는 성균관컨설팅이 운영합니다</p>
</div></body></html>'''


def guide_png():
    from playwright.sync_api import sync_playwright
    mark = open(os.path.join(OUT, 'assets', 'img', 'icons', 'mark.svg'), encoding='utf-8').read().replace('<svg ', '<svg width="64" height="64" ')
    page = GUIDE_HTML % {'font': os.path.join(ROOT, 'fonts'), 'mark': mark, 'site': SITE.replace('https://', '')}
    tmp = os.path.join(ROOT, '.guide.html')
    open(tmp, 'w', encoding='utf-8').write(page)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': 1080, 'height': 1000})
        pg.goto('file://' + tmp)
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(SHOPDIR, 'guide.png'), full_page=True)
        b.close()
    os.remove(tmp)


RETURN_JS = '''<script>
/* 사진소(SAJINSO): 사진소 상품을 결제하면 결제 완료 화면에서 사진소 접수 화면(/order/)으로 돌려보낸다. 다른 상품 결제에는 아무 일도 하지 않는다. 2026.12.12 추가 */
(function () {
  var MAP = %(map)s, KEY = 'sajinso_pay', SITE = '%(site)s';
  function q(k) { try { return new URLSearchParams(location.search).get(k) || ''; } catch (e) { return ''; } }
  function read() { try { return JSON.parse(sessionStorage.getItem(KEY) || 'null'); } catch (e) { return null; } }
  function start() {
    var path = location.pathname;
    if (path.indexOf('/shop_payment_complete') === 0) {
      var o = read(), code = q('order_code'), no = q('order_no');
      if (!o || Date.now() - o.t > 6 * 3600 * 1000) return;
      if (!((code && o.code === code) || (!code && no && o.no === no))) return;
      try { sessionStorage.removeItem(KEY); } catch (e) {}
      var oc = code || o.code || '', url = SITE + '/order/?no=' + encodeURIComponent(no || o.no || '') + '&p=' + o.p + (oc ? '&c=' + encodeURIComponent(oc) : '') + '&from=pay', waited = 0;
      var t = setInterval(function () {
        waited += 300;
        var txt = document.body ? document.body.innerText : '', ready = /주문번호|결제 ?금액|결제 ?완료|주문 ?완료/.test(txt);
        if (!ready && waited < 6000) return;
        clearInterval(t);
        var deposit = /가상계좌|입금 ?계좌|입금 ?기한|무통장/.test(txt);
        var bar = document.createElement('div');
        bar.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:2147483000;display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:center;padding:16px 20px calc(16px + env(safe-area-inset-bottom));background:#222222;color:#F4EEE5;font:600 15px/1.5 Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;box-shadow:0 -10px 30px rgba(34,34,34,.25)';
        bar.innerHTML = '<span>' + (deposit ? '입금 계좌를 확인한 뒤 사진소에서 사진을 접수해 두세요. 입금이 확인되면 바로 작업을 시작해요.' : '결제가 끝났어요. 올려 두신 사진을 사진소에서 접수합니다.') + '</span><a href="' + url + '" style="padding:10px 18px;border-radius:10px;background:#F7F3ED;color:#222222;font-weight:800;text-decoration:none">사진소에서 사진 접수하기</a>';
        document.body.appendChild(bar);
        if (!deposit) setTimeout(function () { location.replace(url); }, 1500);
      }, 300);
      return;
    }
    if (path.indexOf('/shop_payment') === 0) {
      var tries = 0, timer = setInterval(function () {
        var links = document.querySelectorAll('a[href*="shop_view/?idx="]'), p = '';
        for (var i = 0; i < links.length; i++) { var m = (links[i].getAttribute('href') || '').match(/idx=(\\d+)/); if (m && MAP[m[1]]) { p = MAP[m[1]]; break; } }
        if (p) { clearInterval(timer); try { sessionStorage.setItem(KEY, JSON.stringify({ p: p, code: q('order_code'), no: q('order_no'), t: Date.now() })); } catch (e) {} }
        else if (++tries > 40) clearInterval(timer);
      }, 250);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
</script>'''


if __name__ == '__main__':
    prods = [product(pr) for pr in TIERS]
    json.dump(prods, open(os.path.join(SHOPDIR, 'products.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    mp = json.dumps({v: 'sj-' + str(k) for k, v in TIERS.items() if v})
    open(os.path.join(SHOPDIR, 'imweb-return.txt'), 'w', encoding='utf-8').write(RETURN_JS % {'map': mp, 'site': SITE})
    guide_png()
    print('imweb ->', SHOPDIR, [x['name'] for x in prods])
