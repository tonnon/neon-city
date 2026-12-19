"""v6 street kit: asphalt, lane markings, crosswalks, sidewalks with curbs, street furniture."""
from PIL import Image, ImageDraw
import random
from sprites import canvas, box, box_up, outline, hexc, shade, NEON

ASPH = (31, 34, 41)
SIDE = (92, 98, 111)
JOINT = (62, 66, 76)
CURB = (142, 148, 160)
CURB_DARK = (24, 26, 31)
WHITE = (214, 218, 226)
YELLOW = (222, 180, 58)


def _noise(im, base, amp, seed, density=1.0):
    px = im.load(); r = random.Random(seed)
    for y in range(32):
        for x in range(32):
            if r.random() < density:
                k = r.randint(-amp, amp)
                px[x, y] = tuple(max(0, min(255, c + k)) for c in base) + (255,)


def asphalt(v=0):
    im = Image.new('RGBA', (32, 32)); _noise(im, ASPH, 4, 100 + v)
    d = ImageDraw.Draw(im); r = random.Random(200 + v)
    for _ in range(3):                                   # specks of aggregate
        x, y = r.randint(0, 31), r.randint(0, 31)
        d.point((x, y), fill=(50, 54, 62))
    if v == 3:                                           # a thin crack
        x, y = r.randint(4, 24), r.randint(4, 24)
        for i in range(9):
            d.point((x + i, y + (i // 3) % 2), fill=(18, 20, 25))
    return im


def lane_dash(vertical, v=0):
    im = asphalt(v); d = ImageDraw.Draw(im)
    if vertical:
        d.rectangle([14, 4, 17, 27], fill=YELLOW); d.line([(14, 4), (14, 27)], fill=shade(YELLOW + (255,), 1.15)[:3])
    else:
        d.rectangle([4, 14, 27, 17], fill=YELLOW); d.line([(4, 14), (27, 14)], fill=shade(YELLOW + (255,), 1.15)[:3])
    return im


def zebra(bars_horizontal, v=0):
    """bars_horizontal: bars long along x (crossing a vertical road)."""
    im = asphalt(v); d = ImageDraw.Draw(im)
    for k in (2, 13, 24):
        if bars_horizontal:
            d.rectangle([1, k, 30, k + 5], fill=WHITE)
        else:
            d.rectangle([k, 1, k + 5, 30], fill=WHITE)
    _wear(im, v)
    return im


def stop_line(side):
    im = asphalt(1); d = ImageDraw.Draw(im)
    if side in 'NS':
        y = 2 if side == 'N' else 26
        d.rectangle([0, y, 31, y + 3], fill=WHITE)
    else:
        x = 2 if side == 'W' else 26
        d.rectangle([x, 0, x + 3, 31], fill=WHITE)
    return im


def _wear(im, v):
    px = im.load(); r = random.Random(300 + v)
    for _ in range(18):
        x, y = r.randint(0, 31), r.randint(0, 31)
        if px[x, y][0] > 150:
            px[x, y] = (150, 154, 162, 255)


def manhole():
    im = asphalt(2); d = ImageDraw.Draw(im)
    d.ellipse([7, 7, 25, 25], fill=(48, 51, 58), outline=(14, 15, 18))
    for k in range(10, 23, 3):
        d.line([(10, k), (22, k)], fill=(33, 35, 41))
    d.arc([7, 7, 25, 25], 200, 290, fill=(74, 78, 88))
    return im


def drain(side):
    im = asphalt(1); d = ImageDraw.Draw(im)
    if side in 'NS':
        y = 1 if side == 'N' else 24
        d.rectangle([8, y, 23, y + 6], fill=(12, 13, 16))
        for x in range(9, 23, 2):
            d.line([(x, y + 1), (x, y + 5)], fill=(70, 74, 84))
    else:
        x = 1 if side == 'W' else 24
        d.rectangle([x, 8, x + 6, 23], fill=(12, 13, 16))
        for y in range(9, 23, 2):
            d.line([(x + 1, y), (x + 5, y)], fill=(70, 74, 84))
    return im


def sidewalk(v=0, curb='', nub=''):
    """concrete slabs 16x16; curb = sides that face the road (N,S,E,W), nub = diagonal corners touching road."""
    im = Image.new('RGBA', (32, 32)); _noise(im, SIDE, 3, 500 + v)
    d = ImageDraw.Draw(im)
    for k in (0, 16):
        d.line([(0, k), (31, k)], fill=JOINT); d.line([(k, 0), (k, 31)], fill=JOINT)
        d.line([(1, k + 1), (31, k + 1)], fill=shade(SIDE + (255,), 1.12)[:3])
        d.line([(k + 1, 1), (k + 1, 31)], fill=shade(SIDE + (255,), 1.12)[:3])
    r = random.Random(600 + v)
    if v == 2:
        x, y = r.randint(3, 25), r.randint(3, 25)
        d.ellipse([x, y, x + 5, y + 3], fill=shade(SIDE + (255,), 0.85)[:3])
    # curb: 5 px light stone strip, 1 px top highlight, 2 px dark shadow toward the road
    for s in curb:
        if s == 'N':
            d.rectangle([0, 0, 31, 6], fill=CURB); d.line([(0, 6), (31, 6)], fill=(176, 182, 194)); d.rectangle([0, 0, 31, 1], fill=CURB_DARK)
        if s == 'S':
            d.rectangle([0, 25, 31, 31], fill=CURB); d.line([(0, 25), (31, 25)], fill=(176, 182, 194)); d.rectangle([0, 30, 31, 31], fill=CURB_DARK)
        if s == 'W':
            d.rectangle([0, 0, 6, 31], fill=CURB); d.line([(6, 0), (6, 31)], fill=(176, 182, 194)); d.rectangle([0, 0, 1, 31], fill=CURB_DARK)
        if s == 'E':
            d.rectangle([25, 0, 31, 31], fill=CURB); d.line([(25, 0), (25, 31)], fill=(176, 182, 194)); d.rectangle([30, 0, 31, 31], fill=CURB_DARK)
    for s in nub:
        x = 0 if 'W' in s else 25; y = 0 if 'N' in s else 25
        d.rectangle([x, y, x + 6, y + 6], fill=CURB)
        dx = x if 'W' in s else x + 5; dy = y if 'N' in s else y + 5
        d.rectangle([dx, dy, dx + 1, dy + 1], fill=CURB_DARK)
    return im


# ------------------------------------------------------------------ furniture
def streetlight(frame=0):
    """2x2 modern street light: slim pole, head with cool LED strip."""
    im = canvas(2, 2); d = ImageDraw.Draw(im)
    d.ellipse([46, 56, 58, 61], fill=(10, 11, 14))
    box(d, 49, 56, 55, 60, 2, hexc('2e323c'))
    for h in range(2, 44):                              # pole leans up-left like every Tibia post
        x, y = 52 - h, 57 - h
        d.line([(x - 1, y), (x + 1, y)], fill=(70, 76, 88))
        d.point((x - 1, y), fill=(118, 126, 142))
    hx, hy = 52 - 44, 57 - 44
    d.polygon([(hx - 6, hy - 2), (hx + 9, hy - 2), (hx + 11, hy + 2), (hx - 4, hy + 2)], fill=(46, 50, 60))
    d.line([(hx - 4, hy + 2), (hx + 11, hy + 2)], fill=(214, 246, 255))
    d.line([(hx - 3, hy + 3), (hx + 10, hy + 3)], fill=(150, 220, 240))
    return outline(im, skip=((214, 246, 255), (150, 220, 240)))


TL_SEQ = {'a': 'G' * 5 + 'Y' + 'R' * 6, 'b': 'R' * 6 + 'G' * 5 + 'Y'}


def traffic_light(frame=0, phase='a'):
    """2x2 pole with a 3-lamp head; 12 frames cycle green/yellow/red (two opposite phases)."""
    im = canvas(2, 2); d = ImageDraw.Draw(im)
    d.ellipse([47, 57, 57, 61], fill=(10, 11, 14))
    for h in range(2, 38):
        x, y = 52 - h, 58 - h
        d.line([(x - 1, y), (x, y)], fill=(54, 58, 68))
    hx, hy = 52 - 38, 58 - 38
    box_up(d, hx - 4, hx + 4, hy + 10, 18, 3, hexc('1b1d23'))
    cols = [((60, 255, 120), 2), ((255, 205, 40), 1), ((255, 50, 60), 0)]
    on = {'G': 0, 'Y': 1, 'R': 2}[TL_SEQ[phase][frame % 12]]
    for i, (c, slot) in enumerate(cols):
        y = hy - 6 + slot * 5
        lit = (i == on)
        d.ellipse([hx - 2, y, hx + 2, y + 4], fill=c if lit else tuple(int(v * 0.25) for v in c))
    return outline(im, skip=tuple(c for c, _ in cols))


def bench(facing='S'):
    im = canvas(2, 1); d = ImageDraw.Draw(im)
    metal = hexc('3a3f4b'); wood = hexc('5a5f6e')
    # seat
    box(d, 30, 18, 60, 24, 6, wood)
    for x in (32, 56):
        d.line([(x, 25), (x, 29)], fill=(20, 22, 27)); d.line([(x - 6, 19), (x - 6, 23)], fill=(20, 22, 27))
    # backrest (north side)
    d.rectangle([24, 4, 54, 9], fill=shade(wood, 0.9)); d.line([(24, 4), (54, 4)], fill=shade(wood, 1.3))
    d.line([(26, 10), (26, 12)], fill=metal); d.line([(52, 10), (52, 12)], fill=metal)
    d.line([(24, 9), (54, 9)], fill=NEON['ciano'])
    return outline(im, skip=(NEON['ciano'][:3],))


def planter():
    """concrete planter with a small pruned tree (ref: neon street bonsai)."""
    im = canvas(2, 2); d = ImageDraw.Draw(im)
    box(d, 40, 48, 60, 60, 8, hexc('5c6170'))
    d.rectangle([33, 41, 51, 51], fill=hexc('2a1f18'))
    for h in range(0, 18):
        d.point((44 - h // 2, 46 - h), fill=(84, 58, 40)); d.point((45 - h // 2, 46 - h), fill=(60, 42, 30))
    r = random.Random(7)
    for (cx, cy, rr) in ((32, 28, 7), (40, 24, 6), (36, 19, 6), (28, 21, 5)):
        d.ellipse([cx - rr, cy - rr // 1.4, cx + rr, cy + rr // 1.4], fill=(40, 96, 62))
        d.ellipse([cx - rr + 2, cy - rr // 1.4, cx + rr - 3, cy], fill=(66, 138, 84))
        for _ in range(4):
            d.point((cx + r.randint(-rr + 2, rr - 2), cy + r.randint(-2, 2)), fill=(110, 190, 110))
    return outline(im)


def hydrant():
    im = canvas(1, 1); d = ImageDraw.Draw(im)
    red = hexc('c8262f')
    d.ellipse([10, 26, 22, 30], fill=(14, 14, 18))
    d.rectangle([12, 12, 20, 27], fill=red); d.rectangle([12, 12, 14, 27], fill=shade(red, 1.25))
    d.ellipse([11, 8, 21, 14], fill=shade(red, 1.1)); d.rectangle([15, 5, 17, 8], fill=shade(red, 0.8))
    d.rectangle([9, 17, 23, 20], fill=shade(red, 0.85)); d.rectangle([10, 26, 22, 27], fill=shade(red, 0.7))
    return outline(im)


def bollard(color='ciano'):
    im = canvas(1, 1); d = ImageDraw.Draw(im)
    d.ellipse([11, 25, 21, 29], fill=(12, 12, 16))
    d.rectangle([13, 12, 19, 27], fill=hexc('3b404c')); d.rectangle([13, 12, 14, 27], fill=hexc('5a6070'))
    d.rectangle([13, 14, 19, 16], fill=NEON[color])
    d.ellipse([12, 10, 20, 14], fill=hexc('4a505e'))
    return outline(im, skip=(NEON[color][:3],))


def trash_bin():
    im = canvas(1, 1); d = ImageDraw.Draw(im)
    d.ellipse([9, 25, 23, 30], fill=(12, 12, 16))
    d.rectangle([10, 11, 22, 27], fill=hexc('2f343f')); d.rectangle([10, 11, 12, 27], fill=hexc('454b58'))
    d.rectangle([9, 8, 23, 11], fill=hexc('3f4552'))
    d.rectangle([10, 18, 22, 19], fill=NEON['rosa'])
    return outline(im, skip=(NEON['rosa'][:3],))
