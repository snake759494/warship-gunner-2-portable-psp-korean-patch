"""Korean replacements for SHTX textures containing Japanese text (8bpp, white + alpha palette)."""
from PIL import Image, ImageDraw, ImageFont
import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FONT = os.path.join(ROOT, 'NanumSquareNeo-eHv.ttf')


def load(d):
    n = 256; w = 1 << d[10]; h = 1 << d[11]
    pal = [tuple(d[12 + i * 4:16 + i * 4]) for i in range(n)]
    px = bytearray(d[12 + n * 4:12 + n * 4 + w * h])
    return n, w, h, pal, px


def text_alpha(txt, box, amax, size=None):
    """alpha mask (L) of txt fitted into box=(w,h), scaled to amax"""
    bw, bh = box; size = size or bh + 6
    while True:
        f = ImageFont.truetype(FONT, size)
        l, t, r, b = f.getbbox(txt)
        if r - l <= bw and b - t <= bh: break
        size -= 1
    m = Image.new('L', (bw, bh), 0)
    ImageDraw.Draw(m).text(((bw - (r - l)) // 2 - l, (bh - (b - t)) // 2 - t), txt, font=f, fill=255)
    return m.point(lambda v: v * amax // 255)


def banner_alpha(txt, box, amax):
    """filled text (alpha 160) + strong outline (amax) + soft glow"""
    from PIL import ImageFilter
    bw, bh = box; size = bh + 6
    while True:
        f = ImageFont.truetype(FONT, size)
        l, t, r, b = f.getbbox(txt, stroke_width=2)
        if r - l <= bw - 4 and b - t <= bh - 4: break
        size -= 1
    pos = ((bw - (r - l)) // 2 - l, (bh - (b - t)) // 2 - t)
    st = Image.new('L', (bw, bh), 0); ImageDraw.Draw(st).text(pos, txt, font=f, fill=255, stroke_width=2, stroke_fill=255)
    fi = Image.new('L', (bw, bh), 0); ImageDraw.Draw(fi).text(pos, txt, font=f, fill=255)
    gl = st.filter(ImageFilter.GaussianBlur(2))
    out = Image.new('L', (bw, bh))
    out.putdata([max(g * 60 // 255, s * amax // 255 if s > fv else 0, fv * 160 // 255) for g, s, fv in zip(gl.getdata(), st.getdata(), fi.getdata())])
    return out


def paint(d, jobs):
    """jobs: list of (clear_rect(x0,y0,x1,y1), txt, amax). white text; nearest alpha palette entry"""
    n, w, h, pal, px = load(d)
    import collections
    for (x0, y0, x1, y1), txt, amax in jobs:
        C = collections.Counter(pal[px[y * w + x]][:3] for y in range(y0, y1) for x in range(x0, x1) if pal[px[y * w + x]][3] > 0)
        fam = C.most_common(1)[0][0]
        cand = [i for i, c in enumerate(pal) if c[:3] == fam]
        if isinstance(amax, tuple) and amax[0] == 'banner': m = banner_alpha(txt, (x1 - x0, y1 - y0), amax[1])
        elif isinstance(amax, tuple) and amax[0] == 'knock': m = text_alpha(txt, (x1 - x0, y1 - y0), 255).point(lambda v: 255 - v)
        else: m = text_alpha(txt, (x1 - x0, y1 - y0), amax)
        for y in range(y0, y1):
            for x in range(x0, x1):
                a = m.getpixel((x - x0, y - y0))
                px[y * w + x] = min(cand, key=lambda i: abs(pal[i][3] - a))
    return d[:12 + n * 4] + bytes(px) + d[12 + n * 4 + w * h:]


def maxalpha(d, rect):
    n, w, h, pal, px = load(d)
    x0, y0, x1, y1 = rect
    return max(pal[px[y * w + x]][3] for y in range(y0, y1) for x in range(x0, x1))


BANNER = [((0, 0, 186, 44), '작전성공', None), ((0, 44, 186, 88), '작전실패', None)]
SUPER = [((5, 33, 89, 51), '초병기전', None), ((5, 62, 89, 80), '초병기전', None)]
RESULT = [((4, 4, 236, 58), '작전성공', ('banner', 255)), ((4, 63, 236, 117), '작전실패', ('banner', 255)),
          ((4, 161, 236, 219), '작전중지', ('banner', 255))]
LABELS = [((163, 5, 212, 21), '미탑재', ('knock',)), ((182, 107, 247, 122), '수중무장', ('knock',)),
          ((182, 133, 247, 147), '자동무장', ('knock',))]
TARGETS = {('CHR', 33): [((203, 75, 253, 93), '없음', 255)], ('CHR', 49): RESULT, ('CHR', 39): LABELS, ('EVT', 294): BANNER, ('EVT', 295): BANNER, ('DSN', 206): SUPER}


GAL = {7: 'Galmuri7.ttf', 9: 'Galmuri9.ttf', 11: 'Galmuri11.ttf'}


def opaque(d, jobs):
    """jobs: (rect, text, font, align, fg) on opaque textures. rect cleared with border-majority colour;
    font: int -> Galmuri<size> (crisp), ('nanum', size) -> antialiased NanumSquareNeo bRg.
    align: 'l','r','c'. fg: RGB or None (= brightest common colour in rect)."""
    import collections
    n, w, h, pal, px = load(d)
    def near(c):
        return min(range(256), key=lambda i: sum((a - b) ** 2 for a, b in zip(pal[i][:3], c)) + (0 if pal[i][3] > 200 else 10 ** 6))
    for (x0, y0, x1, y1), txt, font, align, fg in jobs:
        side = None
        if isinstance(fg, dict): side = fg.get('side'); fg = fg.get('fg')
        if side:
            xs = (range(max(0, x0 - 3), x0) if 'l' in side else range(0)), (range(x1, min(w, x1 + 3)) if 'r' in side else range(0))
            bgi = collections.Counter(px[y * w + x] for y in range(y0, y1) for r in xs for x in r).most_common(1)[0][0]
        elif pal[collections.Counter(px[y * w + x] for y in range(y0, y1) for x in range(x0, x1)).most_common(1)[0][0]][3] < 128:
            bgi = collections.Counter(px[y * w + x] for y in range(y0, y1) for x in range(x0, x1)).most_common(1)[0][0]
        else:
            ins = sorted((px[y * w + x] for y in range(y0, y1) for x in range(x0, x1)), key=lambda i: sum(pal[i][:3]))
            bgi = collections.Counter(ins[len(ins) // 6: len(ins) * 3 // 5]).most_common(1)[0][0]
        bg = pal[bgi][:3]
        if fg is None:
            C = collections.Counter(px[y * w + x] for y in range(y0, y1) for x in range(x0, x1))
            fg = max((pal[i][:3] for i, c in C.items() if c > 3), key=lambda c: sum(abs(a - b) for a, b in zip(c, bg)))
        for y in range(y0, y1):
            for x in range(x0, x1): px[y * w + x] = bgi
        lines = txt.split('|'); bw, bh = x1 - x0, y1 - y0
        if isinstance(font, int):
            f = ImageFont.truetype(os.path.join(ROOT, 'tools', 'fonts', GAL[font]), font + 1 if font == 11 else font + (1 if font == 9 else 1)); aa = False; lh = font + 1
        else:
            f = ImageFont.truetype(os.path.join(ROOT, 'NanumSquareNeo-cBd.ttf'), font[1]); aa = True; lh = font[2] if len(font) > 2 else font[1] + 2
        m = Image.new('L', (bw, bh), 0); dr = ImageDraw.Draw(m)
        if not aa: dr.fontmode = '1'
        ty = (bh - lh * len(lines)) // 2
        for k, ln in enumerate(lines):
            l, t, r, b = dr.textbbox((0, 0), ln, font=f)
            tx = {'l': -l, 'r': bw - r, 'c': (bw - (r - l)) // 2 - l}[align]
            dr.text((tx, ty + k * lh + (lh - (b - t)) // 2 - t), ln, font=f, fill=255)
        cache = {}
        for y in range(bh):
            for x in range(bw):
                a = m.getpixel((x, y))
                if a < 24: continue
                c = tuple(int(bg[j] + (fg[j] - bg[j]) * a / 255) for j in range(3))
                if c not in cache: cache[c] = near(c)
                px[(y0 + y) * w + x0 + x] = cache[c]
    return d[:12 + n * 4] + bytes(px) + d[12 + n * 4 + w * h:]


N12 = ('nanum', 11, 12)
CHART = [((150, 6, 330, 32), '전투 화면 조작 일람', ('nanum', 19, 22), 'c', None),
         ((40, 32, 90, 46), '좌선회', N12, 'r', None), ((408, 32, 470, 46), '우선회', N12, 'l', None),
         ((4, 76, 110, 123), '좌우：|퀵 메뉴|상하：|속도 조절', N12, 'r', None),
         ((30, 139, 90, 153), '조준 이동', N12, 'r', None),
         ((408, 67, 500, 91), '위 방향으로|무장 전환', N12, 'l', None), ((408, 101, 470, 115), '공격', N12, 'l', None),
         ((408, 124, 500, 148), '아래 방향으로|무장 전환', N12, 'l', None), ((408, 156, 480, 170), '정밀 사격', N12, 'l', None),
         ((244, 186, 310, 201), '요격 모드', N12, 'c', None), ((328, 186, 404, 201), '전술 메뉴', N12, 'c', None)]
INTRO1 = [((0, 74, 320, 139), '때는 1년을 거슬러 올라가――|1938년4월5일0800시|윌키아 해군대학 단함 연습과정 개시', ('nanum', 14, 22), 'c', None)]
INTRO2 = [((0, 74, 320, 139), '그리고 현재――|1939년3월25일1200시|습격 2시간 후', ('nanum', 14, 22), 'c', None)]
L = {'side': 'l'}
T252 = [((9, 7, 50, 16), '공격력', 7, 'l', L), ((9, 21, 52, 30), '장전시간', 7, 'l', L), ((9, 35, 50, 44), '탄 수', 7, 'l', L),
        ((11, 49, 44, 58), '산포계', 7, 'l', {'side': 'r'}), ((9, 62, 50, 71), '사 정', 7, 'l', L)]
T249 = [((6, 9, 40, 18), '선체중량', 7, 'l', None), ((6, 22, 40, 31), '방어평가', 7, 'l', None),
        ((6, 45, 40, 54), '선체중량', 7, 'l', None), ((6, 58, 40, 67), '방어평가', 7, 'l', None),
        ((58, 22, 66, 31), '대', 7, 'c', (230, 210, 150)), ((58, 57, 66, 66), '대', 7, 'c', (230, 210, 150)),
        ((84, 22, 98, 31), '집중', 7, 'c', None), ((84, 57, 98, 66), '완전', 7, 'c', None)]
T274 = [((1, 66, 106, 76), '함선의 주력인 대함／대지', 7, 'l', None)]
W278 = (236, 226, 222)
T278 = [((32, 3, 74, 13), '작전개시', 9, 'c', None), ((32, 18, 74, 28), '장비개장', 9, 'c', W278), ((32, 33, 74, 43), '연구개발', 9, 'c', W278),
        ((32, 47, 42, 57), '연', 9, 'c', None), ((62, 47, 74, 57), '습', 9, 'c', None),
        ((32, 64, 42, 73), '기', 9, 'c', W278), ((62, 64, 74, 73), '능', 9, 'c', W278)]
T3 = [((201, 11, 233, 22), '결행시각', 7, 'c', None)]
OPAQUE = {('DSN', 252): T252, ('DSN', 249): T249, ('DSN', 274): T274, ('DSN', 278): T278, ('DSN', 3): T3, ('CHR', 43): CHART, ('EVT', 263): INTRO1, ('EVT', 264): INTRO2}


def caption(d, txt, cy, size=12):
    """Small caption over an opaque picture without erasing it: white text, dark outline, blended per pixel
    and mapped to the nearest existing palette colour (like a movie subtitle)."""
    import numpy as np
    n, w, h, pal, px = load(d)
    F = ImageFont.truetype(os.path.join(ROOT, 'NanumSquareNeo-eHv.ttf'), size * 4)
    l, t, r, b = F.getbbox(txt); W, H = r - l + 40, b - t + 40
    big = Image.new('LA', (W, H), (0, 0)); dr = ImageDraw.Draw(big)
    dr.text((20 - l, 20 - t), txt, font=F, fill=(255, 255), stroke_width=6, stroke_fill=(0, 255))
    sm = np.asarray(big.resize((W // 4, H // 4), Image.LANCZOS)).astype(np.float32) / 255
    sw, sh = W // 4, H // 4; x0 = (480 - sw) // 2; y0 = cy - sh // 2
    P = np.array([c[:3] for c in pal], np.float32); cache = {}
    for y in range(sh):
        for x in range(sw):
            a = sm[y, x, 1] * 0.92
            if a < 0.03: continue
            i = (y0 + y) * w + x0 + x
            c = tuple(int(v) for v in P[px[i]] * (1 - a) + np.full(3, 255 * sm[y, x, 0]) * a)
            if c not in cache: cache[c] = int(((P - c) ** 2).sum(1).argmin())
            px[i] = cache[c]
    return d[:12 + n * 4] + bytes(px) + d[12 + n * 4 + w * h:]


def pic0(data, txt='워십거너 2 포터블', cy=128, size=11):
    """XMB logo (PIC0.PNG, RGBA): small caption under the logo, original left as is."""
    import io
    im = Image.open(io.BytesIO(data)).convert('RGBA')
    F = ImageFont.truetype(os.path.join(ROOT, 'NanumSquareNeo-eHv.ttf'), size * 4)
    l, t, r, b = F.getbbox(txt); W, H = r - l + 40, b - t + 40
    big = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(big)
    dr.text((20 - l, 20 - t), txt, font=F, fill=(255, 255, 255, 255), stroke_width=6, stroke_fill=(20, 20, 20, 255))
    sm = big.resize((W // 4, H // 4), Image.LANCZOS)
    im.alpha_composite(sm, ((im.width - sm.width) // 2 - 6, cy - sm.height // 2))
    return im


OPAQUE_CAP = {('CHR', 17): ('워십거너 2 포터블', 165)}


def build(kind, num, d):
    if (kind, num) in OPAQUE_CAP: return caption(d, *OPAQUE_CAP[(kind, num)])
    if (kind, num) in OPAQUE: return opaque(d, OPAQUE[(kind, num)])
    jobs = [(r, t, a or maxalpha(d, r)) for r, t, a in TARGETS[(kind, num)]]
    return paint(d, jobs)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.join(ROOT, 'work'))
    for (k, i) in list(TARGETS) + list(OPAQUE) + list(OPAQUE_CAP):
        d = open(os.path.join(ROOT, 'work/unp/%s/%04d.lz' % (k, i)), 'rb').read()
        nd = build(k, i, d); assert len(nd) == len(d)
        n, w, h, pal, px = load(nd)
        im = Image.new('RGB', (w, h)); im.putdata([pal[p][:3] for p in px])
        im.resize((w * 3, h * 3), Image.NEAREST).save(os.path.join(ROOT, 'work/shots/img_%s%d.png' % (k, i)))
