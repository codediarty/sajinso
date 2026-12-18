# -*- coding: utf-8 -*-
"""사진소(SAJINSO) 정적 사이트 빌드
사용: python3 build.py [출력 폴더]   (기본 dist. 이미지는 img.py 가 같은 폴더에 만든다)"""
import os, json, sys, json, hashlib, html, shutil
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import *  # noqa
from pages import HOME_FAQ, FAQ_GROUPS, GUIDE_STEPS, GUIDE_TIPS, BABY_VS, BABY_FAQ, BABY_TIPS

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'dist'))
TODAY = date.today().isoformat()
E = lambda s: html.escape(str(s), quote=True)
PAGES_OUT = []


def u(path=''):
    return BASE + path


def au(path=''):
    return SITE + path


def won(n):
    return f'{n:,}원'


def jd(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


VER = {}


def asset(path):
    full = os.path.join(OUT, path.lstrip('/'))
    if path not in VER and os.path.exists(full):
        VER[path] = hashlib.md5(open(full, 'rb').read()).hexdigest()[:8]
    return u(path) + ('?v=' + VER[path] if path in VER else '')


def hrs(h):
    return f'{h}시간'


MARK = ('<svg viewBox="0 0 48 48" aria-hidden="true" focusable="false"><rect width="48" height="48" rx="11" fill="#222"/>'
        '<rect x="18" y="11" width="12" height="7" rx="2" fill="#F7F3ED"/><rect x="9" y="15" width="30" height="22" rx="4.5" fill="#F7F3ED"/>'
        '<circle cx="24" cy="26" r="7.4" fill="#222"/><circle cx="24" cy="26" r="3.5" fill="#B89B7B"/><circle cx="33.6" cy="19.6" r="1.7" fill="#222"/></svg>')
I_MENU = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
I_DOWN = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
I_ARROW = '<svg class="show-arrow" viewBox="0 0 64 40" aria-hidden="true"><path d="M4 30C16 8 40 4 56 16" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/><path d="M47 10l10 6-9 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'

ORG = {'@type': 'Organization', '@id': au('/#org'), 'name': '사진소', 'alternateName': ['SAJINSO', '사진소 SAJINSO', '사진소 온라인 사진관'], 'url': au('/'),
       'logo': au('/assets/img/icons/icon-512.png'), 'email': OPERATOR['email'], 'slogan': TAGLINE,
       'parentOrganization': {'@type': 'Organization', 'name': OPERATOR['name'], 'url': OPERATOR['url']}}
WEBSITE = {'@type': 'WebSite', '@id': au('/#website'), 'url': au('/'), 'name': '사진소 SAJINSO', 'alternateName': ['사진소', 'SAJINSO'], 'inLanguage': 'ko-KR', 'publisher': {'@id': au('/#org')}}


def svc_url(s):
    return u('/' + s['id'] + '/')


def offers(s):
    return [{'@type': 'Offer', 'name': f"{s['name']} {n}", 'price': p, 'priceCurrency': 'KRW', 'availability': 'https://schema.org/InStock',
             'url': (SHOP + TIERS[p]) if TIERS.get(p) else au('/' + s['id'] + '/'), 'seller': {'@id': au('/#org')}} for n, p in (('1장', s['price1']), ('3장', s['price3']))]


def faq_ld(faq):
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}


def crumb_ld(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': au(p)} for i, (n, p) in enumerate(items)]}


def head(m):
    canon = au(m['path'])
    og = au('/assets/img/og/' + m.get('og', 'home') + '.jpg')
    graph = [ORG, WEBSITE, {'@type': 'WebPage', '@id': canon + '#page', 'url': canon, 'name': m['title'], 'description': m['desc'], 'isPartOf': {'@id': au('/#website')},
                            'inLanguage': 'ko-KR', 'primaryImageOfPage': {'@type': 'ImageObject', 'url': og}, 'datePublished': LAUNCH, 'dateModified': TODAY}] + m.get('ld', [])
    robots = 'noindex,follow' if m.get('noindex') else 'index,follow,max-image-preview:large,max-snippet:-1'
    pre = ''.join(f'<link rel="preload" as="image" href="{E(x[0])}" imagesrcset="{E(x[1])}" imagesizes="{E(x[2])}" fetchpriority="high">\n' for x in m.get('preload', []))
    kw = f'<meta name="keywords" content="{E(m["kw"])}">\n' if m.get('kw') else ''
    nv = f'<meta name="naver-site-verification" content="{NAVER_VERIFY}">\n' if NAVER_VERIFY else ''
    return f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(m['title'])}</title>
<meta name="description" content="{E(m['desc'])}">
{kw}<link rel="canonical" href="{canon}">
<meta name="robots" content="{robots}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="사진소 SAJINSO">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{E(m.get('ogtitle', m['title']))}">
<meta property="og:description" content="{E(m['desc'])}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{E(m.get('ogtitle', m['title']))}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(m.get('ogtitle', m['title']))}">
<meta name="twitter:description" content="{E(m['desc'])}">
<meta name="twitter:image" content="{og}">
<meta name="theme-color" content="#F7F3ED">
<meta name="application-name" content="사진소">
<meta name="format-detection" content="telephone=no">
{nv}<link rel="icon" href="{u('/favicon.ico')}" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="{u('/assets/img/icons/mark.svg')}">
<link rel="apple-touch-icon" href="{u('/assets/img/icons/apple-touch-icon.png')}">
<link rel="manifest" href="{u('/site.webmanifest')}">
{pre}<link rel="stylesheet" href="{u('/assets/fonts/pretendard/pretendardvariable-dynamic-subset.css')}">
<link rel="stylesheet" href="{asset('/assets/css/site.css')}">
<script type="application/ld+json">{jd({'@context': 'https://schema.org', '@graph': graph})}</script>
</head>
'''


def header(cur=''):
    groups = []
    for cid, cname in CATS:
        items = ''.join(f'<li><a href="{svc_url(s)}"' + (' aria-current="page"' if s['id'] == cur else '') + f'><span>{E(s["name"])}</span><b>{won(s["price1"])}</b></a></li>'
                        for s in SERVICES if s['cat'] == cid)
        on = any(s['id'] == cur and s['cat'] == cid for s in SERVICES)
        if cid == 'baby':   # 주력: 50일, 100일, 돌을 한곳에 모은 화면
            items = f'<li class="all"><a href="{u("/baby/")}"' + (' aria-current="page"' if cur == 'baby' else '') + '><span>아기 성장 사진 한눈에</span><b>50일·100일·돌</b></a></li>' + items
            on = on or cur == 'baby'
        groups.append(f'<div class="nav-grp{" on" if on else ""}"><button type="button" class="nav-btn" aria-expanded="false">{E(cname)}{I_DOWN}</button><ul class="nav-drop">{items}</ul></div>')
    guide = ' aria-current="page"' if cur == 'guide' else ''
    return f'''<body>
<a class="skip" href="#main">본문 바로가기</a>
<header class="top"><div class="wrap">
<a class="logo" href="{u('/')}" aria-label="사진소 처음 화면">{MARK}<span class="ko">사진소</span><span class="en">SAJINSO</span></a>
<nav class="nav" id="nav" aria-label="메뉴">{''.join(groups)}<a class="nav-link" href="{u('/guide/')}"{guide}>이용안내</a></nav>
<a class="btn btn-ink top-cta" href="{u('/#make') if cur != 'home' else '#make'}">내 사진 만들기</a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav" aria-label="메뉴 열기">{I_MENU}</button>
</div></header>
<main id="main">
'''


def footer(scripts=(), sticky=False, href='#make'):
    o = OPERATOR
    hub = lambda cid: f'<li><a href="{u("/baby/")}">아기 성장 사진</a></li>' if cid == 'baby' else ''
    cols = ''.join(f'<div><h2>{E(cname)}</h2><ul>' + hub(cid) + ''.join(f'<li><a href="{svc_url(s)}">{E(s["name"])}</a></li>' for s in SERVICES if s['cat'] == cid) + '</ul></div>' for cid, cname in CATS)
    js = ''.join(f'<script src="{asset("/assets/js/" + s)}" defer></script>\n' for s in ('config.js', 'store.js', 'site.js') + tuple(scripts))
    st = f'<a class="btn btn-ink btn-lg sticky-cta" href="{href}">내 사진 만들기</a>\n' if sticky else ''
    return f'''</main>
{st}<footer class="foot"><div class="wrap">
<div class="foot-top">
<div class="foot-brand"><a class="logo" href="{u('/')}">{MARK}<span class="ko">사진소</span><span class="en">SAJINSO</span></a>
<p class="tagline">{TAGLINE}</p>
<p>휴대폰 사진으로 만드는 온라인 사진관. 생성형 AI로 장면을 만들고 사람이 끝까지 다듬어요.</p>
<p class="pet">반려동물과 함께하는 사진은 <a href="{PETFLIX}/" rel="noopener">펫플릭스</a>에서 맡아요.</p></div>
<div class="foot-cols">{cols}<div><h2>안내</h2><ul><li><a href="{u('/menu/')}">메뉴와 가격</a></li><li><a href="{u('/guide/')}">이용안내</a></li><li><a href="{u('/faq/')}">자주 묻는 질문</a></li><li><a href="{u('/order/')}">접수 확인</a></li><li><a href="{u('/terms/')}">이용약관</a></li><li><a href="{u('/privacy/')}"><b>개인정보처리방침</b></a></li><li><a href="{u('/refund/')}">환불 정책</a></li></ul></div></div>
</div>
<p class="biz">사진소 SAJINSO는 {o['name']}이 운영해요. 상호 {o['name']} | 대표 {o['ceo']} | 사업자등록번호 {o['bizNo']} | 통신판매업 신고 {o['mailOrderNo']}<br>주소 {o['address']} | 이메일 <a href="mailto:{o['email']}">{o['email']}</a> | <a href="{o['chat']}" rel="noopener">채팅 상담</a><br>결과물은 생성형 AI로 만들고 사람이 보정한 이미지예요. 예시 사진도 생성형 AI로 만든 이미지예요. © 2026 사진소</p>
</div></footer>
{js}</body>
</html>
'''


def write(path, content):
    full = os.path.join(OUT, path.lstrip('/'), 'index.html') if path.endswith('/') else os.path.join(OUT, path.lstrip('/'))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f:
        f.write(content)
    PAGES_OUT.append(path)


# ---------------------------------------------------------------- 조각
def ex_img(key, alt, sizes='(max-width:700px) 46vw, 270px', eager=False, big=False):
    w = (560, 800) if big else (360, 560)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="{u(f"/assets/img/ex/{key}-{w[0]}.webp")}" srcset="{u(f"/assets/img/ex/{key}-{w[0]}.webp")} {w[0]}w, {u(f"/assets/img/ex/{key}-{w[1]}.webp")} {w[1]}w" '
            f'sizes="{sizes}" width="{w[0]}" height="{w[0] * 5 // 4}" alt="{E(alt)}" {load} decoding="async">')


def ex_alt(s):
    return f"{s['name']} 예시: {s['styles'][0][1]}, {s['styles'][0][2]}"


SET = {x[0]: x for x in SETS}
SHOW_SIZES = '(max-width:900px) 92vw, 520px'


POS = json.load(open(os.path.join(ROOT, 'img-src', 'flat', 'pos.json')))


def show(sets, autoplay=True):
    """실사 장면: 테이블 위 휴대폰(원래 사진)과 인화한 사진(사진소가 만든 사진, 같은 사람). 여러 세트면 단추로 바꾼다"""
    scenes, caps, tabs = [], [], []
    for i, sid in enumerate(sets):
        _id, label, svc, alt_b, alt_a = SET[sid]
        s = SERVICE[svc]
        pb, pa = POS[sid]['b'], POS[sid]['a']
        cls = ' class="scene on"' if i == 0 else ' class="scene" aria-hidden="true"'
        load = 'fetchpriority="high"' if i == 0 else 'loading="lazy"'
        f = {w: u(f'/assets/img/flat/{sid}-{w}.webp') for w in (560, 800, 1080)}
        tb = 'top' if pb[1] < 93 else 'bottom'
        scenes.append(f'<figure{cls}><img src="{f[800]}" srcset="{f[560]} 560w, {f[800]} 800w, {f[1080]} 1080w" sizes="{SHOW_SIZES}" width="800" height="1000" '
                      f'alt="휴대폰 속 {E(alt_b)}과, 그 사진으로 만든 {E(alt_a)} 인화 예시" {load} decoding="async">'
                      f'<span class="tag" style="left:{pb[0]}%;{tb}:{pb[1] if tb == "top" else 3}%" aria-hidden="true">휴대폰에 있던 사진</span>'
                      f'<span class="tag dark" style="left:{pa[0]}%;top:{min(pa[1], 92)}%" aria-hidden="true">사진소가 만든 사진</span></figure>')
        caps.append(f'<a{" class=\"on\"" if i == 0 else ""} href="{svc_url(s)}" tabindex="{0 if i == 0 else -1}">{E(s["name"])} <span>1장 {won(s["price1"])}</span></a>')
        tabs.append(f'<button type="button" data-i="{i}" aria-pressed="{"true" if i == 0 else "false"}">{E(label)}</button>')
    tabs_html = f'<div class="show-tabs" role="group" aria-label="예시 고르기">{"".join(tabs)}</div>' if len(sets) > 1 else ''
    return f'''<div class="show"{' data-show' if len(sets) > 1 and autoplay else ''}>
<div class="show-stage" data-group>{''.join(scenes)}</div>
<p class="show-cap" data-group>{''.join(caps)}</p>
{tabs_html}<p class="show-note">예시 사진은 생성형 AI로 만든 이미지예요. 실제 사진은 보내 주신 사진으로 만들어요.</p>
</div>'''


def compare(kind, ratio, before='보정 전', after='보정 후', alt_b='', alt_a='', eager=False):
    w = 720
    h = w * ratio[1] // ratio[0]
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    b480, b720 = u(f'/assets/img/cmp/{kind}-b-480.webp'), u(f'/assets/img/cmp/{kind}-b-720.webp')
    a480, a720 = u(f'/assets/img/cmp/{kind}-a-480.webp'), u(f'/assets/img/cmp/{kind}-a-720.webp')
    return f'''<figure class="cmp-fig"><div class="cmp" data-cmp style="--pos:50%;aspect-ratio:{ratio[0]}/{ratio[1]}">
<img class="cmp-b" src="{b480}" srcset="{b480} 480w, {b720} 720w" sizes="(max-width:900px) 86vw, 440px" width="{w}" height="{h}" alt="{E(alt_b)}" {load} decoding="async">
<img class="cmp-a" src="{a480}" srcset="{a480} 480w, {a720} 720w" sizes="(max-width:900px) 86vw, 440px" width="{w}" height="{h}" alt="{E(alt_a)}" {load} decoding="async">
<span class="cmp-tag b">{E(before)}</span><span class="cmp-tag a">{E(after)}</span><span class="cmp-line" aria-hidden="true"></span>
<input class="cmp-range" type="range" min="0" max="100" value="50" aria-label="{E(before)}과 {E(after)} 비교: 밀어서 보기"></div>
<figcaption>가운데 막대를 밀어 {E(before)}과 {E(after)}을 비교해 보세요. 예시 이미지예요.</figcaption>
</figure>'''


def card(s, sizes='(max-width:700px) 46vw, (max-width:1000px) 30vw, 270px'):
    badge = '<span class="badge">대표 메뉴</span>' if s['id'] in FLAGSHIP else '<span class="badge">많이 찾아요</span>' if s.get('best') else ''
    return (f'<li class="card">{badge}<a href="{svc_url(s)}"><figure class="print">{ex_img(s["ex"], ex_alt(s), sizes)}</figure>'
            f'<span class="card-name">{E(s["name"])}</span><span class="card-sub">{E(s["sub"])}</span><span class="card-price">1장 <b>{won(s["price1"])}</b></span></a></li>')


REP = '<i class="rep">대표</i>'


def board():
    """메뉴판: 사진관 벽에 걸린 가격표처럼"""
    cols = []
    for cid, cname in CATS:
        rows = ''.join(f'<li><a href="{svc_url(s)}"><span class="nm">{E(s["name"])}{REP if s["id"] in FLAGSHIP else ""}</span><span class="dots" aria-hidden="true"></span>'
                       f'<span class="pr">{won(s["price1"])}</span><span class="pr3">3장 {won(s["price3"])}</span></a></li>' for s in SERVICES if s['cat'] == cid)
        cols.append(f'<div class="board-col"><h3>{E(cname)}</h3><ul>{rows}</ul></div>')
    return f'<div class="board">{"".join(cols)}</div>'


def grow(cur=''):
    """주력 메뉴(50일, 100일, 돌). 실제로 시간 순서라 순서 목록으로 두고 선과 점으로 잇는다. cur: 지금 보고 있는 메뉴"""
    sizes = '(max-width:700px) 30vw, (max-width:1000px) 30vw, 340px'
    out = []
    for sid in FLAGSHIP:
        s = SERVICE[sid]
        when, line = GROW[sid]
        f = lambda w: u(f'/assets/img/ex/{s["ex"]}-{w}.webp')
        img = (f'<img src="{f(560)}" srcset="{f(360)} 360w, {f(560)} 560w, {f(800)} 800w" sizes="{sizes}" width="560" height="700" '
               f'alt="{E(ex_alt(s))}" loading="lazy" decoding="async">')
        body = (f'<figure class="print">{img}</figure><div class="grow-body"><h3>{E(s["name"])}</h3><p class="grow-line">{E(line)}</p>'
                f'<p class="grow-sty">{E(", ".join(n for _, n, _ in s["styles"]))}</p>'
                f'<p class="grow-price">1장 <b>{won(s["price1"])}</b><span>3장 {won(s["price3"])}</span></p>')
        if sid == cur:
            out.append(f'<li class="grow-item here"><p class="grow-when">{E(when)}</p><div class="grow-link" aria-current="page">{body}<p class="grow-here">지금 보고 있는 사진</p></div></div></li>')
        else:
            out.append(f'<li class="grow-item"><p class="grow-when">{E(when)}</p><a class="grow-link" href="{svc_url(s)}">{body}</div></a></li>')
    return '<ol class="grow">' + ''.join(out) + '</ol>'


def faq_html(faq):
    return '<div class="faq">' + ''.join(f'<details><summary>{E(q)}</summary><div class="a"><p>{E(a)}</p></div></details>' for q, a in faq) + '</div>'


def band(title, text, href='#make', label='내 사진 만들기'):
    return f'<section class="sec tight"><div class="wrap"><div class="band"><div><h2>{E(title)}</h2><p>{E(text)}</p></div><a class="btn btn-paper btn-lg" href="{href}">{E(label)}</a></div></div></section>\n'


def steps():
    items = [('사진 올리기', '휴대폰에 있는 사진을 올려요. 함께 찍은 사진이 없어도 돼요.'),
             ('분위기와 장수', '원하는 분위기와 1장, 3장을 골라요. 바라는 모습은 요청사항에 적어요.'),
             ('결제하면 접수 끝', '결제를 마치면 올려 둔 사진이 자동으로 접수되고 확인 메일이 가요.'),
             ('이메일로 받기', '사람이 원본과 비교해 다듬은 고해상도 사진을 이틀 안에 받아요.')]
    return '<ol class="steps">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in items) + '</ol>'


def maker(svc='baby100', pack='one', title='사진 접수', lead='사진을 올리고 결제하면 접수가 끝나요. 이름과 이메일은 결제 화면에서 한 번만 적으면 돼요.'):
    s = SERVICE[svc]
    groups = ''.join(f'<div class="svc-grp"><span class="grp">{E(cname)}</span><div class="pills">' +
                     ''.join(f'<label class="pill"><input type="radio" name="svc" value="{x["id"]}"' + (' checked' if x['id'] == svc else '') + f'><span>{E(x["name"])}</span></label>'
                             for x in SERVICES if x['cat'] == cid) + '</div></div>' for cid, cname in CATS)
    styles = ''.join(f'<label class="style"><input type="radio" name="style" value="{k}"' + (' checked' if i == 0 else '') + f'><span><b>{E(n)}</b><small>{E(d)}</small></span></label>'
                     for i, (k, n, d) in enumerate(s['styles']))
    chips = ''.join(f'<button type="button" data-chip="{E(c)}">{E(c)}</button>' for c in s['chips'])
    lab, hint, mx = s['photo']
    pk = lambda pid, n, p, h: (f'<label class="pack"><input type="radio" name="pack" value="{pid}"' + (' checked' if pid == pack else '') +
                               f'><span class="box"><b>{n}</b><em data-price="{pid}">{won(p)}</em><small data-hours="{pid}">{hrs(h)} 안에</small></span></label>')
    return f'''<section class="sec make" id="make" aria-labelledby="makeT"><div class="wrap">
<form class="slip" id="maker" data-svc="{svc}" data-pack="{pack}" novalidate>
<div class="slip-head"><h2 id="makeT">{E(title)}</h2><p>{E(lead)}</p></div>
<fieldset class="slip-row"><legend>무엇을 만들까요</legend><div class="svc-pick">{groups}</div></fieldset>
<div class="slip-row" id="upRow">
<div class="row-h"><h3 id="upH">{E(lab)} 올리기</h3><span class="count" id="upCount">0/{mx}</span></div>
<div class="drop" id="upDrop"><input type="file" id="upInput" accept="image/*,.heic,.heif" multiple hidden><ul class="thumbs" id="upThumbs"></ul>
<button type="button" class="add" id="upAdd">사진 고르기</button><p class="hint" id="upHint">{E(hint)}</p></div>
</div>
<fieldset class="slip-row"><legend>분위기</legend><div class="styles" id="styleBox">{styles}</div></fieldset>
<fieldset class="slip-row"><legend>장수</legend><div class="packs">{pk('one', '1장', s['price1'], s['hours'])}{pk('three', '3장', s['price3'], s['hours3'])}</div><p class="hint" id="packHint">3장은 같은 분위기에서 자세와 구도를 바꿔 만들어요.</p></fieldset>
<div class="slip-row"><label class="row-h" for="mkReq"><h3>요청사항 <small>선택</small></h3></label>
<textarea id="mkReq" rows="3" maxlength="2000" placeholder="{E(s['ph'])}"></textarea>
<div class="chips" id="chipBox">{chips}</div></div>
<div class="slip-foot">
<div class="total"><span id="sumLine">{E(s['name'])} 1장, {hrs(s['hours'])} 안에 이메일로</span><strong id="sumPrice">{won(s['price1'])}</strong></div>
<p class="err" id="mkErr" role="alert" hidden></p>
<button class="btn btn-ink btn-lg btn-block" id="mkPay" type="submit">{won(s['price1'])} 결제하고 접수하기</button>
<p class="fine">결제는 운영사 {OPERATOR['name']}의 결제 화면(아임웹)에서 해요. 결제를 마치면 올려 둔 사진이 자동으로 접수돼요. 본인, 가족 또는 사용 동의를 받은 분의 사진만 올려 주세요.</p>
</div>
</form></div></section>
'''


def facts(s):
    return (f'<ul class="facts"><li>1장 <b>{won(s["price1"])}</b></li><li><b>{hrs(s["hours"])}</b> 안에 이메일로</li>'
            f'<li>무료 수정 <b>{REVISIONS}회</b></li></ul>')


# ---------------------------------------------------------------- 첫 화면
def home():
    popular = ['family', 'profile', 'id-photo', 'couple', 'wedding', 'newborn', 'extended-family', 'restore']   # 주력(50일, 100일, 돌)은 바로 위 묶음에서 따로 보여 준다
    cards = ''.join(card(SERVICE[k]) for k in popular)
    items = [{'@type': 'ListItem', 'position': i + 1, 'name': s['name'], 'url': au('/' + s['id'] + '/')} for i, s in enumerate(SERVICES)]
    ld = [{'@type': 'ItemList', 'name': '사진소 메뉴', 'itemListElement': items}, faq_ld(HOME_FAQ),
          {'@type': 'Service', '@id': au('/#service'), 'name': '사진소 온라인 사진관', 'serviceType': '사진 제작, 사진 합성, 사진 보정, 사진 복원', 'provider': {'@id': au('/#org')},
           'areaServed': {'@type': 'Country', 'name': '대한민국'}, 'description': '휴대폰으로 찍은 사진을 받아 아기 50일·100일·돌사진, 가족사진, 증명·프로필, 커플·웨딩사진으로 만들고 보정, 복원해 이메일로 보내는 온라인 사진관',
           'image': au('/assets/img/flat/baby100-1080.webp'),
           'offers': {'@type': 'AggregateOffer', 'priceCurrency': 'KRW', 'lowPrice': min(s['price1'] for s in SERVICES), 'highPrice': max(s['price3'] for s in SERVICES), 'offerCount': len(SERVICES) * 2}}]
    first = HOME_SETS[0]
    m = {'path': '/', 'title': '사진소 SAJINSO | 50일·100일·돌사진, 가족사진 온라인 사진관',
         'desc': '50일 사진, 100일 사진, 돌사진부터 가족사진, 증명사진, 프로필, 커플·웨딩사진, 사진 보정·복원까지. 휴대폰 사진으로 사진소에서 간편하게 만들어 이틀 안에 이메일로 받아요. 1장 9,900원부터.',
         'kw': '사진소, 온라인 사진관, 50일 사진, 100일 사진, 백일사진, 돌사진, 아기 성장 사진, 셀프 백일사진, 셀프 돌사진, 가족사진, 증명사진, 프로필 사진, 커플사진, 웨딩사진, AI 사진, 사진 합성, 사진 보정, 사진 복원',
         'og': 'home', 'ogtitle': '사진소 | 사진관에 가지 않아도, 특별한 한 장', 'ld': ld,
         'preload': [(u(f'/assets/img/flat/{first}-800.webp'), f'{u(f"/assets/img/flat/{first}-560.webp")} 560w, {u(f"/assets/img/flat/{first}-800.webp")} 800w, {u(f"/assets/img/flat/{first}-1080.webp")} 1080w', SHOW_SIZES)]}
    body = f"""<section class="hero" aria-labelledby="h1"><div class="wrap hero-grid">
<div class="hero-head">
<h1 id="h1">사진관에 가지 않아도,<br>특별한 한 장</h1>
<p class="sub">휴대폰에 있는 사진으로 만드는 온라인 사진관</p>
</div>
{show(HOME_SETS)}
<div class="hero-body">
<p class="lead">50일·100일·돌사진부터 가족사진, 증명·프로필, 커플·웨딩사진까지. 사진을 올리면 생성형 AI로 장면을 만들고 사람이 원본과 나란히 놓고 끝까지 다듬어 이메일로 보내 드려요.</p>
<div class="cta-row"><a class="btn btn-ink btn-lg" href="#make">내 사진 만들기</a><a class="btn btn-line btn-lg" href="#menu">메뉴와 가격 보기</a></div>
<ul class="facts"><li>1장 <b>9,900원</b>부터</li><li><b>48시간</b> 안에 이메일로</li><li>무료 수정 <b>{REVISIONS}회</b></li></ul>
</div>
</div></section>

<section class="sec soft" aria-labelledby="growT"><div class="wrap">
<div class="sec-head"><h2 id="growT">50일, 100일, 돌사진</h2><p>성장앨범을 계약하지 않아도, 필요한 때에 한 장씩 맡겨요. 한복과 백일상, 돌상은 준비하지 않아도 돼요.</p></div>
{grow()}
<p class="grow-more"><a class="btn btn-line" href="{u('/baby/')}">아기 성장 사진 한눈에 보기</a><span>50일, 100일이 지났어도 그때 찍어 둔 사진으로 만들 수 있어요.</span></p>
</div></section>

<section class="sec" aria-labelledby="popT"><div class="wrap">
<div class="sec-head"><h2 id="popT">가족사진, 프로필, 웨딩사진도</h2><p>예시 사진은 사진소가 생성형 AI로 만든 이미지예요. 실제 사진은 보내 주신 사진의 얼굴 그대로 만들어요.</p></div>
<ul class="cards four">{cards}</ul>
</div></section>

<section class="sec dark" id="menu" aria-labelledby="menuT"><div class="wrap">
<div class="sec-head"><h2 id="menuT">사진소 메뉴판</h2><p>사람 수, 사진 수와 관계없이 메뉴와 장수로만 정해요. 3장을 고르면 한 장씩 맡길 때보다 저렴해요.</p></div>
{board()}
<p class="board-note"><a href="{u('/menu/')}">메뉴마다 받는 것과 걸리는 시간 자세히 보기</a></p>
</div></section>

<section class="sec" aria-labelledby="howT"><div class="wrap">
<div class="sec-head"><h2 id="howT">맡기는 방법은 네 단계예요</h2><p>회원가입도, 촬영 예약도 없어요. 이름과 이메일은 결제 화면에서 한 번만 적어요.</p></div>
{steps()}
</div></section>
{maker('baby100')}
<section class="sec" aria-labelledby="rsT"><div class="wrap two">
<div><div class="sec-head"><h2 id="rsT">앨범 속 옛날 사진도, 다시 선명하게</h2><p>빛바래고 긁히고 접힌 사진을 사람이 한 곳씩 복원해요. 흑백사진은 자연스러운 컬러로, 영정사진과 액자용으로도 만들어 드려요.</p></div>
<ul class="promise"><li><b>한 곳씩 직접 복원</b><span>긁힘, 얼룩, 접힌 자국을 지워요.</span></li><li><b>얼굴은 그대로</b><span>흐린 얼굴을 선명하게, 다른 사람처럼 바꾸지 않아요.</span></li></ul>
<p style="margin-top:22px"><a class="btn btn-line" href="{u('/restore/')}">사진 복원 자세히 보기</a></p></div>
{compare('restore', (4, 5), '복원 전', '복원 후', '빛바래고 긁히고 접힌 1970년대 가족사진 예시', '긁힌 자국과 얼룩을 지우고 색을 되살린 가족사진 예시')}
</div></section>

<section class="sec soft" aria-labelledby="prT"><div class="wrap">
<div class="sec-head"><h2 id="prT">사진소가 지키는 네 가지</h2></div>
<ul class="promise four"><li><b>사람이 끝까지</b><span>생성형 AI로 만든 뒤 얼굴, 손, 인원, 옷이 어색하지 않은지 사람이 하나씩 확인해요.</span></li>
<li><b>원본 얼굴 그대로</b><span>얼굴은 보내 주신 원본을 기준으로 두고 옷과 배경, 빛을 바꿔요.</span></li>
<li><b>사진은 {KEEP_DAYS}일 뒤 삭제</b><span>보내 주신 사진은 제작에만 쓰고, 결과물을 보낸 뒤 {KEEP_DAYS}일이 지나면 지워요.</span></li>
<li><b>무료 수정 {REVISIONS}회</b><span>받은 뒤 {REVISE_DAYS}일 안에 닮지 않은 곳, 어색한 곳을 무료로 고쳐 드려요.</span></li></ul>
</div></section>

<section class="sec" aria-labelledby="faqT"><div class="wrap two">
<div class="sec-head"><h2 id="faqT">맡기기 전에 많이 물어봐요</h2><p>다른 질문은 <a href="{u('/faq/')}">자주 묻는 질문</a>에서 찾거나 {OPERATOR['email']} 로 물어봐 주세요.</p></div>
{faq_html(HOME_FAQ)}
</div></section>
{band('오늘 맡기면, 이틀 안에 받아요', '휴대폰에 있는 사진 몇 장이면 시작할 수 있어요. 결제를 마치면 바로 접수돼요.')}"""
    write('/', head(m) + header('home') + body + footer(('maker.js',), sticky=True))


# ---------------------------------------------------------------- 메뉴 페이지
def service(s):
    sid, cat = s['id'], s['cat']
    if sid == 'retouch':
        vis = compare('retouch', (3, 4), '보정 전', '보정 후', '어두운 카페에서 찍은 원본 사진 예시', '배경 속 사람과 물건을 지우고 색을 정리한 보정 사진 예시', eager=True)
    elif sid == 'restore':
        vis = compare('restore', (4, 5), '복원 전', '복원 후', '빛바래고 긁히고 접힌 옛날 가족사진 예시', '복원하고 색을 되살린 가족사진 예시', eager=True)
    else:
        set_id = next((x[0] for x in SETS if x[2] == sid), None)
        vis = show([set_id], autoplay=False) if set_id else f'<div class="hero-visual"><figure class="print">{ex_img(s["ex"], ex_alt(s), "(max-width:900px) 78vw, 430px", eager=True, big=True)}<figcaption>{E(s["styles"][0][1])} 예시. 생성형 AI로 만든 이미지예요.</figcaption></figure></div>'
    pre = []
    if sid not in ('retouch', 'restore') and not any(x[2] == sid for x in SETS):
        pre = [(u(f'/assets/img/ex/{s["ex"]}-560.webp'), f'{u(f"/assets/img/ex/{s[chr(101)+chr(120)]}-560.webp")} 560w, {u(f"/assets/img/ex/{s[chr(101)+chr(120)]}-800.webp")} 800w', '(max-width:900px) 78vw, 430px')]
    who = ''.join(f'<li><h3>{E(a)}</h3><p>{E(b)}</p></li>' for a, b in s['who'])
    pts = ''.join(f'<li><h3>{E(a)}</h3><p>{E(b)}</p></li>' for a, b in s['points'])
    sty = ''.join(f'<li><b>{E(n)}</b><span>{E(d)}</span></li>' for _, n, d in s['styles'])
    tips = ''.join(f'<li>{E(t)}</li>' for t in s['tips'])
    flag = sid in FLAGSHIP
    rel = ''.join(card(SERVICE[r]) for r in (GROW_MORE if flag else s['related'][:4]))
    sibs = [x for x in SERVICES if x['cat'] == cat and x['id'] != sid]
    sib = ''.join(f'<a class="chip-link" href="{svc_url(x)}">{E(x["name"])} {won(x["price1"])}</a>' for x in sibs)
    unit = '사진 3장 보정' if sid == 'retouch' else '사진 3장 복원' if sid == 'restore' else '결과물 3장'
    unit1 = '사진 1장 보정' if sid == 'retouch' else '사진 1장 복원' if sid == 'restore' else '결과물 1장'
    price_cards = f'''<div class="price-pair">
<div class="price-card"><h3>{E(s['name'])} 1장</h3><p class="pr">{s['price1']:,}<small>원</small></p><ul><li>{unit1}</li><li>결제 확인 후 {hrs(s['hours'])} 안에</li><li>무료 수정 {REVISIONS}회</li></ul><a class="btn btn-line" href="#make" data-pack-go="one">1장으로 맡기기</a></div>
<div class="price-card best"><span class="flag">더 많이 골라요</span><h3>{E(s['name'])} 3장</h3><p class="pr">{s['price3']:,}<small>원</small></p><ul><li>{unit}, 한 장에 {won(int(round(s['price3'] / 3, -2)))}꼴</li><li>결제 확인 후 {hrs(s['hours3'])} 안에</li><li>무료 수정 {REVISIONS}회</li></ul><a class="btn btn-ink" href="#make" data-pack-go="three">3장으로 맡기기</a></div>
</div>'''
    service_ld = {'@type': 'Service', 'name': s['h1'], 'alternateName': s['kw'][:6], 'serviceType': s['name'], 'provider': {'@id': au('/#org')},
                  'areaServed': {'@type': 'Country', 'name': '대한민국'}, 'description': s['desc'], 'image': au(f'/assets/img/ex/{s["ex"]}-800.webp'), 'offers': offers(s)}
    m = {'path': f'/{sid}/', 'title': s['title'], 'desc': s['desc'], 'og': sid, 'ogtitle': f'{s["h1"]} | 사진소', 'kw': ', '.join(s['kw']),
         'ld': [service_ld, faq_ld(s['faq']), crumb_ld([('사진소', '/'), ('아기 성장 사진', '/baby/') if flag else (CAT[cat], f'/menu/#{cat}'), (s['name'], f'/{sid}/')])], 'preload': pre}
    crumb2 = f'<a href="{u("/baby/")}">아기 성장 사진</a>' if flag else f'<a href="{u("/menu/")}#{cat}">{E(CAT[cat])}</a>'
    grow_sec = f'''<section class="sec soft" aria-labelledby="grT"><div class="wrap">
<div class="sec-head"><h2 id="grT">50일, 100일, 돌. 시기마다 이어서 남겨요</h2><p>이미 지나간 시기도 그 무렵에 찍어 둔 사진으로 만들 수 있어요. <a href="{u('/baby/')}">아기 성장 사진 한눈에 보기</a></p></div>
{grow(sid)}
</div></section>
''' if flag else ''
    note = ''
    if sid == 'id-photo':
        note = '<p class="note">여권·신분증 제출용은 얼굴을 바꾸지 않고 배경과 밝기만 정리해요. 제출처마다 사진 기준이 달라, 접수 여부는 제출처 기준을 꼭 확인해 주세요.</p>'
    body = f'''<section class="hero" aria-labelledby="h1"><div class="wrap hero-grid">
<div class="hero-head">
<nav class="crumb" aria-label="현재 위치"><a href="{u('/')}">사진소</a><span>/</span>{crumb2}<span>/</span>{E(s['name'])}</nav>
<h1 id="h1">{E(s['h1'])}</h1>
<p class="sub">{E(s['sub'])}</p>
</div>
{vis}
<div class="hero-body">
<p class="lead">{E(s['lead'])}</p>
<div class="cta-row"><a class="btn btn-ink btn-lg" href="#make">사진 올리고 맡기기</a><a class="btn btn-line btn-lg" href="#price">가격 보기</a></div>
{facts(s)}
{note}
</div>
</div></section>

<section class="sec" aria-labelledby="whoT"><div class="wrap">
<div class="sec-head"><h2 id="whoT">이런 분들이 맡겨요</h2></div>
<ul class="who">{who}</ul>
</div></section>

<section class="sec soft" id="price" aria-labelledby="prT"><div class="wrap two">
<div><div class="sec-head"><h2 id="prT">{E(s['name'])} 가격</h2><p>사람 수와 관계없이 장수로만 정해요. 고해상도 JPG로 이메일로 보내 드리고, 무료 수정 {REVISIONS}회가 들어 있어요.</p></div>
<div class="sibs">{sib}</div></div>
{price_cards}
</div></section>

<section class="sec" aria-labelledby="howT"><div class="wrap two">
<div><div class="sec-head"><h2 id="howT">이렇게 만들어요</h2><p>생성형 AI로 장면을 만들고, 사람이 원본과 나란히 놓고 끝까지 다듬어요.</p></div>
<h3 class="mini">고를 수 있는 분위기</h3><ul class="styles-list">{sty}</ul></div>
<ul class="points">{pts}</ul>
</div></section>
{maker(sid, 'one', f'{s["name"]} 접수')}
<section class="sec" aria-labelledby="tipT"><div class="wrap two">
<div><div class="sec-head"><h2 id="tipT">사진은 이렇게 골라 주세요</h2></div><ul class="tips">{tips}</ul>
<p class="kw"><b>이렇게도 찾아요</b>{E(", ".join(s["kw"]))}</p></div>
<div><div class="sec-head"><h2 id="fqT">{E(s['name'])}, 자주 묻는 질문</h2></div>{faq_html(s['faq'])}</div>
</div></section>

{grow_sec}<section class="sec{'' if flag else ' soft'}" aria-labelledby="rlT"><div class="wrap">
<div class="sec-head"><h2 id="rlT">함께 많이 맡기는 사진</h2></div>
<ul class="cards four">{rel}</ul>
</div></section>
{band(f'{s["name"]}, 오늘 맡기면 {"내일" if s["hours"] <= 24 else "이틀 안에"} 받아요', f'1장 {won(s["price1"])}, 3장 {won(s["price3"])}. 결제를 마치면 올려 둔 사진이 바로 접수돼요.')}'''
    write(f'/{sid}/', head(m) + header(sid) + body + footer(('maker.js',), sticky=True))


# ---------------------------------------------------------------- 메뉴와 가격, 이용안내, 자주 묻는 질문
def page_head(h1, p):
    return f'<section class="sec page-head"><div class="wrap"><h1>{E(h1)}</h1><p>{p}</p></div></section>'


def menu_page():
    rows = ''
    for cid, cname in CATS:
        more = f'<a class="cat-link" href="{u("/baby/")}">50일·100일·돌 한눈에 보기</a>' if cid == 'baby' else ''
        rows += f'<tr class="cat" id="{cid}" role="row"><th colspan="4" scope="colgroup" role="columnheader">{E(cname)}{more}</th></tr>'
        for s in SERVICES:
            if s['cat'] == cid:
                rows += (f'<tr role="row"><th scope="row" role="rowheader"><a href="{svc_url(s)}">{E(s["name"])}</a>{REP if s["id"] in FLAGSHIP else ""}<small>{E(s["styles"][0][1])}, {E(s["styles"][1][1])}, {E(s["styles"][2][1])}</small></th>'
                         f'<td role="cell" data-l="1장">{won(s["price1"])}</td><td role="cell" data-l="3장">{won(s["price3"])}</td><td role="cell" data-l="받는 때">{hrs(s["hours"])} / {hrs(s["hours3"])}</td></tr>')
    items = [{'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'Service', 'name': s['name'], 'url': au('/' + s['id'] + '/'), 'offers': offers(s)}} for i, s in enumerate(SERVICES)]
    m = {'path': '/menu/', 'title': '사진소 메뉴와 가격 | 백일사진, 가족사진, 증명사진 가격 | 사진소',
         'desc': '사진소 12가지 메뉴와 가격이에요. 증명사진, 사진 보정 9,900원, 신생아·50일·프로필 19,900원, 100일·돌·커플·복원 29,900원, 가족사진 39,900원. 3장은 한 장씩보다 저렴해요.',
         'og': 'menu', 'ld': [{'@type': 'ItemList', 'name': '사진소 메뉴와 가격', 'itemListElement': items}, crumb_ld([('사진소', '/'), ('메뉴와 가격', '/menu/')])]}
    body = page_head('메뉴와 가격', '사람 수, 사진 수와 관계없이 메뉴와 장수로만 정해요. 구독 없이 한 번만 결제하고, 모든 메뉴에 무료 수정 1회가 들어 있어요.') + f'''
<section class="sec" style="padding-top:20px"><div class="wrap">
<div class="table-scroll"><table class="menu-table" role="table"><thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader">메뉴</th><th scope="col" role="columnheader">1장</th><th scope="col" role="columnheader">3장</th><th scope="col" role="columnheader">받는 때(1장 / 3장)</th></tr></thead><tbody role="rowgroup">{rows}</tbody></table></div>
<p class="fine" style="margin-top:14px">받는 때는 결제 확인 후 시간이에요. 가상계좌는 입금이 확인된 때부터 세요. 결과물은 긴 변 4,000px 안팎의 고해상도 JPG이고, 파일 정보에 생성형 AI 이미지 표시가 들어가요.</p>
</div></section>
<section class="sec dark" aria-labelledby="bT"><div class="wrap"><div class="sec-head"><h2 id="bT">한눈에 보는 메뉴판</h2></div>{board()}</div></section>
{band('메뉴를 골랐다면, 바로 맡겨요', '사진을 올리고 결제하면 접수가 끝나요.', u('/#make'))}'''
    write('/menu/', head(m) + header('menu') + body + footer(sticky=True, href=u('/#make')))


def baby_page():
    """주력 모음 화면: 아기 성장 사진(50일, 100일, 돌)"""
    trio = [SERVICE[k] for k in FLAGSHIP]
    low = min(x['price1'] for x in trio)
    first = FLAGSHIP[0]
    vs = ''.join(f'<tr role="row"><th scope="row" role="rowheader">{E(a)}</th><td role="cell" data-l="스튜디오 성장앨범">{E(b)}</td><td role="cell" data-l="셀프 촬영">{E(c)}</td>'
                 f'<td role="cell" class="me" data-l="사진소">{E(d)}</td></tr>' for a, b, c, d in BABY_VS)
    rows = ''.join(f'<tr role="row"><th scope="row" role="rowheader"><a href="{svc_url(x)}">{E(x["name"])}</a>{REP if x["id"] in FLAGSHIP else ""}<small>{E(", ".join(n for _, n, _ in x["styles"]))}</small></th>'
                   f'<td role="cell" data-l="1장">{won(x["price1"])}</td><td role="cell" data-l="3장">{won(x["price3"])}</td><td role="cell" data-l="받는 때">{hrs(x["hours"])} / {hrs(x["hours3"])}</td></tr>'
                   for x in trio + [x for x in SERVICES if x['cat'] == 'baby' and x['id'] not in FLAGSHIP])   # 주력 세 가지 먼저, 신생아는 끝에
    tips = ''.join(f'<li>{E(t)}</li>' for t in BABY_TIPS)
    rel = ''.join(card(SERVICE[r]) for r in GROW_MORE)
    kw = ['아기 성장 사진', '성장앨범', '50일 사진', '100일 사진', '백일사진', '돌사진', '셀프 백일사진', '셀프 돌사진', '아기 사진 촬영', '아기 사진 합성']
    items = [{'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'Service', 'name': x['name'], 'url': au('/' + x['id'] + '/'), 'offers': offers(x)}} for i, x in enumerate(trio)]
    pic = lambda name, w: u(f'/assets/img/ex/baby50-{name}-{w}.webp')
    pair = lambda name, alt: (f'<img src="{pic(name, 360)}" srcset="{pic(name, 360)} 360w, {pic(name, 560)} 560w" sizes="(max-width:900px) 40vw, 230px" width="360" height="450" '
                              f'alt="{E(alt)}" loading="lazy" decoding="async">')
    m = {'path': '/baby/', 'title': '아기 성장 사진 | 50일·100일·돌사진, 성장앨범 대신 한 장씩 | 사진소',
         'desc': f'50일 사진, 100일 사진(백일사진), 돌사진을 집에서 찍은 사진으로 만들어요. 성장앨범 계약, 한복 대여, 상차림 없이 필요한 시기에 한 장씩. 1장 {won(low)}부터, 48시간 안에 이메일로 보내 드려요.',
         'kw': ', '.join(kw), 'og': 'baby', 'ogtitle': '아기 성장 사진: 50일, 100일, 돌 | 사진소',
         'ld': [{'@type': 'ItemList', 'name': '아기 성장 사진', 'itemListElement': items}, faq_ld(BABY_FAQ), crumb_ld([('사진소', '/'), ('아기 성장 사진', '/baby/')])],
         'preload': [(u(f'/assets/img/flat/{first}-800.webp'), f'{u(f"/assets/img/flat/{first}-560.webp")} 560w, {u(f"/assets/img/flat/{first}-800.webp")} 800w, {u(f"/assets/img/flat/{first}-1080.webp")} 1080w', SHOW_SIZES)]}
    body = f"""<section class="hero" aria-labelledby="h1"><div class="wrap hero-grid">
<div class="hero-head">
<nav class="crumb" aria-label="현재 위치"><a href="{u('/')}">사진소</a><span>/</span>아기 성장 사진</nav>
<h1 id="h1">아기 성장 사진</h1>
<p class="sub">50일, 100일, 돌. 필요한 때에 한 장씩</p>
</div>
{show(FLAGSHIP)}
<div class="hero-body">
<p class="lead">성장앨범을 계약하지 않아도, 사진관을 예약하지 않아도 돼요. 집에서 찍은 아기 사진으로 50일 사진, 100일 사진, 돌사진을 만들어 이메일로 보내 드려요. 아기 얼굴과 표정은 원본 그대로 살려요.</p>
<div class="cta-row"><a class="btn btn-ink btn-lg" href="#make">사진 올리고 맡기기</a><a class="btn btn-line btn-lg" href="#price">가격 보기</a></div>
<ul class="facts"><li>1장 <b>{won(low)}</b>부터</li><li><b>48시간</b> 안에 이메일로</li><li>무료 수정 <b>{REVISIONS}회</b></li></ul>
</div>
</div></section>

<section class="sec soft" aria-labelledby="growT"><div class="wrap">
<div class="sec-head"><h2 id="growT">시기마다 한 장씩, 세 가지 성장 사진</h2><p>한복과 백일상, 돌상은 준비하지 않아도 돼요. 사진을 누르면 메뉴마다 고를 수 있는 분위기와 자세한 안내를 볼 수 있어요.</p></div>
{grow()}
</div></section>

<section class="sec" aria-labelledby="thenT"><div class="wrap two">
<div><div class="sec-head"><h2 id="thenT">50일, 100일이 지났어도 만들 수 있어요</h2><p>그 무렵에 휴대폰으로 찍어 둔 사진이 있으면 돼요. 돌을 앞두고 지나간 50일, 100일 사진까지 한꺼번에 맡겨도 좋아요.</p></div>
<ul class="promise" style="margin-top:26px"><li><b>그때 찍어 둔 사진으로</b><span>사진첩에 있는 사진 몇 장이면 그 시기의 얼굴 그대로 만들어요.</span></li>
<li><b>한복과 상차림은 준비 없이</b><span>백일상, 돌상, 한복, 소품은 사진소가 장면으로 만들어요.</span></li>
<li><b>가족과 함께도</b><span>엄마 아빠, 형제 사진을 함께 올리면 가족이 함께한 사진으로 만들어요.</span></li></ul></div>
<div class="then-now">
<figure class="print">{pair('then', '놀이 매트 위에서 휴대폰으로 찍은 아기 사진 예시')}<figcaption>그때 휴대폰으로 찍은 사진</figcaption></figure>
<svg class="then-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>
<figure class="print">{pair('now', '그 사진으로 만든 곰돌이 모자 50일 사진 예시')}<figcaption>그 사진으로 만든 50일 사진</figcaption></figure>
<p class="fine">예시 사진은 생성형 AI로 만든 이미지예요.</p>
</div>
</div></section>

<section class="sec soft" aria-labelledby="vsT"><div class="wrap">
<div class="sec-head"><h2 id="vsT">성장앨범, 셀프 촬영과 이렇게 달라요</h2><p>사진소 사진은 실제 촬영이 아니라 보내 주신 사진으로 만드는 이미지예요. 대신 준비할 것이 없고, 필요한 시기만 맡길 수 있어요.</p></div>
<div class="table-scroll"><table class="vs" role="table"><thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader"><span class="sr">비교 항목</span></th><th scope="col" role="columnheader">스튜디오 성장앨범</th><th scope="col" role="columnheader">셀프 촬영</th><th scope="col" role="columnheader" class="me">사진소</th></tr></thead><tbody role="rowgroup">{vs}</tbody></table></div>
</div></section>

<section class="sec" id="price" aria-labelledby="prT"><div class="wrap">
<div class="sec-head"><h2 id="prT">아기 성장 사진 가격</h2><p>사람 수와 관계없이 메뉴와 장수로만 정해요. 3장은 같은 분위기에서 자세와 구도를 바꿔 만들어요.</p></div>
<div class="table-scroll"><table class="menu-table" role="table"><thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader">메뉴</th><th scope="col" role="columnheader">1장</th><th scope="col" role="columnheader">3장</th><th scope="col" role="columnheader">받는 때(1장 / 3장)</th></tr></thead><tbody role="rowgroup">{rows}</tbody></table></div>
<p class="fine" style="margin-top:14px">받는 때는 결제 확인 후 시간이에요. 모든 메뉴에 무료 수정 {REVISIONS}회가 들어 있고, 긴 변 4,000px 안팎의 고해상도 JPG로 보내 드려요.</p>
</div></section>
{maker('baby100', 'one', '아기 성장 사진 접수')}
<section class="sec" aria-labelledby="tipT"><div class="wrap two">
<div><div class="sec-head"><h2 id="tipT">사진은 이렇게 골라 주세요</h2></div><ul class="tips">{tips}</ul>
<p class="kw"><b>이렇게도 찾아요</b>{E(", ".join(kw))}</p></div>
<div><div class="sec-head"><h2 id="fqT">아기 성장 사진, 자주 묻는 질문</h2></div>{faq_html(BABY_FAQ)}</div>
</div></section>

<section class="sec soft" aria-labelledby="rlT"><div class="wrap">
<div class="sec-head"><h2 id="rlT">함께 많이 맡기는 사진</h2></div>
<ul class="cards four">{rel}</ul>
</div></section>
{band('아기 성장 사진, 오늘 맡기면 이틀 안에 받아요', f'1장 {won(low)}부터. 결제를 마치면 올려 둔 사진이 바로 접수돼요.')}"""
    write('/baby/', head(m) + header('baby') + body + footer(('maker.js',), sticky=True))


def guide_page():
    st = ''.join(f'<li><h3>{E(a)}</h3><p>{E(b)}</p></li>' for a, b in GUIDE_STEPS)
    tp = ''.join(f'<li><h3>{E(a)}</h3><p>{E(b)}</p></li>' for a, b in GUIDE_TIPS)
    m = {'path': '/guide/', 'title': '이용안내 | 사진소 주문 방법과 잘 나오는 사진 고르는 법 | 사진소',
         'desc': '사진소 주문은 메뉴 고르기, 사진 올리기, 결제하기면 끝이에요. 결과물이 잘 나오는 원본 사진 고르는 법, 결제와 접수, 받는 때와 무료 수정까지 한 번에 정리했어요.',
         'og': 'guide', 'ld': [{'@type': 'HowTo', 'name': '사진소에 사진 맡기는 방법', 'step': [{'@type': 'HowToStep', 'position': i + 1, 'name': a, 'text': b} for i, (a, b) in enumerate(GUIDE_STEPS)]},
                              crumb_ld([('사진소', '/'), ('이용안내', '/guide/')])]}
    body = page_head('이용안내', '회원가입도, 촬영 예약도 없어요. 휴대폰에 있는 사진으로 다섯 단계면 끝나요.') + f'''
<section class="sec" style="padding-top:20px"><div class="wrap"><ol class="steps five">{st}</ol></div></section>
<section class="sec soft" aria-labelledby="tT"><div class="wrap"><div class="sec-head"><h2 id="tT">결과물이 잘 나오는 사진</h2><p>원본 사진이 좋을수록 닮은 정도가 높아져요.</p></div><ul class="who five">{tp}</ul></div></section>
<section class="sec" aria-labelledby="dT"><div class="wrap two">
<div class="sec-head"><h2 id="dT">받는 때와 수정</h2><p>증명사진과 사진 보정은 24시간, 나머지 메뉴는 48시간 안에 보내 드려요. 3장은 하루가 더 걸려요. 받은 뒤 {REVISE_DAYS}일 안에 {REVISIONS}번 무료로 고쳐 드려요.</p></div>
<ul class="tips"><li>결과물 메일에 답장으로 고칠 곳을 적어 주세요.</li><li>처음과 다른 새 분위기로 다시 만드는 것은 새 주문이에요.</li><li>제작을 시작하기 전에는 전액 환불해 드려요. <a href="{u('/refund/')}">환불 정책</a></li></ul>
</div></section>
{band('이제 맡겨 볼까요?', '사진을 올리고 결제하면 접수가 끝나요.', u('/#make'))}'''
    write('/guide/', head(m) + header('guide') + body + footer(sticky=True, href=u('/#make')))


def faq_page():
    allq = [x for _, g in FAQ_GROUPS for x in g]
    secs = ''.join(f'<section class="sec{" soft" if i % 2 else ""}" aria-labelledby="f{i}"><div class="wrap two"><div class="sec-head"><h2 id="f{i}">{E(t)}</h2></div>{faq_html(g)}</div></section>' for i, (t, g) in enumerate(FAQ_GROUPS))
    m = {'path': '/faq/', 'title': '자주 묻는 질문 | 사진소 주문, 결제, 수정, 환불 | 사진소',
         'desc': '사진소 주문과 결제, 제작 방법, 받는 때, 무료 수정과 환불, 사진 삭제와 개인정보까지 자주 묻는 질문을 모았어요. 얼굴이 바뀌지 않는지, 여권 사진도 되는지 확인해 보세요.',
         'og': 'faq', 'ld': [faq_ld(allq), crumb_ld([('사진소', '/'), ('자주 묻는 질문', '/faq/')])]}
    body = page_head('자주 묻는 질문', f'찾는 답이 없으면 {OPERATOR["email"]} 로 물어봐 주세요.') + secs + band('궁금한 게 풀렸다면, 바로 맡겨요', '사진을 올리고 결제하면 접수가 끝나요.', u('/#make'))
    write('/faq/', head(m) + header('faq') + body + footer(sticky=True, href=u('/#make')))


def order_page():
    m = {'path': '/order/', 'title': '사진 접수 | 사진소', 'desc': '결제를 마친 주문의 사진을 접수하는 화면이에요. 올려 둔 사진이 자동으로 접수되고, 다른 기기에서 결제했다면 여기서 다시 올릴 수 있어요.', 'noindex': True}
    opts = ''.join(f'<optgroup label="{E(cname)}">' + ''.join(f'<option value="{s["id"]}">{E(s["name"])}</option>' for s in SERVICES if s['cat'] == cid) + '</optgroup>' for cid, cname in CATS)
    body = f'''<section class="sec page-head"><div class="wrap" id="orderPage">
<div id="oWork" hidden><h1 id="oWorkH">사진을 보내고 있어요</h1><dl class="sum" id="oWorkSum"></dl>
<p id="oMsg" class="msg"></p><div class="bar" id="oBarBox" hidden><span id="oBar"></span></div>
<p class="err" id="oErr" role="alert" hidden></p>
<p id="oRetryBox" hidden><button class="btn btn-ink" type="button" id="oRetry">다시 보내기</button></p>
<div id="oAsk" hidden><label for="oAskNo">주문번호</label><div class="ask"><input id="oAskNo" inputmode="numeric" autocomplete="off" placeholder="결제 완료 화면, 주문 확인 메일의 번호"><button class="btn btn-ink" type="button" id="oAskSend">접수하기</button></div>
<p class="fine">아직 결제하지 않았다면 <button class="linkish" type="button" id="oAskNew">처음부터 다시 하기</button></p></div>
</div>
<div id="oDone" hidden tabindex="-1"><h1 id="oDoneH">접수됐어요</h1><p id="oDoneT"></p>
<div class="res" id="oRes" hidden><ul class="res-grid" id="oResGrid"></ul>
<p class="res-act"><button class="btn btn-line" type="button" id="oSaveAll">사진 모두 저장</button></p>
<p class="fine">휴대폰에서는 사진을 길게 눌러 사진 앱에 저장할 수도 있어요.</p>
<div class="redo" id="oRedo" hidden><h2>마음에 들지 않으면 다시 만들기</h2><p class="fine" id="oRedoT"></p>
<label class="sr" for="oNote">고칠 점</label><textarea id="oNote" rows="3" maxlength="500" placeholder="예) 조금 더 밝게, 아빠 표정을 더 자연스럽게"></textarea>
<p class="err" id="oRedoErr" role="alert" hidden></p><button class="btn btn-ink" type="button" id="oRedoBtn">다시 만들기</button></div></div>
<dl class="sum" id="oDoneSum"></dl><ol class="tl" id="oTl"></ol>
<p style="margin-top:24px"><a class="btn btn-line" href="{u('/')}">사진소 처음으로</a></p></div>
<form id="oForm" class="slip" hidden novalidate>
<div class="slip-head"><h1>사진 접수</h1><p>결제를 마쳤는데 사진이 접수되지 않았다면, 여기서 주문번호와 사진을 보내 주세요. 다른 기기에서 결제한 경우에도 여기서 접수하면 돼요.</p></div>
<div class="slip-row"><label class="row-h" for="oNo"><h3>주문번호</h3></label><input id="oNo" inputmode="numeric" autocomplete="off" placeholder="결제 완료 화면, 주문 확인 메일의 번호"></div>
<div class="slip-row"><label class="row-h" for="oSvc"><h3>메뉴</h3></label><select id="oSvc">{opts}</select>
<div class="packs small"><label class="pack"><input type="radio" name="fpack" value="one" checked><span class="box"><b>1장</b></span></label><label class="pack"><input type="radio" name="fpack" value="three"><span class="box"><b>3장</b></span></label></div></div>
<div class="slip-row"><div class="row-h"><h3>사진</h3><span class="count" id="fCount">0</span></div>
<div class="drop" id="fDrop"><input type="file" id="fInput" accept="image/*,.heic,.heif" multiple hidden><ul class="thumbs" id="fThumbs"></ul><button type="button" class="add" id="fAdd">사진 고르기</button></div></div>
<div class="slip-row"><label class="row-h" for="oReq"><h3>요청사항 <small>선택</small></h3></label><textarea id="oReq" rows="3" maxlength="2000" placeholder="원하는 분위기와 바라는 모습을 적어 주세요."></textarea></div>
<div class="slip-foot"><p class="err" id="oFormErr" role="alert" hidden></p><button class="btn btn-ink btn-lg btn-block" type="submit">접수하기</button></div>
</form>
<noscript><p>이 화면은 자바스크립트가 필요해요. 주문번호와 사진을 {OPERATOR['email']} 로 보내 주세요.</p></noscript>
</div></section>'''
    write('/order/', head(m) + header('order') + body + footer(('order.js',)))


def check_page():
    """운영자 확인 화면: 자동 제작 시안을 보고 승인하거나 보류한다(검수 메일의 주소로만 들어온다)."""
    m = {'path': '/check/', 'title': '시안 확인 | 사진소', 'desc': '사진소 운영자가 자동 제작 시안을 확인하는 화면이에요.', 'noindex': True}
    body = '''<section class="sec page-head"><div class="wrap" id="checkPage" style="max-width:860px">
<h1>시안 확인</h1><p id="cLead">검수 메일에 있는 주소로 들어오면 시안이 보여요.</p>
<dl class="sum" id="cSum"></dl>
<h2 id="cDraftH" hidden style="margin-top:28px">시안</h2><ul id="cDrafts" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;padding:0;margin:14px 0 0"></ul>
<h2 id="cOrigH" hidden style="margin-top:28px">원본</h2><ul id="cOrigs" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:14px;padding:0;margin:14px 0 0"></ul>
<p class="hint" style="margin-top:18px">사진을 누르면 원본 크기로 열려요. 눈과 표정, 머리카락과 털 경계, 어깨가 겹친 부분, 조명과 배경을 원본과 나란히 확인해 주세요.</p>
<div id="cAct" hidden style="margin-top:22px"><p style="display:flex;flex-wrap:wrap;gap:10px"><button class="btn btn-ink" type="button" id="cOk">승인하고 고객에게 보내기</button><button class="btn btn-line" type="button" id="cNo">보류하고 직접 만들기</button></p>
<p style="margin-top:12px"><label for="cNote" class="hint">보류하는 이유(선택)</label><br><input id="cNote" type="text" maxlength="200" style="width:100%;max-width:460px;padding:10px 12px;border:1px solid #cfc6ba;border-radius:10px;font:inherit"></p></div>
<p id="cMsg" role="status" hidden style="margin-top:18px;font-weight:700"></p>
</div></section>'''
    write('/check/', head(m) + header('order') + body + footer(('check.js',)))


def doc_page(path, h1, desc, content):
    m = {'path': path, 'title': f'{h1} | 사진소', 'desc': desc, 'ld': [crumb_ld([('사진소', '/'), (h1, path)])]}
    write(path, head(m) + header() + f'<section class="sec page-head"><div class="wrap doc"><h1>{E(h1)}</h1><p class="fine">시행일 {LAUNCH}</p>{content}</div></section>' + footer())


def legal():
    o = OPERATOR
    terms = f'''
<h2>제1조 목적</h2><p>이 약관은 {o['name']}(이하 회사)이 운영하는 사진소 SAJINSO(이하 서비스)에서 사진 제작, 보정, 복원 서비스를 이용하는 조건과 절차, 회사와 이용자의 권리와 의무를 정해요.</p>
<h2>제2조 서비스 내용</h2><p>서비스는 이용자가 올린 사진과 요청사항을 바탕으로 생성형 AI로 장면을 만들고 사람이 보정해 완성한 사진, 또는 사람이 보정하거나 복원한 사진(이하 결과물)을 이메일로 보내는 디지털 제작 서비스예요. 인화, 액자, 배송은 하지 않아요.</p>
<h2>제3조 생성형 AI 사용 고지</h2><p>회사는 인공지능 기본법에 따라 서비스가 생성형 AI를 활용한다는 사실을 미리 알리고, 결과물 파일 정보(메타데이터)와 전달 메일에 생성형 AI로 만든 이미지라는 표시를 넣어요. 사이트의 예시 사진도 생성형 AI로 만든 이미지예요.</p>
<h2>제4조 주문과 결제</h2><p>이용자는 메뉴를 고르고 사진을 올린 뒤 회사의 결제 화면(아임웹)에서 결제해요. 결제가 확인되면 접수가 완료되고 결제 시 입력한 이메일로 접수 확인 메일을 보내요. 가상계좌는 입금이 확인된 때 접수가 완료돼요.</p>
<h2>제5조 전달 기한</h2><p>증명사진과 사진 보정 1장은 결제 확인 후 24시간 안에, 그 밖의 메뉴 1장은 48시간 안에 보내요. 3장은 각각 24시간을 더해요. 사진으로 제작하기 어렵거나 추가 자료가 필요하면 그 사실을 알리고, 이용자가 자료를 보낸 때부터 다시 세요.</p>
<h2>제6조 수정</h2><p>결과물을 받은 날부터 {REVISE_DAYS}일 안에 {REVISIONS}회 무료로 수정을 요청할 수 있어요. 처음 고른 분위기와 다른 새 장면을 요청하는 것은 수정이 아닌 새 주문으로 봐요.</p>
<h2>제7조 이용자의 의무</h2><ul><li>본인, 가족 또는 사용 동의를 받은 사람의 사진만 올려야 해요. 아동의 사진은 보호자가 맡겨야 해요.</li><li>유명인이나 동의 없는 타인의 사진, 타인을 비방하거나 속이려는 목적, 성적인 표현, 아동을 부적절하게 표현하는 요청은 받지 않으며, 이런 주문은 제작 전이면 전액 환불하고 접수를 취소해요.</li><li>여권, 신분증 같은 공적 서류에 쓰는 사진의 규격과 접수 여부는 제출처 기준에 따르며, 이용자가 확인해야 해요.</li></ul>
<h2>제8조 결과물의 이용</h2><p>이용자는 결과물을 개인 소장, SNS, 선물, 인화, 청첩장, 이력서 같은 개인 용도로 자유롭게 쓸 수 있어요. 광고, 상품 판매 같은 상업적 이용은 회사와 미리 협의해야 해요. 회사는 이용자의 동의 없이 결과물을 예시나 광고에 쓰지 않아요.</p>
<h2>제9조 청약철회와 환불</h2><p>결과물은 이용자의 주문에 따라 개별로 만드는 주문 제작 용역이에요. 청약철회와 환불 기준은 <a href="{u('/refund/')}">환불 정책</a>을 따라요.</p>
<h2>제10조 책임의 제한</h2><p>회사는 생성형 AI의 특성상 결과물이 원본과 완전히 같지 않을 수 있다는 점에 대해, 무료 수정과 환불 정책에 정한 범위 밖의 책임을 지지 않아요. 천재지변, 결제 대행사나 이메일 서비스의 장애처럼 회사가 통제할 수 없는 사유로 생긴 지연에는 책임을 지지 않아요.</p>
<h2>제11조 분쟁 해결</h2><p>서비스 이용과 관련한 분쟁은 회사 소재지를 관할하는 법원을 관할 법원으로 해요.</p>
<h2>운영사</h2><p>상호 {o['name']} | 대표 {o['ceo']} | 사업자등록번호 {o['bizNo']} | 통신판매업 신고 {o['mailOrderNo']} | 주소 {o['address']} | 이메일 {o['email']}</p>'''
    privacy = f'''
<p>{o['name']}(이하 회사)은 사진소 SAJINSO(이하 서비스)를 운영하면서 이용자의 개인정보를 개인정보 보호법에 따라 처리해요.</p>
<h2>1. 처리하는 개인정보</h2>
<table><tr><th>구분</th><th>항목</th><th>목적</th><th>보유 기간</th></tr>
<tr><td>제작 의뢰</td><td>사진(얼굴 포함), 요청사항</td><td>결과물 제작과 수정</td><td>결과물 전달 후 {KEEP_DAYS}일(수정 기간 포함) 뒤 삭제</td></tr>
<tr><td>결제와 주문</td><td>이름, 이메일, 휴대전화번호, 주문번호, 결제 정보</td><td>결제 확인, 결과물 전달, 문의 응대</td><td>전자상거래법에 따라 계약·결제 기록 5년, 소비자 불만·분쟁 기록 3년</td></tr>
<tr><td>접속 기록</td><td>접속 일시, 브라우저 정보</td><td>서비스 운영과 보안</td><td>3개월</td></tr></table>
<p>사진 속 얼굴은 결과물 제작에만 쓰고, 사람을 알아보거나 인증하는 데 쓰지 않아요. 사진은 결제를 마칠 때까지 이용자 기기의 브라우저에만 보관되고, 결제 후 회사로 전송돼요. 14세 미만 아동의 사진은 법정대리인(보호자)이 맡긴 경우에만 처리해요.</p>
<h2>2. 처리 위탁과 국외 이전</h2>
<table><tr><th>받는 곳</th><th>내용</th></tr>
<tr><td>주식회사 아임웹, NHN KCP</td><td>결제 화면 운영과 결제 처리</td></tr>
<tr><td>Google LLC (미국)</td><td>접수 서버(Google Apps Script)와 이메일 운영. 사진과 요청사항이 접수 시 전송돼요.</td></tr>
<tr><td>생성형 AI 서비스 제공사 (미국 등)</td><td>결과물 제작을 위해 사진을 전송해요. 제작이 끝나면 회사가 올린 사진을 지워요.</td></tr></table>
<p>국외로 옮기는 개인정보는 사진과 요청사항이며, 접수와 제작 때 암호화된 통신으로 전송돼요. 국외 이전을 원하지 않으면 주문 전에 문의해 주세요. 다만 이 경우 서비스 제공이 어려울 수 있어요.</p>
<h2>3. 이용자의 권리</h2><p>이용자는 언제든 자기 개인정보의 열람, 정정, 삭제, 처리 정지를 요청할 수 있어요. {o['email']} 로 요청하면 지체 없이 처리해요. 결과물을 받기 전에 사진 삭제를 요청하면 제작이 중단되고 환불 정책에 따라 환불해요.</p>
<h2>4. 파기</h2><p>보유 기간이 지나거나 목적을 이룬 개인정보는 지체 없이 지워요. 전자 파일은 복구할 수 없는 방법으로 지워요.</p>
<h2>5. 안전성 확보 조치</h2><p>사진과 주문 정보는 권한이 있는 담당자만 볼 수 있고, 전송 구간은 암호화돼요.</p>
<h2>6. 개인정보 보호책임자</h2><p>{o['name']} 대표 {o['ceo']} | {o['email']}</p>
<p>개인정보 침해 신고나 상담은 개인정보침해신고센터(privacy.kisa.or.kr, 국번 없이 118)에도 할 수 있어요.</p>'''
    refund = f'''
<p>사진소 결과물은 이용자의 사진과 요청에 따라 하나씩 만드는 주문 제작 용역이에요. 전자상거래 등에서의 소비자보호에 관한 법률 제17조 제2항 제5호에 따라 제작이 시작된 뒤에는 청약철회가 제한될 수 있어요. 대신 아래 기준으로 환불해 드려요.</p>
<table><tr><th>시점</th><th>환불</th></tr>
<tr><td>결제 후 제작을 시작하기 전 (접수 확인 메일을 받기 전 포함)</td><td>전액 환불</td></tr>
<tr><td>제작을 시작한 뒤, 결과물을 받기 전</td><td>결제 금액의 50% 환불</td></tr>
<tr><td>결과물을 받은 뒤</td><td>환불하지 않아요. 대신 {REVISE_DAYS}일 안에 {REVISIONS}번 무료로 고쳐 드려요.</td></tr>
<tr><td>약속한 기한 안에 보내지 못한 경우</td><td>원하시면 전액 환불</td></tr>
<tr><td>사진 상태나 요청 내용 때문에 제작할 수 없다고 회사가 판단한 경우</td><td>전액 환불</td></tr></table>
<h2>이런 경우에는 다시 만들어 드려요</h2><ul><li>결과물이 고른 메뉴, 분위기와 명백히 다를 때</li><li>얼굴이 원본과 뚜렷하게 다르고, 수정으로도 고쳐지지 않을 때</li><li>손가락, 인원 수처럼 눈에 띄는 오류가 있을 때</li></ul>
<h2>환불 요청</h2><p>{o['email']} 로 주문번호와 사유를 보내 주세요. 결제 수단에 따라 영업일 기준 3~7일 안에 환불돼요.</p>'''
    doc_page('/terms/', '이용약관', '사진소 온라인 사진관의 이용약관이에요. 서비스 내용, 생성형 AI 사용 고지, 주문과 결제, 전달 기한, 무료 수정, 결과물 이용 범위를 안내해요.', terms)
    doc_page('/privacy/', '개인정보처리방침', f'사진소가 처리하는 개인정보와 보내 주신 사진의 보관, 삭제 기준을 안내해요. 사진은 제작에만 쓰고 결과물 전달 후 {KEEP_DAYS}일이 지나면 지워요.', privacy)
    doc_page('/refund/', '환불 정책', '사진소 사진 제작의 청약철회와 환불 기준이에요. 제작 시작 전 전액 환불, 약속한 시간 안에 못 보내면 원하실 때 전액 환불해 드려요.', refund)


def not_found():
    m = {'path': '/404.html', 'title': '페이지를 찾을 수 없어요 | 사진소', 'desc': '찾는 페이지가 없어요. 사진소 처음 화면이나 메뉴에서 다시 찾아보세요.', 'noindex': True}
    links = f'<li><a href="{u("/baby/")}">아기 성장 사진(50일, 100일, 돌)</a></li>' + ''.join(f'<li><a href="{svc_url(s)}">{E(s["name"])}</a></li>' for s in SERVICES)
    body = f'''<section class="sec page-head"><div class="wrap doc"><h1>페이지를 찾을 수 없어요</h1><p>주소가 바뀌었거나 없는 페이지예요. 아래에서 찾아보세요.</p>
<p style="margin-top:20px"><a class="btn btn-ink" href="{u('/')}">사진소 처음으로</a></p><ul style="margin-top:28px">{links}</ul></div></section>'''
    with open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8') as f:
        f.write(head(m) + header() + body + footer())


# ---------------------------------------------------------------- 사이트맵, robots, llms, 설정
def extras():
    imgs = {'/': ['/assets/img/flat/' + x + '-1080.webp' for x in HOME_SETS]}
    for s in SERVICES:
        imgs['/' + s['id'] + '/'] = ['/assets/img/ex/' + s['ex'] + '-800.webp']
    imgs['/baby/'] = ['/assets/img/flat/' + x + '-1080.webp' for x in FLAGSHIP]
    urls = []
    for p in PAGES_OUT:
        if p in ('/order/', '/check/'):
            continue
        pri = '1.0' if p == '/' else '0.9' if p == '/baby/' or any(p == '/' + s['id'] + '/' for s in SERVICES) else '0.6' if p in ('/terms/', '/privacy/', '/refund/') else '0.7'
        im = ''.join(f'<image:image><image:loc>{au(x)}</image:loc></image:image>' for x in imgs.get(p, []))
        urls.append(f'<url><loc>{au(p)}</loc><lastmod>{TODAY}</lastmod><priority>{pri}</priority>{im}</url>')
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
          + '\n'.join(urls) + '\n</urlset>\n')
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
    open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: /order/\nDisallow: /check/\nDisallow: /_src/\n\nSitemap: {au("/sitemap.xml")}\n')
    llms = [f'# 사진소 SAJINSO', '', f'> {TAGLINE}. 휴대폰 사진으로 만드는 온라인 사진관(운영 {OPERATOR["name"]}).', '',
            '사진을 올리고 메뉴, 분위기, 장수를 고른 뒤 결제하면 생성형 AI로 장면을 만들고 사람이 다듬어 이메일로 보내요. 결과물은 생성형 AI 이미지예요.', '', '## 대표 메뉴: 아기 성장 사진',
            f'- [아기 성장 사진 한눈에 보기]({au("/baby/")}): 50일 사진, 100일 사진, 돌사진. 성장앨범 계약 없이 필요한 시기에 한 장씩, 지나간 시기도 그때 찍어 둔 사진으로 만들 수 있어요.']
    llms += [f'- [{SERVICE[k]["name"]}]({au("/" + k + "/")}): 1장 {won(SERVICE[k]["price1"])}, 3장 {won(SERVICE[k]["price3"])}. {GROW[k][1]}' for k in FLAGSHIP]
    llms += ['', '## 메뉴']
    llms += [f'- [{s["name"]}]({au("/" + s["id"] + "/")}): 1장 {won(s["price1"])}, 3장 {won(s["price3"])}, {s["hours"]}시간 안에. {s["sub"]}' for s in SERVICES]
    llms += ['', '## 안내', f'- [메뉴와 가격]({au("/menu/")})', f'- [이용안내]({au("/guide/")})', f'- [자주 묻는 질문]({au("/faq/")})', f'- [환불 정책]({au("/refund/")})', f'- 문의: {OPERATOR["email"]}', f'- 반려동물 사진: [펫플릭스]({PETFLIX}/)']
    open(os.path.join(OUT, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(llms) + '\n')
    man = {'name': '사진소 SAJINSO', 'short_name': '사진소', 'start_url': u('/'), 'scope': u('/'), 'display': 'standalone', 'background_color': '#F7F3ED', 'theme_color': '#F7F3ED', 'lang': 'ko',
           'icons': [{'src': u('/assets/img/icons/icon-192.png'), 'sizes': '192x192', 'type': 'image/png'}, {'src': u('/assets/img/icons/icon-512.png'), 'sizes': '512x512', 'type': 'image/png'},
                     {'src': u('/assets/img/icons/icon-maskable-512.png'), 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}
    open(os.path.join(OUT, 'site.webmanifest'), 'w', encoding='utf-8').write(json.dumps(man, ensure_ascii=False, indent=1))
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    if DOMAIN:
        open(os.path.join(OUT, 'CNAME'), 'w').write(DOMAIN + '\n')
    for name, body in SITE_VERIFY.items():
        open(os.path.join(OUT, name), 'w', encoding='utf-8').write(body)


def statics():
    for d in ('css', 'js'):
        os.makedirs(os.path.join(OUT, 'assets', d), exist_ok=True)
        for f in os.listdir(os.path.join(ROOT, 'static', d)):
            shutil.copy(os.path.join(ROOT, 'static', d, f), os.path.join(OUT, 'assets', d, f))
    cfg = {'base': BASE, 'api': API, 'shop': SHOP, 'auto': AUTO, 'contact': OPERATOR['email'], 'maxBytes': 20 * 1024 * 1024,
           'tiers': {str(k): v for k, v in TIERS.items()},
           'services': {s['id']: {'name': s['name'], 'cat': s['cat'], 'p1': s['price1'], 'p3': s['price3'], 'h1': s['hours'], 'h3': s['hours3'],
                                  'photo': list(s['photo']), 'styles': [list(x) for x in s['styles']], 'chips': s['chips'], 'url': svc_url(s), 'ph': s['ph'],
                                  'unit': '보정' if s['id'] == 'retouch' else '복원' if s['id'] == 'restore' else ''} for s in SERVICES}}
    open(os.path.join(OUT, 'assets', 'js', 'config.js'), 'w', encoding='utf-8').write('window.SJ=' + json.dumps(cfg, ensure_ascii=False) + ';\n')
    pd = os.path.join(OUT, 'assets', 'fonts', 'pretendard')
    if not os.path.exists(os.path.join(pd, 'woff2-dynamic-subset')):
        src = '/home/claude/fontpkg/x_pretendard-1.3.9/package/dist/web/variable'
        os.makedirs(pd, exist_ok=True)
        shutil.copy(os.path.join(src, 'pretendardvariable-dynamic-subset.css'), pd)
        shutil.copytree(os.path.join(src, 'woff2-dynamic-subset'), os.path.join(pd, 'woff2-dynamic-subset'))
    os.makedirs(os.path.join(OUT, 'assets', 'img', 'icons'), exist_ok=True)
    open(os.path.join(OUT, 'assets', 'img', 'icons', 'mark.svg'), 'w').write(MARK.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" '))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    statics()
    home()
    for s in SERVICES:
        service(s)
    menu_page(); baby_page(); guide_page(); faq_page(); order_page(); check_page(); legal(); not_found()
    extras()
    print('pages', len(PAGES_OUT), '->', OUT)
