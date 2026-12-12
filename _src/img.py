# -*- coding: utf-8 -*-
"""사진소 이미지 만들기: 예시 사진(webp), 전후 비교, 공유(OG) 이미지, 아임웹 상품 이미지, 아이콘.
사용: python3 img.py [출력 폴더]   (기본 dist)"""
import os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import SERVICES, SERVICE, SETS, TIERS

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'dist'))
SRC = os.path.join(ROOT, 'img-src')
FONT = os.path.join(ROOT, 'fonts')
IMG = os.path.join(OUT, 'assets', 'img')
for d in ('ex', 'show', 'cmp', 'og', 'shop', 'icons'):
    os.makedirs(os.path.join(IMG, d), exist_ok=True)

INK = (34, 34, 34)
PAPER = (247, 243, 237)
SAND = (184, 155, 123)
GRAY = (110, 102, 95)
WHITE = (255, 255, 255)


def font(w, size):
    return ImageFont.truetype(os.path.join(FONT, {'x': 'Pretendard-ExtraBold.otf', 'b': 'Pretendard-Bold.otf', 's': 'Pretendard-SemiBold.otf',
                                                  'm': 'Pretendard-Medium.otf', 'r': 'Pretendard-Regular.otf'}[w]), size)


def load(name):
    return Image.open(os.path.join(SRC, name + '.png')).convert('RGB')


def runs(mask, minlen=40):
    out, start = [], None
    for i, v in enumerate(mask):
        if not v and start is None:
            start = i
        if v and start is not None:
            out.append((start, i)); start = None
    if start is not None:
        out.append((start, len(mask)))
    return [r for r in out if r[1] - r[0] > minlen]


def split(name):
    """전후 한 장(가운데 흰 띠)을 두 장으로"""
    im = load('d-' + name)
    a = np.asarray(im).astype(int)
    cols = runs((a.min(axis=2) > 236).mean(axis=0) > 0.97)
    (x0, x1), (x2, x3) = cols[0], cols[-1]
    return im.crop((x0 + 2, 0, x1 - 2, im.height)), im.crop((x2 + 2, 0, x3 - 2, im.height))


def crop_ratio(im, rw, rh, cx=0.5, cy=0.5):
    w, h = im.size
    tw, th = min(w, int(h * rw / rh)), min(h, int(w * rh / rw))
    x, y = int((w - tw) * cx), int((h - th) * cy)
    return im.crop((x, y, x + tw, y + th))


def webp(im, path, w, h, q=80):
    im.resize((w, h), Image.LANCZOS).save(os.path.join(IMG, path), 'WEBP', quality=q, method=6)


def damaged(im):
    """복원 예시용: 빛바래고 긁히고 접힌 옛 사진 (복원한 사진에서 거꾸로 만든다)"""
    w, h = im.size
    rnd = random.Random(7)
    g = ImageOps.grayscale(im).filter(ImageFilter.GaussianBlur(1.6))
    old = ImageOps.colorize(g, (58, 40, 26), (236, 214, 176)).convert('RGB')
    old = ImageEnhance.Contrast(old).enhance(0.72)
    old = Image.blend(old, Image.new('RGB', (w, h), (214, 190, 150)), 0.18)
    d = ImageDraw.Draw(old)
    for _ in range(int(w * h / 260)):          # 먼지
        x, y = rnd.randrange(w), rnd.randrange(h)
        c = rnd.choice([(250, 240, 222), (78, 60, 44)])
        r = rnd.choice([0, 0, 0, 1])
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    for _ in range(14):                         # 긁힌 자국
        x = rnd.randrange(w); y0 = rnd.randrange(h // 2); L = rnd.randrange(h // 5, int(h * 0.8))
        d.line([(x, y0), (x + rnd.randrange(-30, 30), min(h, y0 + L))], fill=(246, 236, 214), width=rnd.choice([1, 1, 2]))
    for k in range(2):                          # 접힌 자국
        y = int(h * (0.38 + 0.27 * k)) + rnd.randrange(-20, 20)
        d.line([(0, y), (w, y + rnd.randrange(-14, 14))], fill=(238, 226, 200), width=3)
        d.line([(0, y + 3), (w, y + 3)], fill=(120, 96, 70), width=1)
    stain = Image.new('L', (w, h), 0)           # 누런 얼룩
    ImageDraw.Draw(stain).ellipse((int(w * 0.55), int(h * 0.02), int(w * 1.15), int(h * 0.42)), fill=120)
    stain = stain.filter(ImageFilter.GaussianBlur(w // 10))
    old = Image.composite(Image.new('RGB', (w, h), (196, 158, 96)), old, stain)
    vig = Image.new('L', (w, h), 0)             # 가장자리 바램
    ImageDraw.Draw(vig).ellipse((-w * 0.2, -h * 0.15, w * 1.2, h * 1.15), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(min(w, h) // 7))
    old = Image.composite(old, Image.new('RGB', (w, h), (120, 92, 62)), vig)
    corner = Image.new('L', (w, h), 0)          # 찢어진 모서리
    ImageDraw.Draw(corner).polygon([(w, h * 0.80), (w, h), (w * 0.84, h)], fill=255)
    old.paste(PAPER, mask=corner)
    return old


def examples():
    """서비스마다 대표 예시(4:5)와 전후 비교 세트"""
    made = {}
    afters = {}
    for sid, _label, _svc, _a, _b in SETS:
        b, a = split(sid)
        afters[sid] = a
        bb = crop_ratio(b, 3, 4, 0.5, 0.35)
        aa = crop_ratio(a, 4, 5, 0.5, 0.3)
        for wpx in (240, 480):
            webp(bb, f'show/{sid}-b-{wpx}.webp', wpx, wpx * 4 // 3, 78)
        for wpx in (560, 800):
            webp(aa, f'show/{sid}-a-{wpx}.webp', wpx, wpx * 5 // 4, 82)
        made['set-' + sid] = (bb, aa)
    # 보정 전후(같은 구도): 비교 슬라이더
    b, a = split('retouch')
    b3, a3 = crop_ratio(b, 3, 4, 0.5, 0.4), crop_ratio(a, 3, 4, 0.5, 0.4)
    for wpx in (480, 720):
        webp(b3, f'cmp/retouch-b-{wpx}.webp', wpx, wpx * 4 // 3, 82)
        webp(a3, f'cmp/retouch-a-{wpx}.webp', wpx, wpx * 4 // 3, 82)
    # 복원 전후: 복원한 사진에서 옛 사진을 만든다
    rs = load('s-restore')
    old = damaged(rs)
    for wpx in (480, 720):
        webp(old, f'cmp/restore-b-{wpx}.webp', wpx, wpx * 5 // 4, 80)
        webp(rs, f'cmp/restore-a-{wpx}.webp', wpx, wpx * 5 // 4, 82)
    made['restore-old'] = old
    src = {'newborn': load('s-newborn'), 'baby50': load('s-baby50'), 'dol': load('s-dol'), 'extfamily': load('s-extfamily'),
           'wedding': load('s-wedding'), 'restore': rs, 'baby100': afters['baby100'], 'family': afters['family'],
           'id': afters['id'], 'profile': afters['profile'], 'couple': afters['couple'], 'retouch': afters['retouch']}
    cy = {'baby100': 0.35, 'family': 0.45, 'id': 0.3, 'profile': 0.3, 'couple': 0.35, 'retouch': 0.35}
    for k, im in src.items():
        im = crop_ratio(im, 4, 5, 0.5, cy.get(k, 0.5))
        for wpx in (360, 560, 800):
            webp(im, f'ex/{k}-{wpx}.webp', wpx, wpx * 5 // 4, 80)
        webp(crop_ratio(im, 1, 1, 0.5, 0.3), f'ex/{k}-sq-160.webp', 160, 160, 76)
        made[k] = im
    return made


def rounded(im, r):
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=r, fill=255)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), m)
    return out


def print_frame(im, w, border=None):
    border = border or max(8, w // 28)
    h = int(w * im.size[1] / im.size[0])
    p = Image.new('RGB', (w + border * 2, h + border * 2), WHITE)
    p.paste(im.resize((w, h), Image.LANCZOS), (border, border))
    return p


def shadowed(canvas, piece, xy, rot=0, blur=22, alpha=70):
    piece = piece.convert('RGBA')
    if rot:
        piece = piece.rotate(rot, resample=Image.BICUBIC, expand=True)
    sh = Image.new('RGBA', (piece.width + 120, piece.height + 120), (0, 0, 0, 0))
    a = piece.split()[3].point(lambda v: alpha if v > 0 else 0)
    sh.paste((60, 44, 30, 255), (60, 76), a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(sh, (xy[0] - 60, xy[1] - 60))
    canvas.alpha_composite(piece, xy)


def mark(size, bg=True):
    """사진소 마크: 차콜 둥근 사각형 위 아이보리 카메라"""
    s = size / 48.0
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if bg:
        d.rounded_rectangle((0, 0, size - 1, size - 1), radius=int(11 * s), fill=INK)
    d.rounded_rectangle((18 * s, 11 * s, 30 * s, 18 * s), radius=int(2 * s), fill=PAPER)
    d.rounded_rectangle((9 * s, 15 * s, 39 * s, 37 * s), radius=int(4.5 * s), fill=PAPER)
    d.ellipse(((24 - 7.4) * s, (26 - 7.4) * s, (24 + 7.4) * s, (26 + 7.4) * s), fill=INK)
    d.ellipse(((24 - 3.5) * s, (26 - 3.5) * s, (24 + 3.5) * s, (26 + 3.5) * s), fill=SAND)
    d.ellipse(((33.6 - 1.7) * s, (19.6 - 1.7) * s, (33.6 + 1.7) * s, (19.6 + 1.7) * s), fill=INK)
    return im


def wrap(text, f, width, d):
    words, lines, cur = text.split(' '), [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def brand(c, x, y, size=46):
    d = ImageDraw.Draw(c)
    c.alpha_composite(mark(size), (x, y))
    d.text((x + size + 14, y + size * 0.08), '사진소', font=font('x', int(size * 0.72)), fill=INK)
    tw = d.textlength('사진소', font=font('x', int(size * 0.72)))
    d.text((x + size + 22 + tw, y + size * 0.3), 'SAJINSO', font=font('s', int(size * 0.36)), fill=GRAY)


def og(name, title, sub, img):
    W, H = 1200, 630
    c = Image.new('RGBA', (W, H), PAPER + (255,))
    d = ImageDraw.Draw(c)
    pr = print_frame(crop_ratio(img, 4, 5), 356, 14)
    shadowed(c, pr, (W - pr.width - 92, 64), rot=2.0)
    x = 84
    brand(c, x, 76)
    size = 66
    while True:
        tf = font('x', size)
        lines = [ln for part in title.split('\n') for ln in wrap(part, tf, 600, d)]
        one = all(len(wrap(part, tf, 600, d)) == 1 for part in title.split('\n'))
        if (one and len(lines) <= 3) or size <= 44:
            break
        size -= 4
    y = 196
    for ln in lines[:3]:
        d.text((x, y), ln, font=tf, fill=INK)
        y += int(size * 1.26)
    sf = font('m', 27)
    y += 12
    for ln in wrap(sub, sf, 600, d)[:2]:
        d.text((x, y), ln, font=sf, fill=GRAY)
        y += 40
    py = max(y + 24, 494)
    d.rounded_rectangle((x, py, x + 392, py + 54), radius=27, fill=INK)
    d.text((x + 28, py + 12), '사진 몇 장으로, 이틀 안에', font=font('b', 25), fill=PAPER)
    c.convert('RGB').save(os.path.join(IMG, 'og', name + '.jpg'), quality=86, progressive=True)


def tier_services(price):
    out = []
    for s in SERVICES:
        if s['price1'] == price:
            out.append((s, '1장'))
    for s in SERVICES:
        if s['price3'] == price:
            out.append((s, '3장'))
    return out


def shop(made):
    W = 1000
    for price in TIERS:
        c = Image.new('RGBA', (W, W), PAPER + (255,))
        d = ImageDraw.Draw(c)
        svc = tier_services(price)
        picks = []
        for s, _ in svc:
            if s['ex'] not in picks:
                picks.append(s['ex'])
        picks = picks[:3]
        if len(picks) == 1:
            pr = print_frame(made[picks[0]], 440, 16)
            shadowed(c, pr, ((W - pr.width) // 2, 60), rot=-1.5)
        elif len(picks) == 2:
            for k, (x, y, r) in zip(picks, [(120, 96, -4), (480, 70, 3.5)]):
                pr = print_frame(made[k], 380, 14)
                shadowed(c, pr, (x, y), rot=r)
        else:
            for k, (x, y, r) in zip([picks[1], picks[2], picks[0]], [(70, 110, -5), (560, 110, 5), (300, 60, 0)]):
                pr = print_frame(made[k], 340, 13)
                shadowed(c, pr, (x, y), rot=r)
        d.rectangle((0, 720, W, W), fill=WHITE)
        brand(c, 60, 752, 52)
        price_txt = f'{price:,}원'
        d.text((60, 830), '맞춤 사진 제작', font=font('x', 46), fill=INK)
        tw = d.textlength('맞춤 사진 제작 ', font=font('x', 46))
        d.text((60 + tw, 830), price_txt, font=font('x', 46), fill=SAND)
        menu = ', '.join(f"{s['name']} {n}" for s, n in svc)
        lines = wrap(menu, font('m', 25), W - 120, d)
        y = 900
        for ln in lines[:2]:
            d.text((60, y), ln, font=font('m', 25), fill=GRAY)
            y += 36
        c.convert('RGB').save(os.path.join(IMG, 'shop', f'{price}.jpg'), quality=88, progressive=True)


def icons():
    big = mark(1024)
    for s in (16, 32, 48, 96, 180, 192, 512):
        name = {180: 'apple-touch-icon.png', 192: 'icon-192.png', 512: 'icon-512.png'}.get(s, f'favicon-{s}.png')
        big.resize((s, s), Image.LANCZOS).save(os.path.join(IMG, 'icons', name))
    big.resize((48, 48), Image.LANCZOS).save(os.path.join(OUT, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
    m = Image.new('RGBA', (512, 512), INK + (255,))
    m.alpha_composite(mark(380, bg=False), (66, 66))
    m.save(os.path.join(IMG, 'icons', 'icon-maskable-512.png'))


if __name__ == '__main__':
    made = examples()
    icons()
    og('home', '사진관에 가지 않아도,\n특별한 한 장', '100일·돌사진부터 가족사진, 증명·프로필, 웨딩, 보정·복원까지', made['set-family'][1])
    for s in SERVICES:
        og(s['id'], s['h1'], s['sub'], made[s['ex']])
    og('menu', '사진소 메뉴와 가격', '12가지 사진, 1장 9,900원부터', made['baby100'])
    og('guide', '사진, 이렇게 고르면 잘 나와요', '사진소 결과물이 잘 나오는 원본 사진 고르는 법', made['profile'])
    og('faq', '사진소 자주 묻는 질문', '주문하기 전에 궁금한 것들을 모았어요', made['couple'])
    shop(made)
    print('images done ->', IMG)
