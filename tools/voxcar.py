"""Voxel renderer for vehicles in the Tibia oblique view.
World axes: x east, y south, z up. Screen = (x - z, y - z). Camera looks from (+1,+1,+1),
so the visible voxel on a pixel is the one with the largest x+y+z.
Models are built at 2x resolution and reduced to game pixels."""
import numpy as np
from PIL import Image

SS = 2  # supersampling factor


def neon(h):
    h = h.lstrip('#')
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], float)


# material ids
EMPTY, PAINT, GLASS, TIRE, RIM, NEONM, HEAD, TAIL, DARK, CHROME, LIGHTBAR_R, LIGHTBAR_B, PAINT2 = range(13)


def build_car(L=150, W=58, kind='car'):
    """returns (mat[x,y,z]) for a car facing +x (east)."""
    H = 52
    m = np.zeros((L, W, H), np.uint8)
    xs = np.arange(L)[:, None, None]; ys = np.arange(W)[None, :, None]; zs = np.arange(H)[None, None, :]
    u = xs / (L - 1)                         # 0 rear .. 1 nose
    yc = np.abs(ys - (W - 1) / 2) / ((W - 1) / 2)   # 0 centre .. 1 side
    clear = 4 if kind == 'car' else 3
    # body height profile: flat rear deck, long hood dropping to a low wedge nose
    hb = np.where(u < 0.6, 23.0, 23.0 - (u - 0.6) / 0.4 * 11.0)
    hb = np.where(u < 0.05, 16 + u / 0.05 * 7, hb)            # rounded tail
    hb = hb - 7.0 * yc ** 4                                     # rounded flanks
    body = (zs >= clear) & (zs <= hb)
    # taper the nose and tail in plan view
    half = np.where(u > 0.9, 1 - (u - 0.9) / 0.1 * 0.18, 1.0)
    half = np.where(u < 0.04, 0.9 + u / 0.04 * 0.1, half)
    body &= yc <= half
    # canopy (teardrop, swept back)
    cu = (u - 0.47) / 0.22
    hc = 22 + 15 * np.clip(1 - cu ** 2, 0, None) - 3 * np.clip(u - 0.47, 0, None) * 4
    cw = 0.8 - 0.32 * np.clip((zs - 22) / 15, 0, 1)            # narrower towards the roof
    canopy = (np.abs(cu) <= 1) & (zs > hb - 1) & (zs <= hc) & (yc <= cw)
    m[body] = PAINT
    m[canopy] = GLASS
    # roof strip in paint colour (pillar) to break the glass
    m[canopy & (zs >= hc - 1.5) & (yc < 0.2)] = PAINT2
    if kind == 'car':
        # wheel arches and wheels
        south = ys > (W - 1) / 2
        for wx in (0.2 * L, 0.79 * L):
            r = 13.0
            d = np.sqrt((xs - wx) ** 2 + (zs - r) ** 2)
            arch = (d <= r + 3) & (yc > 0.7) & south
            m[arch & (m == PAINT)] = EMPTY
            wheel = (d <= r) & (yc > 0.72) & (yc <= 0.97)
            m[wheel & south] = TIRE
            m[(d <= r * 0.6) & (yc > 0.9) & (yc <= 0.97) & south] = RIM
            m[(d <= r * 0.2) & (yc > 0.9) & (yc <= 0.97) & south] = DARK
        # rear wing on two posts
        post = ((np.abs(xs - 6) <= 1)) & ((np.abs(yc - 0.55) < 0.06)) & (zs > 20) & (zs <= 28)
        m[post] = DARK
        wing = (xs <= 10) & (xs >= 1) & (zs >= 28) & (zs <= 30) & (yc <= 0.92)
        m[wing] = PAINT2
        # side intake behind the door
        intake = (np.abs(u - 0.66) < 0.05) & (yc > 0.9) & (zs >= 10) & (zs <= 16) & (m == PAINT)
        m[intake] = DARK
    # neon strip along the sill and lights
    side = (yc > 0.93) & (m == PAINT)
    m[side & (zs >= clear) & (zs <= clear + 1)] = NEONM
    m[(yc > 0.86) & (m == PAINT) & (np.abs(zs - (hb - 3)) < 0.8) & (u > 0.1) & (u < 0.9)] = NEONM
    m[(xs >= L - 3) & (zs >= 11) & (zs <= 13) & (m != EMPTY) & (m != TIRE)] = HEAD
    m[(xs <= 2) & (zs >= 15) & (zs <= 18) & (m != EMPTY)] = TAIL
    m[(xs >= L - 4) & (zs <= clear + 2) & (m != EMPTY)] = DARK                   # front splitter
    if kind == 'spinner':
        m[(yc > 0.86) & (m == PAINT) & (np.abs(zs - 13) < 1.6)] = CHROME
        for tx in (0.15, 0.85):
            thr = (np.abs(u - tx) < 0.05) & (yc < 0.8) & (zs == clear)
            m[thr] = NEONM
        bar = (np.abs(u - 0.45) < 0.06) & (zs >= np.floor(hc).max() - 1) & (zs <= np.floor(hc).max() + 1) & (yc < 0.5)
        lb = np.zeros_like(m, bool); lb |= bar
        m[lb & (ys < W / 2)] = LIGHTBAR_R
        m[lb & (ys >= W / 2)] = LIGHTBAR_B
        # wing fins
        fin = (u > 0.05) & (u < 0.3) & (zs >= 15) & (zs <= 17) & (yc > 0.9) & (yc <= 1.0)
        m[fin] = PAINT2
    return m


def render(m, colors, ox, oy, canvas=(64, 64), lift=0, underglow=None, shadow=False, rotate_south=False, frame=0):
    """m: material grid (x,y,z) at SS resolution facing east. Returns RGBA image of `canvas` game pixels.
    ox, oy: game-pixel position of the model's (x=0,y=0) ground corner."""
    if rotate_south:
        # car facing south: model x (length) becomes world y, model y becomes world x (mirrored for right-handedness)
        m = np.transpose(m, (1, 0, 2))[::-1, :, :]
    X, Y, Z = m.shape
    occ = m != EMPTY
    # normals from a smoothed occupancy field
    f = occ.astype(float)
    k = f.copy()
    for _ in range(3):
        for ax in range(3):
            k = (np.roll(k, 1, ax) + k + np.roll(k, -1, ax)) / 3
    gx, gy, gz = np.gradient(k)
    n = -np.stack([gx, gy, gz], -1)
    nn = np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
    n = n / nn
    Lgt = np.array([-0.45, 0.35, 1.0]); Lgt /= np.linalg.norm(Lgt)
    V = np.array([1, 1, 1.0]); V /= np.linalg.norm(V)
    Hh = (Lgt + V); Hh /= np.linalg.norm(Hh)
    diff = np.clip((n * Lgt).sum(-1), 0, 1)
    spec = np.clip((n * Hh).sum(-1), 0, 1) ** 12 * 0.6
    cw, ch = canvas[0] * SS, canvas[1] * SS
    img = np.zeros((ch, cw, 3)); alpha = np.zeros((ch, cw), bool); depth = np.full((ch, cw), -1e9)
    lz = lift * SS
    # ground layer: shadow / underglow
    if shadow or underglow is not None:
        foot = occ.any(axis=2)
        fx, fy = np.nonzero(foot)
        if len(fx):
            from scipy.ndimage import binary_dilation
            fp = np.zeros((X + 12, Y + 12), bool); fp[fx + 6, fy + 6] = True
            ring = binary_dilation(fp, iterations=5)
            if underglow is not None:
                ring2 = ring & ~binary_dilation(fp, iterations=1)
                for (a, b) in zip(*np.nonzero(ring2)):
                    sx, sy = int(ox * SS + a - 6), int(oy * SS + b - 6)
                    if 0 <= sx < cw and 0 <= sy < ch:
                        img[sy, sx] = underglow * 0.75; alpha[sy, sx] = True; depth[sy, sx] = -1e8
            if shadow:
                for (a, b) in zip(*np.nonzero(ring)):
                    sx, sy = int(ox * SS + a - 6), int(oy * SS + b - 6)
                    if 0 <= sx < cw and 0 <= sy < ch:
                        img[sy, sx] = (10, 10, 16); alpha[sy, sx] = True; depth[sy, sx] = -1e8
    xi, yi, zi = np.nonzero(occ)
    mats = m[xi, yi, zi]
    sx = (ox * SS + xi - (zi + lz)).astype(int); sy = (oy * SS + yi - (zi + lz)).astype(int)
    dpt = xi + yi + zi
    order = np.argsort(dpt)
    for idx in order:
        a, b = sx[idx], sy[idx]
        if not (0 <= a < cw and 0 <= b < ch):
            continue
        mat = mats[idx]
        base = colors.get(mat, np.array([200, 0, 200.]))
        if frame and mat in (LIGHTBAR_R, LIGHTBAR_B):
            base = colors[LIGHTBAR_B if mat == LIGHTBAR_R else LIGHTBAR_R]
        x_, y_, z_ = xi[idx], yi[idx], zi[idx]
        if mat in (NEONM, HEAD, TAIL, LIGHTBAR_R, LIGHTBAR_B):
            c = base
        else:
            d = diff[x_, y_, z_]
            amb = 0.42
            c = base * (amb + (1 - amb) * d)
            if mat in (PAINT, PAINT2, GLASS, CHROME, RIM):
                c = c + spec[x_, y_, z_] * (255 if mat != GLASS else 200)
            if mat == GLASS:   # sky reflection gradient
                c = c + np.array([30, 60, 90]) * max(0, n[x_, y_, z_][2])
        img[b, a] = np.clip(c, 0, 255); alpha[b, a] = True; depth[b, a] = dpt[idx]
    # reduce SSxSS -> 1 game pixel
    out = np.zeros((canvas[1], canvas[0], 4), np.uint8)
    for gy in range(canvas[1]):
        for gx in range(canvas[0]):
            blk = alpha[gy * SS:(gy + 1) * SS, gx * SS:(gx + 1) * SS]
            if blk.sum() >= 2:
                cols = img[gy * SS:(gy + 1) * SS, gx * SS:(gx + 1) * SS][blk]
                out[gy, gx, :3] = cols.mean(0).astype(np.uint8); out[gy, gx, 3] = 255
    im = Image.fromarray(out, 'RGBA')
    return outline(im)


def outline(im, color=(12, 12, 18, 255)):
    a = np.array(im)
    op = a[:, :, 3] > 0
    nb = np.zeros_like(op)
    nb[1:, :] |= op[:-1, :]; nb[:-1, :] |= op[1:, :]; nb[:, 1:] |= op[:, :-1]; nb[:, :-1] |= op[:, 1:]
    edge = nb & ~op
    a[edge] = color
    return Image.fromarray(a, 'RGBA')


def car_colors(paint, accent):
    p = neon(paint)
    return {PAINT: p, PAINT2: p * 0.55, GLASS: np.array([22, 32, 52.]), TIRE: np.array([24, 24, 28.]),
            RIM: np.array([150, 160, 178.]), NEONM: neon(accent), HEAD: np.array([235, 250, 255.]),
            TAIL: np.array([255, 40, 70.]), DARK: np.array([18, 18, 22.]), CHROME: np.array([170, 180, 195.]),
            LIGHTBAR_R: np.array([255, 40, 40.]), LIGHTBAR_B: np.array([40, 110, 255.])}


def car_sprite(paint, accent, facing='east', kind='car', frame=0):
    m = build_car(kind=kind)
    cols = car_colors(paint, accent)
    glow = None if kind == 'spinner' else neon(accent)
    lift = 8 if kind == 'spinner' else 0
    if facing == 'east':
        return render(m, cols, ox=14, oy=30, canvas=(96, 64), underglow=glow, shadow=kind == 'spinner', lift=lift, frame=frame)
    return render(m, cols, ox=30, oy=14, canvas=(64, 96), underglow=glow, shadow=kind == 'spinner', lift=lift, rotate_south=True, frame=frame)


def orient_model(m, facing):
    if facing == 'east':
        return m
    if facing == 'west':
        return m[::-1, :, :].copy()
    s = np.transpose(m, (1, 0, 2))[::-1, :, :]
    if facing == 'south':
        return s.copy()
    return s[:, ::-1, :].copy()      # north


def car_outfit(paint, accent, facing, kind='car', frame=0, cx=None, cy=None):
    """96x96 creature frame; footprint centred at (cx, cy) game px."""
    if cx is None:   # keep the body over the creature tile across the travel axis
        cx, cy = (58, 76) if facing in ('east', 'west') else (76, 58)
    m = orient_model(build_car(kind=kind), facing)
    X, Y, Z = m.shape
    cols = car_colors(paint, accent)
    glow = None if kind == 'spinner' else neon(accent)
    if glow is not None and frame == 1:
        glow = glow * 0.7
    lift = (8 + (frame % 2)) if kind == 'spinner' else 0
    ox = cx - X / SS / 2; oy = cy - Y / SS / 2
    return render(m, cols, ox=ox, oy=oy, canvas=(96, 96), underglow=glow, shadow=kind == 'spinner', lift=lift, frame=frame)
