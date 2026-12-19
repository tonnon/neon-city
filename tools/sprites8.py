"""v8: profundidade dos prédios (fachadas com janelas por andar, parapeito com neon no telhado, laje, equipamentos de
cobertura) e a decoração da Matrix. Tudo modelado em voxels e rasterizado como os veículos (vehicles.py): faces
topo/sul/leste com sombreamento chapado estilo Tibia, altura subindo para cima-esquerda, sem transparência parcial.

Coordenadas: px do sprite. Num sprite 64x64 o quadro do item é [32,64)x[32,64); objetos altos invadem o quadro de
cima-esquerda. As paredes seguem a geometria medida das paredes originais (30308..30311):
  horizontal  x 32..64, y 56..64, altura 32      vertical  x 56..64, y 32..64      pilar  x 56..64, y 56..64
"""
import math, os
import numpy as np
from PIL import Image

SS = 2                       # voxels por px
RS = 2                       # amostras por voxel em cada face
FACE_OFFS = (((-2, -2), (-1, -2), (-2, -1), (-1, -1)),      # topo
             ((-2, 0), (-1, 0), (-1, 1), (0, 1)),          # sul
             ((0, -2), (0, -1), (1, -1), (1, 0)))          # leste
SHADE = (1.0, 0.80, 0.62)
OUTLINE = (14, 14, 20)


class Vox:
    """grade de voxels sobre o sprite (W x H px, altura Z px). Materiais: índices em pal (0 = vazio)."""

    def __init__(self, W=64, H=64, Z=48):
        self.W, self.H, self.Z = W, H, Z
        self.m = np.zeros((W * SS, H * SS, Z * SS), np.uint8)
        X, Y, Zn = self.m.shape
        self.x = (np.arange(X, dtype=np.float32)[:, None, None] + 0.5) / SS
        self.y = (np.arange(Y, dtype=np.float32)[None, :, None] + 0.5) / SS
        self.z = (np.arange(Zn, dtype=np.float32)[None, None, :] + 0.5) / SS

    def put(self, mask, mat):
        mask = np.broadcast_to(mask, self.m.shape)
        if callable(mat):
            vals = np.broadcast_to(mat(self.x, self.y, self.z), self.m.shape)
            self.m[mask] = vals[mask]
        else:
            self.m[mask] = mat

    def box(self, x0, x1, y0, y1, z0, z1, mat):
        self.put((self.x >= x0) & (self.x < x1) & (self.y >= y0) & (self.y < y1) & (self.z >= z0) & (self.z < z1), mat)

    def cyl(self, cx, cy, r, z0, z1, mat, ry=None):
        ry = ry or r
        self.put((((self.x - cx) / r) ** 2 + ((self.y - cy) / ry) ** 2 <= 1) & (self.z >= z0) & (self.z < z1), mat)

    def ball(self, cx, cy, cz, r, mat, rz=None):
        rz = rz or r
        self.put(((self.x - cx) ** 2 + (self.y - cy) ** 2) / r ** 2 + (self.z - cz) ** 2 / rz ** 2 <= 1, mat)

    def clear(self, x0, x1, y0, y1, z0, z1):
        self.box(x0, x1, y0, y1, z0, z1, 0)


def render(v, pal, emit=(), outline=True, skip_outline=()):
    """pal: {mat: (r,g,b)}; emit: materiais sem sombreamento (neon, telas). Devolve RGBA W x H."""
    m = v.m
    occ = m != 0
    pad = np.pad(occ, 1)
    c0 = pad[1:-1, 1:-1, 1:-1]
    exposed = (c0 & ~pad[1:-1, 1:-1, 2:], c0 & ~pad[1:-1, 2:, 1:-1], c0 & ~pad[2:, 1:-1, 1:-1])
    R = SS * RS
    Wr, Hr = v.W * R, v.H * R
    pix_l, dep_l, mat_l, face_l = [], [], [], []
    for f in range(3):
        xi, yi, zi = np.nonzero(exposed[f])
        p = RS * (xi - zi); q = RS * (yi - zi)
        dep = xi + yi + zi
        mats = m[xi, yi, zi]
        for dx, dy in FACE_OFFS[f]:
            px, py = p + dx, q + dy
            ok = (px >= 0) & (px < Wr) & (py >= 0) & (py < Hr)
            pix_l.append((py * Wr + px)[ok]); dep_l.append(dep[ok]); mat_l.append(mats[ok])
            face_l.append(np.full(ok.sum(), f, np.int8))
    pix = np.concatenate(pix_l); dep = np.concatenate(dep_l); mat = np.concatenate(mat_l); face = np.concatenate(face_l)
    order = np.lexsort((dep, pix))
    ps = pix[order]
    last = np.r_[ps[1:] != ps[:-1], True]
    sel = order[last]
    pix, mat, face = pix[sel], mat[sel], face[sel]
    lut = np.zeros((256, 3), np.float32)
    for k, c in pal.items():
        lut[k] = c
    col = lut[mat]
    shade = np.array(SHADE, np.float32)[face]
    em = np.isin(mat, list(emit))
    col = np.where(em[:, None], col, col * shade[:, None])
    img = np.zeros((Hr * Wr, 3), np.float32); img[pix] = col
    alpha = np.zeros(Hr * Wr, bool); alpha[pix] = True
    matimg = np.zeros(Hr * Wr, np.uint8); matimg[pix] = mat
    H, W = v.H, v.W
    a4 = alpha.reshape(H, R, W, R).transpose(0, 2, 1, 3).reshape(H, W, R * R)
    c4 = img.reshape(H, R, W, R, 3).transpose(0, 2, 1, 3, 4).reshape(H, W, R * R, 3)
    m4 = matimg.reshape(H, R, W, R).transpose(0, 2, 1, 3).reshape(H, W, R * R)
    cnt = a4.sum(-1)
    opaque = cnt * 2 >= R * R
    mean = (c4 * a4[..., None]).sum(2) / np.maximum(cnt, 1)[..., None]
    # emissivos finos (filetes de neon) não podem sumir na média: a cor do material emissivo vence
    for e in emit:
        hit = ((m4 == e) & a4).sum(-1) >= max(2, R * R // 4)
        mean[hit & opaque] = lut[e]
    out = np.zeros((H, W, 4), np.uint8)
    out[opaque, :3] = np.clip(mean[opaque], 0, 255).astype(np.uint8); out[opaque, 3] = 255
    if outline:
        op = out[..., 3] > 0
        nb = np.zeros_like(op)
        nb[1:, :] |= op[:-1, :]; nb[:-1, :] |= op[1:, :]; nb[:, 1:] |= op[:, :-1]; nb[:, :-1] |= op[:, 1:]
        edge = nb & ~op
        out[edge, :3] = OUTLINE; out[edge, 3] = 255
    return Image.fromarray(out, 'RGBA').copy()


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


NEON = {'ciano': hexc('2ff3ff'), 'rosa': hexc('ff2fb4'), 'verde': hexc('3dff6e'), 'amarelo': hexc('ffe23a'),
        'vermelho': hexc('ff3b3b'), 'roxo': hexc('b45cff')}

# ------------------------------------------------------------------ fachadas (paredes dos andares de cima)
# materiais das fachadas
F_CONC, F_CONC2, F_CAP, F_SLAB, F_GLASS, F_GLASS_HI, F_LIT, F_LIT2, F_FRAME, F_DARK, F_CODE = range(1, 12)
FACADE_STYLES = {
    # concreto grafite, vidro azul-noite, janelas acesas em âmbar e ciano
    'urb': {F_CONC: (86, 90, 104), F_CONC2: (70, 74, 88), F_CAP: (132, 138, 154), F_SLAB: (150, 156, 172),
            F_GLASS: (34, 50, 80), F_GLASS_HI: (66, 92, 128), F_LIT: (226, 186, 118), F_LIT2: (176, 140, 86),
            F_FRAME: (46, 50, 62), F_DARK: (24, 26, 34), F_CODE: (255, 206, 120)},
    # Matrix: vidro preto esverdeado, montantes grafite, janelas acesas com chuva de código
    'mx': {F_CONC: (34, 38, 40), F_CONC2: (26, 30, 32), F_CAP: (70, 78, 76), F_SLAB: (61, 255, 110),
           F_GLASS: (10, 26, 18), F_GLASS_HI: (30, 70, 46), F_LIT: (20, 70, 36), F_LIT2: (40, 120, 60),
           F_FRAME: (18, 20, 22), F_DARK: (8, 10, 10), F_CODE: (90, 255, 140)},
}
FACADE_EMIT = {'urb': (F_LIT,), 'mx': (F_SLAB, F_CODE)}


def _facade_face(u, z, lit, style, seed):
    """material da face da fachada: u = posição ao longo da parede (0..32), z = altura (0..32).
    Cada andar: laje clara embaixo (marca o piso), peitoril de concreto, faixa de vidro com quatro vãos por quadro,
    verga e concreto até a laje do andar de cima. A face é cisalhada 45° pela projeção: o que dá leitura de andar são
    as linhas horizontais (laje, peitoril, verga); janela acesa é exceção, senão vira listra."""
    u, z = np.broadcast_arrays(u, z)
    out = np.full(u.shape, F_CONC, np.uint8)
    out[z < 1] = F_DARK
    out[(z >= 1) & (z < 3)] = F_SLAB
    out[(z >= 8) & (z < 9.5)] = F_FRAME
    band = (z >= 9.5) & (z < 23)
    mull = (u % 8) < 1
    glass = np.where(((u + z + seed * 5) % 17) < 2, F_GLASS_HI, F_GLASS)
    glass = np.where(z >= 21, F_GLASS_HI, glass)
    half = np.where(u < 16, lit[0], lit[1]).astype(bool)
    if style == 'mx':
        colx = (np.floor(u) % 3 == 1)
        rain = ((np.floor(z) + seed * 7 + np.floor(u) * 5) % 6) < 3
        litm = np.where(colx & rain, F_CODE, F_LIT)
    else:
        litm = np.where(np.floor(z) % 3 == 0, F_LIT2, F_LIT)
    win = np.where(half, litm, glass)
    out[band] = win[band]
    out[band & mull] = F_FRAME
    out[(z >= 23) & (z < 24.5)] = F_FRAME
    if style == 'mx':
        out[(z >= 1) & (z < 2)] = F_SLAB
        out[(z >= 2) & (z < 3)] = F_CONC2
    return out


def facade(piece, style='urb', variant=0):
    """piece: 'h', 'v', 'corner', 'pole'. variant escolhe quais janelas estão acesas."""
    lits = [((0, 0), (0, 0)), ((1, 0), (0, 0)), ((0, 0), (0, 1))][variant % 3]
    v = Vox(64, 64, 34)

    def hface(x, y, z):            # parede horizontal: face sul em y = 63
        u = x - 32
        face = _facade_face(u, z, lits[0], style, variant)
        inner = (y < 63)           # miolo da parede
        return np.where(inner, F_CONC2, face)

    def vface(x, y, z):            # parede vertical: face leste em x = 63
        u = y - 32
        face = _facade_face(u, z, lits[1], style, variant + 1)
        return np.where(x < 63, F_CONC2, face)
    if piece in ('v', 'corner'):
        v.box(56, 64, 32, 64, 0, 32, vface)
    if piece in ('h', 'corner'):
        v.box(32, 64, 56, 64, 0, 32, hface)
    if piece == 'pole':
        v.box(56, 64, 56, 64, 0, 32, F_CONC)
        v.box(62, 64, 56, 64, 2, 30, F_CONC2)
    # tampa (topo da parede): concreto claro com friso
    if piece in ('h', 'corner'):
        v.box(32, 64, 56, 64, 32, 33, F_CAP)
    if piece in ('v', 'corner'):
        v.box(56, 64, 32, 64, 32, 33, F_CAP)
    if piece == 'pole':
        v.box(56, 64, 56, 64, 32, 33, F_CAP)
    pal = FACADE_STYLES[style]
    return render(v, pal, emit=FACADE_EMIT[style], outline=False)


# ------------------------------------------------------------------ parapeito (borda do telhado)
P_CONC, P_CAP, P_NEON, P_RAIL = 1, 2, 3, 4


def parapet(piece, color='ciano', mx=False):
    """mureta baixa sobre a fachada (mesma posição das paredes), com filete de neon no topo e corrimão."""
    v = Vox(64, 64, 16)
    H = 6
    if piece in ('v', 'corner'):
        v.box(57, 64, 32, 64, 0, H, P_CONC)
        v.box(57, 64, 32, 64, H, H + 1, P_CAP)
        v.box(63, 64, 32, 64, H - 2, H, P_NEON)
    if piece in ('h', 'corner'):
        v.box(32, 64, 57, 64, 0, H, P_CONC)
        v.box(32, 64, 57, 64, H, H + 1, P_CAP)
        v.box(32, 64, 63, 64, H - 2, H, P_NEON)
    if piece == 'pole':
        v.box(56, 64, 56, 64, 0, H + 3, P_CONC)
        v.box(56, 64, 56, 64, H + 3, H + 4, P_CAP)
        v.box(63, 64, 56, 64, H, H + 2, P_NEON)
        v.box(56, 64, 63, 64, H, H + 2, P_NEON)
    pal = {P_CONC: (40, 42, 48) if mx else (92, 96, 110), P_CAP: (66, 72, 72) if mx else (150, 156, 170),
           P_NEON: NEON[color], P_RAIL: (170, 180, 196)}
    return render(v, pal, emit=(P_NEON,), outline=False)


# ------------------------------------------------------------------ laje (piso do telhado) e pisos da Matrix
def _noise(seed, w=32, h=32):
    r = np.random.RandomState(seed)
    return r.rand(h, w)


def roof_slab(variant=0, mx=False):
    """laje impermeabilizada: placas com juntas, pontilhado de textura; variantes com ralo e mancha."""
    n = _noise(11 + variant)
    base = np.array((26, 28, 30) if mx else (62, 66, 76), np.float32)
    img = np.zeros((32, 32, 3), np.float32) + base
    img += ((n > 0.82) * 6 - (n < 0.12) * 6)[..., None]
    j = np.zeros((32, 32), bool)
    j[[0, 16], :] = True; j[:, [0, 16]] = True
    img[j] = (base * 0.72) if not mx else (24, 70, 40)
    img[1, :] = img[1, :] * 1.08; img[17, :] = img[17, :] * 1.08
    if variant == 1:     # ralo
        for yy in range(6, 11):
            for xx in range(22, 27):
                img[yy, xx] = base * 0.5 if (xx + yy) % 2 else base * 0.8
    if variant == 2:     # mancha de impermeabilização refeita
        mk = (np.hypot(np.arange(32)[None, :] - 9, np.arange(32)[:, None] - 23) < 5) & ((np.arange(32)[None, :] + np.arange(32)[:, None]) % 2 == 0)
        img[mk] = base * 0.84
    if mx:               # grade fina verde (o "chão" da simulação também aparece nas lajes)
        g = np.zeros((32, 32), bool); g[[8, 24], :] = True; g[:, [8, 24]] = True
        img[g & ((np.arange(32)[None, :] + np.arange(32)[:, None]) % 2 == 0)] = (22, 54, 32)
    a = np.full((32, 32, 1), 255, np.uint8)
    return Image.fromarray(np.concatenate([np.clip(img, 0, 255).astype(np.uint8), a], -1), 'RGBA')


def mx_floor(variant=0):
    """piso da Matrix: placas pretas polidas com juntas verdes finas (a grade da simulação)."""
    n = _noise(31 + variant)
    base = np.array((18, 22, 22), np.float32)
    img = np.zeros((32, 32, 3), np.float32) + base
    img += ((n > 0.86) * 5)[..., None]
    yy, xx = np.mgrid[0:32, 0:32]
    refl = ((xx + yy) % 23 < 2) & (variant != 1)
    img[refl] = img[refl] + 10
    seam = (xx == 0) | (yy == 0)
    img[seam] = (30, 120, 62)
    img[(xx == 1) & ~seam] = img[(xx == 1) & ~seam] * 0.7
    if variant == 2:     # marca no centro da placa (cruz de alinhamento)
        img[(np.abs(xx - 16) <= 2) & (yy == 16)] = (30, 100, 54)
        img[(np.abs(yy - 16) <= 2) & (xx == 16)] = (30, 100, 54)
    a = np.full((32, 32, 1), 255, np.uint8)
    return Image.fromarray(np.concatenate([np.clip(img, 0, 255).astype(np.uint8), a], -1), 'RGBA')


GLYPH = ['01110', '10001', '00110', '11011', '01010', '10101', '11100', '00111', '01101', '10110']


def code_floor(frame=0, seed=0):
    """piso com a chuva de código correndo por baixo de um vidro preto (animado, 4 quadros)."""
    img = np.zeros((32, 32, 3), np.float32) + (10, 16, 14)
    rs = np.random.RandomState(77 + seed)
    for col in range(1, 32, 4):
        speed = 1 + rs.randint(0, 2)
        head = (rs.randint(0, 32) + frame * 8 * speed) % 32
        for t in range(12):
            y = (head - t) % 32
            on = rs.rand() < 0.8
            if not on:
                continue
            c = np.array((200, 255, 210) if t == 0 else (40, 255 - t * 16, 100 - t * 5), np.float32)
            img[y, col] = c
            if t % 3 == 0 and col + 1 < 32:
                img[y, col + 1] = c * 0.7
    yy, xx = np.mgrid[0:32, 0:32]
    img[(xx == 0) | (yy == 0)] = (24, 70, 40)
    a = np.full((32, 32, 1), 255, np.uint8)
    return Image.fromarray(np.concatenate([np.clip(img, 0, 255).astype(np.uint8), a], -1), 'RGBA')


def white_floor(variant=0):
    """piso do Construto: branco puro, juntas quase invisíveis."""
    img = np.zeros((32, 32, 3), np.float32) + (236, 240, 240)
    yy, xx = np.mgrid[0:32, 0:32]
    img[(xx == 0) | (yy == 0)] = (214, 220, 222)
    if variant:
        img[((xx + yy) % 29) < 1] = (250, 252, 252)
    a = np.full((32, 32, 1), 255, np.uint8)
    return Image.fromarray(np.concatenate([img.astype(np.uint8), a], -1), 'RGBA')


def glitch_floor(frame=0):
    """piso corrompido (Bloco Corrompido): placa preta com blocos que piscam em verde/branco fora do lugar."""
    img = np.zeros((32, 32, 3), np.float32) + (16, 20, 20)
    yy, xx = np.mgrid[0:32, 0:32]
    img[(xx == 0) | (yy == 0)] = (30, 120, 62)
    rs = np.random.RandomState(5 + frame)
    for _ in range(4):
        x0, y0 = rs.randint(2, 26), rs.randint(2, 28)
        w, h = rs.randint(3, 8), rs.randint(1, 3)
        c = (61, 255, 110) if rs.rand() < 0.6 else (210, 255, 220)
        img[y0:y0 + h, x0:x0 + w] = c
        img[y0 + h:y0 + h + 1, x0 + 2:x0 + w + 2] = (20, 90, 44)
    a = np.full((32, 32, 1), 255, np.uint8)
    return Image.fromarray(np.concatenate([np.clip(img, 0, 255).astype(np.uint8), a], -1), 'RGBA')


def track_floor(axis='h'):
    """leito do trilho da Estação Limbo: brita escura, dormentes e dois trilhos de aço."""
    n = _noise(91)
    img = np.zeros((32, 32, 3), np.float32) + (40, 40, 44)
    img += ((n > 0.6) * 10 - (n < 0.2) * 8)[..., None]
    yy, xx = np.mgrid[0:32, 0:32]
    a_, b_ = (xx, yy) if axis == 'h' else (yy, xx)
    img[(a_ % 8) < 3] = img[(a_ % 8) < 3] * 0.0 + (74, 58, 44)            # dormentes
    for r in (9, 22):
        img[(b_ == r) | (b_ == r + 1)] = (150, 158, 170)
        img[b_ == r + 2] = (60, 62, 70)
    a = np.full((32, 32, 1), 255, np.uint8)
    return Image.fromarray(np.concatenate([np.clip(img, 0, 255).astype(np.uint8), a], -1), 'RGBA')


def platform_edge(side='s'):
    """borda da plataforma: faixa amarela tátil e friso de luz."""
    img = np.zeros((32, 32, 3), np.float32) + (120, 124, 132)
    yy, xx = np.mgrid[0:32, 0:32]
    b_ = yy if side == 's' else xx
    img[b_ >= 24] = (230, 196, 40)
    img[(b_ >= 24) & ((xx + yy) % 4 == 0)] = (180, 150, 30)
    img[b_ >= 30] = (60, 62, 70)
    img[(xx == 0) | (yy == 0)] = (100, 104, 112)
    a = np.full((32, 32, 1), 255, np.uint8)
    return Image.fromarray(np.concatenate([np.clip(img, 0, 255).astype(np.uint8), a], -1), 'RGBA')


# ------------------------------------------------------------------ equipamentos de cobertura
M_METAL, M_METAL2, M_DARK, M_GRILLE, M_TANK, M_TANK2, M_RED, M_GLASS, M_GLASS2, M_LEG, M_GREEN, M_WHITE = range(1, 13)
ROOF_PAL = {M_METAL: (150, 156, 168), M_METAL2: (112, 118, 130), M_DARK: (36, 38, 46), M_GRILLE: (60, 64, 74),
            M_TANK: (176, 180, 188), M_TANK2: (140, 146, 156), M_RED: (255, 52, 60), M_GLASS: (60, 96, 140),
            M_GLASS2: (120, 170, 210), M_LEG: (70, 74, 84), M_GREEN: (61, 255, 110), M_WHITE: (236, 240, 244)}


def ac_unit():
    """condensadora de ar-condicionado: caixa metálica, grelha lateral e ventilador no topo."""
    v = Vox(64, 64, 20)
    v.box(37, 61, 42, 60, 0, 1, M_DARK)
    v.box(38, 60, 43, 59, 1, 13, M_METAL)
    v.box(38, 60, 58.5, 59, 3, 11, lambda x, y, z: np.where((np.floor(z) % 2) == 0, M_GRILLE, M_METAL2))
    v.box(59.5, 60, 43, 59, 3, 11, lambda x, y, z: np.where((np.floor(z) % 2) == 0, M_GRILLE, M_METAL2))
    v.cyl(49, 51, 6.5, 13, 14, M_DARK)
    v.put(((v.x - 49) ** 2 + (v.y - 51) ** 2 <= 2.2 ** 2) & (v.z >= 13) & (v.z < 14.5), M_METAL2)
    ang = np.arctan2(v.y - 51, v.x - 49)
    v.put((((v.x - 49) ** 2 + (v.y - 51) ** 2) < 6 ** 2) & (np.abs(np.sin(2 * ang)) < 0.35) & (v.z >= 13) & (v.z < 13.5), M_GRILLE)
    return render(v, ROOF_PAL)


def water_tank():
    """caixa d'água baixa e larga sobre pés de aço."""
    v = Vox(64, 64, 22)
    for (lx, ly) in ((39, 43), (57, 43), (39, 59), (57, 59)):
        v.box(lx - 1, lx + 1, ly - 1, ly + 1, 0, 5, M_LEG)
    v.box(37, 60, 41, 61, 4, 5, M_LEG)
    v.cyl(48.5, 51, 11, 5, 17, lambda x, y, z: np.where((np.floor(z) % 5) == 0, M_TANK2, M_TANK))
    v.cyl(48.5, 51, 9.5, 17, 18, M_TANK2)
    v.cyl(48.5, 51, 3, 18, 19, M_METAL2)
    return render(v, ROOF_PAL)


def antenna(frame=0):
    """mastro de telecomunicações com luz vermelha de balizamento (pisca)."""
    v = Vox(64, 96, 72)
    v.box(44, 56, 80, 92, 0, 2, M_DARK)
    v.box(49, 51, 85, 87, 2, 66, M_METAL)
    for zz in range(10, 62, 12):
        v.box(45, 55, 85.5, 86.5, zz, zz + 1, M_METAL2)
    v.box(47, 53, 84, 88, 40, 44, M_TANK)          # antenas setoriais
    v.box(48, 52, 84, 85, 30, 36, M_TANK2)
    v.ball(50, 86, 67, 2.2, M_RED if frame == 0 else M_DARK)
    img = render(v, ROOF_PAL, emit=(M_RED,))
    return img


def skylight():
    """claraboia: moldura metálica com vidro (rente à laje)."""
    v = Vox(64, 64, 6)
    v.box(34, 62, 36, 62, 0, 3, M_METAL2)
    v.box(36, 60, 38, 60, 2, 4, lambda x, y, z: np.where(((np.floor(x) + np.floor(y)) % 9) < 2, M_GLASS2, M_GLASS))
    v.box(47.5, 48.5, 38, 60, 2, 4.5, M_METAL)
    return render(v, ROOF_PAL)


# ------------------------------------------------------------------ Matrix
X_BLACK, X_GREEN, X_GREEN2, X_RED, X_RED2, X_BLUE, X_LEATHER, X_LEATHER2, X_WOOD, X_WOOD2, X_SCREEN, X_STATIC, \
    X_GRAY, X_WHITE, X_GLASS, X_PINK, X_PINK2, X_METAL, X_MARBLE, X_MARBLE2, X_SKIN, X_WATER, X_WATER2, X_GOLD, \
    X_CLOTH, X_CREAM = range(1, 27)
MX_PAL = {X_BLACK: (22, 24, 26), X_GREEN: (61, 255, 110), X_GREEN2: (24, 120, 60), X_RED: (220, 30, 40),
          X_RED2: (150, 18, 26), X_BLUE: (40, 110, 255), X_LEATHER: (150, 24, 30), X_LEATHER2: (104, 16, 22),
          X_WOOD: (120, 80, 50), X_WOOD2: (84, 54, 34), X_SCREEN: (34, 200, 90), X_STATIC: (200, 210, 205),
          X_GRAY: (110, 114, 120), X_WHITE: (238, 240, 240), X_GLASS: (150, 200, 220), X_PINK: (255, 90, 150),
          X_PINK2: (170, 40, 90), X_METAL: (150, 156, 166), X_MARBLE: (226, 222, 214), X_MARBLE2: (188, 182, 172),
          X_SKIN: (220, 180, 150), X_WATER: (70, 150, 220), X_WATER2: (170, 220, 250), X_GOLD: (230, 190, 80),
          X_CLOTH: (240, 240, 236), X_CREAM: (232, 214, 170)}
MX_EMIT = (X_GREEN, X_SCREEN, X_STATIC, X_PINK, X_BLUE)


def code_pillar(frame=0):
    """totem de código: monólito de vidro preto com chuva de caracteres verdes nas faces (animada),
    base de metal e tampa luminosa. Sólido, para ler como objeto em pé e não como haste deitada."""
    W, H = 64, 64
    v = Vox(W, H, 44)
    cx, cy, r, top = 48, 50, 5.5, 34
    v.box(cx - r - 2, cx + r + 2, cy - r - 2, cy + r + 2, 0, 2, X_BLACK)
    v.box(cx - r - 1, cx + r + 1, cy - r - 1, cy + r + 1, 2, 4, X_METAL)

    def code(x, y, z):
        ix, iy, iz = np.floor(x).astype(int), np.floor(y).astype(int), np.floor(z).astype(int)
        lane = ix + iy                                   # cada coluna de pixels da face é uma "trilha"
        on = (lane % 2) == 0
        off = (lane * 37 + (lane * lane) * 11) % 23      # fase própria de cada trilha
        t = (iz + frame * 5 + off) % 18                  # 0 = cabeça (topo da gota), cresce para cima
        glyph = ((lane * 131 + iz * 71) % 7) != 0        # falhas entre caracteres
        m = np.full(np.shape(x), X_BLACK)
        m = np.where(on & glyph & (t < 9), X_GREEN2, m)
        m = np.where(on & glyph & (t < 4), X_GREEN, m)
        m = np.where(on & (t == 0), X_STATIC, m)
        edge = ((np.abs(x - cx) > r - 1) & (np.abs(y - cy) > r - 1))
        return np.where(edge, X_GREEN2, m)

    v.box(cx - r, cx + r, cy - r, cy + r, 4, top, code)
    v.box(cx - r - 1, cx + r + 1, cy - r - 1, cy + r + 1, top, top + 2, X_METAL)
    v.box(cx - r + 1, cx + r - 1, cy - r + 1, cy + r - 1, top + 2, top + 3, X_GREEN)
    return render(v, MX_PAL, emit=MX_EMIT)


def armchair(facing='s'):
    """poltrona de couro vermelho (o Construto)."""
    v = Vox(64, 64, 24)
    v.box(38, 58, 40, 60, 0, 2, X_LEATHER2)
    v.box(38, 58, 40, 60, 2, 9, X_LEATHER)
    if facing == 's':
        v.box(38, 58, 40, 45, 9, 21, X_LEATHER)       # encosto atrás (norte)
        v.box(39, 57, 44, 45, 10, 20, X_LEATHER2)
    else:
        v.box(38, 58, 55, 60, 9, 21, X_LEATHER)       # encosto ao sul
    v.box(38, 41, 40, 60, 9, 14, X_LEATHER2)          # braços
    v.box(55, 58, 40, 60, 9, 14, X_LEATHER2)
    v.box(41, 55, 45, 59, 9, 10, X_RED)                # almofada
    return render(v, MX_PAL)


def side_table():
    """mesinha redonda com um copo d'água."""
    v = Vox(64, 64, 20)
    v.cyl(48, 50, 1.5, 0, 11, X_BLACK)
    v.cyl(48, 50, 4, 0, 1, X_BLACK)
    v.cyl(48, 50, 7, 11, 12, X_WOOD)
    v.cyl(46, 49, 1.5, 12, 16, X_GLASS)
    return render(v, MX_PAL)


def crt_tv(frame=0):
    """TV de tubo antiga sobre um rack (a tela mostra estática / o deserto do real)."""
    v = Vox(64, 64, 30)
    v.box(38, 60, 44, 58, 0, 9, X_WOOD2)
    v.box(39, 59, 57.5, 58, 2, 8, X_WOOD)
    v.box(40, 58, 44, 57, 9, 25, X_GRAY)
    v.box(42, 56, 56.5, 57, 11, 23, lambda x, y, z: np.where(((np.floor(x) * 7 + np.floor(z) * 3 + frame * 5) % 5) < 2,
                                                             X_STATIC, X_SCREEN if frame else X_GRAY))
    v.box(48, 50, 48, 50, 25, 30, X_BLACK)             # antena
    return render(v, MX_PAL, emit=(X_STATIC, X_SCREEN))


def pill_pedestal():
    """pedestal com as duas pílulas: vermelha e azul, sob uma redoma de vidro."""
    v = Vox(64, 64, 26)
    v.box(40, 58, 42, 60, 0, 12, X_BLACK)
    v.box(41, 57, 43, 59, 12, 13, X_GREEN)
    v.box(42, 56, 44, 58, 13, 14, X_WHITE)
    v.ball(45, 51, 15.5, 1.6, X_RED, rz=1.3)
    v.ball(53, 51, 15.5, 1.6, X_BLUE, rz=1.3)
    img = render(v, MX_PAL, emit=(X_RED, X_BLUE, X_GREEN))
    # redoma: só o contorno em pontilhado (sem transparência parcial)
    px = img.load()
    for z in range(14, 25):
        for x in (41, 56):
            sx, sy = x - z, 58 - z
            if (z % 2 == 0) and 0 <= sx < 64:
                px[sx, sy] = (180, 220, 230, 255)
    return img


def black_cat(frame=0):
    """gato preto sentado (o déjà vu: ele passa duas vezes)."""
    v = Vox(64, 64, 16)
    v.ball(48, 52, 4, 4, X_BLACK, rz=4)
    v.ball(47, 50, 9, 2.6, X_BLACK)
    v.box(45.5, 46.5, 49, 50, 11, 13, X_BLACK)
    v.box(47.5, 48.5, 49, 50, 11, 13, X_BLACK)
    tx = 53 if frame == 0 else 52
    v.box(tx, tx + 1, 50, 56, 0, 2, X_BLACK)
    v.box(tx + 1, tx + 2, 52 + frame, 53 + frame, 2, 6, X_BLACK)
    img = render(v, MX_PAL)
    px = img.load()
    ex, ey = 47 - 9, 51 - 9
    px[ex - 1, ey] = (120, 255, 120, 255); px[ex + 1, ey] = (120, 255, 120, 255)
    return img


def oven():
    """fogão antigo com forno (a cozinha da Oráculo cheira a biscoito)."""
    v = Vox(64, 64, 22)
    v.box(36, 60, 40, 60, 0, 16, X_CREAM)
    v.box(38, 58, 59.5, 60, 3, 12, X_BLACK)
    v.box(39, 57, 59.6, 60, 5, 10, lambda x, y, z: np.where(z > 9, X_GOLD, X_WOOD2))
    for (cx, cy) in ((42, 45), (54, 45), (42, 54), (54, 54)):
        v.cyl(cx, cy, 3, 16, 17, X_BLACK)
    v.box(36, 60, 40, 42, 16, 21, X_CREAM)
    return render(v, MX_PAL)


def cookie_tray():
    """bandeja de biscoitos recém-saídos do forno (vai no balcão)."""
    v = Vox(64, 64, 14)
    v.box(40, 58, 46, 58, 8, 9, X_METAL)
    for i, (cx, cy) in enumerate(((43, 49), (48, 49), (53, 49), (45, 54), (50, 54), (55, 54))):
        v.cyl(cx, cy, 2, 9, 10, X_WOOD if i % 2 else X_GOLD)
    return render(v, MX_PAL, outline=False)


def desk_pc():
    """mesa de escritório com monitor de tubo verde e teclado (o cubículo da empresa de software)."""
    v = Vox(64, 64, 30)
    v.box(34, 62, 40, 58, 10, 12, X_GRAY)
    v.box(35, 37, 41, 57, 0, 10, X_BLACK)
    v.box(59, 61, 41, 57, 0, 10, X_BLACK)
    v.box(42, 56, 42, 52, 12, 25, (190, 190, 176) and X_CREAM)
    v.box(44, 54, 51.5, 52, 14, 23, lambda x, y, z: np.where(((np.floor(z) + np.floor(x) * 3) % 4) == 0, X_GREEN, X_SCREEN))
    v.box(43, 55, 53, 57, 12, 13, X_CREAM)
    return render(v, MX_PAL, emit=(X_GREEN, X_SCREEN))


def office_chair():
    """cadeira de escritório (de costas para o sul, virada para a mesa)."""
    v = Vox(64, 64, 22)
    v.cyl(48, 50, 6, 0, 1, X_BLACK)
    v.box(47, 49, 49, 51, 1, 8, X_METAL)
    v.box(42, 54, 44, 56, 8, 10, X_BLACK)
    v.box(42, 54, 54, 56, 10, 20, X_BLACK)
    return render(v, MX_PAL)


def monitor_wall(frame=0):
    """parede de monitores (a sala do Arquiteto): grade de telas, cada uma com um reflexo do escolhido."""
    v = Vox(64, 64, 34)
    v.box(32, 64, 58, 62, 0, 32, X_BLACK)

    def screens(x, y, z):
        cx = np.floor((x - 32) / 8); cz = np.floor(z / 8)
        inside = (((x - 32) % 8) > 1) & ((z % 8) > 1)
        lit = ((cx * 3 + cz * 5 + frame) % 4) != 0
        pat = np.where(((np.floor(x) + np.floor(z) * 2) % 5) == 0, X_STATIC, X_SCREEN)
        return np.where(inside & lit, pat, np.where(inside, X_GREEN2, X_BLACK))
    v.box(32, 64, 61.5, 62, 1, 32, screens)
    return render(v, MX_PAL, emit=(X_SCREEN, X_STATIC))


def pod(frame=0):
    """cápsula da usina: casulo de vidro com líquido rosa e cabos (o deserto do real)."""
    v = Vox(64, 64, 40)
    cx, cy = 48, 49
    v.box(38, 60, 39, 61, 0, 3, X_BLACK)
    v.cyl(cx, cy, 9, 3, 28, X_PINK2)
    v.cyl(cx, cy, 7.5, 5, 27, lambda x, y, z: np.where(((np.floor(z) + frame * 3) % 8) < 2, X_WHITE, X_PINK))
    v.cyl(cx, cy, 9.5, 28, 31, X_BLACK)
    v.box(47, 49, 40, 42, 31, 36, X_BLACK)
    v.box(39, 41, 48, 50, 20, 34, X_BLACK)
    return render(v, MX_PAL, emit=(X_PINK, X_WHITE))


def lobby_column():
    """coluna de mármore do saguão (altura de um andar, base e capitel)."""
    v = Vox(64, 64, 36)
    v.box(38, 60, 40, 62, 0, 3, X_MARBLE2)
    v.box(41, 57, 43, 59, 3, 29, lambda x, y, z: np.where(((np.floor(x) - 41) % 4) == 0, X_MARBLE2, X_MARBLE))
    v.box(38, 60, 40, 62, 29, 32, X_MARBLE2)
    return render(v, MX_PAL)


def metal_detector():
    """pórtico detector de metais do saguão (passa-se por dentro)."""
    v = Vox(64, 64, 30)
    v.box(33, 37, 50, 60, 0, 24, X_GRAY)
    v.box(59, 63, 50, 60, 0, 24, X_GRAY)
    v.box(33, 63, 50, 60, 24, 27, X_GRAY)
    v.box(33, 37, 59.5, 60, 6, 22, lambda x, y, z: np.where((np.floor(z) % 4) == 0, X_GREEN, X_BLACK))
    v.box(44, 52, 59.5, 60, 25, 26, X_RED)
    return render(v, MX_PAL, emit=(X_GREEN, X_RED))


def fountain(frame=0):
    """chafariz de mármore (o programa de treino: a praça cheia de gente). Cabe no quadro (bloqueia só um tile)."""
    v = Vox(64, 64, 30)
    cx, cy = 47, 48
    v.cyl(cx, cy, 15, 0, 6, X_MARBLE2)
    v.cyl(cx, cy, 13, 5, 6, lambda x, y, z: np.where(((np.floor(x) + np.floor(y) + frame * 3) % 7) < 2, X_WATER2, X_WATER))
    v.cyl(cx, cy, 2.5, 6, 16, X_MARBLE)
    v.cyl(cx, cy, 6, 16, 18, X_MARBLE2)
    v.cyl(cx, cy, 4.5, 17, 18, X_WATER)
    v.ball(cx, cy, 20, 1.8, X_WATER2, rz=2 + frame % 2)
    return render(v, MX_PAL)

def statue_red():
    """estátua da mulher de vermelho sobre pedestal (a distração do programa de treino)."""
    v = Vox(64, 64, 40)
    cx, cy = 48, 50
    v.box(39, 58, 41, 60, 0, 8, X_MARBLE2)
    v.box(40, 57, 42, 59, 8, 9, X_MARBLE)
    v.cyl(cx, cy, 5.5, 9, 24, X_RED, ry=4)
    v.cyl(cx, cy, 2.8, 24, 30, X_RED2, ry=2.2)
    v.ball(cx, cy, 32.5, 2.6, X_SKIN)
    v.ball(cx, cy + 1, 34, 2.8, X_GOLD, rz=2.2)
    v.box(cx - 4, cx - 3, cy - 1, cy + 1, 20, 28, X_SKIN)
    return render(v, MX_PAL)


def restaurant_table():
    """mesa redonda com toalha branca, taças e castiçal (o restaurante francês do Merovíngio)."""
    v = Vox(64, 64, 24)
    v.cyl(48, 50, 10, 0, 12, X_CLOTH)
    v.cyl(48, 50, 10.5, 11, 12, X_CLOTH)
    v.cyl(43, 47, 1.2, 12, 16, X_GLASS)
    v.cyl(53, 53, 1.2, 12, 16, X_GLASS)
    v.cyl(48, 50, 1, 12, 19, X_GOLD)
    v.box(47.5, 48.5, 49.5, 50.5, 19, 21, X_GOLD)
    return render(v, MX_PAL)


def keymaker_door():
    """porta do corredor do Chaveiro (só decorativa, na parede norte do corredor): madeira com número em bronze."""
    v = Vox(64, 64, 34)
    v.box(32, 64, 56, 62, 0, 32, X_WOOD2)
    v.box(36, 60, 61.5, 62, 0, 28, lambda x, y, z: np.where(((np.floor(x) - 36) % 12) == 0, X_WOOD2, X_WOOD))
    v.box(55, 57, 62, 63, 13, 15, X_GOLD)
    v.box(45, 51, 61.6, 62, 22, 25, X_GOLD)
    return render(v, MX_PAL)


def key_rack():
    """painel de chaves do Chaveiro: centenas de chaves penduradas."""
    v = Vox(64, 64, 30)
    v.box(32, 64, 58, 62, 6, 28, X_WOOD2)

    def keys(x, y, z):
        k = ((np.floor(x) % 3) == 0) & ((np.floor(z) % 5) < 3)
        return np.where(k, X_GOLD, X_WOOD)
    v.box(33, 63, 61.5, 62, 7, 27, keys)
    return render(v, MX_PAL)


def spoon_stand():
    """pedestal com uma colher entortada (não existe colher)."""
    v = Vox(64, 64, 22)
    v.box(42, 54, 44, 56, 0, 12, X_WHITE)
    v.box(43, 53, 45, 55, 12, 13, X_GREEN)
    v.box(47, 48, 49, 50, 13, 17, X_METAL)
    v.box(47, 50, 49, 50, 17, 18, X_METAL)
    v.ball(50, 49.5, 18.5, 1.5, X_METAL, rz=1)
    return render(v, MX_PAL, emit=(X_GREEN,))


def phone_old():
    """telefone de disco tocando (as saídas da Matrix) sobre uma mesinha."""
    v = Vox(64, 64, 22)
    v.box(42, 56, 46, 56, 0, 10, X_WOOD2)
    v.box(44, 54, 47, 55, 10, 13, X_BLACK)
    v.box(43, 55, 47, 49, 13, 15, X_BLACK)
    v.cyl(49, 52, 2.5, 13, 13.6, X_WHITE)
    return render(v, MX_PAL)


# ------------------------------------------------------------------ v10: Backdoors, Château e andares da Matrix
X_FIRE, X_FIRE2, X_STEEL, X_STONE, X_STONE2, X_CARPET, X_LED = range(27, 34)
MX_PAL.update({X_FIRE: (255, 140, 40), X_FIRE2: (255, 226, 120), X_STEEL: (196, 204, 216), X_STONE: (214, 202, 178),
               X_STONE2: (170, 158, 136), X_CARPET: (150, 22, 34), X_LED: (80, 255, 130)})
W_WHITE, W_WHITE2, W_SEAM, W_BASE, W_LIGHT, W_GOLD = 1, 2, 3, 4, 5, 6
W_PAL = {W_WHITE: (238, 240, 238), W_WHITE2: (214, 218, 218), W_SEAM: (190, 196, 198), W_BASE: (160, 166, 170),
         W_LIGHT: (214, 255, 236), W_GOLD: (220, 186, 90)}


def white_wall(piece):
    """parede das Backdoors: branco liso com juntas de painel quase invisíveis, rodapé e friso de luz no topo."""
    v = Vox(64, 64, 34)

    def face(u, z):
        u, z = np.broadcast_arrays(u, z)
        m = np.full(u.shape, W_WHITE, np.uint8)
        m[(u % 16) < 0.7] = W_SEAM
        m[(z >= 15.5) & (z < 16.2)] = W_SEAM
        m[z < 2] = W_BASE
        m[(z >= 30) & (z < 31)] = W_LIGHT
        return m

    def hf(x, y, z):
        return np.where(y < 63, W_WHITE2, face(x - 32, z))

    def vf(x, y, z):
        return np.where(x < 63, W_WHITE2, face(y - 32, z))
    if piece in ('v', 'corner'):
        v.box(56, 64, 32, 64, 0, 32, vf)
        v.box(56, 64, 32, 64, 32, 33, W_WHITE2)
    if piece in ('h', 'corner'):
        v.box(32, 64, 56, 64, 0, 32, hf)
        v.box(32, 64, 56, 64, 32, 33, W_WHITE2)
    if piece == 'pole':
        v.box(56, 64, 56, 64, 0, 32, W_WHITE)
        v.box(56, 64, 56, 64, 32, 33, W_WHITE2)
    return render(v, W_PAL, emit=(W_LIGHT,), outline=False)


def backdoor(axis='h', variant=0):
    """porta das Backdoors (decorativa, sobre a parede branca): folha branca com batente, maçaneta dourada e um
    número; a variante 1 tem uma fresta de luz verde por baixo (o código do outro lado)."""
    v = Vox(64, 64, 34)
    if axis == 'h':
        v.box(37, 59, 61.5, 63.6, 0, 27, W_SEAM)                    # batente
        v.box(38.5, 57.5, 63, 64, 0, 25.5, W_WHITE2)                # folha
        v.box(39.5, 56.5, 63.5, 64, 13, 13.6, W_SEAM)
        v.box(53.5, 55.5, 63.5, 64.5, 11, 13, W_GOLD)
        v.box(45, 51, 63.5, 64.2, 21, 23, W_GOLD)
        if variant:
            v.box(38.5, 57.5, 63.5, 64.5, 0, 1, W_LIGHT)
    else:
        v.box(61.5, 63.6, 37, 59, 0, 27, W_SEAM)
        v.box(63, 64, 38.5, 57.5, 0, 25.5, W_WHITE2)
        v.box(63.5, 64, 39.5, 56.5, 13, 13.6, W_SEAM)
        v.box(63.5, 64.5, 53.5, 55.5, 11, 13, W_GOLD)
        v.box(63.5, 64.2, 45, 51, 21, 23, W_GOLD)
        if variant:
            v.box(63.5, 64.5, 38.5, 57.5, 0, 1, W_LIGHT)
    return render(v, W_PAL, emit=(W_LIGHT,), outline=False)


def balustrade(piece):
    """balaustrada de pedra do Château (beira das galerias): plinto, balaústres torneados e corrimão."""
    v = Vox(64, 64, 16)

    def run(x0, x1, y0, y1, along_x):
        v.box(x0, x1, y0, y1, 0, 2, X_STONE2)
        v.box(x0, x1, y0, y1, 9, 11, X_STONE)
        v.box(x0, x1, y0, y1, 11, 11.6, X_STONE2)
        for k in np.arange(2, 32, 4):
            if along_x:
                v.cyl(x0 + k, (y0 + y1) / 2, 1.4, 2, 9, X_STONE)
                v.cyl(x0 + k, (y0 + y1) / 2, 1.9, 4.5, 6, X_STONE)
            else:
                v.cyl((x0 + x1) / 2, y0 + k, 1.4, 2, 9, X_STONE)
                v.cyl((x0 + x1) / 2, y0 + k, 1.9, 4.5, 6, X_STONE)
    if piece in ('h', 'corner'):
        run(32, 64, 58, 63, True)
    if piece in ('v', 'corner'):
        run(58, 63, 32, 64, False)
    if piece in ('pole', 'corner'):
        v.box(57, 64, 57, 64, 0, 13, X_STONE2)
        v.box(57.5, 63.5, 57.5, 63.5, 2, 12, X_STONE)
        v.box(56.5, 64, 56.5, 64, 13, 14.5, X_STONE)
    return render(v, MX_PAL)


def marble_statue(variant=0):
    """estátua clássica de mármore sobre pedestal (o Château do Merovíngio); variante 1 segura uma lança."""
    v = Vox(64, 64, 40)
    cx, cy = 48, 50
    v.box(39, 58, 41, 60, 0, 7, X_MARBLE2)
    v.box(40, 57, 42, 59, 7, 8, X_MARBLE)
    v.cyl(cx, cy, 5.5, 8, 22, lambda x, y, z: np.where(((np.floor(x) + np.floor(z)) % 5) == 0, X_MARBLE2, X_MARBLE), ry=4)
    v.cyl(cx, cy, 4.2, 22, 28, X_MARBLE, ry=3.2)
    v.box(cx - 6, cx + 6, cy - 2, cy + 2, 25, 28, X_MARBLE)            # ombros
    v.ball(cx, cy, 31, 2.7, X_MARBLE)
    v.ball(cx - 0.5, cy - 0.5, 32.5, 2.4, X_MARBLE2, rz=1.6)          # cabelo
    if variant:
        v.box(cx + 6, cx + 7, cy - 0.5, cy + 0.5, 8, 36, X_GOLD)
        v.box(cx + 5.5, cx + 7.5, cy - 1, cy + 1, 36, 38, X_STEEL)
    else:
        v.box(cx - 7, cx - 5.5, cy - 1, cy + 1, 18, 27, X_MARBLE)      # braço
    return render(v, MX_PAL)


def armor_stand():
    """armadura completa num suporte, com escudo e espada (as armas antigas da escadaria)."""
    v = Vox(64, 64, 38)
    cx, cy = 48, 50
    v.box(40, 57, 43, 58, 0, 2, X_WOOD2)
    v.box(cx - 3.5, cx - 0.5, cy - 1.5, cy + 1.5, 2, 13, X_STEEL)
    v.box(cx + 0.5, cx + 3.5, cy - 1.5, cy + 1.5, 2, 13, X_STEEL)
    v.box(cx - 4.5, cx + 4.5, cy - 2.5, cy + 2.5, 13, 24, lambda x, y, z: np.where((np.floor(z) % 4) == 0, X_METAL, X_STEEL))
    v.box(cx - 6.5, cx + 6.5, cy - 2, cy + 2, 21, 24, X_STEEL)
    v.box(cx - 7, cx - 5, cy - 1.5, cy + 1.5, 13, 22, X_METAL)
    v.box(cx + 5, cx + 7, cy - 1.5, cy + 1.5, 13, 22, X_METAL)
    v.ball(cx, cy, 27, 3.2, X_STEEL, rz=3.6)
    v.box(cx - 2.5, cx + 2.5, cy + 2.6, cy + 3.2, 26.5, 27.5, X_BLACK)  # viseira
    v.box(cx - 0.5, cx + 0.5, cy - 2, cy + 1, 30, 34, X_RED)            # pluma
    v.box(cx + 7.5, cx + 9, cy - 4, cy + 4, 8, 20, X_RED2)             # escudo
    v.box(cx + 7.5, cx + 9.2, cy - 1, cy + 1, 9, 19, X_GOLD)
    v.box(cx - 9, cx - 8, cy + 1, cy + 2, 2, 24, X_STEEL)              # espada em pé
    v.box(cx - 10.5, cx - 6.5, cy + 1, cy + 2, 18, 19, X_GOLD)
    return render(v, MX_PAL)


def weapon_rack():
    """painel de armas antigas na parede norte: espadas cruzadas, machados e um escudo de brasão."""
    v = Vox(64, 64, 32)
    v.box(34, 62, 59, 62, 6, 28, X_WOOD2)

    def arms(x, y, z):
        a = np.abs((x - 48) - (z - 17)) < 0.9
        b = np.abs((x - 48) + (z - 17)) < 0.9
        blade = (a | b) & (np.abs(z - 17) < 9)
        hilt = (a | b) & (np.abs(z - 17) >= 9) & (np.abs(z - 17) < 10.5)
        axe = ((np.abs(x - 38) < 0.8) | (np.abs(x - 58) < 0.8)) & (z > 9) & (z < 26)
        head = ((np.abs(x - 38) < 3) | (np.abs(x - 58) < 3)) & (z > 21) & (z < 25)
        shield = ((x - 48) ** 2 + (z - 17) ** 2) < 12
        m = np.full(np.shape(x), X_WOOD, np.uint8)
        m = np.where(axe, X_WOOD2, m)
        m = np.where(head, X_STEEL, m)
        m = np.where(blade, X_STEEL, m)
        m = np.where(hilt, X_GOLD, m)
        return np.where(shield, np.where(((x - 48) ** 2 + (z - 17) ** 2) < 5, X_GOLD, X_RED2), m)
    v.box(35, 61, 61.5, 62.5, 7, 27, arms)
    return render(v, MX_PAL)


def fireplace(frame=0):
    """lareira de pedra encostada na parede norte, com fogo (2 quadros) e castiçais dourados."""
    v = Vox(64, 64, 32)
    v.box(34, 62, 52, 62, 0, 22, X_STONE)
    v.box(32, 64, 51, 62, 22, 24, X_STONE2)
    v.clear(39, 57, 55, 63, 2, 13)                              # boca da lareira
    v.box(39, 57, 54, 56, 2, 13, X_BLACK)                       # fundo enegrecido
    for (fx, h) in ((43, 7 + frame * 2), (48, 10 - frame * 2), (53, 6 + frame)):
        v.box(fx - 2, fx + 2, 57, 60, 2, 2 + h, X_FIRE)
        v.box(fx - 1, fx + 1, 59.5, 60.5, 2, 2 + h * 0.6, X_FIRE2)
    v.box(38, 58, 57, 62.5, 1, 2, X_STONE2)
    for cx in (37, 59):
        v.cyl(cx, 55, 1, 24, 29, X_GOLD)
        v.box(cx - 0.5, cx + 0.5, 54.5, 55.5, 29, 31, X_FIRE2)
    return render(v, MX_PAL, emit=(X_FIRE, X_FIRE2))


def carpet(kind='v'):
    """tapete vermelho do Château (piso): v = passadeira norte-sul com barra dourada nas laterais, h = leste-oeste,
    c = miolo com losangos discretos."""
    img = np.zeros((32, 32, 3), np.float32) + MX_PAL[X_CARPET]
    yy, xx = np.mgrid[0:32, 0:32]
    gold = np.array(MX_PAL[X_GOLD], np.float32)
    dark = np.array((104, 14, 24), np.float32)
    if kind == 'v':
        img[(xx < 3) | (xx > 28)] = dark
        img[(xx == 3) | (xx == 28)] = gold
    elif kind == 'h':
        img[(yy < 3) | (yy > 28)] = dark
        img[(yy == 3) | (yy == 28)] = gold
    dia = (np.abs(xx - 16) + np.abs(yy - 16)) % 10 == 0
    img[dia & ((xx + yy) % 2 == 0)] = (172, 40, 50)
    a = np.full((32, 32, 1), 255, np.uint8)
    return Image.fromarray(np.concatenate([np.clip(img, 0, 255).astype(np.uint8), a], -1), 'RGBA')


def jack_chair():
    """cadeira de conexão (a da nave): reclinada, couro gasto, encosto de cabeça com o plugue e o cabo até o chão."""
    v = Vox(64, 64, 26)
    v.box(43, 53, 46, 56, 0, 4, X_METAL)
    v.box(40, 56, 48, 60, 4, 8, X_LEATHER2)                     # assento (pés ao sul)
    v.box(40, 56, 44, 48, 6, 12, X_LEATHER2)                    # encosto inclinado
    v.box(40, 56, 41, 44, 9, 16, X_LEATHER2)
    v.box(43, 53, 39, 41, 13, 20, X_GRAY)                       # apoio da cabeça
    v.box(47, 49, 38, 39, 15, 18, X_STEEL)                      # o plugue
    v.box(47.5, 48.5, 36, 38, 1, 17, X_BLACK)                   # cabo
    v.box(38, 40, 48, 58, 8, 10, X_METAL)
    v.box(56, 58, 48, 58, 8, 10, X_METAL)
    v.box(52, 56, 58, 62, 2, 5, X_METAL)                        # apoio dos pés
    return render(v, MX_PAL)


def server_rack(frame=0):
    """rack de servidores: gabinete preto com fileiras de LEDs verdes piscando (2 quadros)."""
    v = Vox(64, 64, 34)
    v.box(40, 58, 46, 60, 0, 30, X_BLACK)

    def front(x, y, z):
        row = (np.floor(z) % 4) == 1
        led = row & (((np.floor(x) * 7 + np.floor(z) * 3 + frame * 5) % 9) < 3)
        vent = (np.floor(z) % 4) == 3
        return np.where(led, X_LED, np.where(vent, X_GRAY, X_BLACK))
    v.box(41, 57, 59.5, 60.2, 2, 28, front)
    v.box(40, 58, 46, 60, 30, 31, X_GRAY)
    return render(v, MX_PAL, emit=(X_LED,))


def preview(out_dir):
    items = [facade('h', 'urb', 0), facade('v', 'urb', 1), facade('corner', 'urb', 2), facade('pole', 'urb'),
             facade('h', 'mx', 0), facade('v', 'mx', 1), facade('corner', 'mx', 2), facade('pole', 'mx'),
             parapet('h'), parapet('v'), parapet('corner'), parapet('pole'), parapet('h', 'verde', True),
             ac_unit(), water_tank(), skylight(), armchair('s'), armchair('n'), side_table(), crt_tv(1), pill_pedestal(),
             black_cat(), oven(), cookie_tray(), desk_pc(), office_chair(), monitor_wall(), restaurant_table(),
             keymaker_door(), key_rack(), spoon_stand(), phone_old(), metal_detector()]
    tall = [antenna(0), code_pillar(0), pod(0), lobby_column(), statue_red(), fountain(0)]
    flat = [roof_slab(0), roof_slab(1), roof_slab(2), roof_slab(0, True), mx_floor(0), mx_floor(1), mx_floor(2),
            code_floor(0), code_floor(1), white_floor(0), glitch_floor(0), track_floor('h'), track_floor('v'), platform_edge('s')]
    cols = 12
    rows = (len(items) + cols - 1) // cols
    W = cols * 70
    sheet = Image.new('RGBA', (W, rows * 70 + 104 + 40), (54, 58, 66, 255))
    for i, im in enumerate(items):
        sheet.alpha_composite(im, ((i % cols) * 70 + 3, (i // cols) * 70 + 3))
    y = rows * 70
    x = 3
    for im in tall:
        sheet.alpha_composite(im, (x, y + 4)); x += im.width + 6
    y += 104
    for i, im in enumerate(flat):
        sheet.alpha_composite(im, (3 + i * 36, y + 4))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(os.path.join(out_dir, 'pecas_v8.png'))


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    preview(os.path.join(os.path.dirname(here), 'mapa_out'))
    print('ok')
