"""Veículos da Neon City (v12): modelos em voxel desenhados como os veículos nativos do Tibia.

Por que não a mesma projeção dos prédios: nela a altura anda 45 graus para cima-esquerda e o carro parecia deitado. As bigas
do cliente original mostram o teto inteiro e a lateral que olha para a câmera (sul quando anda na horizontal, leste quando
anda na vertical). Aqui cada direção tem a sua câmera:
    tela x = x - a*z        tela y = b*y - c*z        (a, b, c mudam com a direção, ver camera())

- 16 direções (de 22,5 em 22,5 graus). Cada direção é um outfit próprio com a MESMA imagem nas 4 posições do outfit: o que
  aparece na tela só depende do outfit que o script escolheu, nunca da direção que o cliente ou o servidor atribuem.
- Cores já aplicadas (uma camada). Fases: 0 parado (luz de freio), 1..3 rodas girando; nas direções de curva só uma fase.
- Nada é desenhado no chão em volta do veículo.
- Estacionados: grupos de quadros carro_<cor>_<e|s|w|n> (cada quadro coberto bloqueia) e as chaves antigas car_*/spinner_*.

python tools/vehicles.py  -> mapa_out/veiculos_catalogo.png (prévia)."""
import math, os, hashlib
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter

SS = 3            # voxels por pixel do modelo
R = 3             # amostras por pixel da tela (em cada eixo)
TELA = 96         # outfit de 3 x 3 quadros

(NADA, PINT, PIN2, NEON, JAQ, VID, PNEU, ARO, CUBO, CROMO, FAROL, LANT, FREIO, PRETO, SIR_R, SIR_B, SIR_0, TAXI, CAPA, VISOR, BANCO, GRADE,
 CARGA, PROP, CALCA, SOMBRA, JUNTA, BRANCO, PELE, LONA, PLACA, SETA) = range(32)
FIXO = {PNEU: (34, 35, 42), ARO: (186, 194, 208), CUBO: (70, 74, 88), CROMO: (196, 204, 218), FAROL: (255, 250, 214), LANT: (176, 22, 44), FREIO: (255, 62, 78),
        PRETO: (30, 32, 40), SIR_R: (255, 52, 62), SIR_B: (66, 128, 255), SIR_0: (58, 34, 52), TAXI: (255, 226, 92), CAPA: (40, 43, 56), VISOR: (74, 238, 255),
        BANCO: (52, 40, 40), GRADE: (20, 21, 28), CARGA: (164, 112, 62), PROP: (120, 240, 255), CALCA: (46, 50, 68), SOMBRA: (16, 16, 22), BRANCO: (232, 236, 244),
        PELE: (226, 176, 140), LONA: (96, 108, 72), PLACA: (214, 220, 232), SETA: (255, 170, 40)}
EMITE = {NEON, FAROL, FREIO, SIR_R, SIR_B, TAXI, VISOR, PROP, LANT}
BRILHA = {PINT, PIN2, BRANCO, CROMO, CAPA, JUNTA}


# ------------------------------------------------------------------ paleta de outfit (igual ao OTClient; o outfit.py usa)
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
hexc = lambda s: tuple(int(s.lstrip('#')[k:k + 2], 16) for k in (0, 2, 4))


# ------------------------------------------------------------------ modelo
class Modelo:
    """voxels do veículo de frente para LESTE. U = 0 (traseira) .. L (frente), V = -W/2 (esquerda) .. +W/2 (direita, sul), Z = altura; em px."""

    def __init__(s, L, W, H):
        s.L, s.W, s.H = L, W, H
        s.m = np.zeros((int(round(L * SS)), int(round(W * SS)), int(round(H * SS))), np.uint8)
        X, Y, Q = s.m.shape
        s.U = ((np.arange(X, dtype=np.float32) + .5) / SS)[:, None, None]
        s.V = ((np.arange(Y, dtype=np.float32) + .5) / SS - W / 2)[None, :, None]
        s.Z = ((np.arange(Q, dtype=np.float32) + .5) / SS)[None, None, :]
        s.A = np.abs(s.V)

    def poe(s, mask, mat, so=None):
        mask = np.broadcast_to(mask, s.m.shape)
        if so is not None: mask = mask & np.isin(s.m, so)
        s.m[mask] = mat

    def perfil(s, pts):
        """curva suave ao longo do comprimento: [(u em px, valor), ...]"""
        from scipy.interpolate import PchipInterpolator
        xs, ys = zip(*pts)
        return PchipInterpolator(xs, ys, extrapolate=True)(np.clip(s.U, xs[0], xs[-1])).astype(np.float32)

    def casco(s, zc, cinto, meia, frente=0.0, tras=0.0, r=2.4, saia=1.4, mat=PINT):
        """parte de baixo da lataria. cinto/meia = perfis; frente/tras = quanto o topo recua em relação ao para-choque; r = raio do ombro."""
        hb, hw = s.perfil(cinto), s.perfil(meia)
        d = np.clip((s.A - (hw - r)) / r, 0, 1); topo = hb - r * (1 - np.sqrt(1 - d * d))
        t = np.clip((s.Z - zc) / np.maximum(hb - zc, 1), 0, 1)
        larg = hw - saia * np.clip(1 - t * 2.6, 0, 1) ** 2
        corpo = (s.Z >= zc) & (s.Z < topo) & (s.A <= larg) & (s.U <= s.L - frente * np.clip(t * 1.6 - .5, 0, 1)) & (s.U >= tras * np.clip(t * 1.6 - .5, 0, 1))
        s.poe(corpo, mat)
        s.corpo, s.hb, s.zc, s.hw = corpo, hb, zc, hw
        s.poe((s.Z < zc) & (s.Z >= .7) & (s.A < s.W / 2 - 2.4) & (s.U > 5) & (s.U < s.L - 5), SOMBRA)            # o vão escuro embaixo do carro
        return corpo

    def cabine(s, zb, zt, tr, fr, w0, w1, teto=PINT, coroa=1.0, col=(), larg_col=1.3, vid=(.10, .84), pf=1.6, cor_col=PINT):
        """cabine com vidros. tr/fr = (u no cinto, u no teto) da vigia e do para-brisa; w0/w1 = meia largura embaixo/em cima; col = posições u das colunas."""
        t = (s.Z - zb) / (zt - zb); tc = np.clip(t, 0, 1)
        ua, ub, hw = tr[0] + (tr[1] - tr[0]) * tc, fr[0] + (fr[1] - fr[0]) * tc, w0 + (w1 - w0) * tc
        r = 2.0; d = np.clip((s.A - (hw - r)) / r, 0, 1)
        cab = (s.Z >= zb - 1.5) & (s.Z < zt - coroa * (s.A / w1) ** 2 - r * (1 - np.sqrt(1 - d * d)) * (tc > .7)) & (s.U >= ua) & (s.U <= ub) & (s.A <= hw)
        s.poe(cab, cor_col)
        v0, v1 = vid; jan = cab & (t > v0) & (t < v1)
        lado = jan & (s.A > hw - 1.4) & (s.U > ua + pf + .6) & (s.U < ub - pf - .6)
        for c in col: lado = lado & (np.abs(s.U - c) > larg_col / 2)
        s.poe(lado, VID)
        s.poe(jan & (s.U > ub - 1.8) & (s.A < hw - pf), VID); s.poe(jan & (s.U < ua + 1.8) & (s.A < hw - pf), VID)
        s.poe(cab & (t >= v1), teto)
        s.cab, s.tcab, s.hcab, s.ua, s.ub = cab, t, hw, ua, ub
        return cab

    def roda(s, uc, r, giro, larg=5.0, raios=5, arco=1.3, teto=None, aro=ARO, fundo=PRETO):
        """rodas dos dois lados em U = uc; giro em radianos. teto = altura máxima do recorte do para-lama."""
        du, dz = s.U - uc, s.Z - r; d = np.sqrt(du * du + dz * dz); lado = s.A > s.W / 2 - larg
        cx = (d <= r + arco) & (s.Z < np.minimum(teto if teto is not None else 99, s.hb - 2.2))
        s.poe(cx & (s.A > s.W / 2 - larg - 1.5) & (s.m != NADA), fundo)
        s.poe(cx & (s.A > s.W / 2 - .9), NADA)
        s._disco(d, du, dz, r, giro, lado & (s.A <= s.W / 2 - .35) & (s.Z < s.hb - 1.8), raios, aro)

    def _disco(s, d, du, dz, r, giro, onde, raios, aro):
        f = np.arctan2(dz, du) + giro
        s.poe((d <= r) & onde, PNEU)
        aro_ = (d <= .66 * r) & onde
        s.poe(aro_, CUBO); s.poe(aro_ & (np.cos(raios * f) > .05), aro); s.poe((d <= .2 * r) & onde, CUBO)
        s.poe((d <= .72 * r) & (d > .6 * r) & onde, aro)

    def roda_moto(s, uc, r, giro, meia=1.7, raios=3, aro=ARO, neon=False):
        du, dz = s.U - uc, s.Z - r; d = np.sqrt(du * du + dz * dz); onde = s.A <= meia
        s._disco(d, du, dz, r, giro, onde, raios, aro)
        if neon: s.poe((d <= .8 * r) & (d > .62 * r) & onde, NEON)

    def tubo(s, a, b, r, mat, lados=False, so=None):
        """cilindro entre a = (u, v, z) e b; lados=True repete espelhado."""
        for k in ((1, -1) if lados else (1,)):
            p, q = np.array(a, float), np.array(b, float); p[1] *= k; q[1] *= k; e = q - p; n = float(e @ e) + 1e-6
            t = np.clip(((s.U - p[0]) * e[0] + (s.V - p[1]) * e[1] + (s.Z - p[2]) * e[2]) / n, 0, 1)
            s.poe((s.U - p[0] - t * e[0]) ** 2 + (s.V - p[1] - t * e[1]) ** 2 + (s.Z - p[2] - t * e[2]) ** 2 <= r * r, mat, so)

    def bola(s, u, v, z, r, mat, ru=None, rz=None, so=None):
        s.poe(((s.U - u) / (ru or r)) ** 2 + ((s.V - v) / r) ** 2 + ((s.Z - z) / (rz or r)) ** 2 <= 1, mat, so)

    def caixa(s, u0, u1, v0, v1, z0, z1, mat, so=None):
        s.poe((s.U >= u0) & (s.U < u1) & (s.V >= v0) & (s.V < v1) & (s.Z >= z0) & (s.Z < z1), mat, so)

    # ---- detalhes comuns aos carros
    def luzes(s, zf, zt, freio, wf=(.42, 1.0), wt=(.40, 1.0), cf=3.6, ct=3.0, barra=False):
        """faróis e lanternas que dobram a quina (aparecem de qualquer direção). barra = filete vermelho de ponta a ponta."""
        ext = s.corpo & (s.m != NADA); hw = s.hw
        casca = (s.A > hw - 1.7) | (s.U > s.L - 2.6) | (s.Z > s.hb - 1.6)
        s.poe(ext & casca & (s.U > s.L - cf) & (s.Z >= zf[0]) & (s.Z < zf[1]) & (s.A >= wf[0] * hw) & (s.A <= wf[1] * hw), FAROL)
        casca = (s.A > hw - 1.7) | (s.U < 2.6) | (s.Z > s.hb - 1.6); mt = FREIO if freio else LANT
        s.poe(ext & casca & (s.U < ct) & (s.Z >= zt[0]) & (s.Z < zt[1]) & (s.A >= wt[0] * hw) & (s.A <= wt[1] * hw), mt)
        if barra: s.poe(ext & (s.U < 1.8) & (s.Z >= zt[1] - 1.2) & (s.Z < zt[1]), mt)

    def filete(s, z0, z1, u0, u1, mat=NEON):
        """linha ao longo da lateral."""
        s.poe(s.corpo & (s.A > s.hw - 2.6) & (s.Z >= z0) & (s.Z < z1) & (s.U > u0) & (s.U < u1), mat, (PINT, PIN2, PRETO, JUNTA, BRANCO))

    def portas(s, us, z0, z1, mac=None):
        """vincos das portas e as maçanetas."""
        for u in us: s.poe(s.corpo & (s.A > s.hw - 1.4) & (np.abs(s.U - u) < .45) & (s.Z > z0) & (s.Z < z1), JUNTA, (PINT, PIN2, BRANCO))
        for u in mac or (): s.poe(s.corpo & (s.A > s.hw - 1.2) & (np.abs(s.U - u) < 1.2) & (np.abs(s.Z - z1 + 2.2) < .5), CROMO, (PINT, PIN2, BRANCO))

    def espelhos(s, u, v, z):
        for k in (1, -1): s.caixa(u - 1.0, u + 1.0, *sorted((k * v, k * (v + 2.6))), z, z + 1.9, PRETO)

    def capo(s, u0, u1, larg, z=None):
        """vincos do capô."""
        for k in (1, -1):
            s.poe(s.corpo & (np.abs(s.V - k * larg) < .5) & (s.U > u0) & (s.U < u1) & (s.Z > s.hb - 1.4), JUNTA, (PINT, PIN2))


GIRO = lambda f: 0.0 if f == 0 else (f - 1) * (2 * math.pi / 5) / 3 + .2


def m_sedan(f=0, tipo='sedan'):
    g = Modelo(60, 29, 27 if tipo != 'sedan' else 23); L = 60
    g.casco(3.2, [(0, 11.6), (3, 13.0), (16, 13.4), (42, 12.9), (54, 11.6), (60, 9.6)], [(0, 11.4), (3, 13.6), (8, 14.4), (50, 14.4), (57, 13.2), (60, 10.8)], 1.6, 1.2)
    g.cabine(12.8, 21.6, (8.5, 15.5), (43.5, 34.5), 12.9, 10.2, col=(26.5,), teto=PINT)
    g.poe(g.corpo & (g.Z < 5.4), PRETO, (PINT,))                                                          # saia e para-choques
    for u in (12.2, 47.6): g.roda(u, 6.0, GIRO(f), teto=11.4)
    g.luzes((8.0, 10.4), (9.2, 12.0), f == 0, barra=True)
    g.poe(g.corpo & (g.U > L - 1.6) & (g.A < 5.4) & (g.Z > 5.6) & (g.Z < 9.0), GRADE); g.poe(g.corpo & (g.U < 1.4) & (g.A < 3.2) & (g.Z > 6.4) & (g.Z < 8.8), PLACA)
    g.portas((18.5, 27.0, 39.0), 5.6, 12.4, (23.0, 32.0)); g.espelhos(38.6, 12.6, 13.2); g.capo(44, 57, 8.6)
    g.filete(5.6, 6.7, 17, 42)
    if tipo == 'taxi':
        for i in range(12):
            for j in range(2):
                if (i + j) % 2: g.filete(8.6 + 1.5 * j, 10.1 + 1.5 * j, 17.5 + 2 * i, 19.5 + 2 * i, PIN2)
        g.caixa(22.4, 27.6, -6, 6, 21, 25.4, TAXI); g.caixa(22.0, 28.0, -6.4, 6.4, 20.8, 22.0, PRETO)
        for v in (-4, -1.4, 1.2, 3.8): g.caixa(22, 28, v - .5, v + .5, 22.8, 24.6, PRETO, (TAXI,))
    if tipo == 'viatura':
        g.poe(g.corpo & (g.A > g.hw - 2.6) & (g.U > 18.5) & (g.U < 39.0) & (g.Z > 6.6), BRANCO, (PINT, JUNTA))
        g.poe(g.cab & (g.tcab >= .84), BRANCO, (PINT,)); g.portas((27.0,), 5.6, 12.4); g.filete(9.0, 10.4, 19.5, 38, SIR_B)
        on = [(1, 1), (1, 0), (0, 1), (1, 0)][f]
        g.caixa(22.0, 27.0, -9, -1, 21, 24.2, SIR_R if on[0] else SIR_0); g.caixa(22.0, 27.0, 1, 9, 21, 24.2, SIR_B if on[1] else SIR_0); g.caixa(21.6, 27.4, -1, 1, 21, 24.0, BRANCO)
        g.caixa(59, 60, -9, 9, 4, 9.6, PRETO); g.caixa(59, 60, -7, 7, 6.2, 7.0, CROMO)
    return g


def m_hatch(f=0):
    g = Modelo(52, 28, 25); L = 52
    g.casco(3.2, [(0, 12.0), (3, 13.8), (30, 13.6), (44, 12.6), (52, 9.8)], [(0, 11.6), (3, 13.4), (8, 14.0), (44, 14.0), (50, 12.6), (52, 10.4)], 1.8, .6)
    g.cabine(13.2, 23.0, (2.0, 6.0), (39.0, 28.5), 12.6, 10.0, teto=PIN2, col=(20.0,))
    g.poe(g.corpo & (g.Z < 5.4), PRETO, (PINT,))
    for u in (10.6, 41.4): g.roda(u, 5.9, GIRO(f), teto=11.4)
    g.luzes((8.4, 11.4), (9.6, 14.6), f == 0, wt=(.62, 1.0), wf=(.5, 1.0))
    g.poe(g.corpo & (g.U > L - 1.6) & (g.A < 5) & (g.Z > 5.6) & (g.Z < 8.0), GRADE); g.poe(g.corpo & (g.U < 1.4) & (g.A < 3.2) & (g.Z > 6.4) & (g.Z < 8.8), PLACA)
    g.portas((17.0, 34.0), 5.6, 12.8, (21.0,)); g.espelhos(33.4, 12.2, 13.6); g.capo(39, 49, 8.0)
    g.filete(5.6, 6.7, 16, 36); g.caixa(3.5, 6.5, -7.5, 7.5, 22.4, 23.6, PRETO)                             # aerofólio do teto
    return g


def m_esportivo(f=0):
    g = Modelo(61, 30, 21); L = 61
    g.casco(2.4, [(0, 11.8), (4, 12.8), (12, 13.0), (24, 11.2), (38, 10.6), (48, 11.4), (55, 9.6), (61, 6.8)], [(0, 12.4), (4, 14.6), (10, 15.0), (30, 14.0), (48, 14.8), (57, 13.0), (61, 9.6)], 2.6, .8, r=3.0)
    g.cabine(10.8, 18.6, (10.5, 21.0), (45.0, 32.5), 12.0, 8.8, teto=PINT, cor_col=PRETO, coroa=1.2)
    g.poe(g.corpo & (g.Z < 4.4), PRETO, (PINT,))
    g.poe((g.A < 5.2) & (g.A > 2.0) & (g.m == PINT) & (g.Z > 7.6), PIN2)                                    # duas faixas de corrida
    for u in (12.0, 48.6): g.roda(u, 6.0, GIRO(f), teto=10.2, larg=5.6)
    g.luzes((6.2, 8.2), (8.4, 10.6), f == 0, wf=(.5, 1.0), cf=5.4, barra=True)
    for k in (1, -1): g.caixa(3.0, 5.0, *sorted((k * 9.4, k * 10.8)), 11.5, 15.4, PRETO)
    g.caixa(1.2, 6.4, -13.2, 13.2, 15.0, 16.4, PINT); g.caixa(1.0, 6.8, -14.2, -12.8, 13.6, 17.0, PRETO); g.caixa(1.0, 6.8, 12.8, 14.2, 13.6, 17.0, PRETO)      # aerofólio
    g.poe(g.corpo & (g.A > g.hw - 1.8) & (np.abs(g.U - 20.5) < 2.4) & (g.Z > 5.6) & (g.Z < 10.0), GRADE, (PINT,))                                        # entrada de ar
    g.poe(g.corpo & (g.U > L - 1.8) & (g.A < 8) & (g.Z > 3.4) & (g.Z < 5.8), GRADE); g.portas((23.4, 39.5), 4.8, 10.6, (27.0,)); g.espelhos(39.2, 12.4, 11.4)
    g.filete(4.6, 5.7, 18.5, 41)
    return g


def m_super(f=0):
    g = Modelo(62, 31, 19); L = 62
    g.casco(2.2, [(0, 11.8), (5, 12.6), (13, 12.8), (26, 10.6), (39, 9.6), (49, 10.6), (57, 8.4), (62, 5.6)], [(0, 13.0), (4, 15.0), (12, 15.5), (32, 13.8), (50, 15.0), (58, 12.6), (62, 8.0)], 3.0, .4, r=3.2)
    g.cabine(10.0, 17.0, (15.0, 27.0), (50.0, 37.0), 11.6, 7.6, teto=VID, cor_col=PIN2, coroa=1.6, pf=1.2)
    g.poe(g.corpo & (g.Z < 4.0), PRETO, (PINT,))
    for i in range(4): g.poe(g.corpo & (np.abs(g.U - 6.0 - 3.0 * i) < .8) & (g.A < 7.0) & (g.Z > 8), PRETO, (PINT,))                                         # grelha do motor
    g.poe(g.corpo & (g.U > 44) & (np.abs(g.A - (g.U - 44) * .32 - 2.0) < .7) & (g.Z > 5.5), PIN2, (PINT,))                                                     # V no capô
    for u in (12.4, 49.4): g.roda(u, 6.0, GIRO(f), teto=9.8, larg=5.8, aro=NEON)
    g.luzes((5.4, 7.0), (8.6, 10.4), f == 0, wf=(.55, 1.0), cf=6.0, barra=True)
    g.poe(g.corpo & (g.A > g.hw - 2.0) & (np.abs(g.U - 22.0) < 3.0) & (g.Z > 5.2) & (g.Z < 9.6), GRADE, (PINT,))
    g.caixa(0, 2.2, -14, 14, 11.6, 13.0, PIN2); g.poe(g.corpo & (g.U < 1.4) & (g.A < 11) & (g.Z < 5.2), GRADE); g.portas((27.0, 43.0), 4.6, 9.8)
    g.filete(4.2, 5.4, 18.5, 42); g.poe(g.corpo & (g.U > L - 3.4) & (g.Z >= 2.6) & (g.Z < 3.6), NEON)
    return g


def m_van(f=0):
    g = Modelo(63, 29, 32); L = 63
    g.casco(3.4, [(0, 28.6), (2, 29.8), (43, 29.8), (47, 28.0), (55, 15.6), (58, 14.0), (63, 11.0)], [(0, 13.2), (2, 14.2), (8, 14.4), (56, 14.2), (61, 12.8), (63, 10.8)], 1.0, 0, r=2.6)
    top = g.hb
    g.poe(g.corpo & (g.Z < 5.8), PRETO, (PINT,))
    g.poe(g.corpo & (g.U > 46.2) & (g.U < 55.4) & (g.Z > top - 2.0) & (g.A < 11.2), VID)                      # para-brisa
    g.poe(g.corpo & (g.A > g.hw - 1.6) & (g.U > 40.0) & (g.U < 52.4) & (g.Z > 16.0) & (g.Z < 25.0) & (g.Z < top - 2.6), VID)      # janela da cabine
    g.poe(g.corpo & (g.A > g.hw - 1.6) & (g.U > 3) & (g.U < 38.5) & (g.Z > 10.6) & (g.Z < 13.4), PIN2)        # faixa da empresa
    g.poe(g.corpo & (g.A > g.hw - 1.6) & (g.Z > 16.6) & (g.Z < 25.4) & (((g.U - 14) / 5.0) ** 2 + ((g.Z - 21) / 4.2) ** 2 < 1), PIN2)
    g.poe(g.corpo & (g.A > g.hw - 1.6) & (((g.U - 14) / 3.0) ** 2 + ((g.Z - 21) / 2.4) ** 2 < 1), PINT, (PIN2,))
    g.poe(g.corpo & (g.A > g.hw - 1.6) & (g.U > 21.5) & (g.U < 35) & (np.abs(g.Z - 22.6) < 1.1), PIN2); g.poe(g.corpo & (g.A > g.hw - 1.6) & (g.U > 21.5) & (g.U < 31) & (np.abs(g.Z - 19.2) < .9), PIN2)
    for u in (12.0, 51.0): g.roda(u, 6.2, GIRO(f), teto=12.0)
    g.luzes((8.2, 11.0), (11.0, 18.0), f == 0, wt=(.8, 1.0), ct=2.0)
    g.poe(g.corpo & (g.U > L - 1.6) & (g.A < 8) & (g.Z > 5.8) & (g.Z < 7.8), GRADE); g.poe(g.corpo & (g.U < 1.2) & (g.A < .5) & (g.Z > 6), JUNTA); g.poe(g.corpo & (g.U < 1.4) & (g.A < 9) & (g.A > 2) & (g.Z > 18) & (g.Z < 25), VID)
    g.portas((20.0, 39.2, 50.6), 6.0, 27.0, (37.0, 42.0)); g.espelhos(51.0, 13.4, 17.0)
    g.caixa(8, 20, -7, 7, 29.4, 31.4, PRETO); g.caixa(9, 19, -6, 6, 31.0, 31.8, CROMO)                        # refrigeração no teto
    g.filete(6.0, 7.1, 18.5, 44)
    return g


def m_picape(f=0):
    g = Modelo(63, 30, 27); L = 63
    g.casco(4.8, [(0, 14.2), (3, 15.2), (46, 15.2), (57, 14.0), (63, 11.4)], [(0, 13.4), (3, 14.6), (8, 15.0), (56, 14.8), (61, 13.2), (63, 11.4)], 1.4, .2, r=2.0)
    g.cabine(14.8, 25.4, (24.0, 26.5), (48.0, 40.0), 13.2, 10.8, teto=PINT, col=(36.0,), pf=1.6)
    cac = (g.U > 3.0) & (g.U < 23.0) & (g.A < 11.8)
    g.poe(cac & (g.Z > 8.4), NADA, (PINT,)); g.poe(cac & (g.Z > 7.2) & (g.Z <= 8.4), PRETO)
    g.poe(g.corpo & (g.Z < 7.0), PRETO, (PINT,))
    g.caixa(5.0, 13.5, -9.5, 0.5, 8.4, 17.0, CARGA); g.caixa(5.0, 13.5, -5.0, -4.0, 8.4, 17.2, PRETO); g.caixa(14.6, 21.0, -9.0, 2.0, 8.4, 13.4, CROMO)
    g.bola(9, 6.2, 11.4, 3.4, PNEU); g.tubo((16, 6.5, 9.5), (21.5, 6.5, 9.5), 1.6, SIR_R)
    g.tubo((22.8, 11.8, 15), (22.8, 11.8, 24.0), .9, CROMO, True); g.tubo((22.8, -11.8, 24.0), (22.8, 11.8, 24.0), .9, CROMO)      # santo-antônio
    for v in (-7.5, -2.5, 2.5, 7.5): g.caixa(38.0, 40.4, v - 1.5, v + 1.5, 25, 26.8, FAROL)                                        # faróis de milha
    for u in (12.6, 50.2): g.roda(u, 7.2, GIRO(f), teto=14.2, larg=5.6, arco=1.7)
    g.luzes((9.6, 12.6), (10.4, 14.4), f == 0, wt=(.8, 1.0), ct=2.2)
    g.poe(g.corpo & (g.U > L - 1.6) & (g.A < 8) & (g.Z > 7.0) & (g.Z < 11.6), GRADE); g.caixa(62, 63, -12, 12, 6.0, 8.4, CROMO)
    g.portas((25.4, 45.0), 7.6, 14.4, (29.0, 38.0)); g.espelhos(43.4, 13.0, 15.4); g.capo(48, 60, 8.0); g.filete(7.2, 8.3, 20.5, 42)
    return g


def m_spinner(f=0):
    """viatura voadora: bolha de vidro na frente, propulsores nos quatro cantos, giroflex alternando."""
    g = Modelo(64, 32, 26); L = 64
    g.casco(5.4, [(0, 12.4), (4, 14.6), (20, 15.6), (40, 13.8), (54, 11.4), (64, 8.6)], [(0, 9.6), (5, 12.2), (14, 12.6), (44, 12.4), (56, 10.6), (64, 6.2)], 3.0, 1.0, r=3.4)
    g.m[(g.m == SOMBRA)] = NADA
    g.cabine(13.6, 21.6, (18.0, 25.0), (55.0, 42.0), 10.6, 7.6, teto=PINT, coroa=2.0, cor_col=PIN2, col=(38.0,), pf=1.2)
    g.filete(9.0, 10.6, 8, 52, PIN2); g.filete(6.4, 7.4, 16, 46)
    on = f % 2
    for u in (12.0, 50.0):                                                                          # nacelas: casco, boca acesa e o jato embaixo
        for k in (1, -1):
            g.poe(((g.U - u) / 8.0) ** 2 + ((g.V - k * 12.2) / 3.8) ** 2 + ((g.Z - 8.4) / 4.4) ** 2 <= 1, PINT)
            g.poe((((g.U - u) / 8.0) ** 2 + ((g.V - k * 12.2) / 3.8) ** 2 + ((g.Z - 8.4) / 4.4) ** 2 <= 1) & (np.abs(g.Z - 8.6) < .8), PRETO)
            g.poe((((g.U - u) / 5.4) ** 2 + ((g.V - k * 12.2) / 2.8) ** 2 <= 1) & (g.Z > 3.0 - on * .8) & (g.Z < 5.0), PROP)
    g.caixa(23.0, 27.6, -8, -1, 21, 23.6, SIR_R if not on else SIR_0); g.caixa(23.0, 27.6, 1, 8, 21, 23.6, SIR_B if on else SIR_0); g.caixa(22.6, 28.0, -1, 1, 21, 23.4, PRETO)
    for k in (1, -1): g.poe((np.abs(g.V - k * (9.0 + (6 - g.U) * .2)) < .9) & (g.U > 0) & (g.U < 10) & (g.Z > 12) & (g.Z < 22 - g.U * .8), PIN2)      # aletas
    g.luzes((8.0, 10.0), (9.6, 12.0), True, wf=(.3, 1.0), cf=4.6, barra=True)
    g.poe(g.corpo & (g.U > L - 1.6) & (g.A < 4) & (g.Z > 6) & (g.Z < 8), GRADE)
    return g


def _piloto(g, quadril, ombro, cab, maos, joelho, pe, passageiro=False):
    g.tubo((quadril[0], 1.6, quadril[1]), (joelho[0], 3.2, joelho[1]), 1.7, CALCA, True); g.tubo((joelho[0], 3.2, joelho[1]), (pe[0], 2.8, pe[1]), 1.4, CALCA, True); g.tubo((pe[0] - .6, 2.8, pe[1] - .6), (pe[0] + 2.0, 2.8, pe[1] - .6), 1.2, PRETO, True)
    g.tubo((quadril[0], 0, quadril[1]), (ombro[0], 0, ombro[1]), 3.0, JAQ); g.tubo((ombro[0] - .4, -2.6, ombro[1]), (ombro[0] - .4, 2.6, ombro[1]), 2.0, JAQ)
    cot = ((ombro[0] + maos[0]) / 2, (ombro[1] + maos[1]) / 2 - 1.6)
    g.tubo((ombro[0], 3.4, ombro[1]), (cot[0], 4.6, cot[1]), 1.3, JAQ, True); g.tubo((cot[0], 4.6, cot[1]), (maos[0], 3.6, maos[1]), 1.1, JAQ, True); g.bola(maos[0], 3.6, maos[1], 1.2, PRETO); g.bola(maos[0], -3.6, maos[1], 1.2, PRETO)
    g.bola(cab[0], 0, cab[1], 3.7, CAPA); g.poe(((g.U - cab[0]) ** 2 + g.V ** 2 + (g.Z - cab[1]) ** 2 <= 3.9 ** 2) & (g.U > cab[0] + 1.2) & (np.abs(g.Z - cab[1] + .2) < 1.4), VISOR)
    g.poe(((g.U - cab[0]) ** 2 + g.V ** 2 + (g.Z - cab[1]) ** 2 <= 3.9 ** 2) & (g.A < .8) & (g.Z > cab[1] + 1.2), NEON)


def m_moto(f=0, tipo='esportiva', piloto=True):
    q = GIRO(f) * 5 / 3
    if tipo == 'esportiva':
        g = Modelo(47, 13, 33); r = 6.4; fr, tr = 39.6, 7.6
        g.tubo((tr, 0, r), (18, 0, 9.5), 1.7, PRETO); g.caixa(16, 27, -3, 3, 5, 12, PRETO); g.tubo((10, 3.6, 8), (24, 3.2, 6.4), 1.5, CROMO)
        cur = g.perfil([(12, 15.4), (20, 17.0), (28, 17.4), (34, 16.4), (42, 10.6)]); lar = g.perfil([(12, 2.2), (20, 3.4), (30, 4.0), (37, 3.2), (43, 1.6)]); bas = g.perfil([(12, 13.6), (17, 10), (22, 5.4), (32, 5.4), (38, 8.4), (43, 9.6)])
        car = (g.U > 12) & (g.U < 43) & (g.Z > bas) & (g.Z < cur - (g.A / lar) ** 2 * 1.6) & (g.A < lar)
        g.poe(car, PINT); g.poe(car & (g.A > lar - 1.3) & (g.Z > 11.4) & (g.Z < 13.0) & (g.U > 20) & (g.U < 38), PIN2); g.poe(car & (g.A > lar - 1.3) & (g.Z > 7.0) & (g.Z < 8.2) & (g.U > 21), NEON)
        g.poe((g.U > 3) & (g.U < 14) & (g.A < 2.2) & (g.Z > 13 + (14 - g.U) * .28) & (g.Z < 15.4 + (14 - g.U) * .22), PINT); g.caixa(9, 19, -2.6, 2.6, 15.6, 17.0, BANCO)
        g.poe((g.U > 34.5) & (g.U < 39.5) & (g.A < 2.6) & (g.Z > 14.6) & (g.Z < 20.4 - (g.U - 34.5) * 1.0), VID)
        g.poe(car & (g.U > 39.6) & (g.Z > 9.6) & (g.A < 2.2), FAROL); g.caixa(2.6, 4.4, -2, 2, 15.6, 17.6, FREIO if f == 0 else LANT)
        g.tubo((fr, 2.0, r), (35.5, 2.4, 15.5), .9, CROMO, True)
        g.roda_moto(fr, r, q, neon=True); g.roda_moto(tr, r, q, 2.0, neon=True)
        if piloto: _piloto(g, (14.5, 18.0), (25.0, 25.2), (28.6, 28.0), (34.0, 18.6), (24.0, 14.0), (17.6, 8.6))
    elif tipo == 'custom':
        g = Modelo(50, 15, 35); fr, tr = 43.0, 8.0
        g.caixa(18, 28, -3.2, 3.2, 4, 11.5, CROMO); g.poe((g.U > 18) & (g.U < 28) & (g.A < 3.4) & (g.Z > 4) & (g.Z < 11.5) & ((g.Z * 1.0).astype(int) % 3 == 0), PRETO)
        g.tubo((tr, 0, 6.6), (20, 0, 10), 1.8, PRETO); g.tubo((4, 4.2, 5.4), (27, 3.8, 5.4), 1.3, CROMO); g.tubo((4, 4.4, 7.8), (24, 3.8, 7.6), 1.1, CROMO)
        tan = (((g.U - 27.5) / 6.6) ** 2 + (g.V / 3.8) ** 2 + ((g.Z - 14.4) / 3.2) ** 2 <= 1); g.poe(tan, PINT); g.poe(tan & (g.A > 2.2) & (np.abs(g.Z - 14.4) < .7), NEON)
        rt = np.sqrt((g.U - tr) ** 2 + (g.Z - 6.6) ** 2); g.poe((rt > 7.2) & (rt < 8.8) & (g.Z > 7.5) & (g.U < 16) & (g.A < 2.8), PIN2)
        rf = np.sqrt((g.U - fr) ** 2 + (g.Z - 6.4) ** 2); g.poe((rf > 6.8) & (rf < 8.0) & (g.Z > 9) & (g.A < 2.0), PIN2)
        g.poe((g.U > 10) & (g.U < 21) & (g.A < 3.2) & (g.Z > 11) & (g.Z < 13.4 + np.clip(13 - g.U, 0, 3) * .9), BANCO)
        g.tubo((fr, 2.0, 6.4), (34.0, 2.4, 20.0), .9, CROMO, True); g.tubo((33.5, -6.4, 21.4), (33.5, 6.4, 21.4), .9, CROMO); g.bola(37.6, 0, 16.8, 2.2, CROMO); g.poe((g.U > 38.0) & ((g.U - 37.6) ** 2 + g.V ** 2 + (g.Z - 16.8) ** 2 < 5.4), FAROL)
        g.caixa(0.6, 2.4, -1.8, 1.8, 11.6, 13.4, FREIO if f == 0 else LANT)
        g.roda_moto(fr, 6.4, q, 1.6, 5); g.roda_moto(tr, 6.6, q, 2.4, 5)
        if piloto: _piloto(g, (15.4, 15.0), (16.6, 25.0), (18.4, 30.0), (32.0, 21.6), (25.0, 14.6), (32.0, 8.0))
    else:
        g = Modelo(58, 15, 28); fr, tr = 48.6, 9.4; r = 7.6
        cur = g.perfil([(3, 11.0), (10, 15.6), (17, 14.0), (24, 11.6), (31, 14.6), (38, 17.6), (44, 16.0), (52, 9.4)]); lar = g.perfil([(3, 2.4), (10, 4.6), (20, 5.6), (34, 6.0), (44, 5.0), (52, 2.4)]); bas = g.perfil([(3, 9.0), (12, 7.0), (18, 3.4), (38, 3.4), (44, 7.0), (52, 8.2)])
        cas = (g.U > 3) & (g.U < 52) & (g.Z > bas) & (g.Z < cur - (g.A / lar) ** 2 * 2.6) & (g.A < lar)
        g.poe(cas, PINT); g.poe(cas & (g.Z < 5.2), PRETO); g.poe(cas & (g.A > lar - 1.5) & (np.abs(g.Z - 9.4) < .8) & (g.U > 17) & (g.U < 41), PIN2); g.poe(cas & (g.A > lar - 1.6) & (g.Z > 5.2) & (g.Z < 6.4) & (g.U > 18) & (g.U < 40), NEON)
        g.caixa(15, 27, -3.4, 3.4, 11.0, 13.0, BANCO); g.caixa(12.5, 15.5, -3.6, 3.6, 12, 18.6, PINT); g.caixa(13.8, 15.8, -3.0, 3.0, 12, 18.0, BANCO)
        if piloto: _piloto(g, (18.6, 14.6), (19.4, 22.0), (21.4, 25.0), (33.0, 17.4), (29.0, 14.4), (36.0, 9.0))
        g.poe((g.U > 32.5) & (g.U < 41) & (g.A < 4.2) & (g.Z > 15) & (g.Z < 23.2 - (g.U - 32.5) * .85), VID)
        g.poe(cas & (g.U > 47.4) & (g.Z > 9.4), FAROL); g.poe(cas & (g.U < 5.4), FREIO if f == 0 else LANT)
        for u in (fr, tr):
            d = np.sqrt((g.U - u) ** 2 + (g.Z - r) ** 2); g.poe((d < r + 1.2) & (g.m != NADA) & (g.Z < 14.2), PRETO); g.poe((d < r + 1.2) & (g.A > 3.2) & (g.Z < 14.2), NADA)
            g._disco(d, g.U - u, g.Z - r, r, q, g.A <= 3.0, 3, PINT); g.poe((d < .82 * r) & (d > .66 * r) & (g.A <= 3.0), NEON)
    return g


# ------------------------------------------------------------------ catálogo: chave -> (construtor(fase), anima sempre?, elevação em px)
KINDS = {
    'sedan': (lambda f: m_sedan(f), False, 0), 'taxi': (lambda f: m_sedan(f, 'taxi'), False, 0), 'viatura': (lambda f: m_sedan(f, 'viatura'), True, 0),
    'hatch': (m_hatch, False, 0), 'esportivo': (m_esportivo, False, 0), 'super': (m_super, False, 0), 'van': (m_van, False, 0), 'picape': (m_picape, False, 0),
    'spinner': (m_spinner, True, 3), 'moto_esportiva': (lambda f: m_moto(f, 'esportiva'), False, 0), 'moto_custom': (lambda f: m_moto(f, 'custom'), False, 0),
    'moto_capsula': (lambda f: m_moto(f, 'capsula'), False, 0), 'moto_parada': (lambda f: m_moto(0, 'esportiva', False), False, 0)}
FASES = 4
# 16 direções no sentido horário a partir de leste; as 4 retas e as 12 de curva
RUMOS = ('e', 'ese', 'se', 'sse', 's', 'ssw', 'sw', 'wsw', 'w', 'wnw', 'nw', 'nnw', 'n', 'nne', 'ne', 'ene')
RETAS = ('e', 's', 'w', 'n')
GRAU = {k: 22.5 * i for i, k in enumerate(RUMOS)}
# cores = (pintura, segunda cor, neon, jaqueta do piloto)
TYPES = {
    'sedan': ('Sedan', [('#b9c0cc', '#1d1f26', '#2ff3ff', '#ffffff'), ('#35508c', '#c9ccd4', '#ff2fb4', '#ffffff'), ('#8c2334', '#1d1f26', '#ffe23a', '#ffffff'), ('#2f7a55', '#c9ccd4', '#2ff3ff', '#ffffff')]),
    'taxi': ('Taxi', [('#f2c02c', '#1d1f26', '#2ff3ff', '#ffffff'), ('#f2c02c', '#1d1f26', '#ff2fb4', '#ffffff')]),
    'viatura': ('Viatura', [('#262a38', '#e8e8f0', '#3b6bff', '#ffffff')]),
    'hatch': ('Hatch', [('#25b4cf', '#e8e8f0', '#ff2fb4', '#ffffff'), ('#ff7a1a', '#23252e', '#2ff3ff', '#ffffff'), ('#a34fe8', '#e8e8f0', '#ffe23a', '#ffffff')]),
    'esportivo': ('Esportivo', [('#d8203a', '#f2f2f6', '#ff2fb4', '#ffffff'), ('#2b2e3c', '#d8203a', '#ff2fb4', '#ffffff'), ('#ffd92e', '#1d1f26', '#2ff3ff', '#ffffff')]),
    'super': ('Superesportivo', [('#2e2f42', '#b45cff', '#c46bff', '#ffffff'), ('#e4e7f0', '#2ff3ff', '#2ff3ff', '#ffffff')]),
    'van': ('Van de Entrega', [('#e6e8ee', '#ff8a1f', '#ff9a2f', '#ffffff'), ('#33467a', '#2ff3ff', '#2ff3ff', '#ffffff')]),
    'picape': ('Picape', [('#ff7a1a', '#1d1f26', '#ffe23a', '#ffffff'), ('#66783f', '#1d1f26', '#ff9a2f', '#ffffff')]),
    'spinner': ('Viatura Voadora', [('#39415a', '#dfe4f0', '#2ff3ff', '#ffffff')]),
    'moto_esportiva': ('Moto', [('#22c3dd', '#1d1f26', '#ff2fb4', '#e0389a'), ('#d8203a', '#e8e8f0', '#2ff3ff', '#2c9fb8'), ('#2b2e3c', '#ffe23a', '#ffe23a', '#d9b82a')]),
    'moto_custom': ('Moto Custom', [('#2b2e3c', '#c9ccd4', '#ff9a2f', '#7a4a2a'), ('#8c2334', '#c9ccd4', '#ff2fb4', '#33353f')]),
    'moto_capsula': ('Moto Capsula', [('#e01f35', '#f2f2f6', '#2ff3ff', '#b3202f'), ('#e4e7f0', '#2b2e3c', '#ff2fb4', '#c93b93')]),
}
# estacionados: chave -> (modelo, cores, nome). Grupos carro_<chave>_<e|s|w|n>; as chaves antigas car_<chave>_east/south seguem valendo.
PARKED = [
    ('amarelo', 'taxi', TYPES['taxi'][1][0], 'taxi estacionado'), ('vermelho', 'esportivo', TYPES['esportivo'][1][0], 'carro esportivo'), ('ciano', 'hatch', TYPES['hatch'][1][0], 'hatch compacto'),
    ('preto', 'super', TYPES['super'][1][0], 'superesportivo'), ('prata', 'sedan', TYPES['sedan'][1][0], 'sedan'), ('azul', 'sedan', TYPES['sedan'][1][1], 'sedan'),
    ('laranja', 'picape', TYPES['picape'][1][0], 'picape'), ('van', 'van', TYPES['van'][1][0], 'van de entrega'), ('moto', 'moto_parada', TYPES['moto_esportiva'][1][0], 'moto esportiva'),
]
PARKED_KEYS = tuple(k for k, *_ in PARKED)
PARKED_CARS = tuple(k for k, kind, *_ in PARKED if not kind.startswith('moto'))
# (tipo, número da cor) -> chave do outfit; a lista de todas as unidades que existem
UNIDADES = [(k, i) for k, (_, cs) in TYPES.items() for i in range(len(cs))]


def look_key(kind, i, rumo):
    """chave do outfit em ids['_looktypes']."""
    return 'v_%s%d_%s' % (kind, i % len(TYPES[kind][1]), rumo)


# ------------------------------------------------------------------ câmera e desenho
def camera(ang, moto=False):
    """a, b, c da projeção para uma direção em graus: na horizontal, teto e lado sul quase sem inclinação; na vertical, teto e lado leste.
    A moto é estreita e tem um piloto em pé: inclina menos."""
    w = abs(math.sin(math.radians(ang)))
    return (.16 + .20 * w, .74 + .10 * w, .92 - .14 * w) if moto else (.16 + .36 * w, .74 + .12 * w, .92 - .27 * w)


def desloca(ang, L, W, moto=False):
    """centro do veículo em relação ao centro do quadro da criatura (px). O outfit só cresce para cima e para a esquerda, então a pegada encosta na
    borda direita/inferior do quadro; na reta o carro fica centrado na faixa."""
    c, s = abs(math.cos(math.radians(ang))), abs(math.sin(math.radians(ang))); b = camera(ang, moto)[1]
    return 16 - max(16., (L / 2) * c + (W / 2) * s) if c > 1e-6 else 0., 16 - max(16., ((L / 2) * s + (W / 2) * c) * b) if s > 1e-6 else 0.


_GEO = {}


def _modelo(kind, f):
    """voxels e normais do tipo (guardados: as 16 direções usam o mesmo modelo)."""
    k = (kind, f)
    if k not in _GEO:
        g = KINDS[kind][0](f); occ = np.pad((g.m != NADA), 4).astype(np.float32)
        q = uniform_filter(uniform_filter(uniform_filter(occ, 7), 5), 3); gx, gy, gz = (-d[4:-4, 4:-4, 4:-4] for d in np.gradient(q)); n = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-6
        _GEO[k] = (g, gx / n, gy / n, gz / n)
    return _GEO[k]


def _cores(kind_cores):
    """material -> cor base, para um conjunto de cores."""
    p, p2, ne, jq = (hexc(c) for c in kind_cores)
    t = np.zeros((32, 3), np.float32)
    for k, v in FIXO.items(): t[k] = v
    t[PINT], t[PIN2], t[NEON], t[JAQ], t[JUNTA] = p, p2, ne, jq, tuple(v * .42 for v in p); t[VID] = (52, 84, 118)
    return t


_RAIO = {}


def _raios(kind, ang, fase, canvas, centro, lift):
    """para cada amostra da tela, a primeira parte do veículo que o raio encontra (de cima para baixo). Guardado: as cores não mudam a geometria."""
    k = (kind, ang, fase, canvas, centro, lift)
    if k in _RAIO: return _RAIO[k]
    g, nx_, ny_, nz_ = _modelo(kind, fase); a, b, c = camera(ang, kind.startswith('moto')); th = math.radians(ang); co, se = math.cos(th), math.sin(th); W, H = canvas
    sx = (np.arange(W * R) + .5) / R - centro[0]; sy = (np.arange(H * R) + .5) / R - centro[1]
    SX, SY = np.meshgrid(sx, sy); SX, SY = SX.ravel().astype(np.float32), SY.ravel().astype(np.float32)
    mat = np.zeros(SX.size, np.uint8); vox = np.zeros(SX.size, np.int64); px = np.zeros(SX.size, np.float32); py = np.zeros(SX.size, np.float32)
    vivo = np.arange(SX.size); m = g.m; X, Y, Q = m.shape
    for q in range(Q - 1, -1, -1):
        z = (q + .5) / SS + lift
        x = SX[vivo] + a * z; y = (SY[vivo] + c * z) / b
        iu = np.floor((x * co + y * se + g.L / 2) * SS).astype(np.int32); iv = np.floor((-x * se + y * co + g.W / 2) * SS).astype(np.int32)
        j = np.flatnonzero((iu >= 0) & (iu < X) & (iv >= 0) & (iv < Y))
        if not j.size: continue
        v = m[iu[j], iv[j], q]; hit = v != NADA
        if hit.any():
            j = j[hit]; t = vivo[j]; mat[t] = v[hit]; vox[t] = (iu[j].astype(np.int64) * Y + iv[j]) * Q + q; px[t] = x[j]; py[t] = y[j]
            fica = np.ones(vivo.size, bool); fica[j] = False; vivo = vivo[fica]
    q = np.flatnonzero(mat != NADA); vq = vox[q]; nu, nv, nz = nx_.ravel()[vq], ny_.ravel()[vq], nz_.ravel()[vq]
    # reduz R x R amostras: o material que domina o pixel decide (bordas nítidas, sem cinza no meio)
    f = lambda t: t.reshape(H, R, W, R).swapaxes(1, 2).reshape(H, W, R * R)
    M = f(mat); cheio = (M != NADA).sum(-1) * 2 >= R * R
    peso = np.stack([(M == k_).sum(-1) * (2.2 if k_ in EMITE else 1.0 if k_ != JUNTA else 1.3) for k_ in range(1, 32)], -1); dom = peso.argmax(-1) + 1
    s = M == dom[..., None]; cnt = np.maximum(s.sum(-1), 1); pos = np.stack([(f(px) * s).sum(-1) / cnt, (f(py) * s).sum(-1) / cnt], -1)
    viz = np.zeros_like(cheio); viz[1:] |= cheio[:-1]; viz[:-1] |= cheio[1:]; viz[:, 1:] |= cheio[:, :-1]; viz[:, :-1] |= cheio[:, 1:]
    r = dict(q=q, mt=mat[q], nx=nu * co - nv * se, ny=nu * se + nv * co, nz=nz, z=(vq % Q + .5) / SS, vis=(a, c / b), sx=SX[q], sy=SY[q], cheio=cheio, s=s, cnt=cnt, pos=pos, borda=viz & ~cheio, n=SX.size)
    if len(_RAIO) > 8: _RAIO.clear()
    _RAIO[k] = r
    return r


def desenha(kind, cores, ang, fase=0, canvas=(TELA, TELA), centro=None, lift=None):
    """imagem RGBA do veículo na direção ang (graus, 0 = leste, 90 = sul) e, por pixel, a posição (x, y) no chão da parte que aparece
    (relativa ao centro do veículo; serve para fatiar os estacionados em quadros)."""
    W, H = canvas; lift = KINDS[kind][2] if lift is None else lift
    if centro is None:
        g = _modelo(kind, fase)[0]; ox, oy = desloca(ang, g.L, g.W, kind.startswith('moto')); centro = (W - 16 + ox, H - 16 + oy)
    r = _raios(kind, ang, fase, canvas, centro, lift)
    img = np.zeros((r['n'], 3), np.float32); img[r['q']] = _luz(r['mt'], _cores(cores), r['nx'], r['ny'], r['nz'], r['z'], r['vis'], r['sx'], r['sy'])
    C = img.reshape(H, R, W, R, 3).swapaxes(1, 2).reshape(H, W, R * R, 3)
    out = np.zeros((H, W, 4), np.uint8); out[..., :3] = np.clip((C * r['s'][..., None]).sum(2) / r['cnt'][..., None], 0, 255); out[..., 3] = 255
    out[~r['cheio']] = 0; out[r['borda']] = (14, 14, 22, 255)
    return Image.fromarray(out, 'RGBA'), r['pos']


def _luz(mt, tab, nx, ny, nz, z, vis, sx, sy):
    """sombreamento: topo claro, sul médio, leste escuro (luz do oeste, como nos prédios) e um brilho nas quinas da pintura."""
    base = tab[mt]; sh = np.clip(.58 + .38 * nz + .13 * ny - .12 * nx, .30, 1.0) * (.80 + .20 * np.clip(z / 9, 0, 1))
    col = base * sh[:, None] + np.array([5, 7, 14], np.float32) * (1 - sh)[:, None]
    v = np.array([vis[0], vis[1], 1.0]); l = np.array([-.50, .20, .84]); h = v / np.linalg.norm(v) + l / np.linalg.norm(l); h /= np.linalg.norm(h)
    sp = np.clip(nx * h[0] + ny * h[1] + nz * h[2], 0, 1)
    br = np.isin(mt, list(BRILHA)); col[br] = col[br] * (1 + .16 * sp[br] ** 5)[:, None] + (255 - np.minimum(col[br], 255)) * (.40 * sp[br] ** 30)[:, None]
    vd = mt == VID                                                        # vidro: escuro na lateral, céu refletido no para-brisa e um risco de luz na diagonal
    if vd.any():
        t = np.clip(nz[vd], 0, 1)[:, None]; col[vd] = np.array([26, 40, 62], np.float32) * (1 - t) + np.array([92, 146, 186], np.float32) * t
        risco = ((sx[vd] - sy[vd] * .8) % 17) < 2.6; col[vd] = np.where(risco[:, None], col[vd] * .55 + np.array([200, 226, 240], np.float32) * .45, col[vd])
    teto = np.array([238, 241, 248], np.float32); col = np.minimum(col, teto)
    em = np.isin(mt, list(EMITE)); col[em] = base[em]
    return np.clip(col, 0, 255)


def _quadros(im):
    """reduz a paleta (o traço do Tibia tem poucas cores por peça) sem mexer nas luzes."""
    a = np.asarray(im).copy(); m = a[..., 3] > 0
    q = Image.fromarray(a[..., :3]).quantize(48, Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB'); a[m, :3] = np.asarray(q)[m]
    return Image.fromarray(a, 'RGBA')


_AQUI = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(os.path.dirname(_AQUI), 'pack_out', 'cache')
_SIG = hashlib.md5(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:10]


def _arq(kind, rumo): return os.path.join(CACHE, 'veic_%s_%s-%s.npz' % (kind, rumo, _SIG))


def prepara(kr):
    """desenha um tipo numa direção em todas as cores e fases e guarda em pack_out/cache (o pack.py chama em paralelo)."""
    kind, rumo = kr; arq = _arq(kind, rumo)
    if os.path.exists(arq): return
    fs = range(FASES) if rumo in RETAS else (1,)
    a = np.stack([np.stack([np.asarray(_quadros(desenha(kind, c, GRAU[rumo], f)[0])) for c in TYPES[kind][1]]) for f in fs])      # fase, cor
    os.makedirs(CACHE, exist_ok=True); tmp = '%s.%d.tmp' % (arq, os.getpid())
    with open(tmp, 'wb') as f: np.savez_compressed(f, a=a)
    os.replace(tmp, arq)
    for v in os.listdir(CACHE):
        if v.startswith('veic_%s_%s-' % kr) and v != os.path.basename(arq) and v.endswith('.npz'): os.remove(os.path.join(CACHE, v))


TAREFAS = [(k, r) for k in TYPES for r in RUMOS]


def outfit(kind, i, rumo):
    """quadros de um outfit: 4 fases nas direções retas, 1 nas de curva."""
    prepara((kind, rumo)); a = np.load(_arq(kind, rumo))['a']
    return [Image.fromarray(q[i], 'RGBA') for q in a]


def grupo_tam(kind, rumo):
    """quadros de chão ocupados por um veículo estacionado."""
    g = _modelo(kind, 0)[0]; n = 2 if g.L > 40 else 1
    return (n, 1) if rumo in 'ew' else (1, n)


def estacionado(kind, cores, rumo, fase=1):
    """imagens de um grupo de quadros (linha a linha). Cada pixel fica no quadro onde está a parte do carro que ele mostra."""
    nx, ny = grupo_tam(kind, rumo); g = _modelo(kind, fase)[0]
    W, H = 32 * nx + 64, 32 * ny + 64; cx, cy = W - 16 * nx, H - 16 * ny
    im, pos = desenha(kind, cores, GRAU[rumo], fase, (W, H), (cx, cy)); a = np.asarray(_quadros(im)); op = a[..., 3] > 0
    b = camera(GRAU[rumo], kind.startswith('moto'))[1]; ix = np.clip(np.floor((pos[..., 0] + 16 * nx) / 32), 0, nx - 1).astype(int); iy = np.clip(np.floor((pos[..., 1] * b + 16 * ny) / 32), 0, ny - 1).astype(int)
    borda = op & (pos == 0).all(-1)                                       # contorno: acompanha o vizinho de dentro
    from scipy.ndimage import distance_transform_edt
    den = op & ~borda; idx = distance_transform_edt(~den, return_indices=True)[1]; ix, iy = ix[idx[0], idx[1]], iy[idx[0], idx[1]]
    out = []
    for j in range(ny):
        for i in range(nx):
            q = np.zeros((96, 96, 4), np.uint8); x1, y1 = W - 32 * (nx - 1 - i), H - 32 * (ny - 1 - j)
            s = np.where((op & (ix == i) & (iy == j))[..., None], a, 0); r = s[max(0, y1 - 96):y1, max(0, x1 - 96):x1]
            q[96 - r.shape[0]:, 96 - r.shape[1]:] = r; out.append(Image.fromarray(q, 'RGBA'))
    return out


def quadro_estacionado(chave, rumo, i):
    """um quadro do grupo carro_<chave>_<rumo> (o pack.py pede cada um em separado)."""
    _, kind, cores, _ = next(p for p in PARKED if p[0] == chave); k = (chave, rumo)
    if k not in _EST: _EST.clear(); _EST[k] = _corta(estacionado(kind, cores, rumo))
    return _EST[k][i]


_EST = {}


def _corta(ims):
    """menor número de quadros comum que contém todas as imagens (âncora embaixo à direita)."""
    a = [np.asarray(q) for q in ims]; w = h = 1
    for q in a:
        ys, xs = np.nonzero(q[..., 3])
        if len(ys): w = max(w, -(-(q.shape[1] - xs.min()) // 32)); h = max(h, -(-(q.shape[0] - ys.min()) // 32))
    return [Image.fromarray(q[-h * 32:, -w * 32:].copy(), 'RGBA') for q in a]


def item_sprite(kind, cores, facing, lift=None, frame=1):
    """item antigo de um quadro só (car_<cor>_east/south): a mesma arte, com a frente na borda do quadro."""
    ang = 0 if facing == 'east' else 90; W, H = (96, 64) if facing == 'east' else (64, 96); g = _modelo(kind, frame)[0]
    ox, oy = desloca(ang, g.L, g.W, kind.startswith('moto'))
    return _quadros(desenha(kind, cores, ang, frame, (W, H), (W - 16 + ox, H - 16 + oy), lift)[0])


# ------------------------------------------------------------------ prévia
def _asfalto(w, h):
    r = np.random.RandomState(3); a = np.zeros((h, w, 4), np.uint8)
    a[..., :3] = np.clip(np.array([31, 34, 41]) + r.randint(-4, 5, (h, w, 1)), 0, 255); a[..., 3] = 255
    return Image.fromarray(a, 'RGBA')


def preview(out_dir):
    """veiculos_catalogo.png: um veículo de cada tipo nas 4 direções retas e nas 4 diagonais."""
    os.makedirs(out_dir, exist_ok=True); cel = 104; us = [(k, 0) for k in TYPES]; rs = ('e', 'se', 's', 'sw', 'w', 'nw', 'n', 'ne')
    fo = _asfalto(cel * len(rs) + 130, cel * len(us))
    from PIL import ImageDraw
    d = ImageDraw.Draw(fo)
    for j, (k, i) in enumerate(us):
        d.text((6, j * cel + 46), TYPES[k][0], fill=(230, 230, 240))
        for q, r in enumerate(rs): fo.alpha_composite(desenha(k, TYPES[k][1][i], GRAU[r], 1)[0], (130 + q * cel, j * cel + 4))
    fo.convert('RGB').save(os.path.join(out_dir, 'veiculos_catalogo.png'))


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    preview(os.path.join(os.path.dirname(here), 'mapa_out')); print('ok')
