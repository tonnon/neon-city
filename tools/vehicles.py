"""Veículos da Neon City: modelos em voxel renderizados na projeção oblíqua do Tibia (altura sobe para cima-esquerda).

- 4 direções por rotação real do modelo (não espelhamento: viatura e motos não trocam de lado).
- Outfit com 2 camadas: a base (pintura em tons de cinza) e o template de cores do Tibia
  (vermelho = body = pintura, verde = legs = segunda cor, azul = feet = neon, amarelo = head = jaqueta do piloto).
  O servidor escolhe as cores de cada veículo no XML do NPC, então um modelo vira vários carros.
- Fases: 0 = parado; 1..3 = rodas girando (o cliente cicla 1..3 enquanto o carro anda).
- Nada é desenhado no chão em volta do veículo (sem anel de neon, sem sombra sólida, sem peças soltas).

python tools/vehicles.py  -> mapa_out/veiculos_catalogo.png e mapa_out/veiculos_animacao.gif (prévia)."""
import math, os
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter

SS = 2   # voxels por pixel do jogo (supersampling)

(EMPTY, PAINT, PAINT2, NEONM, RIDER, GLASS, TIRE, RIM, HUB, CHROME, HEAD, TAIL, DARK, LBAR_R, LBAR_B, SIGN, HELMET,
 VISOR, SEAT, GRILLE, CARGO, THRUST, PANTS) = range(23)
MASK = {PAINT: (255, 0, 0), PAINT2: (0, 255, 0), NEONM: (0, 0, 255), RIDER: (255, 255, 0)}
EMISSIVE = {HEAD, TAIL, LBAR_R, LBAR_B, SIGN, VISOR, NEONM, THRUST}
FIXED = {GLASS: (44, 62, 96), TIRE: (40, 40, 48), RIM: (176, 184, 200), HUB: (62, 64, 76), CHROME: (184, 194, 210),
         HEAD: (244, 252, 255), TAIL: (255, 44, 70), DARK: (24, 24, 30), LBAR_R: (255, 40, 52), LBAR_B: (48, 112, 255),
         SIGN: (255, 228, 96), HELMET: (34, 36, 46), VISOR: (60, 240, 255), SEAT: (30, 28, 34), GRILLE: (14, 14, 18),
         CARGO: (150, 104, 58), THRUST: (110, 236, 255), PANTS: (36, 38, 50)}
DIM = 0.28          # luz apagada (giroflex alternando)


# ------------------------------------------------------------------ paleta de outfit (igual ao OTClient)
def otc_color(color):
    H_STEPS, SI_VALUES = 19, 7
    if color >= H_STEPS * SI_VALUES:
        color = 0
    if color % H_STEPS != 0:
        l1 = (color % H_STEPS) / 18.0
        l2, l3 = [(0.25, 1.0), (0.25, 0.75), (0.5, 0.75), (0.667, 0.75), (1.0, 1.0), (1.0, 0.75), (1.0, 0.5)][color // H_STEPS]
    else:
        l1, l2, l3 = 0.0, 0.0, 1 - color / H_STEPS / SI_VALUES
    if l3 == 0:
        return (0, 0, 0)
    if l2 == 0:
        v = int(l3 * 255)
        return (v, v, v)
    if l1 < 1 / 6:
        r = l3; b = l3 * (1 - l2); g = b + (l3 - b) * 6 * l1
    elif l1 < 2 / 6:
        g = l3; b = l3 * (1 - l2); r = g - (l3 - b) * (6 * l1 - 1)
    elif l1 < 3 / 6:
        g = l3; r = l3 * (1 - l2); b = r + (l3 - r) * (6 * l1 - 2)
    elif l1 < 4 / 6:
        b = l3; r = l3 * (1 - l2); g = b - (l3 - r) * (6 * l1 - 3)
    elif l1 < 5 / 6:
        b = l3; g = l3 * (1 - l2); r = g + (l3 - g) * (6 * l1 - 4)
    else:
        r = l3; g = l3 * (1 - l2); b = r - (l3 - g) * (6 * l1 - 5)
    return (int(r * 255), int(g * 255), int(b * 255))


PALETTE = [otc_color(i) for i in range(133)]


def pal(hexstr):
    """índice da paleta de outfit mais próximo de uma cor (#rrggbb)."""
    h = hexstr.lstrip('#'); c = np.array([int(h[k:k + 2], 16) for k in (0, 2, 4)], float)
    return int(np.argmin([((np.array(p, float) - c) ** 2).sum() for p in PALETTE]))


# ------------------------------------------------------------------ grade de voxels
class Grid:
    """Modelo virado para leste (+u = frente). U, V, Z em pixels do jogo (float); u = U/L (0 traseira .. 1 frente),
    vc = distância ao eixo central normalizada (0 centro .. 1 lateral)."""

    def __init__(self, L, W, H):
        self.L, self.W, self.H = L, W, H
        self.m = np.zeros((int(round(L * SS)), int(round(W * SS)), int(round(H * SS))), np.uint8)
        X, Y, Zn = self.m.shape
        self.U = (np.arange(X, dtype=np.float32)[:, None, None] + 0.5) / SS
        self.V = (np.arange(Y, dtype=np.float32)[None, :, None] + 0.5) / SS
        self.Z = (np.arange(Zn, dtype=np.float32)[None, None, :] + 0.5) / SS
        self.u = self.U / L
        self.vc = np.abs(self.V - W / 2) / (W / 2)
        self.right = self.V > W / 2          # lado direito do veículo (+v)

    def put(self, mask, mat, where=None):
        mask = np.broadcast_to(mask, self.m.shape)
        if where is not None:
            mask = mask & np.isin(self.m, where)
        self.m[mask] = mat

    def wheel(self, uc, r, theta, tw=0.3, spokes=3, gap=0.7, carve=True, inner=0.55, top=None):
        """roda nos dois lados, centro em U=uc (px), raio r; theta = rotação (rad, negativa andando para a frente).
        top = altura máxima da caixa de roda (deixa o para-lama inteiro por cima, sem faixa preta vista do alto)."""
        du = self.U - uc; dz = self.Z - r
        d = np.sqrt(du ** 2 + dz ** 2)
        side = self.vc > 1 - tw
        if carve:   # caixa de roda: abre a lataria e escurece o fundo
            well = (d <= r + gap) & (self.m != EMPTY)
            if top is not None:
                well = well & (self.Z < top)
            self.put(well & (self.vc > inner), EMPTY)
            self.put(well & (self.vc <= inner), DARK)
        phi = np.arctan2(dz, du)
        self.put((d <= r) & side, TIRE)
        notch = (d > 0.78 * r) & (np.mod(phi - theta, 2 * math.pi / 10) < 0.2)
        self.put((d <= r) & side & notch, HUB)
        rim = (d <= 0.64 * r) & side
        spoke = np.cos(spokes * (phi - theta)) > 0.3
        self.put(rim & spoke, RIM)
        self.put(rim & ~spoke, HUB)
        self.put((d <= 0.24 * r) & side, CHROME)

    def bike_wheel(self, uc, r, theta, half_w=1.5, spokes=3):
        """roda de moto: pneu estreito no eixo central (meia largura half_w px)."""
        du = self.U - uc; dz = self.Z - r
        d = np.sqrt(du ** 2 + dz ** 2)
        dv = np.abs(self.V - self.W / 2)
        side = dv <= half_w
        phi = np.arctan2(dz, du)
        self.put((d <= r) & side, TIRE)
        notch = (d > 0.78 * r) & (np.mod(phi - theta, 2 * math.pi / 10) < 0.2)
        self.put((d <= r) & side & notch, HUB)
        rim = (d <= 0.66 * r) & side
        spoke = np.cos(spokes * (phi - theta)) > 0.3
        self.put(rim & spoke, RIM)
        self.put(rim & ~spoke, HUB)
        self.put((d <= 0.24 * r) & (dv <= half_w + 0.5), CHROME)


def _profile(u, pts):
    """interpolação linear de um perfil [(u, valor), ...]."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return np.interp(u, xs, ys).astype(np.float32)


def car_body(g, clear, belt_pts, roof, cab, wf, wr, half_pts=None, tumble=0.22, cw0=0.86, roof_mat=PAINT, pillars=True):
    """lataria + cabine. belt_pts: perfil da altura da lataria ao longo de u; cab=(u0,u1) cabine; wf/wr = fração
    do comprimento ocupada pelo para-brisa / vigia traseira (inclinação)."""
    u, vc, Z = g.u, g.vc, g.Z
    hb = _profile(u, belt_pts) - 1.4 * vc ** 6
    half = _profile(u, half_pts or [(0, 0.86), (0.05, 1), (0.93, 1), (1, 0.82)])
    body = (Z >= clear) & (Z < hb) & (vc <= half)
    g.put(body, PAINT)
    c0, c1 = cab
    belt = _profile(u, belt_pts)
    r = np.full(u.shape, roof, np.float32)
    r = np.where(u > c1 - wf, roof - (roof - belt) * (u - (c1 - wf)) / wf, r)
    r = np.where(u < c0 + wr, roof - (roof - belt) * ((c0 + wr) - u) / wr, r)
    frac = np.clip((Z - belt) / np.maximum(roof - belt, 1e-3), 0, 1)
    cw = cw0 - tumble * frac
    cabin = (u >= c0) & (u <= c1) & (Z >= hb - 0.6) & (Z < r) & (vc <= cw)
    g.put(cabin, GLASS)
    flat = (u >= c0 + wr) & (u <= c1 - wf)
    g.put(cabin & flat & (Z >= r - 1.1), roof_mat)                                         # teto só na parte plana
    g.put(cabin & (Z >= r - 1.1) & (vc > cw - 0.1), roof_mat)                              # calha do teto (contorno)
    if pillars:
        edge = vc > cw - 0.12
        g.put(cabin & edge & (np.abs(u - (c1 - wf * 0.5)) < 0.7 / g.L), PAINT)            # coluna A (fina)
        g.put(cabin & edge & (u < c0 + wr * 0.7), PAINT)                                   # coluna C
        bp = (c0 + wr + c1 - wf) / 2
        g.put(cabin & (np.abs(u - bp) < 0.6 / g.L) & (vc > cw - 0.25), PAINT2)             # coluna B
    return body, hb, belt


def car_lights(g, body, clear, head_z, tail_z, head_w=(0.40, 0.92), tail_full=True):
    u, vc, Z = g.u, g.vc, g.Z
    nose = u > 1 - 1.4 / g.L
    g.put(body & nose & (Z >= head_z[0]) & (Z < head_z[1]) & (vc >= head_w[0]) & (vc <= head_w[1]), HEAD)
    g.put(body & nose & (Z >= clear) & (Z < clear + 1.4) & (vc < 0.7), GRILLE)
    tail = u < 1.3 / g.L
    g.put(body & tail & (Z >= tail_z[0]) & (Z < tail_z[1]) & (vc <= (0.95 if tail_full else 0.9)) &
          ((vc >= 0.35) if not tail_full else True), TAIL)


def neon_sill(g, body, clear):
    g.put(body & (g.vc > 0.88) & (g.Z < clear + 1.1) & (g.u > 0.04) & (g.u < 0.96), NEONM, where=[PAINT])


def door_seam(g, body, clear, belt, at):
    g.put(body & (g.vc > 0.9) & (np.abs(g.u - at) < 0.45 / g.L) & (g.Z > clear + 1.4) & (g.Z < belt - 0.8),
          DARK, where=[PAINT, PAINT2])


# ------------------------------------------------------------------ modelos
def wheels(g, belt_pts, us, r, theta, lip=1.3, **kw):
    """rodas nas posições us (fração do comprimento); a caixa de roda para 'lip' px abaixo da linha da lataria."""
    for uu in us:
        g.wheel(uu * g.L, r, theta, top=float(np.interp(uu, [p[0] for p in belt_pts], [p[1] for p in belt_pts])) - lip,
                **kw)


def m_sedan(theta=0.0, variant='sedan', lbar=(1, 1)):
    g = Grid(58, 26, 27 if variant == 'taxi' else 25)
    clear = 2.6
    roof = 19.8
    belt_pts = [(0, 9.4), (0.04, 11.8), (0.66, 12.2), (0.95, 10.8), (1, 9.0)]
    body, hb, belt = car_body(g, clear, belt_pts, roof, (0.27, 0.69), 0.15, 0.10)
    wheels(g, belt_pts, (0.2, 0.8), 4.7, theta)
    car_lights(g, body, clear, (7.0, 9.0), (9.0, 10.8))
    neon_sill(g, body, clear)
    door_seam(g, body, clear, 12, 0.48)
    if variant == 'taxi':
        sign = (np.abs(g.u - 0.5) < 2.4 / g.L) & (g.vc < 0.42) & (g.Z >= roof) & (g.Z < roof + 2.6)
        g.put(sign, SIGN)
        g.put(sign & (g.Z < roof + 0.7), DARK)
        chk = ((g.U // 2).astype(int) % 2 == 0)
        g.put(body & chk & (g.vc > 0.84) & (g.Z >= 9.4) & (g.Z < 10.8) & (g.u > 0.08) & (g.u < 0.92), PAINT2,
              where=[PAINT])
    if variant == 'viatura':
        bar = (np.abs(g.u - 0.5) < 2.6 / g.L) & (g.vc < 0.74) & (g.Z >= roof) & (g.Z < roof + 1.8)
        g.put(bar & ~g.right, LBAR_R if lbar[0] else DARK)
        g.put(bar & g.right, LBAR_B if lbar[1] else DARK)
        g.put(bar & (g.vc < 0.1), DARK)
        g.put(body & (g.u > 0.29) & (g.u < 0.62) & (g.vc > 0.72) & (g.Z > clear + 1.3) & (g.Z < 11.2), PAINT2,
              where=[PAINT])
        g.put(body & (g.u > 1 - 1.2 / g.L) & (g.Z >= clear + 0.4) & (g.Z < 6.4) & (g.vc < 0.8), DARK)   # para-choque
    return g


def m_hatch(theta=0.0):
    g = Grid(46, 24, 24)
    clear = 2.6
    belt_pts = [(0, 9.8), (0.03, 11.4), (0.72, 11.6), (0.95, 10.2), (1, 8.8)]
    body, hb, belt = car_body(g, clear, belt_pts, 20.2, (0.05, 0.74), 0.20, 0.06,
                              half_pts=[(0, 0.9), (0.04, 1), (0.92, 1), (1, 0.84)], roof_mat=PAINT2)
    wheels(g, belt_pts, (0.19, 0.81), 4.4, theta)
    car_lights(g, body, clear, (6.8, 8.6), (9.0, 12.6), tail_full=False)
    neon_sill(g, body, clear)
    door_seam(g, body, clear, 11.6, 0.5)
    return g


def m_sport(theta=0.0):
    g = Grid(62, 28, 19)
    clear = 2.2
    belt_pts = [(0, 9.8), (0.04, 10.8), (0.62, 10.6), (0.86, 10.0), (0.98, 7.6), (1, 6.8)]
    body, hb, belt = car_body(g, clear, belt_pts, 16.2, (0.30, 0.63), 0.17, 0.12,
                              half_pts=[(0, 0.9), (0.05, 1), (0.9, 0.96), (1, 0.78)], tumble=0.26, cw0=0.8)
    lip = (g.u < 0.06) & (g.Z >= 10.4) & (g.Z < 12.0) & (g.vc < 0.92)             # spoiler integrado (ducktail)
    g.put(lip, PAINT2)
    wheels(g, belt_pts, (0.19, 0.79), 4.7, theta, lip=1.0)
    car_lights(g, body, clear, (6.0, 7.2), (8.4, 9.8))
    neon_sill(g, body, clear)
    g.put(body & (g.vc > 0.9) & (np.abs(g.u - 0.31) < 2.0 / g.L) & (g.Z > clear + 1.6) & (g.Z < 8.0), DARK,
          where=[PAINT])                                                                 # entrada de ar lateral
    door_seam(g, body, clear, 10, 0.5)
    return g


def m_super(theta=0.0):
    g = Grid(68, 30, 17)
    clear = 2.0
    belt_pts = [(0, 9.4), (0.05, 10.0), (0.6, 9.8), (0.86, 9.4), (0.98, 6.6), (1, 5.8)]
    body, hb, belt = car_body(g, clear, belt_pts, 14.6, (0.33, 0.67), 0.2, 0.18,
                              half_pts=[(0, 0.94), (0.06, 1), (0.6, 0.97), (0.9, 0.86), (1, 0.7)],
                              tumble=0.3, cw0=0.72, roof_mat=PAINT2, pillars=False)
    wheels(g, belt_pts, (0.2, 0.78), 4.6, theta, lip=0.9, spokes=5)
    car_lights(g, body, clear, (5.0, 6.2), (7.0, 8.6))
    g.put(body & (g.u < 1.3 / g.L) & (g.Z < clear + 1.6), DARK)                          # difusor
    neon_sill(g, body, clear)
    g.put(body & (g.vc > 0.9) & (np.abs(g.u - 0.3) < 2.4 / g.L) & (g.Z > clear + 1.2) & (g.Z < 7.6), DARK, where=[PAINT])
    return g


def m_van(theta=0.0):
    g = Grid(60, 27, 29)
    u, vc, Z = g.u, g.vc, g.Z
    clear = 3.0
    top = _profile(u, [(0, 24.5), (0.02, 25.5), (0.78, 25.5), (0.9, 14.0), (0.97, 12.0), (1, 10.0)]) - 1.6 * vc ** 8
    half = _profile(u, [(0, 0.94), (0.03, 1), (0.95, 1), (1, 0.86)])
    body = (Z >= clear) & (Z < top) & (vc <= half)
    g.put(body, PAINT)
    wind = body & (u > 0.79) & (u < 0.9) & (Z > 13.0) & (vc < 0.86)                    # para-brisa
    g.put(wind & (Z > top - 1.4), GLASS)
    g.put(body & (u > 0.80) & (u < 0.91) & (Z > top - 1.6) & (Z > 12.5) & (vc < 0.84), GLASS)
    g.put(body & (u > 0.68) & (u < 0.8) & (Z > 14.5) & (Z < 22.0) & (vc > 0.9), GLASS)   # janela da cabine
    g.put(body & (u > 0.05) & (u < 0.66) & (Z >= 10.5) & (Z < 12.5) & (vc > 0.86), PAINT2)   # faixa lateral
    g.put(body & (Z > 24.0) & (u < 0.78), PAINT2)                                         # teto
    for uc in (0.17 * g.L, 0.83 * g.L):
        g.wheel(uc, 4.8, theta, top=11.6)
    nose = u > 1 - 1.4 / g.L
    g.put(body & nose & (Z >= 6.4) & (Z < 8.6) & (vc >= 0.4) & (vc <= 0.92), HEAD)
    g.put(body & nose & (Z >= clear) & (Z < clear + 1.6) & (vc < 0.7), GRILLE)
    tail = u < 1.3 / g.L
    g.put(body & tail & (vc > 0.72) & (Z >= 8.0) & (Z < 16.0), TAIL)
    g.put(body & tail & (vc < 0.06) & (Z > clear + 1) & (Z < 23.5), DARK)                # porta traseira
    neon_sill(g, body, clear)
    door_seam(g, body, clear, 22, 0.67)
    return g


def m_pickup(theta=0.0):
    g = Grid(64, 28, 24)
    u, vc, Z = g.u, g.vc, g.Z
    clear = 3.6
    belt_pts = [(0, 11.6), (0.03, 12.6), (0.78, 13.0), (0.96, 11.6), (1, 10.0)]
    body, hb, belt = car_body(g, clear, belt_pts, 21.0, (0.44, 0.79), 0.12, 0.05, roof_mat=PAINT)
    bed = (u > 0.035) & (u < 0.43) & (vc < 0.80) & (Z > clear + 3.0)                     # caçamba aberta
    g.put(bed & (g.m == PAINT), EMPTY)
    g.put((u > 0.03) & (u < 0.435) & (vc < 0.82) & (Z > clear + 2.2) & (Z <= clear + 3.0), DARK)
    crate = (u > 0.08) & (u < 0.22) & (vc < 0.6) & (Z > clear + 3.0) & (Z < 16.0)
    g.put(crate, CARGO)
    g.put(crate & (np.abs(g.U - 0.15 * g.L) < 0.4), DARK)
    g.put((np.abs(u - 0.415) < 0.6 / g.L) & (vc < 0.86) & (Z > 12.0) & (Z < 19.0) & ((vc > 0.7) | (Z > 18.0)), DARK)   # santo-antônio
    wheels(g, belt_pts, (0.18, 0.82), 5.4, theta, spokes=5, lip=1.6)
    car_lights(g, body, clear, (8.0, 10.2), (9.4, 12.4), tail_full=False)
    neon_sill(g, body, clear)
    door_seam(g, body, clear, 13, 0.6)
    return g


def m_spinner(frame=0):
    """viatura voadora: sem rodas, propulsores nos cantos, giroflex alternando."""
    g = Grid(60, 26, 22)
    clear = 3.2
    body, hb, belt = car_body(g, clear, [(0, 9.0), (0.05, 10.6), (0.62, 10.6), (0.95, 8.4), (1, 6.8)], 17.6,
                              (0.28, 0.66), 0.16, 0.12, half_pts=[(0, 0.8), (0.06, 1), (0.9, 0.95), (1, 0.74)],
                              tumble=0.25, cw0=0.82)
    u, vc, Z = g.u, g.vc, g.Z
    g.put(body & (Z >= 7.0) & (Z < 8.4) & (vc > 0.8), PAINT2)                            # faixa da polícia
    on = frame % 2
    for uc in (0.16, 0.84):                                                               # propulsores
        pod = (np.abs(u - uc) < 4.0 / g.L) & (vc > 0.62) & (Z < clear + 2.2)
        g.put(pod, DARK)
        g.put(pod & (Z < 1.2 + on * 0.6), THRUST)
        g.put(pod & (vc > 0.94) & (Z < clear + 1.4), THRUST)
    bar = (np.abs(u - 0.47) < 2.6 / g.L) & (vc < 0.74) & (Z >= 17.6) & (Z < 19.2)
    g.put(bar & ~g.right, LBAR_R if on == 0 else DARK)
    g.put(bar & g.right, LBAR_B if on == 1 else DARK)
    g.put(bar & (vc < 0.1), DARK)
    fin = (u > 0.04) & (u < 0.2) & (Z >= 9.5) & (Z < 12.5) & (vc > 0.9)
    g.put(fin, PAINT2)
    car_lights(g, body, clear, (6.0, 7.6), (8.0, 9.6))
    return g


def _limb(g, a, b, rad, mat, vsel):
    """cilindro entre os pontos a=(u,z) e b=(u,z) em px, restrito às colunas vsel."""
    (ua, za), (ub, zb) = a, b
    du, dz = ub - ua, zb - za
    L2 = du * du + dz * dz + 1e-6
    t = np.clip(((g.U - ua) * du + (g.Z - za) * dz) / L2, 0, 1)
    d2 = (g.U - (ua + t * du)) ** 2 + (g.Z - (za + t * dz)) ** 2
    g.put((d2 <= rad * rad) & vsel, mat)


def _rider(g, hip, shoulder, head, hands, knee, foot, lean_helmet=0.0):
    """piloto: jaqueta = cor 'head' do outfit (template amarelo); medidas em px absolutos a partir do eixo."""
    dv = np.abs(g.V - g.W / 2)
    _limb(g, hip, knee, 1.1, PANTS, (dv > 0.9) & (dv < 2.7))
    _limb(g, knee, foot, 1.0, PANTS, (dv > 1.0) & (dv < 2.9))
    _limb(g, hip, shoulder, 1.9, RIDER, dv < 2.1)
    _limb(g, shoulder, hands, 0.8, RIDER, (dv > 1.5) & (dv < 3.0))
    hu, hz = head
    d = np.sqrt((g.U - hu) ** 2 + (g.Z - hz) ** 2 + (g.V - g.W / 2) ** 2)
    g.put(d <= 2.5, HELMET)
    g.put((d <= 2.5) & (g.U > hu + 0.8 + lean_helmet) & (g.Z > hz - 1.1) & (g.Z < hz + 0.8), VISOR)


def m_moto(theta=0.0, style='esportiva', rider=True):
    if style == 'esportiva':
        g = Grid(42, 12, 25)
        u, Z, U = g.u, g.Z, g.U
        dv = np.abs(g.V - g.W / 2)
        fw, rw, r = 35.5, 6.5, 4.6
        top = _profile(U / 1.0, [(14, 12.5), (20, 14.2), (27, 14.6), (33, 13.6), (38, 9.5)])
        wid = _profile(U / 1.0, [(14, 1.7), (22, 2.5), (31, 2.7), (38, 1.6)])
        fair = (U > 14) & (U < 38.5) & (Z > 4.2) & (Z < top) & (dv < wid)
        g.put(fair, PAINT)
        g.put(fair & (dv > wid - 0.7) & (Z > 7.0) & (Z < 8.2) & (U > 17), NEONM)           # filete neon lateral
        g.put(fair & (U > 22) & (U < 31) & (Z > 9.0) & (Z < 11.0) & (dv > wid - 0.7), PAINT2)  # grafismo
        g.put((U > 5) & (U < 15) & (Z > 11.0) & (Z < 13.4) & (dv < 1.5), PAINT)            # rabeta
        g.put((U > 11) & (U < 18) & (Z >= 13.0) & (Z < 14.0) & (dv < 1.7), SEAT)
        g.put((U > 30) & (U < 34) & (Z >= 13.6) & (Z < 16.0) & (dv < 1.8), GLASS)          # bolha
        g.put(fair & (U > 37.0) & (Z > 8.5) & (Z < 11.0) & (dv < 1.2), HEAD)
        g.put((U > 4.4) & (U < 5.8) & (Z > 11.3) & (Z < 13.0) & (dv < 1.2), TAIL)
        _limb(g, (fw, r), (32, 12.5), 0.8, CHROME, (dv > 0.8) & (dv < 2.0))                # garfo
        _limb(g, (rw, r), (17, 7.5), 0.9, DARK, (dv > 0.6) & (dv < 2.0))                   # balança
        _limb(g, (8, 6.0), (22, 5.0), 0.9, CHROME, (g.V > g.W / 2 + 1.6) & (dv < 3.2))     # escape
        g.bike_wheel(fw, r, theta)
        g.bike_wheel(rw, r, theta)
        if rider:
            _rider(g, hip=(16.5, 14.6), shoulder=(25.5, 19.5), head=(29.0, 21.2), hands=(31.5, 15.2),
                   knee=(23.0, 11.2), foot=(18.0, 7.2))
    elif style == 'custom':
        g = Grid(46, 12, 23)
        u, Z, U = g.u, g.Z, g.U
        dv = np.abs(g.V - g.W / 2)
        fw, rw = 40.0, 6.8
        tank = (U > 21) & (U < 31) & (Z > 9.5) & (Z < _profile(U / 1.0, [(21, 11.5), (25, 14.0), (29, 13.6), (31, 12.0)])) & \
            (dv < _profile(U / 1.0, [(21, 1.6), (25, 2.5), (31, 1.8)]))
        g.put(tank, PAINT)
        g.put(tank & (dv > 1.6) & (Z > 11.2) & (Z < 12.2), NEONM)
        rf = np.sqrt((U - rw) ** 2 + (Z - 5.4) ** 2)
        g.put((rf > 5.6) & (rf < 7.0) & (Z > 5.0) & (U < 13) & (dv < 2.0), PAINT2)         # paralama traseiro
        ff = np.sqrt((U - fw) ** 2 + (Z - 5.0) ** 2)
        g.put((ff > 5.2) & (ff < 6.2) & (Z > 6.5) & (dv < 1.7), PAINT2)                    # paralama dianteiro
        g.put((U > 11) & (U < 21) & (Z >= 9.0) & (Z < 10.6) & (dv < 2.0), SEAT)
        eng = (U > 18) & (U < 27) & (Z > 3.2) & (Z < 9.2) & (dv < 2.2)                    # motor V2
        g.put(eng, CHROME)
        g.put(eng & ((Z.astype(int) % 2) == 0) & (dv > 1.4), DARK)
        _limb(g, (6, 4.4), (25, 3.6), 0.8, CHROME, (g.V > g.W / 2 + 2.2) & (dv < 3.6))     # escapes
        _limb(g, (fw, 5.0), (33, 16.5), 0.7, CHROME, (dv > 0.8) & (dv < 1.9))              # garfo longo
        _limb(g, (32.5, 17.5), (34, 18.0), 0.6, CHROME, dv < 4.2)                          # guidão largo
        g.put((U > 37) & (U < 39.5) & (Z > 12.0) & (Z < 14.5) & (dv < 1.4), HEAD)
        g.put((U > 1.5) & (U < 3.0) & (Z > 9.0) & (Z < 10.4) & (dv < 1.2), TAIL)
        g.bike_wheel(fw, 5.0, theta, half_w=1.4)
        g.bike_wheel(rw, 5.4, theta, half_w=2.0, spokes=5)
        _rider(g, hip=(15.5, 11.2), shoulder=(15.0, 19.0), head=(16.2, 21.0), hands=(33.0, 17.5),
               knee=(23.5, 11.0), foot=(28.0, 5.8))
    else:   # cápsula: carenagem fechada com bolha
        g = Grid(44, 12, 18)
        u, vc, Z, U = g.u, g.vc, g.Z, g.U
        fw, rw = 0.84 * g.L, 0.16 * g.L
        top = _profile(u, [(0.04, 8), (0.15, 12.5), (0.5, 13.0), (0.8, 11.5), (0.97, 7)])
        shell = (Z > 3.0) & (Z < top) & (vc < _profile(u, [(0.03, 0.4), (0.15, 0.85), (0.85, 0.85), (0.98, 0.45)]))
        g.put(shell, PAINT)
        g.put(shell & (vc > 0.74) & (Z > 6.5) & (Z < 7.6), NEONM)
        g.put(shell & (Z > 9.5) & (Z < 10.6) & (vc > 0.7), PAINT2)
        g.put(shell & (U > 41.5) & (Z > 6.0) & (Z < 9.0) & (vc < 0.5), HEAD)
        g.put(shell & (U < 3.5) & (Z > 6.5) & (Z < 9.5) & (vc < 0.6), TAIL)
        hu = 22.0
        dome = np.sqrt(((g.U - hu) / 1.6) ** 2 + (g.Z - 12.0) ** 2 + ((g.V - g.W / 2) * 1.2) ** 2) <= 4.6
        g.put(dome & (Z >= 12.0), GLASS)
        _rider(g, hip=(17.0, 10.0), shoulder=(21.0, 14.0), head=(22.5, 15.0), hands=(27.0, 11.5),
               knee=(24.0, 8.0), foot=(22.0, 5.0))
        g.put(dome & (Z >= 12.0) & ~np.isin(g.m, [HELMET, VISOR, RIDER]), GLASS)
        for wc in (fw, rw):
            well = (np.sqrt((U - wc) ** 2 + (Z - 4.4) ** 2) <= 5.1) & (Z < 9.0)
            g.put(well & (g.m != EMPTY), DARK)
            g.bike_wheel(wc, 4.4, theta, half_w=1.6)
    return g


# ------------------------------------------------------------------ catálogo
KINDS = {   # chave: (construtor(fase) -> Grid, elevação em px, anima sempre?)
    'sedan': (lambda f: m_sedan(_theta(f)), None, False),
    'taxi': (lambda f: m_sedan(_theta(f), 'taxi'), None, False),
    'viatura': (lambda f: m_sedan(_theta(f), 'viatura', [(1, 1), (1, 0), (0, 1), (1, 1)][f]), None, False),
    'hatch': (lambda f: m_hatch(_theta(f)), None, False),
    'esportivo': (lambda f: m_sport(_theta(f)), None, False),
    'super': (lambda f: m_super(_theta(f)), None, False),
    'van': (lambda f: m_van(_theta(f)), None, False),
    'picape': (lambda f: m_pickup(_theta(f)), None, False),
    'spinner': (lambda f: m_spinner(f), (8, 9, 10, 9), True),
    'moto_esportiva': (lambda f: m_moto(_theta(f), 'esportiva'), None, False),
    'moto_custom': (lambda f: m_moto(_theta(f), 'custom'), None, False),
    'moto_capsula': (lambda f: m_moto(_theta(f), 'capsula'), None, False),
    'moto_parada': (lambda f: m_moto(0.0, 'esportiva', rider=False), None, False),   # só item estacionado
}
FRAMES = 4


def _theta(f):
    """fase 0 = parado; 1..3 = um terço de volta (3 raios) por fase, girando para a frente."""
    return 0.0 if f == 0 else -(f - 1) * (2 * math.pi / 3) / 3


# ------------------------------------------------------------------ orientação e render
def orient(m, facing):
    """rotação de verdade: leste = modelo; sul = frente para +y; oeste = 180°; norte = frente para -y."""
    if facing == 'east':
        return m
    if facing == 'west':
        return m[::-1, ::-1, :]
    t = np.transpose(m, (1, 0, 2))
    if facing == 'south':
        return t[::-1, :, :]
    return t[:, ::-1, :]


def orient_deg(m, deg):
    """rotação livre no plano do chão: a frente (+x do modelo) passa a apontar para (cos deg, sin deg) em
    coordenadas de tela (x leste, y sul). Usada nas vistas diagonais da curva (45°, 135°...)."""
    X, Y, Zn = m.shape
    S = int(math.ceil(math.hypot(X, Y))) + 2
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    i, j = np.meshgrid(np.arange(S) + 0.5 - S / 2, np.arange(S) + 0.5 - S / 2, indexing='ij')
    a = np.floor(i * c + j * s + X / 2).astype(int)        # inverso da rotação -> coordenadas do modelo
    b = np.floor(-i * s + j * c + Y / 2).astype(int)
    ok = (a >= 0) & (a < X) & (b >= 0) & (b < Y)
    out = np.full((S, S, Zn), EMPTY, m.dtype)
    out[ok] = m[a[ok], b[ok]]
    return out


# altura: na projeção do mapa (altura vai para cima-esquerda) o modelo com proporção real parecia "achatado",
# visto quase só de cima. Tudo acima da linha das rodas (TALL_Z0 px) é esticado em TALL, para a lateral aparecer
# como a dos objetos do mapa; as rodas continuam redondas. O fator cai sozinho para o tipo caber no quadro 3x3
# (frente/costas, diagonal da curva e o item estacionado) e é o mesmo em todas as direções e fases do tipo.
TALL, TALL_Z0 = 1.5, 6.0
_KZ = {}


def _top_px(m):
    zs = np.nonzero((m != EMPTY).any((0, 1)))[0]
    return (zs.max() + 1) / SS if len(zs) else 0.0


def tall_k(kind):
    if kind not in _KZ:
        build, lifts, anim = KINDS[kind]
        gs = [build(f) for f in range(FRAMES)]
        g = gs[0]
        top = max(_top_px(x.m) for x in gs)
        lift = max(lifts) if lifts else 0
        if top <= TALL_Z0:
            _KZ[kind] = 1.0
        else:
            room = min(94 - g.L - lift,                          # norte/sul: comprimento + altura no quadro de 96
                       94 - (g.L + g.W) * 0.7071 - lift,         # vista diagonal da curva
                       48 - g.W / 2 - lift) - TALL_Z0            # item estacionado (quadro de 64)
            _KZ[kind] = float(max(1.0, min(TALL, room / (top - TALL_Z0))))
    return _KZ[kind]


def tall(m, k, z0=TALL_Z0):
    """estica o modelo na altura acima de z0 px (vizinho mais próximo)."""
    if k == 1.0:
        return m
    X, Y, Z = m.shape
    Zn = int(np.ceil((z0 + (Z / SS - z0) * k) * SS))
    zs = (np.arange(Zn) + 0.5) / SS
    old = np.where(zs <= z0, zs, z0 + (zs - z0) / k)
    zi = np.minimum(np.floor(old * SS).astype(int), Z - 1)
    return m[:, :, zi]


LIGHT = np.array([-0.45, 0.35, 1.0], np.float32); LIGHT /= np.linalg.norm(LIGHT)
OUTLINE = (12, 12, 18, 255)
RS = 2                  # amostras de raster por voxel: cada face visível (topo, sul, leste) vira 4 amostras exatas
# deslocamento das 4 amostras de cada face em relação a (p, q) = RS * (x - z, y - z)
FACE_OFFS = (((-2, -2), (-1, -2), (-2, -1), (-1, -1)),      # topo
             ((-2, 0), (-1, 0), (-1, 1), (0, 1)),          # sul (lateral que encara a câmera)
             ((0, -2), (0, -1), (1, -1), (1, 0)))          # leste
FACE_N = np.array([[0, 0, 1], [0, 1, 0], [1, 0, 0]], np.float32)
FACE_SHADE = np.array([1.0, 0.74, 0.54], np.float32)       # sombreamento chapado estilo Tibia
AMB = 0.35
TOP_LIT = AMB + (1 - AMB) * float(FACE_N[0] @ LIGHT)


def _shade_colors(mats, face, ns):
    """cor de cada amostra: material x (sombreamento da face + curvatura suave)."""
    s_face = FACE_SHADE[face]
    s_smooth = (AMB + (1 - AMB) * np.clip(ns @ LIGHT, 0, 1)) / TOP_LIT
    shade = 0.62 * s_face + 0.38 * s_smooth
    col = np.zeros((len(mats), 3), np.float32)
    for mat in np.unique(mats):
        w = mats == mat
        if mat in MASK:
            base = np.array([236, 236, 236], np.float32)
        else:
            base = np.array(FIXED[mat], np.float32)
        if mat == NEONM:
            c = np.full((w.sum(), 3), 255, np.float32)
        elif mat in EMISSIVE:
            c = base[None, :] * np.where(face[w] == 0, 1.0, 0.86)[:, None]
        else:
            c = base[None, :] * shade[w][:, None]
            if mat == GLASS:      # vidro: reflexo do céu nas faces de cima, escuro nas laterais
                up = np.clip(ns[w][:, 2], 0, 1) * (face[w] == 0)
                c = c + np.array([40, 66, 100], np.float32)[None, :] * up[:, None]
            elif mat in (CHROME, RIM):
                c = c + 26 * (face[w] == 0)[:, None]
        col[w] = c
    return np.clip(col, 0, 255)


def render(m, cx, cy, canvas=(96, 96), lift=0):
    """m orientado (x leste, y sul, z cima). (cx, cy) = centro da pegada no chão, em px do canvas.
    Rasteriza as faces expostas de cada voxel (topo, sul, leste) com z-buffer e reduz para pixels do jogo.
    Devolve (base RGBA, template RGBA)."""
    X, Y, Zn = m.shape
    occ = m != EMPTY
    pad = np.pad(occ, 1)
    c0 = pad[1:-1, 1:-1, 1:-1]
    exposed = (c0 & ~pad[1:-1, 1:-1, 2:], c0 & ~pad[1:-1, 2:, 1:-1], c0 & ~pad[2:, 1:-1, 1:-1])
    k = uniform_filter(occ.astype(np.float32), size=5, mode='constant')
    k = uniform_filter(k, size=3, mode='constant')
    gx, gy, gz = np.gradient(k)
    R = SS * RS
    Wr, Hr = canvas[0] * R, canvas[1] * R
    p0 = int(round(RS * (cx * SS - X / 2 - lift * SS)))
    q0 = int(round(RS * (cy * SS - Y / 2 - lift * SS)))
    pix_l, dep_l, vox_l, face_l = [], [], [], []
    for f in range(3):
        xi, yi, zi = np.nonzero(exposed[f])
        p = p0 + RS * (xi - zi); q = q0 + RS * (yi - zi)
        lin = np.ravel_multi_index((xi, yi, zi), m.shape)
        dep = xi + yi + zi
        for dx, dy in FACE_OFFS[f]:
            px, py = p + dx, q + dy
            ok = (px >= 0) & (px < Wr) & (py >= 0) & (py < Hr)
            pix_l.append((py * Wr + px)[ok]); dep_l.append(dep[ok]); vox_l.append(lin[ok])
            face_l.append(np.full(ok.sum(), f, np.int8))
    pix = np.concatenate(pix_l); dep = np.concatenate(dep_l); vox = np.concatenate(vox_l); face = np.concatenate(face_l)
    order = np.lexsort((dep, pix))
    ps = pix[order]
    last = np.r_[ps[1:] != ps[:-1], True]
    sel = order[last]
    pix, vox, face = pix[sel], vox[sel], face[sel]
    mats = m.ravel()[vox]
    ns = -np.stack([gx.ravel()[vox], gy.ravel()[vox], gz.ravel()[vox]], -1)
    ns /= (np.linalg.norm(ns, axis=-1, keepdims=True) + 1e-6)
    col = _shade_colors(mats, face, ns)
    gl = mats == GLASS                      # reflexo diagonal nos vidros
    if gl.any():
        px_, py_ = pix % Wr, pix // Wr
        streak = ((px_ + py_) % (R * 12)) < R * 2
        col[gl & streak] = np.clip(col[gl & streak] + np.array([46, 58, 70], np.float32), 0, 255)
    img = np.zeros((Hr * Wr, 3), np.float32); img[pix] = col
    alpha = np.zeros(Hr * Wr, bool); alpha[pix] = True
    matimg = np.zeros(Hr * Wr, np.uint8); matimg[pix] = mats
    # reduz RxR amostras -> 1 pixel do jogo
    H, W = canvas[1], canvas[0]
    a4 = alpha.reshape(H, R, W, R).transpose(0, 2, 1, 3).reshape(H, W, R * R)
    c4 = img.reshape(H, R, W, R, 3).transpose(0, 2, 1, 3, 4).reshape(H, W, R * R, 3)
    m4 = matimg.reshape(H, R, W, R).transpose(0, 2, 1, 3).reshape(H, W, R * R)
    cnt = a4.sum(-1)
    opaque = cnt * 2 >= R * R
    mean = (c4 * a4[..., None]).sum(2) / np.maximum(cnt, 1)[..., None]
    best = np.zeros((H, W), np.uint8); bestn = np.zeros((H, W), int)
    for mat in np.unique(m4[a4]):
        c = ((m4 == mat) & a4).sum(-1)
        upd = c > bestn
        best[upd] = mat; bestn[upd] = c[upd]
    base = np.zeros((H, W, 4), np.uint8)
    base[opaque, :3] = np.clip(mean[opaque], 0, 255).astype(np.uint8); base[opaque, 3] = 255
    tmpl = np.zeros((H, W, 4), np.uint8)
    for mat, mc in MASK.items():
        sel_ = opaque & (best == mat)
        tmpl[sel_, :3] = mc; tmpl[sel_, 3] = 255
        if mat != NEONM:   # base da pintura em cinza puro (o cliente multiplica pela cor do outfit)
            g_ = base[sel_, :3].astype(np.float32).mean(-1, keepdims=True)
            base[sel_, :3] = np.clip(g_, 0, 255).astype(np.uint8)
    # contorno escuro de 1 px (fora da silhueta)
    op = base[..., 3] > 0
    nb = np.zeros_like(op)
    nb[1:, :] |= op[:-1, :]; nb[:-1, :] |= op[1:, :]; nb[:, 1:] |= op[:, :-1]; nb[:, :-1] |= op[:, 1:]
    edge = nb & ~op
    base[edge] = OUTLINE
    return Image.fromarray(base, 'RGBA'), Image.fromarray(tmpl, 'RGBA')


def place(facing, g, canvas):
    """centro da pegada no canvas: a frente encosta na borda do quadro da criatura (canto inferior direito)."""
    W, H = canvas
    if facing in ('east', 'west'):
        return W - 2 - g.L / 2, H - 16
    return W - 16, H - 2 - g.L / 2


DIRS = ('north', 'east', 'south', 'west')


def outfit_frames(kind):
    """frames[fase][direção] -> (base, template), na ordem de direções do Tibia (N, E, S, W)."""
    build, lifts, anim = KINDS[kind]
    out = []
    for f in range(FRAMES):
        g = build(f)
        lift = lifts[f] if lifts else 0
        row = []
        for d in DIRS:
            cx, cy = place(d, g, (96, 96))
            row.append(render(orient(tall(g.m, tall_k(kind)), d), cx, cy, (96, 96), lift))
        out.append(row)
    return out, anim


# curva em 3 etapas (reto -> 45° -> reto): na esquina o carro dá um passo com a vista diagonal. A pegada diagonal
# fica a meio caminho entre a de leste/oeste (que se estende para trás, a oeste do quadro) e a de norte/sul (para
# cima), recuada só o bastante para caber nos 3x3 quadros do outfit.
DIAG = {'ne': -45, 'se': 45, 'sw': 135, 'nw': -135}
# um outfit por diagonal, com a mesma imagem nas 4 direções (o script troca antes do passo da esquina)


def diag_frames(kind):
    """frames[fase][diagonal] -> (base, template) para ne, se, sw, nw."""
    build, lifts, anim = KINDS[kind]
    out = []
    for f in range(FRAMES):
        g = build(f)
        lift = lifts[f] if lifts else 0
        row = {}
        for dn, deg in DIAG.items():
            m = orient_deg(tall(g.m, tall_k(kind)), deg)
            half = (g.L / 2 + g.W / 2) * 0.7071       # meia caixa da pegada girada (px)
            c = 96 - 2 - half
            row[dn] = render(m, c, c, (96, 96), lift)
        out.append(row)
    return out, anim


def colorize(base, tmpl, colors):
    """aplica as cores (head, body, legs, feet) como o cliente: base x cor da paleta nas áreas do template."""
    b = np.array(base).astype(np.float32); t = np.array(tmpl)
    for mc, ci in zip(((255, 255, 0), (255, 0, 0), (0, 255, 0), (0, 0, 255)), colors):
        w = (t[..., 3] > 0) & (t[..., 0] == mc[0]) & (t[..., 1] == mc[1]) & (t[..., 2] == mc[2])
        b[w, :3] = b[w, :3] * np.array(PALETTE[ci], np.float32) / 255
    return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), 'RGBA')


def item_sprite(kind, colors, facing, lift=0, frame=0):
    """carro estacionado (item fixo, cores já aplicadas): leste 96x64, sul 64x96."""
    g = KINDS[kind][0](frame)
    canvas = (96, 64) if facing == 'east' else (64, 96)
    if facing == 'east':
        cx, cy = canvas[0] - 2 - g.L / 2, canvas[1] - 16
    else:
        cx, cy = canvas[0] - 16, canvas[1] - 2 - g.L / 2
    b, t = render(orient(tall(g.m, tall_k(kind)), facing), cx, cy, canvas, lift)
    return colorize(b, t, colors)


# ------------------------------------------------------------------ tipos usados no jogo
# cores = (head = jaqueta do piloto, body = pintura, legs = segunda cor, feet = neon), em hex -> paleta do outfit
TYPES = {
    'sedan': ('Sedan', [('#ffffff', '#c9ccd4', '#1d1f26', '#2ff3ff'), ('#ffffff', '#3a4a6b', '#c9ccd4', '#ff2fb4'),
                        ('#ffffff', '#7a1f2b', '#1d1f26', '#ffe23a'), ('#ffffff', '#2d6b4a', '#c9ccd4', '#2ff3ff')]),
    'taxi': ('Taxi', [('#ffffff', '#e8c33a', '#1d1f26', '#2ff3ff'), ('#ffffff', '#e8c33a', '#1d1f26', '#ff2fb4')]),
    'viatura': ('Viatura', [('#ffffff', '#1d1f26', '#e8e8f0', '#3b6bff')]),
    'hatch': ('Hatch', [('#ffffff', '#2bb3c9', '#e8e8f0', '#ff2fb4'), ('#ffffff', '#ff7a1a', '#1d1f26', '#2ff3ff'),
                        ('#ffffff', '#b45cff', '#e8e8f0', '#ffe23a')]),
    'esportivo': ('Esportivo', [('#ffffff', '#d0243a', '#1d1f26', '#ff2fb4'), ('#ffffff', '#1d1f26', '#d0243a', '#ff2fb4'),
                                ('#ffffff', '#ffe23a', '#1d1f26', '#2ff3ff')]),
    'super': ('Superesportivo', [('#ffffff', '#1d1f26', '#b45cff', '#b45cff'), ('#ffffff', '#e8e8f0', '#2ff3ff', '#2ff3ff')]),
    'van': ('Van de Entrega', [('#ffffff', '#e8e8f0', '#ff9a2f', '#ff9a2f'), ('#ffffff', '#3a4a6b', '#2ff3ff', '#2ff3ff')]),
    'picape': ('Picape', [('#ffffff', '#ff7a1a', '#1d1f26', '#ffe23a'), ('#ffffff', '#5b6b3a', '#1d1f26', '#ff9a2f')]),
    'spinner': ('Viatura Voadora', [('#ffffff', '#20232b', '#e8e8f0', '#2ff3ff')]),
    'moto_esportiva': ('Moto', [('#ff2fb4', '#2ff3ff', '#1d1f26', '#ff2fb4'), ('#2ff3ff', '#d0243a', '#e8e8f0', '#2ff3ff'),
                                ('#ffe23a', '#1d1f26', '#ffe23a', '#ffe23a')]),
    'moto_custom': ('Moto Custom', [('#7a4a2a', '#1d1f26', '#c9ccd4', '#ff9a2f'), ('#1d1f26', '#7a1f2b', '#c9ccd4', '#ff2fb4')]),
    'moto_capsula': ('Moto Capsula', [('#2b6bff', '#d0243a', '#e8e8f0', '#2ff3ff'), ('#ff2fb4', '#e8e8f0', '#1d1f26', '#ff2fb4')]),
}
# carros estacionados (itens fixos): chave do item car_<chave>_east/south -> (modelo, cores, nome)
PARKED = [
    ('amarelo', 'taxi', ('#ffffff', '#e8c33a', '#1d1f26', '#2ff3ff'), 'taxi estacionado'),
    ('vermelho', 'esportivo', ('#ffffff', '#d0243a', '#1d1f26', '#ff2fb4'), 'carro esportivo'),
    ('ciano', 'hatch', ('#ffffff', '#2bb3c9', '#e8e8f0', '#ff2fb4'), 'hatch compacto'),
    ('preto', 'super', ('#ffffff', '#1d1f26', '#b45cff', '#b45cff'), 'superesportivo'),
    ('prata', 'sedan', ('#ffffff', '#c9ccd4', '#1d1f26', '#2ff3ff'), 'sedan'),
    ('azul', 'sedan', ('#ffffff', '#3a4a6b', '#c9ccd4', '#ff2fb4'), 'sedan'),
    ('laranja', 'picape', ('#ffffff', '#ff7a1a', '#1d1f26', '#ffe23a'), 'picape'),
    ('van', 'van', ('#ffffff', '#e8e8f0', '#ff9a2f', '#ff9a2f'), 'van de entrega'),
    ('moto', 'moto_parada', ('#ffffff', '#2ff3ff', '#1d1f26', '#ff2fb4'), 'moto esportiva'),
]
PARKED_KEYS = tuple(k for k, *_ in PARKED)
PARKED_CARS = tuple(k for k, kind, *_ in PARKED if not kind.startswith('moto'))


def type_colors(kind, i):
    """cores (índices da paleta) da i-ésima unidade de um tipo."""
    sets = TYPES[kind][1]
    return C(*sets[i % len(sets)])


# cores de exemplo (head, body, legs, feet) para prévias e para os carros estacionados
def C(head, body, legs, feet):
    return tuple(pal(x) if isinstance(x, str) else x for x in (head, body, legs, feet))


# ------------------------------------------------------------------ prévia
def _asphalt(w, h):
    r = np.random.RandomState(3)
    a = np.zeros((h, w, 4), np.uint8)
    a[..., :3] = np.clip(np.array([31, 34, 41]) + r.randint(-4, 5, (h, w, 1)), 0, 255)
    a[..., 3] = 255
    a[::32, :, :3] = (40, 44, 52); a[:, ::32, :3] = (40, 44, 52)
    return Image.fromarray(a, 'RGBA')


SAMPLE = {
    'sedan': ('#ffffff', '#c9ccd4', '#1d1f26', '#2ff3ff'), 'taxi': ('#ffffff', '#e8c33a', '#1d1f26', '#2ff3ff'),
    'viatura': ('#ffffff', '#1d1f26', '#e8e8f0', '#3b6bff'), 'hatch': ('#ffffff', '#2bb3c9', '#e8e8f0', '#ff2fb4'),
    'esportivo': ('#ffffff', '#d0243a', '#1d1f26', '#ff2fb4'), 'super': ('#ffffff', '#1d1f26', '#b45cff', '#b45cff'),
    'van': ('#ffffff', '#e8e8f0', '#ff9a2f', '#ff9a2f'), 'picape': ('#ffffff', '#ff7a1a', '#1d1f26', '#ffe23a'),
    'spinner': ('#ffffff', '#20232b', '#e8e8f0', '#2ff3ff'),
    'moto_esportiva': ('#ff2fb4', '#2ff3ff', '#1d1f26', '#ff2fb4'), 'moto_custom': ('#7a4a2a', '#1d1f26', '#c9ccd4', '#ff9a2f'),
    'moto_capsula': ('#2b6bff', '#d0243a', '#e8e8f0', '#2ff3ff'),
}


def preview(out_dir, gif=True):
    """veiculos_catalogo.png (12 tipos x 4 direções x 2 quadros) e, com gif=True, veiculos_animacao.gif."""
    os.makedirs(out_dir, exist_ok=True)
    kinds = list(TYPES)
    cell = 112
    sheet = Image.new('RGBA', (cell * 8 + 160, cell * len(kinds)), (18, 19, 24, 255))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    gif_frames = []
    for row, kind in enumerate(kinds):
        frames, anim = outfit_frames(kind)
        cols = C(*SAMPLE[kind])
        d.text((6, row * cell + 50), kind, fill=(230, 230, 240))
        for j, dname in enumerate(DIRS):
            for k, f in enumerate((0, 2)):
                bg = _asphalt(96, 96)
                img = colorize(*frames[f][j], cols)
                bg.alpha_composite(img)
                sheet.alpha_composite(bg, (160 + (j * 2 + k) * cell, row * cell + 8))
    sheet.convert('RGB').save(os.path.join(out_dir, 'veiculos_catalogo.png'))
    if not gif:
        return
    # animação: 3 veículos andando para leste e um para o sul, como o cliente interpola (passo de 158 ms)
    show = ['taxi', 'esportivo', 'moto_esportiva', 'viatura']
    fr = {k: outfit_frames(k)[0] for k in show}
    step_ms, fps = 158, 30
    for t in range(0, 158 * 12, 1000 // fps):
        bg = _asphalt(32 * 12, 32 * 8)
        for i, k in enumerate(show[:3]):
            s = t / step_ms
            tile = int(s); frac = s - tile
            phase = 1 + int((t / (step_ms / 3))) % 3
            img = colorize(*fr[k][phase][1], C(*SAMPLE[k]))
            x = (tile + frac) * 32 - 64; y = i * 64 + 64 - 96 + 32
            bg.alpha_composite(img, (int(x), int(y)))
        s = t / step_ms; phase = 1 + int((t / (step_ms / 3))) % 3
        img = colorize(*fr['viatura'][phase][2], C(*SAMPLE['viatura']))
        bg.alpha_composite(img, (32 * 9 - 64, int(s * 32 * 0.5) - 64))
        gif_frames.append(bg.convert('P', palette=Image.ADAPTIVE))
    gif_frames[0].save(os.path.join(out_dir, 'veiculos_animacao.gif'), save_all=True, append_images=gif_frames[1:],
                       duration=1000 // fps, loop=0)


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    preview(os.path.join(os.path.dirname(here), 'mapa_out'))
    print('ok')
