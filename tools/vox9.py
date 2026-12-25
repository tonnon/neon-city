"""vox9 - renderer voxel da v12 (fachadas, telhados, objetos de cena).

Coordenadas do mundo em px do jogo, com a origem no canto de cima-esquerda do quadro do item: o quadro ocupa
x 0..32, y 0..32 no chão (z = 0). Projeção do mapa do Tibia: tela = (x - z, y - z), então altura sobe para
cima-esquerda e só aparecem as faces de cima, sul e leste. Um item de w x h quadros é o recorte da tela que termina
em (32, 32).

Além do sombreamento chapado por face (topo claro, sul médio, leste escuro) o render soma:
  - sombra de contato (oclusão): cantos e encontros com o chão escurecem, quinas vivas clareiam;
  - curvatura suave (cilindros e bolas ficam redondos);
  - brilho de neon: material emissivo tinge as superfícies vizinhas da cor dele;
  - grão discreto, para o material não parecer plástico liso.
Sem transparência parcial (o cliente 8.60 não tem): borda sempre dura, contorno escuro de 1 px nos objetos."""
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter, gaussian_filter

SS = 2                      # voxels por px
RS = 2                      # amostras por voxel em cada face
R = SS * RS
FACE_OFFS = (((-2, -2), (-1, -2), (-2, -1), (-1, -1)),      # topo
             ((-2, 0), (-1, 0), (-1, 1), (0, 1)),          # sul
             ((0, -2), (0, -1), (1, -1), (1, 0)))          # leste
FACE_K = np.array((1.0, 0.76, 0.55), np.float32)
LIGHT = np.array([-0.42, 0.34, 1.0], np.float32); LIGHT /= np.linalg.norm(LIGHT)
OUTLINE = (12, 12, 20)
SHADOW_TINT = np.array((10, 12, 30), np.float32)            # sombra puxa para o azul-noite


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mixc(a, b, t):
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


def lum(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c)


NEON = {'ciano': hexc('2ff3ff'), 'rosa': hexc('ff2fb4'), 'verde': hexc('3dff6e'), 'amarelo': hexc('ffd23a'),
        'vermelho': hexc('ff3b3b'), 'roxo': hexc('b45cff'), 'laranja': hexc('ff8a2a'), 'branco': hexc('eaf6ff'),
        'azul': hexc('3b7bff'), 'quente': hexc('ffd9a0')}


class Vox:
    """Grade de voxels sobre a caixa (x0..x1, y0..y1, z0..z1) em px. Os materiais são nomes (str) registrados em
    self.pal com cor; emissivos têm a cor em self.emit (força do brilho)."""

    def __init__(self, x0=0, x1=32, y0=0, y1=32, z1=48, z0=0):
        self.b = (x0, x1, y0, y1, z0, z1)
        self.m = np.zeros((int(round((x1 - x0) * SS)), int(round((y1 - y0) * SS)), int(round((z1 - z0) * SS))), np.uint8)
        X, Y, Z = self.m.shape
        self.x = ((np.arange(X, dtype=np.float32) + 0.5) / SS + x0)[:, None, None]
        self.y = ((np.arange(Y, dtype=np.float32) + 0.5) / SS + y0)[None, :, None]
        self.z = ((np.arange(Z, dtype=np.float32) + 0.5) / SS + z0)[None, None, :]
        self.cols = [None]; self.ems = [0.0]; self.idx = {}; self.grain = [0.0]

    def mat(self, color, emit=0.0, grain=0.05):
        """índice do material (cor RGB ou '#hex' ou nome em NEON); emit > 0 = brilha."""
        if isinstance(color, str):
            if color in NEON:
                color, emit = NEON[color], emit or 1.0
            else:
                color = hexc(color)
        k = (tuple(int(c) for c in color), float(emit), float(grain))
        if k not in self.idx:
            self.idx[k] = len(self.cols)
            self.cols.append(k[0]); self.ems.append(k[1]); self.grain.append(k[2])
            assert len(self.cols) < 255
        return self.idx[k]

    def _m(self, c):
        return c if isinstance(c, (int, np.integer)) else self.mat(c)

    def put(self, mask, c, only=None):
        mask = np.broadcast_to(mask, self.m.shape)
        if only is not None:
            mask = mask & (self.m != 0) if only is True else mask & np.isin(self.m, only)
        if isinstance(c, np.ndarray):
            vals = np.broadcast_to(c, self.m.shape)
            self.m[mask] = vals[mask]
        else:
            self.m[mask] = 0 if c is None else self._m(c)

    def _s(self, a, b, axis):
        """fatia de índices do intervalo [a, b) no eixo."""
        o = self.b[axis * 2]
        n = self.m.shape[axis]
        return slice(max(0, min(n, int(round((a - o) * SS)))), max(0, min(n, int(round((b - o) * SS)))))

    def box(self, x0, x1, y0, y1, z0, z1, c, only=None):
        s = (self._s(x0, x1, 0), self._s(y0, y1, 1), self._s(z0, z1, 2))
        if only is not None:
            sub = self.m[s]
            w = (sub != 0) if only is True else np.isin(sub, only)
            sub[w] = 0 if c is None else self._m(c)
        else:
            self.m[s] = 0 if c is None else self._m(c)

    def cyl(self, cx, cy, r, z0, z1, c, ry=None):
        ry = ry or r
        self.put((((self.x - cx) / r) ** 2 + ((self.y - cy) / ry) ** 2 <= 1) & (self.z >= z0) & (self.z < z1), c)

    def ring(self, cx, cy, r, w, z0, z1, c):
        d = np.sqrt((self.x - cx) ** 2 + (self.y - cy) ** 2)
        self.put((d <= r) & (d > r - w) & (self.z >= z0) & (self.z < z1), c)

    def ball(self, cx, cy, cz, r, c, rz=None, ry=None):
        rz = rz or r; ry = ry or r
        self.put(((self.x - cx) / r) ** 2 + ((self.y - cy) / ry) ** 2 + ((self.z - cz) / rz) ** 2 <= 1, c)

    def tube(self, p, q, r, c):
        """cilindro entre os pontos p e q (x, y, z)."""
        p = np.array(p, np.float32); q = np.array(q, np.float32); d = q - p; L = float(d @ d) + 1e-6
        t = np.clip(((self.x - p[0]) * d[0] + (self.y - p[1]) * d[1] + (self.z - p[2]) * d[2]) / L, 0, 1)
        self.put((self.x - p[0] - t * d[0]) ** 2 + (self.y - p[1] - t * d[1]) ** 2 + (self.z - p[2] - t * d[2]) ** 2 <= r * r, c)

    def path(self, pts, r, c):
        for a, b in zip(pts, pts[1:]):
            self.tube(a, b, r, c)

    def noise(self, seed=0):
        rs = np.random.RandomState(seed)
        return rs.rand(*self.m.shape).astype(np.float32)


def shade(v, ao=1.0, smooth=0.35, seed=1):
    """voxels -> amostras visíveis: devolve (linhas de tela px, cores, emissão, x do voxel, y do voxel)."""
    m = v.m
    occ = m != 0
    pad = np.pad(occ, 1)
    c0 = pad[1:-1, 1:-1, 1:-1]
    exposed = (c0 & ~pad[1:-1, 1:-1, 2:], c0 & ~pad[1:-1, 2:, 1:-1], c0 & ~pad[2:, 1:-1, 1:-1])
    # ocupação borrada: canto fechado > plano > quina viva. O chão (z < 0) conta como cheio.
    P = 6
    o2 = np.pad(occ.astype(np.float32), ((P, P), (P, P), (P, P)))
    if v.b[4] <= 0:
        o2[:, :, :P] = 1.0
    k = uniform_filter(uniform_filter(o2, 7, mode='nearest'), 5, mode='nearest')
    g = np.gradient(k)
    lut = np.zeros((256, 3), np.float32); em = np.zeros(256, np.float32); gr = np.zeros(256, np.float32)
    for i, c in enumerate(v.cols):
        if c is not None:
            lut[i] = c; em[i] = v.ems[i]; gr[i] = v.grain[i]
    out = []
    step = ((0, 0, 3), (0, 3, 0), (3, 0, 0))
    rs = np.random.RandomState(seed)
    grain = rs.randn(4096).astype(np.float32)
    for f in range(3):
        xi, yi, zi = np.nonzero(exposed[f])
        if not len(xi):
            continue
        mt = m[xi, yi, zi]
        a = k[xi + P + step[f][0], yi + P + step[f][1], zi + P + step[f][2]]
        n = -np.stack([gg[xi + P, yi + P, zi + P] for gg in g], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
        s = FACE_K[f] * (1 - smooth) + smooth * (0.38 + 0.66 * np.clip(n @ LIGHT, 0, 1))
        s = s * (1 - ao * 1.15 * np.clip(a - 0.30, -0.14, 0.45))
        gi = (xi // SS * 73 + yi // SS * 151 + zi // SS * 283) & 4095          # grão por px, estável
        s = s * (1 + gr[mt] * grain[gi])
        col = lut[mt] * s[:, None] + SHADOW_TINT * np.clip(1 - s, 0, 1)[:, None] * 0.6
        e = em[mt] > 0
        col[e] = lut[mt[e]]
        out.append((f, xi, yi, zi, col, np.where(e, em[mt], 0)))
    return out


def raster(v, W, H, ao=1.0, smooth=0.35, glow=1.0, seed=1, owner=None, right=32, bottom=32):
    """rasteriza numa tela de W x H px cujo canto inferior direito é o ponto (right, bottom) do mundo.
    owner: função (x, y, z em px) -> inteiro (dono do voxel); devolve também o mapa de donos."""
    Wr, Hr = W * R, H * R
    ox = (right - W); oy = (bottom - H)
    pl, dl, cl, el, ol = [], [], [], [], []
    b = v.b
    for f, xi, yi, zi, col, e in shade(v, ao, smooth, seed):
        p = RS * (xi - zi) + int(round((b[0] - b[4] - ox) * R)); q = RS * (yi - zi) + int(round((b[2] - b[4] - oy) * R))
        dep = (xi + yi + zi).astype(np.int32)
        own = owner(xi / SS + b[0], yi / SS + b[2], zi / SS + b[4]) if owner else None
        for dx, dy in FACE_OFFS[f]:
            px, py = p + dx, q + dy
            ok = (px >= 0) & (px < Wr) & (py >= 0) & (py < Hr)
            pl.append((py * Wr + px)[ok]); dl.append(dep[ok]); cl.append(col[ok]); el.append(e[ok])
            if owner:
                ol.append(own[ok])
    if not pl:
        z = np.zeros((H, W, 4), np.uint8)
        return z, np.zeros((H, W), int)
    pix = np.concatenate(pl); dep = np.concatenate(dl)
    order = np.lexsort((dep, pix))
    ps = pix[order]
    sel = order[np.r_[ps[1:] != ps[:-1], True]]
    pix = pix[sel]; col = np.concatenate(cl)[sel]; e = np.concatenate(el)[sel]
    img = np.zeros((Hr * Wr, 3), np.float32); img[pix] = col
    al = np.zeros(Hr * Wr, bool); al[pix] = True
    em = np.zeros(Hr * Wr, np.float32); em[pix] = e

    def cells(a, *t):
        return a.reshape(H, R, W, R, *t).swapaxes(1, 2).reshape(H, W, R * R, *t)
    a4, c4, e4 = cells(al), cells(img, 3), cells(em)
    cnt = a4.sum(-1); opaque = cnt * 2 >= R * R
    mean = (c4 * a4[..., None]).sum(2) / np.maximum(cnt, 1)[..., None]
    # filete emissivo fino não some na média
    ecnt = (e4 > 0).sum(-1)
    ecol = (c4 * (e4 > 0)[..., None]).sum(2) / np.maximum(ecnt, 1)[..., None]
    ew = ecnt >= R * R // 4
    mean[ew] = ecol[ew]
    if glow:
        src = ecol * (e4.max(-1) * np.minimum(1, ecnt / (R * R / 2)))[..., None]
        halo = np.stack([gaussian_filter(src[..., i], 1.8) * 0.75 + gaussian_filter(src[..., i], 5.0) * 0.9 for i in range(3)], -1)
        base = 0.30 + mean / 255.0
        w = opaque & ~ew
        mean[w] = mean[w] + glow * (halo * base)[w]
    out = np.zeros((H, W, 4), np.uint8)
    out[opaque, :3] = np.clip(mean[opaque], 0, 255).astype(np.uint8); out[opaque, 3] = 255
    own = np.zeros((H, W), int)
    if owner:
        ob = np.full(Hr * Wr, -999, np.int32); ob[pix] = np.concatenate(ol)[sel]
        o4 = cells(ob)
        best = np.full((H, W), -999); bn = np.zeros((H, W), int)
        for u in np.unique(o4[a4]):
            c = ((o4 == u) & a4).sum(-1); w = c > bn
            best[w] = u; bn[w] = c[w]
        own = best
    return out, own


def _splat(f, a, c):
    """amostras de cada face visível para uma câmera (a, c): lista de (dx, dy, dz) em unidades de voxel do ponto amostrado."""
    q = [(k + .5) / RS for k in range(RS)]
    if f == 0: return [(i, j, 1.) for i in q for j in q]
    if f == 1: return [(i, 1 - 1e-3, k) for i in q for k in q]
    return [(1 - 1e-3, j, k) for j in q for k in q]


def raster_obj(v, W, H, cam, ao=1.0, smooth=0.35, glow=1.0, seed=1, owner=None, right=32, bottom=32):
    """como raster(), mas para objeto solto no chão: a altura sobe `c` px para cima e só `a` px para a esquerda por px de altura
    (na parede é 1 e 1, e uma estátua parecia caída). Acabamento de pixel-art, como os objetos do cliente: cada pixel tem a cor de UMA
    face de UM material (sem borrão entre peças), traço escuro onde uma parte passa na frente da outra e um fio claro nas quinas."""
    a, c = cam; Wr, Hr = W * R, H * R; b = v.b
    ox, oy = right - W, bottom - H
    P_, D_, C_, E_, G_, O_ = [], [], [], [], [], []
    for f, xi, yi, zi, col, e in shade(v, ao, smooth, seed):
        x = xi + b[0] * SS; y = yi + b[2] * SS; z = zi + b[4] * SS          # em voxels do mundo
        dep = (a * x + c * y + z).astype(np.float32); g = v.m[xi, yi, zi].astype(np.int32) * 3 + f
        own = owner(xi / SS + b[0], yi / SS + b[2], zi / SS + b[4]) if owner else None
        for dx, dy, dz in _splat(f, a, c):
            px = np.floor((x + dx - a * (z + dz) - ox * SS) * RS).astype(np.int32); py = np.floor((y + dy - c * (z + dz) - oy * SS) * RS).astype(np.int32)
            ok = (px >= 0) & (px < Wr) & (py >= 0) & (py < Hr)
            P_.append((py * Wr + px)[ok]); D_.append(dep[ok]); C_.append(col[ok]); E_.append(e[ok]); G_.append(g[ok])
            if owner: O_.append(own[ok])
    out = np.zeros((H, W, 4), np.uint8)
    if not P_ or not sum(map(len, P_)):
        return out, np.zeros((H, W), int)
    pix = np.concatenate(P_); dep = np.concatenate(D_); order = np.lexsort((dep, pix)); ps = pix[order]; sel = order[np.r_[ps[1:] != ps[:-1], True]]; pix = pix[sel]

    def grade(vals, vazio, t=(), dt=np.float32):
        q = np.full((Hr * Wr,) + t, vazio, dt); q[pix] = vals
        return q.reshape((H, R, W, R) + t).swapaxes(1, 2).reshape((H, W, R * R) + t)
    grp = grade(np.concatenate(G_)[sel], -1, dt=np.int32); cor = grade(np.concatenate(C_)[sel], 0, (3,)); emi = grade(np.concatenate(E_)[sel], 0); prof = grade(dep[sel], 0)
    cheio = grp >= 0; op = cheio.sum(-1) * 2 >= R * R
    ys, xs = np.nonzero(op); g = grp[ys, xs]; em = emi[ys, xs]
    peso = np.where(em > 0, 2.0, 1.0) * (g >= 0)
    voto = ((g[:, :, None] == g[:, None, :]) * peso[:, None, :]).sum(-1) * (g >= 0); dono = g[np.arange(len(g)), voto.argmax(-1)]
    s = (g == dono[:, None]); n = s.sum(-1)
    m = (cor[ys, xs] * s[..., None]).sum(1) / n[:, None]; brilho = (em * s).sum(-1) / n
    img = np.zeros((H, W, 3), np.float32); img[ys, xs] = m; luz = np.zeros((H, W), np.float32); luz[ys, xs] = brilho
    Z = np.full((H, W), -1e9, np.float32); Z[ys, xs] = (prof[ys, xs] * s).sum(-1) / n; face = np.full((H, W), -1); face[ys, xs] = dono % 3
    sh = lambda q, dy, dx, vz: np.pad(q, 1, constant_values=vz)[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
    if glow:
        src = img * luz[..., None]
        halo = np.stack([gaussian_filter(src[..., i], 1.6) * .6 + gaussian_filter(src[..., i], 4.0) * .7 for i in range(3)], -1); w = op & (luz <= 0)
        img[w] += glow * (halo * (.30 + img / 255.))[w]
    ap = luz <= 0
    quina = op & ap & (face == 0) & np.isin(sh(face, 1, 0, -1), (1,)) & (np.abs(sh(Z, 1, 0, -1e9) - Z) < 7)          # borda da frente de um tampo
    img[quina] = img[quina] * 1.10 + 16
    salto = np.max([np.where(sh(op, dy, dx, False), sh(Z, dy, dx, -1e9) - Z, 0) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))], 0)
    fundo = op & ap & (salto > 11); img[fundo] = img[fundo] * .38 + np.array((6, 6, 12), np.float32) * .6
    out[op, :3] = np.clip(img[op], 0, 255).astype(np.uint8); out[op, 3] = 255
    own = np.zeros((H, W), int)
    if owner:
        o4 = grade(np.concatenate(O_)[sel], -999, dt=np.int32)[ys, xs]; w = o4 >= 0
        voto = ((o4[:, :, None] == o4[:, None, :]) & w[:, None, :]).sum(-1) * w; own = np.full((H, W), -999); own[ys, xs] = o4[np.arange(len(o4)), voto.argmax(-1)]
    return out, own


def add_outline(a, color=OUTLINE):
    op = a[..., 3] > 0
    nb = np.zeros_like(op)
    nb[1:, :] |= op[:-1, :]; nb[:-1, :] |= op[1:, :]; nb[:, 1:] |= op[:, :-1]; nb[:, :-1] |= op[:, 1:]
    e = nb & ~op
    a[e, :3] = color; a[e, 3] = 255
    return a


def render(v, w=2, h=2, outline=True, **kw):
    """imagem do item de w x h quadros (canto inferior direito = canto do quadro do item)."""
    a, _ = raster(v, w * 32, h * 32, **kw)
    if outline:
        a = add_outline(a)
    return Image.fromarray(a, 'RGBA').copy()


def render_strip(v, axis, n, h_tiles=2, **kw):
    """peça contínua de n quadros ao longo de x ('x') ou y ('y'): renderiza tudo junto (oclusão e brilho atravessam a
    emenda) e devolve a lista de n imagens 64x64, cada uma só com os pixels do seu trecho."""
    S = 32 * n
    if axis == 'x':
        W, H = S + 32, 32 * h_tiles
        a, own = raster(v, W, H, owner=lambda x, y, z: np.clip(np.floor(x / 32), 0, n - 1).astype(int), right=S, **kw)
        out = []
        for i in range(n):
            t = a.copy(); t[own != i] = 0
            x1 = W - 32 * (n - 1 - i)
            out.append(Image.fromarray(t[:, x1 - 64:x1], 'RGBA').copy())
        return out
    W, H = 32 * h_tiles, S + 32
    a, own = raster(v, W, H, owner=lambda x, y, z: np.clip(np.floor(y / 32), 0, n - 1).astype(int), bottom=S, **kw)
    out = []
    for i in range(n):
        t = a.copy(); t[own != i] = 0
        y1 = H - 32 * (n - 1 - i)
        out.append(Image.fromarray(t[y1 - 64:y1], 'RGBA').copy())
    return out


def render_grid(v, nx, ny, w=2, h=2, outline=True, cam=None, **kw):
    """peça grande que ocupa nx x ny quadros: renderiza tudo junto e reparte por quadro dono do voxel. Devolve a lista
    de imagens de w x h quadros na ordem linha a linha (y, depois x); quadro sem voxel vira None."""
    X1, Y1 = 32 * nx, 32 * ny
    W, H = X1 + 32 * (w - 1), Y1 + 32 * (h - 1)
    own_f = lambda x, y, z: (np.clip(np.floor(y / 32), 0, ny - 1) * nx + np.clip(np.floor(x / 32), 0, nx - 1)).astype(int)
    a, own = raster_obj(v, W, H, cam, owner=own_f, right=X1, bottom=Y1, **kw) if cam else raster(v, W, H, owner=own_f, right=X1, bottom=Y1, **kw)
    if outline:                                       # contorno da silhueta inteira; o pixel vai para o dono vizinho
        op = a[..., 3] > 0
        b = add_outline(a.copy())
        edge = (b[..., 3] > 0) & ~op
        o2 = np.where(op, own, -1)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sh = np.roll(o2, (dy, dx), (0, 1))
            own = np.where(edge & (own * 0 + o2 < 0) & (sh >= 0) & ~op, np.maximum(np.where(op, own, -1), sh), own)
        a = b
    out = []
    for j in range(ny):
        for i in range(nx):
            t = a.copy(); t[own != j * nx + i] = 0
            x1, y1 = W - 32 * (nx - 1 - i), H - 32 * (ny - 1 - j)
            c = t[max(0, y1 - 32 * h):y1, max(0, x1 - 32 * w):x1]
            im = np.zeros((32 * h, 32 * w, 4), np.uint8)
            im[32 * h - c.shape[0]:, 32 * w - c.shape[1]:] = c
            out.append(Image.fromarray(im, 'RGBA').copy() if im[..., 3].any() else None)
    return out


# ------------------------------------------------------------------ texturas de chão (imagens grandes que se repetem)
def tilenoise(n, scale, seed, w=None):
    """ruído suave que se repete em n px (e em w px na horizontal)."""
    w = w or n
    rs = np.random.RandomState(seed)
    a = rs.rand(n, w).astype(np.float32)
    a = gaussian_filter(a, scale, mode='wrap')
    a -= a.min(); a /= max(a.max(), 1e-6)
    return a


def to_img(a):
    a = np.clip(a, 0, 255).astype(np.uint8)
    return Image.fromarray(np.concatenate([a, np.full(a.shape[:2] + (1,), 255, np.uint8)], -1), 'RGBA')


def wall_shadow(a, n=False, w=False, depth=11, k=0.52):
    """sombra de contato no chão junto a uma parede ao norte (n) e/ou a oeste (w)."""
    a = np.asarray(a.convert('RGB') if isinstance(a, Image.Image) else a, np.float32)
    H, W = a.shape[:2]
    f = np.ones((H, W), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if n:
        f *= 1 - k * np.clip(1 - (yy % 32) / depth, 0, 1) ** 1.4
    if w:
        f *= 1 - k * np.clip(1 - (xx % 32) / depth, 0, 1) ** 1.4
    return to_img(a * f[..., None] + SHADOW_TINT * (1 - f)[..., None] * 0.5)
