# -*- coding: utf-8 -*-
"""사진소 이미지 만들기: 예시 사진(webp), 전후 비교, 공유(OG) 이미지, 아임웹 상품 이미지, 아이콘.
사용: python3 img.py [출력 폴더]   (기본 dist)"""
import os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import SERVICES, SERVICE, SETS, TIERS
import cv2, json
from flatlay import compose

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'dist'))
SRC = os.path.join(ROOT, 'img-src')
FONT = os.path.join(ROOT, 'fonts')
IMG = os.path.join(OUT, 'assets', 'img')
for d in ('ex', 'flat', 'cmp', 'og', 'shop', 'icons'):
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
    """복원 예시용 옛 사진: 복원한 사진을 빛바랜 세피아로 바꾸고, Figma AI로 만든 낡은 인화지 질감(접힘, 긁힘, 얼룩, 찢긴 모서리)을 입힌다"""
    w, h = im.size
    tex = Image.open(os.path.join(SRC, 'damage.png')).convert('RGB').resize((w, h), Image.LANCZOS)
    t = np.asarray(tex).astype(np.float32)
    tl = t.mean(axis=2)
    g = np.asarray(ImageOps.grayscale(im).filter(ImageFilter.GaussianBlur(1.3))).astype(np.float32) / 255
    g = 0.16 + 0.70 * g                                      # 빛바래 대비가 줄어든 사진
    lo, hi = np.array([62, 44, 30], np.float32), np.array([232, 210, 172], np.float32)
    sep = lo + (hi - lo) * g[..., None]                       # 세피아
    big = cv2.GaussianBlur(t, (0, 0), 18)
    fine = t / np.maximum(big, 1)                             # 긁힘, 먼지, 접힌 자국 (작은 무늬)
    tone = big / np.median(big.reshape(-1, 3), axis=0)        # 얼룩, 가장자리 바램 (큰 무늬)
    out = sep * fine * np.power(np.clip(tone, 0.4, 1.6), 0.9)
    fl = fine.mean(axis=2)
    white = np.clip((fl - 1.07) / 0.22, 0, 1)[..., None]     # 흰 긁힘은 인화지 바탕색으로
    out = out * (1 - white) + np.array([238, 228, 206], np.float32) * white
    sat = (t.max(axis=2) - t.min(axis=2)) / np.maximum(t.max(axis=2), 1)
    backing = ((tl > 214) & (sat < 0.07)).astype(np.float32)  # 찢어져 드러난 흰 뒷종이
    backing = cv2.GaussianBlur(backing, (0, 0), 1.0)[..., None]
    out = out * (1 - backing) + t * backing
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def examples():
    """서비스마다 대표 예시(4:5)와 전후 비교 세트"""
    made = {}
    afters = {}
    pos = {}
    for sid, _label, _svc, _a, _b in SETS:
        b, a = split(sid)
        afters[sid] = a
        bb = crop_ratio(b, 3, 4, 0.5, 0.35)
        aa = crop_ratio(a, 4, 5, 0.5, 0.3)
        scene, info = compose(os.path.join(SRC, 'flat', f'raw-{sid}.png'), bb, aa)
        for wpx in (560, 800, 1080):
            webp(scene, f'flat/{sid}-{wpx}.webp', wpx, wpx * 5 // 4, 84)
        W, H = scene.size
        ph, pr = np.array(info['phone']), np.array(info['print'])
        pos[sid] = {'b': [round(float(ph[:, 0].mean()) / W * 100, 1), round(float(ph[:, 1].max()) / H * 100 + 2.2, 1)],
                    'a': [round(float(pr[:, 0].mean()) / W * 100, 1), round(float(pr[:, 1].max()) / H * 100 + 2.2, 1)]}
        made['set-' + sid] = (bb, aa)
        made['flat-' + sid] = scene
    json.dump(pos, open(os.path.join(SRC, 'flat', 'pos.json'), 'w'), indent=1)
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
    # 신생아, 50일, 돌, 대가족, 웨딩의 대표 예시는 따로 만든 한 장짜리 원본(s-*.png)을 쓴다. 첫 화면 장면(flat)에는 전후 세트의 사진이 들어간다
    src = {'newborn': load('s-newborn'), 'baby50': load('s-baby50'), 'dol': load('s-dol'), 'extfamily': load('s-extfamily'),
           'wedding': load('s-wedding'), 'restore': rs, 'baby100': afters['baby100'], 'family': afters['family'],
           'id': afters['id'], 'profile': afters['profile'], 'couple': afters['couple'], 'retouch': afters['retouch']}
    cy = {'baby100': 0.35, 'family': 0.45, 'id': 0.3, 'profile': 0.3, 'couple': 0.35, 'retouch': 0.35, 'newborn': 0.4, 'baby50': 0.35, 'dol': 0.3, 'extfamily': 0.4, 'wedding': 0.3}
    for k, im in src.items():
        im = crop_ratio(im, 4, 5, 0.5, cy.get(k, 0.5))
        for wpx in (360, 560, 800):
            webp(im, f'ex/{k}-{wpx}.webp', wpx, wpx * 5 // 4, 80)
        webp(crop_ratio(im, 1, 1, 0.5, 0.3), f'ex/{k}-sq-160.webp', 160, 160, 76)
        made[k] = im
    # 아기 성장 사진 모음 화면: 그때 찍어 둔 사진과, 그 사진으로 만든 사진을 나란히 (같은 아기)
    bb, aa = made['set-baby50']
    for wpx in (360, 560):
        webp(crop_ratio(bb, 4, 5, 0.5, 0.45), f'ex/baby50-then-{wpx}.webp', wpx, wpx * 5 // 4, 80)
        webp(crop_ratio(aa, 4, 5, 0.5, 0.3), f'ex/baby50-now-{wpx}.webp', wpx, wpx * 5 // 4, 80)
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
    """공유 이미지 1200x630: 왼쪽 글, 오른쪽 실사 장면(휴대폰 사진과 완성 사진)"""
    W, H = 1200, 630
    c = Image.new('RGBA', (W, H), PAPER + (255,))
    d = ImageDraw.Draw(c)
    pw = 500
    ph = crop_ratio(img, pw, H, 0.5, 0.5).resize((pw, H), Image.LANCZOS)
    c.paste(ph, (W - pw, 0))
    x, tw = 72, W - pw - 72 - 56
    brand(c, x, 70)
    size = 62
    while True:
        tf = font('x', size)
        lines = [ln for part in title.split('\n') for ln in wrap(part, tf, tw, d)]
        if len(lines) <= 3 or size <= 40:
            break
        size -= 4
    y = 186
    for ln in lines[:3]:
        d.text((x, y), ln, font=tf, fill=INK)
        y += int(size * 1.26)
    sf = font('m', 25)
    y += 10
    for ln in wrap(sub, sf, tw, d)[:2]:
        d.text((x, y), ln, font=sf, fill=GRAY)
        y += 38
    py = max(y + 22, 500)
    label = '휴대폰 사진 몇 장으로'
    lw = d.textlength(label, font=font('b', 24))
    d.rounded_rectangle((x, py, x + lw + 56, py + 54), radius=27, fill=INK)
    d.text((x + 28, py + 13), label, font=font('b', 24), fill=PAPER)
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
        c = Image.new('RGBA', (W, W), WHITE + (255,))
        d = ImageDraw.Draw(c)
        svc = tier_services(price)
        sid = next((x[0] for s, _ in svc for x in SETS if x[2] == s['id']), None)
        if sid:
            top = crop_ratio(made['flat-' + sid], W, 700, 0.5, 0.55).resize((W, 700), Image.LANCZOS)
        else:
            top = crop_ratio(made[svc[0][0]['ex']], W, 700, 0.5, 0.4).resize((W, 700), Image.LANCZOS)
        c.paste(top, (0, 0))
        brand(c, 60, 742, 52)
        price_txt = f'{price:,}원'
        d.text((60, 822), '맞춤 사진 제작', font=font('x', 46), fill=INK)
        tw = d.textlength('맞춤 사진 제작 ', font=font('x', 46))
        d.text((60 + tw, 822), price_txt, font=font('x', 46), fill=SAND)
        menu = ', '.join(f"{s['name']} {n}" for s, n in svc)
        lines = wrap(menu, font('m', 25), W - 120, d)
        y = 894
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
    og('home', '사진관에 가지 않아도,\n특별한 한 장', '50일·100일·돌사진부터 가족사진, 증명·프로필, 웨딩, 보정·복원까지', made['flat-baby100'])
    og('baby', '아기 성장 사진', '50일, 100일, 돌. 성장앨범 계약 없이 필요한 때에 한 장씩', made['flat-dol'])
    flat_of = {x[2]: 'flat-' + x[0] for x in SETS}
    for s in SERVICES:
        og(s['id'], s['h1'], s['sub'], made.get(flat_of.get(s['id'], ''), made[s['ex']]))
    og('menu', '사진소 메뉴와 가격', '12가지 사진, 1장 9,900원부터', made['flat-family'])
    og('guide', '사진, 이렇게 고르면 잘 나와요', '사진소 결과물이 잘 나오는 원본 사진 고르는 법', made['flat-profile'])
    og('faq', '사진소 자주 묻는 질문', '주문하기 전에 궁금한 것들을 모았어요', made['flat-couple'])
    shop(made)
    print('images done ->', IMG)
