"""Procedural pixel art for the cyberpunk object pack (Tibia 8.60 oblique view).
Screen projection: height h shifts a point up-left by (h, h). Light comes from the top-left,
so top faces are brightest, south faces medium, east faces darkest."""
from PIL import Image, ImageDraw
import random

rng = random.Random(1984)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)


def hexc(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def canvas(w, h):
    return Image.new('RGBA', (w * 32, h * 32), (0, 0, 0, 0))


def box(d, ax, ay, bx, by, H, base, z=0, top=None):
    """footprint [ax..bx]x[ay..by] on the ground, raised z, height H."""
    o = z
    t = top or shade(base, 1.25)
    # east face
    d.polygon([(bx - o, ay - o), (bx - o, by - o), (bx - o - H, by - o - H), (bx - o - H, ay - o - H)], fill=shade(base, 0.6))
    # south face
    d.polygon([(ax - o, by - o), (bx - o, by - o), (bx - o - H, by - o - H), (ax - o - H, by - o - H)], fill=shade(base, 0.85))
    # top
    d.rectangle([ax - o - H, ay - o - H, bx - o - H, by - o - H], fill=t)


def outline(im, color=(16, 16, 22, 255), skip=()):
    px = im.load(); W, H = im.size
    src = im.copy(); sp = src.load()
    for y in range(H):
        for x in range(W):
            if sp[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    X, Y = x + dx, y + dy
                    if 0 <= X < W and 0 <= Y < H and sp[X, Y][3] and sp[X, Y][:3] not in skip:
                        px[x, y] = color
                        break
    return im


NEON = {'rosa': hexc('ff2fb4'), 'ciano': hexc('2ff3ff'), 'verde': hexc('3dff6e'), 'amarelo': hexc('ffe23a'),
        'vermelho': hexc('ff3b3b'), 'roxo': hexc('b45cff'), 'laranja': hexc('ff9a2f')}
LIGHT = {'rosa': 184, 'ciano': 35, 'verde': 31, 'amarelo': 210, 'vermelho': 180, 'roxo': 147, 'laranja': 198, 'branco': 215, 'azul': 53}


# ---------------------------------------------------------------- cars
def car(color, facing='east', underglow=None, police=False, frame=0, hover=0):
    im = canvas(2, 2); d = ImageDraw.Draw(im)
    body = hexc(color) if isinstance(color, str) else color
    glass = hexc('1d3550'); glass_hi = hexc('6fb3e0'); dark = hexc('15151a')
    if hover:   # ground shadow for flying cars
        if facing == 'east':
            d.ellipse([10, 50, 60, 60], fill=hexc('0b0b10'))
        else:
            d.ellipse([22, 16, 46, 62], fill=hexc('0b0b10'))
    z = hover
    if facing == 'east':
        ax, ay, bx, by = 8, 42, 62, 56
        if underglow and not hover:
            d.line([(ax + 2, by + 2), (bx - 2, by + 2)], fill=NEON[underglow], width=2)
        if not hover:
            for wx in (ax + 6, bx - 14):
                d.rectangle([wx, by - 4, wx + 8, by + 1], fill=dark)
        box(d, ax, ay, bx, by, 9, body, z)
        box(d, ax + 14, ay + 2, bx - 14, by - 2, 7, glass, z + 9, top=shade(body, 1.15))
        # side windows on the south face of the cabin
        o = z + 9
        d.polygon([(ax + 16 - o, by - 2 - o), (bx - 16 - o, by - 2 - o), (bx - 16 - o - 6, by - 2 - o - 6), (ax + 16 - o - 6, by - 2 - o - 6)], fill=glass)
        d.line([(ax + 20 - o - 3, by - 2 - o - 3), (ax + 26 - o - 3, by - 2 - o - 3)], fill=glass_hi)
        # lights
        d.rectangle([bx - z - 3, by - z - 6, bx - z - 1, by - z - 3], fill=hexc('fff2a0'))      # headlight (east face)
        d.rectangle([ax - z, by - z - 6, ax - z + 2, by - z - 3], fill=hexc('ff2a2a'))           # taillight
        d.line([(ax - z + 4, by - z - 4), (bx - z - 6, by - z - 4)], fill=shade(body, 0.55))    # door line
        if police:
            c1, c2 = (hexc('ff2a2a'), hexc('2a6bff')) if frame == 0 else (hexc('2a6bff'), hexc('ff2a2a'))
            tx, ty = (ax + bx) // 2 - z - 16, ay + 2 - z - 16
            d.rectangle([tx - 5, ty, tx - 1, ty + 2], fill=c1)
            d.rectangle([tx, ty, tx + 4, ty + 2], fill=c2)
    else:   # facing south (we see the front)
        ax, ay, bx, by = 22, 10, 50, 60
        if underglow and not hover:
            d.line([(ax - 1, ay + 4), (ax - 1, by - 2)], fill=NEON[underglow], width=2)
            d.line([(ax + 2, by + 2), (bx - 2, by + 2)], fill=NEON[underglow], width=2)
        if not hover:
            for wy in (ay + 8, by - 12):
                d.rectangle([bx - 1, wy, bx + 2, wy + 8], fill=dark)
            d.rectangle([ax + 2, by - 3, ax + 7, by + 1], fill=dark); d.rectangle([bx - 7, by - 3, bx - 2, by + 1], fill=dark)
        box(d, ax, ay, bx, by, 9, body, z)
        box(d, ax + 2, ay + 14, bx - 2, by - 16, 7, glass, z + 9, top=shade(body, 1.15))
        o = z + 9
        d.polygon([(ax + 4 - o, by - 16 - o), (bx - 4 - o, by - 16 - o), (bx - 4 - o - 6, by - 16 - o - 6), (ax + 4 - o - 6, by - 16 - o - 6)], fill=glass)
        d.line([(ax + 6 - o - 2, by - 16 - o - 2), (ax + 12 - o - 2, by - 16 - o - 2)], fill=glass_hi)
        d.rectangle([ax - z + 1, by - z - 5, ax - z + 4, by - z - 3], fill=hexc('fff2a0'))
        d.rectangle([bx - z - 4, by - z - 5, bx - z - 1, by - z - 3], fill=hexc('fff2a0'))
        d.line([(ax - z + 7, by - z - 4), (bx - z - 7, by - z - 4)], fill=dark)
        if police:
            c1, c2 = (hexc('ff2a2a'), hexc('2a6bff')) if frame == 0 else (hexc('2a6bff'), hexc('ff2a2a'))
            tx, ty = (ax + bx) // 2 - z - 16, (ay + by) // 2 - z - 16
            d.rectangle([tx - 5, ty, tx - 1, ty + 2], fill=c1)
            d.rectangle([tx, ty, tx + 4, ty + 2], fill=c2)
    return outline(im, skip=tuple(NEON[c][:3] for c in NEON))


# ---------------------------------------------------------------- neon wall signs
GLYPHS = [
    [(0, 0, 4, 0), (2, 0, 2, 6), (0, 3, 4, 3)], [(0, 0, 0, 6), (0, 0, 4, 0), (4, 0, 4, 6), (0, 6, 4, 6)],
    [(0, 1, 4, 1), (2, 1, 0, 6), (2, 3, 4, 6)], [(1, 0, 1, 6), (3, 0, 3, 6), (0, 2, 4, 2), (0, 5, 4, 5)],
    [(0, 0, 4, 0), (4, 0, 4, 3), (0, 3, 4, 3), (0, 3, 0, 6), (0, 6, 4, 6)], [(2, 0, 2, 6), (0, 2, 4, 2), (0, 6, 1, 4), (4, 6, 3, 4)],
    [(0, 0, 4, 6), (4, 0, 0, 6)], [(0, 0, 4, 0), (0, 6, 4, 6), (2, 0, 2, 6)]]


def glyph(d, x, y, g, c):
    for (a, b, e, f) in g:
        d.line([(x + a, y + b), (x + e, y + f)], fill=c)


def neon_sign_h(color, seed, frame=0):
    """hangs on a horizontal wall (2x1); must stay in the left half like Tibia wall lamps."""
    im = canvas(2, 1); d = ImageDraw.Draw(im)
    r = random.Random(seed)
    c = NEON[color]; dim = shade(c, 0.45)
    d.rectangle([2, 2, 31, 19], fill=hexc('0c0c14'))
    d.rectangle([2, 2, 31, 19], outline=c if frame == 0 else dim)
    d.line([(3, 20), (30, 20)], fill=hexc('050508'))
    for i in range(4):
        cc = c if not (frame == 1 and i == 2) else dim
        glyph(d, 5 + i * 7, 7, r.choice(GLYPHS), cc)
    return im


def neon_sign_v(color, seed, frame=0):
    """hangs on a vertical wall (1x2); must stay in the top half like Tibia wall lamps."""
    im = canvas(1, 2); d = ImageDraw.Draw(im)
    r = random.Random(seed)
    c = NEON[color]; dim = shade(c, 0.45)
    d.rectangle([3, 1, 15, 31], fill=hexc('0c0c14'))
    d.rectangle([3, 1, 15, 31], outline=c if frame == 0 else dim)
    for i in range(3):
        cc = c if not (frame == 1 and i == 1) else dim
        glyph(d, 7, 4 + i * 9, r.choice(GLYPHS), cc)
    return im


# ---------------------------------------------------------------- billboard / hologram
def billboard(frame=0):
    im = canvas(2, 2); d = ImageDraw.Draw(im)
    steel = hexc('3a3f4a')
    for px in (14, 50):
        box(d, px, 52, px + 3, 55, 36, steel)
    # screen panel (thin box), its south face is the screen
    ax, ay, bx, by, H = 6, 48, 62, 51, 34
    box(d, ax, ay, bx, by, H, hexc('22262e'))
    # screen area = south face parallelogram; fill with content lines
    def sp(u, v):   # u along x (0..1), v height (0..1) -> screen point on south face
        x = ax + u * (bx - ax); h = v * H
        return (int(x - h), int(by - h))
    cols = [NEON['rosa'], NEON['ciano'], NEON['verde']]
    c = cols[frame % 3]
    for vi in range(3, 31):
        v = vi / 34
        for ui in range(2, 54):
            u = ui / 56
            x, y = sp(u, v)
            if frame == 0:      # pink face silhouette / eye
                cx, cy = 0.5, 0.5
                r2 = ((u - cx) * 2.2) ** 2 + ((v - cy) * 1.6) ** 2
                on = 0.18 < r2 < 0.30 or ((u - cx) * 6) ** 2 + ((v - cy) * 4) ** 2 < 0.25
            elif frame == 1:    # cyan glyph bars
                on = (ui // 5) % 2 == 0 and (vi * 7 + ui * 3) % 11 < 6
            else:               # green code rain
                on = (ui % 4 == 0) and ((vi + ui * 3) % 9 < 5)
            if on:
                im.putpixel((x, y), c[:3] + (255,))
            elif (vi + ui) % 2 == 0:
                im.putpixel((x, y), shade(c, 0.18))
    return outline(im, skip=tuple(NEON[k][:3] for k in NEON))


def hologram(color, frame=0):
    """big holographic advertisement figure on a projector (2x2)."""
    im = canvas(2, 2); d = ImageDraw.Draw(im)
    c = NEON[color]
    box(d, 30, 52, 48, 60, 4, hexc('2a2e38'))
    d.rectangle([36, 53, 42, 55], fill=c)
    # figure made of scanlines (every other row), slightly offset per frame
    shift = (0, 1, 0, -1)[frame % 4]
    cx = 38
    def rowspan(y):
        if y < 10: return None
        t = y
        if t < 18: w = 4                        # head
        elif t < 20: w = 2                      # neck
        elif t < 34: w = 9 - (t - 20) // 4      # shoulders/torso
        elif t < 46: w = 5 + (t - 34) // 3      # dress
        else: return None
        return w
    for y in range(10, 46):
        if (y + frame) % 2:
            continue
        w = rowspan(y)
        if w is None:
            continue
        x0 = cx - w - (46 - y) // 3 + shift
        for x in range(x0, x0 + 2 * w + 1):
            if 0 <= x < 64:
                im.putpixel((x, y), c[:3] + (255,) if (x + y) % 3 else shade(c, 0.6))
    return im


# ---------------------------------------------------------------- street furniture
def box_up(d, ax, bx, by, H, dep, base, top=None):
    """upright box: front face is a plain rectangle, depth goes up-left (Tibia furniture style)."""
    t = top or shade(base, 1.25)
    d.polygon([(ax, by), (ax, by - H), (ax - dep, by - H - dep), (ax - dep, by - dep)], fill=shade(base, 0.6))
    d.polygon([(ax, by - H), (bx, by - H), (bx - dep, by - H - dep), (ax - dep, by - H - dep)], fill=t)
    d.rectangle([ax, by - H, bx, by], fill=shade(base, 0.9))


def vending(color):
    im = canvas(2, 2); d = ImageDraw.Draw(im)
    c = NEON[color]
    ax, bx, by, H, dep = 38, 58, 61, 40, 8
    box_up(d, ax, bx, by, H, dep, hexc('2b2f3a'))
    # glowing display with product rows
    d.rectangle([ax + 2, by - H + 3, bx - 2, by - 12], fill=shade(c, 0.22), outline=c)
    for row in range(4):
        y = by - H + 6 + row * 6
        for k in range(4):
            x = ax + 4 + k * 4
            d.rectangle([x, y, x + 2, y + 3], fill=(235, 235, 245, 255) if (row + k) % 3 else c)
    d.rectangle([ax + 3, by - 9, bx - 8, by - 6], fill=hexc('0d0d12'))        # slot
    d.rectangle([bx - 6, by - 10, bx - 3, by - 5], fill=c)                       # coin light
    d.line([(ax, by - H), (bx, by - H)], fill=c)                                 # neon top edge
    return outline(im, skip=(c[:3], (235, 235, 245)))


def phone_booth():
    im = canvas(2, 2); d = ImageDraw.Draw(im)
    fr = hexc('16261b'); glass = hexc('3f9a5c')
    ax, bx, by, H, dep = 38, 58, 61, 46, 10
    box_up(d, ax, bx, by, H, dep, glass, top=hexc('1c2a20'))
    d.rectangle([ax, by - H, bx, by], outline=fr)
    d.line([((ax + bx) // 2, by - H + 8), ((ax + bx) // 2, by)], fill=fr)
    for y in (by - 30, by - 15):
        d.line([(ax, y), (bx, y)], fill=fr)
    d.rectangle([ax + 4, by - 26, ax + 8, by - 19], fill=hexc('0b0b0b'))          # phone
    d.line([(ax + 6, by - 19), (ax + 6, by - 14)], fill=hexc('0b0b0b'))
    d.rectangle([ax + 1, by - H + 1, bx - 1, by - H + 6], fill=NEON['verde'])     # sign band
    d.line([(ax + 3, by - H + 3), (bx - 3, by - H + 3)], fill=hexc('0b2a12'))
    return outline(im, skip=(NEON['verde'][:3],))


def neon_pole(color):
    im = canvas(2, 2); d = ImageDraw.Draw(im)
    c = NEON[color]
    box(d, 50, 54, 58, 60, 3, hexc('2a2e38'))
    for h in range(3, 48):
        x, y = 54 - h, 58 - h
        for k in range(-1, 2):
            im.putpixel((x + k, y), (58, 63, 74, 255))
        if h > 16:
            im.putpixel((x + 2, y), c[:3] + (255,))
            im.putpixel((x + 3, y), c[:3] + (255,))
            im.putpixel((x + 4, y), shade(c, 0.6))
    return outline(im, skip=(c[:3], shade(c, 0.6)[:3]))


def drone(frame=0):
    im = canvas(1, 1); d = ImageDraw.Draw(im)
    dy = frame
    d.ellipse([9, 24, 23, 29], fill=hexc('0b0b10'))           # shadow
    box(d, 12, 12 + dy, 22, 18 + dy, 3, hexc('3b414d'))
    for (x, y) in ((6, 8 + dy), (22, 8 + dy), (6, 16 + dy), (22, 16 + dy)):
        d.line([(x - 3, y), (x + 3, y)], fill=hexc('9aa3b5') if frame == 0 else hexc('5a6273'))
    d.point((14, 14 + dy), fill=NEON['vermelho'])
    return outline(im, skip=(NEON['vermelho'][:3],))


def barrier(color):
    im = canvas(1, 1); d = ImageDraw.Draw(im)
    c = NEON[color]
    box(d, 4, 22, 30, 26, 7, hexc('2a2e38'))
    for x in range(2, 26, 2):
        d.point((x - 4, 22 - 4), fill=c)
        d.point((x - 3, 22 - 3), fill=c)
    return outline(im, skip=(c[:3],))
