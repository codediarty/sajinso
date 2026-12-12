# -*- coding: utf-8 -*-
"""Figma AI로 만든 실사 장면(휴대폰 화면은 초록, 인화지 사진 칸은 자홍색)에 실제 전후 사진을 끼워 넣는다.
초록 칸에는 '휴대폰에 있던 사진', 자홍 칸에는 '완성 사진'. 장면의 빛(밝기 변화)은 그대로 살린다."""
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(ROOT, 'fonts')


def _mask(bgr, kind):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    if kind == 'green':
        m = (h >= 40) & (h <= 85) & (s >= 110) & (v >= 90)
    else:  # magenta
        m = (h >= 138) & (h <= 165) & (s >= 110) & (v >= 90)
    m = m.astype(np.uint8) * 255
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    if n < 2:
        raise ValueError('no ' + kind + ' area')
    i = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    m = (lab == i).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    filled = np.zeros_like(m)
    cv2.drawContours(filled, cs, -1, 255, -1)
    return filled, max(cs, key=cv2.contourArea)


def _order(pts):
    """네 꼭짓점: 왼쪽 위, 오른쪽 위, 오른쪽 아래, 왼쪽 아래"""
    pts = np.array(pts, dtype=np.float32)
    c = pts.mean(axis=0)
    ang = np.arctan2(pts[:, 1] - c[1], pts[:, 0] - c[0])
    pts = pts[np.argsort(ang)]            # -pi..pi: 왼쪽 위부터 시계 방향이 되도록 정렬
    s = pts.sum(axis=1)
    k = int(np.argmin(s))
    return np.roll(pts, -k, axis=0)


def _quad(cnt, rounded):
    if not rounded:
        peri = cv2.arcLength(cnt, True)
        for eps in (0.01, 0.015, 0.02, 0.03, 0.04):
            ap = cv2.approxPolyDP(cnt, eps * peri, True)
            if len(ap) == 4 and cv2.isContourConvex(ap):
                return _order(ap.reshape(4, 2))
    box = cv2.boxPoints(cv2.minAreaRect(cnt))
    return _order(box)


def _light(bgr, mask, kind):
    """칸 안의 밝기 변화(창빛, 그늘)를 0.82~1.06 배율로"""
    ch = bgr[..., 1] if kind == 'green' else np.maximum(bgr[..., 2], bgr[..., 0])
    ch = ch.astype(np.float32)
    inside = mask > 0
    med = float(np.median(ch[inside]))
    lum = np.where(inside, ch / max(med, 1), 1.0).astype(np.float32)
    lum = cv2.GaussianBlur(lum, (0, 0), 9)
    return np.clip(lum, 0.82, 1.06)


def phone_screen(photo, w, h, clock='9:41'):
    """사진 앱으로 사진을 띄운 휴대폰 화면(검은 바탕, 위 상태 표시줄)"""
    scr = Image.new('RGB', (w, h), (0, 0, 0))
    pw = w
    ph = int(round(pw * photo.height / photo.width))
    if ph > h * 0.86:
        ph = int(h * 0.86); pw = int(round(ph * photo.width / photo.height))
    scr.paste(photo.resize((pw, ph), Image.LANCZOS), ((w - pw) // 2, (h - ph) // 2 + int(h * 0.01)))
    d = ImageDraw.Draw(scr)
    fs = max(10, int(w * 0.062))
    f = ImageFont.truetype(os.path.join(FONT, 'Pretendard-SemiBold.otf'), fs)
    top = int(h * 0.028)
    d.text((int(w * 0.11), top), clock, font=f, fill=(255, 255, 255))
    # 배터리, 신호 (작게)
    bx, by, bw, bh = int(w * 0.80), top + int(fs * 0.18), int(w * 0.085), int(fs * 0.62)
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=max(2, bh // 4), outline=(255, 255, 255), width=max(1, fs // 12))
    d.rectangle((bx + 3, by + 3, bx + int(bw * 0.72), by + bh - 3), fill=(255, 255, 255))
    for i in range(4):
        x = int(w * 0.66) + i * int(fs * 0.36)
        hh = int(bh * (0.35 + 0.22 * i))
        d.rectangle((x, by + bh - hh, x + int(fs * 0.22), by + bh), fill=(255, 255, 255))
    # 아래 홈 막대
    d.rounded_rectangle((int(w * 0.34), int(h * 0.972), int(w * 0.66), int(h * 0.972) + max(3, int(h * 0.006))), radius=3, fill=(235, 235, 235))
    return scr


def _place(scene, content, quad, mask, light, feather=1.2, gloss=0.0):
    H, W = scene.shape[:2]
    cw, ch = content.size
    src = np.float32([[0, 0], [cw, 0], [cw, ch], [0, ch]])
    M = cv2.getPerspectiveTransform(src, quad.astype(np.float32))
    c = cv2.cvtColor(np.asarray(content), cv2.COLOR_RGB2BGR)
    warped = cv2.warpPerspective(c, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    warped *= light[..., None]
    if gloss:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        g = np.clip(1 - np.abs((xx + yy) - (W * 0.55 + H * 0.15)) / (H * 0.45), 0, 1) * gloss * 255
        warped = warped + g[..., None]
    m = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=1).astype(np.float32) / 255
    m = cv2.GaussianBlur(m, (0, 0), feather)[..., None]
    out = scene.astype(np.float32) * (1 - m) + np.clip(warped, 0, 255) * m
    return out


def _despill(img, mask, kind):
    ring = cv2.dilate(mask, np.ones((9, 9), np.uint8)) & ~cv2.dilate(mask, np.ones((3, 3), np.uint8))
    b, g, r = img[..., 0], img[..., 1], img[..., 2]
    sel = ring > 0
    if kind == 'green':
        lim = np.maximum(r, b)
        fix = sel & (g > lim)
        g[fix] = lim[fix]
    else:
        lim = g + 6
        fix = sel & (np.minimum(r, b) > lim)
        r[fix] = np.minimum(r[fix], lim[fix]); b[fix] = np.minimum(b[fix], lim[fix])
    return img


def compose(scene_path, before, after, out_path=None, clock='9:41'):
    """scene_path: Figma 장면 PNG. before: 휴대폰 화면에 띄울 사진, after: 인화 사진에 넣을 사진 (PIL)."""
    bgr = cv2.imread(scene_path, cv2.IMREAD_COLOR)
    gm, gc = _mask(bgr, 'green')
    mm, mc = _mask(bgr, 'magenta')
    gq, mq = _quad(gc, rounded=True), _quad(mc, rounded=False)
    # 휴대폰 화면: 세로가 긴 쪽이 위아래가 되도록
    e1, e2 = np.linalg.norm(gq[1] - gq[0]), np.linalg.norm(gq[3] - gq[0])
    if e1 > e2:      # 가로가 더 길게 잡혔으면 한 칸 돌린다
        gq = np.roll(gq, 1, axis=0); e1, e2 = e2, e1
    sw, sh = int(round(e1)) * 2, int(round(e2)) * 2
    screen = phone_screen(before, sw, sh, clock)
    # 인화지: 사진 칸 비율에 맞게 자른다
    p1, p2 = np.linalg.norm(mq[1] - mq[0]), np.linalg.norm(mq[3] - mq[0])
    if p1 > p2 and after.height > after.width:
        mq = np.roll(mq, 1, axis=0); p1, p2 = p2, p1
    ratio = p1 / p2
    aw, ah = after.size
    if aw / ah > ratio:
        nw = int(ah * ratio); crop = after.crop(((aw - nw) // 2, 0, (aw - nw) // 2 + nw, ah))
    else:
        nh = int(aw / ratio); y0 = int((ah - nh) * 0.35); crop = after.crop((0, y0, aw, y0 + nh))
    out = bgr.astype(np.float32)
    out = _place(out, screen, gq, gm, np.ones(gm.shape, np.float32) * 0.97, feather=1.0, gloss=0.035)
    out = _place(out, crop, mq, mm, _light(bgr, mm, 'magenta'), feather=1.0)
    out = np.clip(out, 0, 255).astype(np.uint8)
    out = _despill(out, gm, 'green')
    out = _despill(out, mm, 'magenta')
    img = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
    if out_path:
        img.save(out_path)
    return img, {'phone': gq.round(1).tolist(), 'print': mq.round(1).tolist(), 'phone_area': int((gm > 0).sum()), 'print_area': int((mm > 0).sum())}
