"""v5 sprites: drone outfits + street-life decor."""
from PIL import Image, ImageDraw
import math, random
from sprites import canvas, box, box_up, outline, hexc, shade, NEON, LIGHT

R = random.Random(777)


def drone_outfit(kind='vigia', frame=0):
    """32x32 creature frame. kind: vigia (red eye), entrega (carries a box), policia (red/blue)."""
    im = canvas(1, 1); d = ImageDraw.Draw(im)
    bob = (0, 1, 2, 1)[frame % 4]
    hz = 12 + bob                       # hover height
    d.ellipse([13, 26, 25, 29], fill=(8, 8, 12, 255))           # shadow on the ground
    body = hexc('3a404c') if kind != 'policia' else hexc('20232b')
    cx, cy = 20 - hz // 2, 27 - hz            # body centre after projection
    # arms + rotors
    for ax, ay in ((-7, -5), (7, -5), (-7, 4), (7, 4)):
        x, y = cx + ax, cy + ay
        d.line([(cx, cy), (x, y)], fill=hexc('22252c'))
        blur = hexc('b9c3d6') if frame % 2 == 0 else hexc('6b7385')
        d.line([(x - 4, y), (x + 4, y)], fill=blur)
        d.line([(x - 2, y - 1), (x + 2, y - 1)], fill=shade(blur, 0.8))
    box(d, cx - 4, cy - 3, cx + 4, cy + 3, 3, body)
    if kind == 'entrega':
        box(d, cx - 3, cy + 3, cx + 3, cy + 8, 4, hexc('b07a3c'))
        d.line([(cx - 1, cy + 1), (cx - 1, cy + 3)], fill=hexc('15151a'))
    eye = NEON['vermelho'] if kind == 'vigia' else (NEON['ciano'] if kind == 'entrega' else (NEON['vermelho'] if frame % 2 else hexc('3b6bff')))
    d.rectangle([cx - 5, cy - 1, cx - 4, cy], fill=eye)
    if kind == 'vigia' and frame % 4 == 0:              # scan line
        for i in range(6):
            d.point((cx - 6 - i, cy + 1 + i), fill=eye)
    return outline(im, skip=(eye[:3],))


def vent(frame=0):
    im = canvas(1, 1); d = ImageDraw.Draw(im)
    d.rectangle([5, 9, 28, 28], fill=hexc('23262d'))
    for y in range(11, 27, 3):
        d.line([(7, y), (26, y)], fill=hexc('0d0e12'))
    d.rectangle([5, 9, 28, 28], outline=hexc('4a505c'))
    steam(im, 16, 20, frame, 18)
    return im


def puddle(color, frame=0):
    im = canvas(1, 1); d = ImageDraw.Draw(im)
    d.ellipse([3, 12, 30, 29], fill=(14, 16, 24, 255))
    c = NEON[color]
    rr = random.Random(3 + frame)
    for i in range(5):
        y = 15 + i * 3 + (frame % 2)
        x0 = 7 + rr.randint(0, 4); x1 = 24 + rr.randint(-3, 3)
        d.line([(x0, y), (x1, y)], fill=shade(c, (0.45, 0.7, 1.0)[(i + frame) % 3]))
    d.ellipse([3, 12, 30, 29], outline=(40, 44, 58, 255))
    return im


def terminal(frame=0):
    im = canvas(1, 1); d = ImageDraw.Draw(im)
    box_up(d, 8, 28, 30, 22, 7, hexc('2b2f38'))
    # screen on the south face, upper part
    d.rectangle([9, 11, 26, 21], fill=hexc('06140a'))
    rr = random.Random(frame * 7 + 1)
    for y in range(12, 21, 2):
        w = rr.randint(3, 15)
        d.line([(10, y), (10 + w, y)], fill=NEON['verde'][:3] + (255,))
    if frame == 2:
        d.rectangle([9, 11, 26, 21], fill=hexc('2a0608'))
        d.text((11, 11), '!!', fill=NEON['vermelho'])
    d.rectangle([9, 23, 26, 26], fill=hexc('15171c'))      # keyboard
    for x in range(10, 26, 2):
        d.point((x, 24), fill=hexc('6b7385'))
    return outline(im, skip=(NEON['verde'][:3], NEON['vermelho'][:3]))


def trash(frame=0):
    im = canvas(1, 1); d = ImageDraw.Draw(im)
    for (x, y, r, c) in ((10, 20, 7, '1b1d22'), (19, 22, 7, '23262c'), (14, 14, 6, '1e2026')):
        d.ellipse([x - r, y - r, x + r, y + r - 2], fill=hexc(c))
        d.arc([x - r, y - r, x + r, y + r - 2], 200, 260, fill=hexc('4a505c'))
    d.rectangle([22, 25, 25, 28], fill=NEON['rosa']); d.rectangle([5, 25, 8, 27], fill=NEON['ciano'])
    return outline(im, skip=(NEON['rosa'][:3], NEON['ciano'][:3]))


def koi(frame=0):
    """floating holographic koi fish, 2x2."""
    im = canvas(2, 2); d = ImageDraw.Draw(im)
    c = NEON['ciano']; p = NEON['rosa']
    d.ellipse([22, 52, 46, 60], fill=(8, 8, 14, 255))
    d.ellipse([28, 54, 40, 58], outline=c[:3] + (180,))
    ang = frame * math.pi / 2
    for i in range(14):
        t = i / 13
        x = 34 + 12 * math.cos(ang + t * 2.2) - 4
        y = 26 + 8 * math.sin(ang + t * 2.2) - 2 * (frame % 2)
        r = 7 - 5 * t
        col = (p if i < 4 else (c if i % 3 else (255, 255, 255, 255)))[:3] + (255,)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=col)
    return outline(im, color=(10, 40, 60, 255))


def datachip(frame=0):
    im = canvas(1, 1); d = ImageDraw.Draw(im)
    box(d, 12, 16, 26, 24, 2, hexc('1f2a22'))
    for x in range(12, 24, 3):
        d.line([(x, 22), (x, 24)], fill=hexc('d8b64a'))
    d.rectangle([14, 15, 19, 18], fill=NEON['verde'] if frame == 0 else shade(NEON['verde'], 0.6))
    return outline(im, skip=(NEON['verde'][:3],))


def ramen_cart():
    """2x1 noodle cart (solid), lantern and steam."""
    im = canvas(2, 1); d = ImageDraw.Draw(im)
    box_up(d, 8, 60, 30, 14, 9, hexc('5b2a1d'))
    d.rectangle([8, 10, 46, 13], fill=hexc('c23b2b'))        # awning
    for x in range(8, 46, 6):
        d.rectangle([x, 10, x + 2, 13], fill=hexc('f0e6d0'))
    d.ellipse([48, 2, 56, 12], fill=NEON['vermelho']); d.line([(52, 12), (52, 15)], fill=hexc('15151a'))
    steam(im, 22, 9, 0, 8)
    return outline(im, skip=(NEON['vermelho'][:3],))


def steam(im, cx, cy, frame, n):
    """dithered steam puff (Tibia sprites have no alpha): checkerboard of light pixels."""
    px = im.load(); rr = random.Random(99 + frame)
    for k in range(n):
        t = k / n
        x0 = cx - int(t * 4) + rr.randint(-4, 4) + (frame % 2) * 2 - 1
        y0 = cy - int(t * 18) - frame * 2 + rr.randint(-2, 2)
        r = 1 + int(t * 3)
        for y in range(y0 - r, y0 + r + 1):
            for x in range(x0 - r, x0 + r + 1):
                if 0 <= x < im.width and 0 <= y < im.height and (x - x0) ** 2 + (y - y0) ** 2 <= r * r and rr.random() < 0.75 - 0.45 * t:
                    px[x, y] = (226, 230, 238, 255) if (x * 7 + y) % 5 else (170, 176, 190, 255)
