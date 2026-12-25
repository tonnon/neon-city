"""Fachadas, paredes internas, platibandas e portas da v12 (render: vox9).

Geometria da parede no quadro (igual às paredes originais): horizontal = 8 px no sul do quadro (y 24..32, face sul em
y = 32), vertical = 8 px no leste (x 24..32, face leste em x = 32), altura 32. A peça horizontal é vista de frente
(face sul) e a vertical de lado (face leste).

Cada família de fachada tem faixas contínuas de 4 quadros e 4 andares diferentes. O dat grava isso como padrão
(patternX/Y pela posição e patternZ pelo andar): um único item id mostra 16 trechos, e as janelas acesas mudam de andar
para andar sem repetir. O que não se repete tem peça própria: 'corner' (quina SE), 'pole' (NW), 'ne' e 'sw'."""
import numpy as np
from PIL import Image
from vox9 import Vox, render_strip, render, NEON, hexc, mixc, lum

NX = 4          # quadros por faixa
NZ = 4          # andares diferentes

# parede, parede2 (painel), laje, caixilho, vidro escuro, vidro reflexo, luz, luz2, detalhe neon
FAM = {
    'corp': dict(nome='fachada corporativa', wall='2a3044', wall2='353c54', slab='8f9ab4', frame='161a28', glass='14233f', glass2='2c4a78',
                 lit='ffe2ab', lit2='9fe8ff', neon='ciano', lit_p=0.30),
    'urbano': dict(nome='fachada de concreto', wall='565a66', wall2='656a78', slab='858b9b', frame='262833', glass='16202f', glass2='31465f',
                   lit='ffcf87', lit2='8fe6ff', neon='rosa', lit_p=0.34),
    'mega': dict(nome='fachada de megabloco', wall='6d665f', wall2='7d756c', slab='a59b8c', frame='2b2728', glass='1a1c26', glass2='3a4152',
                 lit='ffb35e', lit2='ff9ad8', neon='laranja', lit_p=0.42),
    'tijolo': dict(nome='fachada de tijolo', wall='63322e', wall2='74403a', slab='8d7468', frame='241718', glass='161a26', glass2='38465c',
                   lit='ffcf7a', lit2='ff8fcf', neon='vermelho', lit_p=0.36),
    'chuva': dict(nome='fachada de zigurate', wall='54483a', wall2='63563f', slab='8a7752', frame='1c1812', glass='1a1c1c', glass2='3b4848',
                  lit='ffc25a', lit2='ffe7a8', neon='amarelo', lit_p=0.22),
    'lata': dict(nome='fachada de chapas', wall='5c5a57', wall2='7a4a34', slab='7d7a72', frame='221f1e', glass='17191d', glass2='3c4446',
                 lit='ffc873', lit2='a7ffc7', neon='verde', lit_p=0.30),
    'porto': dict(nome='fachada de galpao', wall='3f5560', wall2='4d6673', slab='7e909a', frame='1a2329', glass='141d22', glass2='375060',
                  lit='ffd58a', lit2='c9f4ff', neon='ciano', lit_p=0.18),
    'mx': dict(nome='fachada espelhada', wall='15191a', wall2='1e2425', slab='3a4a44', frame='0a0d0d', glass='0c1a14', glass2='1d4432',
               lit='39d876', lit2='1c7a42', neon='verde', lit_p=0.20),
    'vila': dict(nome='fachada de pedra clara', wall='b9ab8d', wall2='cbbfa4', slab='ddd3bd', frame='4a3524', glass='1c2630', glass2='4a6072',
                 lit='ffcf86', lit2='ffe6b0', neon='quente', lit_p=0.45, borda='8b8068'),           # o Château: ancien régime no meio da grade verde
}


def _c(f, k):
    return hexc(FAM[f][k]) if k not in ('neon',) else NEON[FAM[f][k]]


class Face:
    """desenha numa face de parede sem se importar com o eixo: u = ao longo da parede, d = saliência para fora."""

    def __init__(self, axis, n, z1=33, out=9):
        self.ax = axis; self.n = n
        if axis == 'x':
            self.v = Vox(0, 32 * n, 22, 32 + out, z1)
        else:
            self.v = Vox(22, 32 + out, 0, 32 * n, z1)
        self.mat = self.v.mat

    def box(self, u0, u1, d0, d1, z0, z1, c, only=None):
        if self.ax == 'x':
            self.v.box(u0, u1, 32 + d0, 32 + d1, z0, z1, c, only)
        else:
            self.v.box(32 + d0, 32 + d1, u0, u1, z0, z1, c, only)

    @property
    def u(self):
        return self.v.x if self.ax == 'x' else self.v.y

    @property
    def d(self):
        return (self.v.y if self.ax == 'x' else self.v.x) - 32

    def put(self, mask, c, only=None):
        self.v.put(mask, c, only)

    def strip(self, cheia=None, **kw):
        """cheia = cor da parede: fecha os furos de 1 px que sobram dentro do paralelogramo da face (deixavam ver o piso de dentro)."""
        ims = render_strip(self.v, self.ax, self.n, **kw)
        out = []; r, c = np.mgrid[0:64, 0:64]; r, c = (r, c) if self.ax == 'x' else (c, r); dentro = (r >= 32) & (c >= r - 31) & (c <= r)
        for im in ims:
            a = np.asarray(im).copy()
            if cheia is not None: f = dentro & (a[..., 3] == 0); a[f] = (*hexc(cheia), 255)
            t = a if self.ax == 'x' else a.transpose(1, 0, 2)                 # o topo (z = 33) perde uma coluna no recorte de 64 px: o vizinho a desenha
            f = (t[:32, 31, 3] == 0) & (t[:32, 30, 3] > 0) & (t[:32, 29, 3] > 0); t[:32, 31][f] = t[:32, 30][f]
            out.append(Image.fromarray(a, 'RGBA'))
        return out


def _glass(F, u0, u1, z0, z1, fam, lit, rs, d=-1.5):
    """pano de vidro recuado: apagado (com reflexo em diagonal) ou aceso (com silhueta de móveis/cortina)."""
    f = FAM[fam]
    if not lit:
        F.box(u0, u1, d - 1, d, z0, z1, f['glass'])
        r = rs.randint(0, 24)
        band = ((F.u + F.v.z * 0.9 + r) % 24) < 3.2
        F.put(band & (F.d >= d - 1) & (F.d < d) & (F.u >= u0) & (F.u < u1) & (F.v.z >= z0) & (F.v.z < z1), F.mat(hexc(f['glass2'])))
        return
    c = hexc(f['lit'] if rs.rand() < 0.72 else f['lit2'])
    F.box(u0, u1, d - 1, d, z0, z1, F.mat(c, emit=0.42))
    k = rs.randint(0, 5)
    dk = lum(c, 0.42)
    if k == 0:                                            # persiana meio fechada
        zz = z1 - (z1 - z0) * 0.45
        F.box(u0, u1, d - 1, d, zz, z1, lum(c, 0.62))
        for t in np.arange(zz, z1, 2):
            F.box(u0, u1, d - 1, d, t, t + 0.7, lum(c, 0.45))
    elif k == 1 and u1 - u0 >= 6:                         # alguém na janela
        m = (u0 + u1) / 2 + rs.randint(-1, 2)
        F.box(m - 1.5, m + 1.5, d - 1, d, z0, z0 + 6, dk); F.box(m - 1, m + 1, d - 1, d, z0 + 6, z0 + 8.5, dk)
    elif k == 2:                                          # mesa/planta
        F.box(u0, u0 + (u1 - u0) * 0.6, d - 1, d, z0, z0 + 3, dk)
    elif k == 3:                                          # cortina lateral
        F.box(u0, u0 + 2, d - 1, d, z0, z1, lum(c, 0.6)); F.box(u1 - 2, u1, d - 1, d, z0, z1, lum(c, 0.6))


def _ac(F, u, z, w=8):
    F.box(u, u + w, 0, 5, z, z + 6, 'b9bec9')
    F.box(u + 1, u + w - 1, 5, 5.5, z + 1, z + 5, '4a4f5c')
    for t in (1.8, 3.0, 4.2):
        F.box(u + 1, u + w - 1, 5, 5.6, z + t, z + t + 0.5, '7d8493')


def _neon_blade(F, u, z0, z1, color, d=5.5):
    """letreiro lâmina na vertical, saindo da parede."""
    F.box(u, u + 1.5, 0, d, z0, z1, '1a1b26')
    F.box(u + 0.3, u + 1.3, d, d + 0.6, z0 + 0.5, z1 - 0.5, F.mat(NEON[color], 1.0))


def _arcos(F, fam, rs, z0, zc, r, varanda):
    """fileira de janelas em arco com pilastras (a cantaria do Château): vão de z0 até o arco de raio r com centro em zc."""
    f = FAM[fam]; z = F.v.z; L = 32 * F.n
    for q in (8, 16, 24): F.box(0, L, -.5, 0, q, q + .5, None)                              # juntas da pedra
    for i in range(F.n):
        u0 = i * 32; m = u0 + 18
        vao = lambda k: ((np.abs(F.u - m) < r + k) & (z >= z0) & (z < zc)) | ((F.u - m) ** 2 + (z - zc) ** 2 < (r + k) ** 2) & (z >= zc)
        F.put(vao(2) & (F.d >= 0) & (F.d < 1), F.mat(f['slab'])); F.put(vao(0) & (F.d >= -4) & (F.d < 1), None)
        lit = rs.rand() < f['lit_p'] + (0 if varanda else .35); c = hexc(f['lit'] if rs.rand() < .7 else f['lit2'])
        F.put(vao(0) & (F.d >= -4) & (F.d < -3), F.mat(c, .5) if lit else F.mat(f['glass'])); F.put(vao(0) & (F.d >= -4) & (F.d < -3) & (((F.u + z * .9) % 24) < 3), F.mat(lum(c, 1.1), .5) if lit else F.mat(f['glass2']))
        if lit: F.put(vao(0) & (F.d >= -4) & (F.d < -3) & ((np.abs(F.u - m) > r - 2.4) | (z > zc + r - 3)), F.mat('8a2b34', .25))       # cortina
        for a, b in ((m - .5, m + .5), (m - r / 2 - .3, m - r / 2 + .3), (m + r / 2 - .3, m + r / 2 + .3)): F.box(a, b, -3, -2.2, z0, zc + r - 1, f['frame'])
        for q in (z0 + (zc - z0) * .5, zc): F.box(m - r, m + r, -3, -2.2, q, q + .7, f['frame'])
        if varanda:                                                                          # guarda-corpo de balaústres
            F.box(m - 10, m + 10, 0, 4, 2.6, 4, f['slab']); F.box(m - 10, m + 10, 2.2, 4, 9, 10.2, f['slab']); [F.box(m - 9 + k * 3, m - 7.6 + k * 3, 2.6, 3.6, 4, 9, f['slab']) for k in range(7)]
        F.box(u0, u0 + 5, 0, 2, 0, 33, f['wall2']); F.box(u0 - .6, u0 + 5.6, 0, 2.8, 25.5, 28, f['slab']); F.box(u0 + 2, u0 + 3, 2, 2.4, 2, 25, f['wall'])
        if rs.rand() < .4:                                                                   # hera subindo a pilastra
            for _ in range(26): a, b = u0 + rs.uniform(-2, 8), rs.uniform(0, 30); F.box(a, a + rs.uniform(1.4, 3), 2, 3.2, b, b + rs.uniform(1.2, 2.6), ('2f6a38', '3f8a46', '27562f')[rs.randint(3)])


def upper(fam, axis, floor):
    """faixa de um andar de cima (NX quadros). floor 0..NZ-1 muda janelas acesas e detalhes."""
    f = FAM[fam]
    rs = np.random.RandomState(1000 * (sorted(FAM).index(fam) + 1) + 10 * floor + (5 if axis == 'y' else 0))
    F = Face(axis, NX)
    L = 32 * NX
    F.box(0, L, -8, 0, 0, 33, f['wall'])
    if fam == 'vila':
        _arcos(F, fam, rs, 5, 17, 7, True)
        F.box(0, L, 0, 3.6, 29.6, 32, f['slab']); F.put((F.d >= 0) & (F.d < 2.6) & (F.v.z >= 28) & (F.v.z < 29.6) & (F.u % 4 < 2), F.mat(f['slab'])); F.box(0, L, 0, 1.4, 0, 2, f['slab'])
        return F.strip(f['wall'])
    if fam in ('corp', 'mx'):
        F.box(0, L, -2.5, 0, 3, 30, None)
        F.box(0, L, -8, -2.5, 3, 30, f['frame'])
        for i in range(NX * 2):
            lit = rs.rand() < f['lit_p']
            u0 = i * 16
            _glass(F, u0, u0 + 16, 4, 29, fam, lit, rs)
        for i in range(NX * 4):                           # montantes finos; a cada 2 quadros um pilar
            F.box(i * 8, i * 8 + 1, -2.5, -0.5, 3, 30, f['frame'])
        for i in range(NX // 2):
            F.box(i * 64, i * 64 + 4, -2.5, 1.5, 0, 32, f['wall2'])
            if fam == 'mx':
                F.box(i * 64 + 1.5, i * 64 + 2.5, 1.5, 2, 0, 32, F.mat(NEON['verde'], 0.8))
        F.box(0, L, -1, 1.5, 0, 2.5, f['slab'])           # laje
        F.box(0, L, -2.5, 0.5, 29.5, 32, f['wall2'])
        F.box(0, L, -2, -1, 15.5, 16.3, f['frame'])
        if floor == 1:
            F.box(0, L, 1.5, 2.1, 0.8, 1.7, F.mat(_c(fam, 'neon'), 0.9))
        return F.strip(f['wall'])
    if fam == 'mega':
        # varandas: vão recuado, porta de vidro, mureta, roupa no varal e condensadoras
        F.box(0, L, -8, 0, 0, 33, f['wall'])
        for i in range(NX):
            u0 = i * 32 + 3
            F.box(u0, u0 + 26, -6, 0, 3, 28, None)
            F.box(u0, u0 + 26, -8, -6, 3, 28, f['wall2'])
            lit = rs.rand() < f['lit_p']
            _glass(F, u0 + 3, u0 + 14, 3, 23, fam, lit, rs, d=-5.5)
            _glass(F, u0 + 17, u0 + 24, 10, 22, fam, lit and rs.rand() < 0.7, rs, d=-5.5)
            F.box(u0, u0 + 26, -1.5, 3, 2, 11, f['slab'])            # mureta da varanda
            F.box(u0, u0 + 26, 3, 3.4, 4, 9, f['wall2'])
            k = rs.randint(0, 5)
            if k == 0:                                               # varal
                for j, c in enumerate(('d8d2c4', '4aa3c7', 'c74a5a', 'd8b04a')):
                    F.box(u0 + 2 + j * 6, u0 + 6 + j * 6, 1.5, 2.2, 13, 20 - (j % 2) * 2, c)
                F.box(u0, u0 + 26, 1.6, 2.0, 20.4, 20.9, '9a9a9a')
            elif k == 1:
                _ac(F, u0 + 15, 12, 9)
            elif k == 2:                                             # plantas na mureta
                for j in range(5):
                    F.box(u0 + 2 + j * 5, u0 + 5 + j * 5, 0, 3.5, 11, 13.5 + (j % 3), ('2f7a3c', '3f9a4a')[j % 2])
            elif k == 3:                                             # faixa de luz do teto
                F.box(u0 + 2, u0 + 24, -3, -1.5, 26.5, 27.5, F.mat(NEON['rosa' if rs.rand() < 0.5 else 'ciano'], 0.8))
        for i in range(NX + 1):
            F.box(i * 32 - 3, i * 32 + 3, 0, 1.5, 0, 33, f['wall2'])
        F.box(0, L, 0, 2.5, 0, 2, f['slab'])
        return F.strip(f['wall'])
    if fam == 'lata':
        cs = [f['wall'], f['wall2'], '4c5a52', '6b5a3a', '51606b', '7a6a58']
        u = 0
        while u < L:                                                 # chapas onduladas remendadas
            w = rs.choice((10, 12, 16, 20)); c = cs[rs.randint(0, len(cs))]
            z0 = 0
            while z0 < 32:
                h = rs.choice((12, 16, 20)); c2 = cs[rs.randint(0, len(cs))] if rs.rand() < 0.45 else c
                F.box(u, min(L, u + w), -8, rs.choice((-1, -0.5, 0)), z0, min(33, z0 + h), c2)
                z0 += h
            u += w
        F.put((F.d >= -1.5) & ((F.u % 4) < 1.3) & (F.v.m != 0), None)
        for i in range(NX):
            if rs.rand() < 0.8:
                u0 = i * 32 + rs.randint(4, 14); w = rs.choice((9, 12))
                F.box(u0 - 1, u0 + w + 1, -2, 0.8, 8, 23, f['frame'])
                F.box(u0, u0 + w, -2, 1, 9, 22, None)
                _glass(F, u0, u0 + w, 9, 22, fam, rs.rand() < f['lit_p'] + 0.15, rs)
                F.box(u0 + w / 2 - 0.5, u0 + w / 2 + 0.5, -1.5, 0.5, 9, 22, f['frame'])
                if rs.rand() < 0.4:                                  # toldo de lona
                    F.box(u0 - 2, u0 + w + 2, 0, 5, 23, 24.5, ('2f6f8f', 'a33a3a', '3f7a4a')[rs.randint(0, 3)])
            if rs.rand() < 0.35:
                _ac(F, i * 32 + 21, 4, 8)
        F.box(0, L, -1, 1.2, 0, 2, '4a4642')
        for t in range(rs.randint(1, 3)):                            # canos
            uu = rs.randint(2, L - 4); F.box(uu, uu + 2, 0, 2, 0, 33, '8a5a3a')
        return F.strip(f['wall'])
    if fam == 'porto':
        F.put((F.d >= -0.8) & ((F.v.z % 4) < 1.4) & (F.v.m != 0), None)          # chapa com nervura horizontal
        for i in range(NX):
            if (i + floor) % 2 == 0:
                u0 = i * 32 + 4
                F.box(u0 - 1, u0 + 25, -3, 0.6, 16, 27, f['frame'])
                F.box(u0, u0 + 24, -3, 1, 17, 26, None)
                _glass(F, u0, u0 + 24, 17, 26, fam, rs.rand() < f['lit_p'] + 0.1, rs)
                for j in range(1, 4):
                    F.box(u0 + j * 6 - 0.5, u0 + j * 6 + 0.5, -2, 0, 17, 26, f['frame'])
            F.box(i * 32, i * 32 + 3, 0, 1.4, 0, 33, f['wall2'])
        F.box(0, L, 0, 1.2, 0, 2, f['slab'])
        return F.strip(f['wall'])
    if fam == 'chuva':
        for i in range(NX * 4):                                      # nervuras do zigurate
            F.box(i * 8, i * 8 + 3, 0, 2.2 if i % 4 else 3.6, 0, 33, f['wall2'] if i % 4 else f['slab'])
        for i in range(NX * 4):
            if rs.rand() < 0.75:
                z0 = rs.choice((5, 12)); h = rs.choice((10, 14))
                F.box(i * 8 + 3.6, i * 8 + 7.4, -2, 0, z0, z0 + h, None)
                _glass(F, i * 8 + 3.6, i * 8 + 7.4, z0, z0 + h, fam, rs.rand() < f['lit_p'] + 0.12, rs)
        F.box(0, L, 0, 3, 0, 2.5, f['slab']); F.box(0, L, 0, 2.4, 28.5, 30.5, lum(_c(fam, 'wall'), 0.7))
        if floor == 2:
            F.box(0, L, 3, 3.6, 0.8, 1.6, F.mat(NEON['laranja'], 0.7))
        return F.strip(f['wall'])
    # urbano e tijolo: parede com janelas em ritmo, peitoril, condensadora, cano e letreiro
    if fam == 'tijolo':
        for z in range(0, 33, 3):                                    # fiadas
            F.box(0, L, -0.6, 0, z, z + 0.6, None)
            F.box(0, L, -1.2, -0.6, z, z + 0.6, lum(_c(fam, 'wall'), 0.6))
        F.put((F.d >= -0.6) & (F.d < 0) & (((F.u + 4 * (np.floor(F.v.z / 3) % 2)) % 8) < 0.6) & (F.v.m != 0), F.mat(lum(_c(fam, 'wall'), 0.62)))
    else:
        for i in range(NX):                                          # juntas do concreto
            F.box(i * 32 + 15.6, i * 32 + 16.2, -0.6, 0, 2, 33, None)
    for i in range(NX * 2):
        u0 = i * 16 + 3
        lit = rs.rand() < f['lit_p']
        F.box(u0 - 1, u0 + 11, -2.5, 0.7, 9, 25, f['frame'])
        F.box(u0, u0 + 10, -2.5, 1, 10, 24, None)
        _glass(F, u0, u0 + 10, 10, 24, fam, lit, rs)
        F.box(u0 + 4.6, u0 + 5.4, -1.5, 0.2, 10, 24, f['frame'])
        F.box(u0 - 1.5, u0 + 11.5, 0, 2, 8, 9.4, f['slab'])          # peitoril
        k = rs.randint(0, 9)
        if k == 0:
            _ac(F, u0 + 1, 2.2, 9)
        elif k == 1:
            for j in range(3):
                F.box(u0 + j * 3.4, u0 + j * 3.4 + 2.6, 0, 2.6, 9.4, 11.5 + j % 2, '3b8a48')
    F.box(0, L, 0, 2, 0, 2.2, f['slab'])
    F.box(0, L, 0, 1, 30, 31.5, f['wall2'])
    uu = 32 * rs.randint(0, NX) + 14.5
    F.box(uu, uu + 1.8, 0, 2, 0, 33, '6f5a4a' if fam == 'tijolo' else '8d93a1')
    if floor in (1, 3):
        _neon_blade(F, 32 * ((floor * 2) % NX) + 30, 4, 28, f['neon'] if floor == 1 else 'ciano')
    if fam == 'tijolo':                                              # escada de incêndio
        b = 32 * ((floor + 1) % NX)
        F.box(b + 2, b + 26, 2, 6.5, 2.4, 3.4, '2b2d36')
        for j in range(0, 25, 4):
            F.box(b + 2 + j, b + 2.8 + j, 6, 6.6, 3.4, 9, '3b3e4a')
        F.box(b + 2, b + 26, 6, 6.6, 8.6, 9.4, '4a4e5c')
    return F.strip(f['wall'])


def upper_pz(fam, axis):
    """as 4 faixas (patternZ = z % 4) de um andar de cima, na ordem do dat."""
    return [im for z in range(NZ) for im in upper(fam, axis, z)]


def base(fam, axis, kind='loja'):
    """térreo: 'loja' = vitrine, porta de enrolar e pôster em sequência; 'lisa' = parede de serviço."""
    f = FAM[fam]
    rs = np.random.RandomState(77 + 13 * sorted(FAM).index(fam) + (5 if axis == 'y' else 0) + (100 if kind == 'lisa' else 0))
    F = Face(axis, NX)
    L = 32 * NX
    F.box(0, L, -8, 0, 0, 33, f['wall'])
    F.box(0, L, 0, 1.2, 0, 4, lum(_c(fam, 'wall'), 0.6))             # rodapé
    F.box(0, L, 0, 2.2, 28, 31, f['slab'])                           # marquise
    if fam == 'vila':                                                # portas-janela do salão, com buxos podados entre elas
        _arcos(F, fam, rs, 1, 16, 8, False)
        for i in range(NX):
            a = i * 32 + 2.5; F.box(a - 2.5, a + 2.5, 2.4, 7, 0, 5, '8c5a3a'); F.put((F.u - a) ** 2 + (F.d - 4.6) ** 2 + (F.v.z - 9) ** 2 < 17, F.mat('2f6a38')); F.put((F.u - a) ** 2 + (F.d - 4.6) ** 2 + (F.v.z - 15) ** 2 < 8, F.mat('3f8a46'))
        F.box(0, L, 2.2, 2.8, 29, 30, F.mat(NEON[f['neon']], .9)); return F.strip(f['wall'])
    seq = ('vit', 'vit', 'rolo', 'cartaz') if kind == 'loja' else ('liso', 'grade', 'liso', 'cano')
    if fam in ('corp', 'mx') and kind == 'loja':
        seq = ('vidro', 'vidro', 'vidro', 'vidro')
    if fam == 'mx' and kind == 'lisa':
        seq = ('vidro', 'liso', 'vidro', 'liso')
    neon = NEON[f['neon']]
    for i, s in enumerate(seq):
        u0 = i * 32
        if s == 'vit':
            F.box(u0 + 2, u0 + 30, -4, 1.4, 4, 25, f['frame'])
            F.box(u0 + 3.5, u0 + 28.5, -4, 2, 5.5, 23.5, None)
            c = hexc(f['lit'] if i == 0 else f['lit2'])
            F.box(u0 + 3.5, u0 + 28.5, -5, -4, 5.5, 23.5, F.mat(lum(c, 0.86), 0.5))
            F.box(u0 + 3.5, u0 + 28.5, -4, -2, 5.5, 8, lum(c, 0.35))                       # balcão da vitrine
            for j in range(5):                                                               # mercadoria
                h = 3 + rs.randint(0, 5); cc = ('c74a5a', '3aa0c7', 'e0c050', '7a5ac7', '4ab070', 'd8d2c4')[rs.randint(0, 6)]
                F.box(u0 + 5 + j * 4.6, u0 + 8 + j * 4.6, -3.6, -2.4, 8, 8 + h, cc)
            F.box(u0 + 3.5, u0 + 28.5, 0.6, 1.2, 25, 27.4, F.mat(neon if i == 0 else NEON['ciano'], 1.0))   # testeira
        elif s == 'vidro':
            F.box(u0, u0 + 32, -3, 0.5, 4, 27, f['frame'])
            F.box(u0 + 1, u0 + 31, -3, 1, 5, 26, None)
            _glass(F, u0 + 1, u0 + 31, 5, 26, fam, i in (1, 2) and kind == 'loja', rs, d=-2)
            F.box(u0 + 15.5, u0 + 16.5, -2, 0, 5, 26, f['frame'])
            if fam == 'mx':
                F.box(u0, u0 + 32, 1.2, 1.7, 26.4, 27.2, F.mat(NEON['verde'], 0.9))
            else:
                F.box(u0, u0 + 32, 2.2, 2.8, 29, 30, F.mat(neon, 0.9))
        elif s == 'rolo':
            F.box(u0 + 2, u0 + 30, 0, 1, 0, 27, f['frame'])
            F.box(u0 + 4, u0 + 28, -1, 1.2, 0, 25, '7c828f')
            F.put((F.u >= u0 + 4) & (F.u < u0 + 28) & (F.d >= 0.4) & (F.v.z < 25) & ((F.v.z % 2.5) < 0.9), F.mat('565b68'), True)
            g = NEON[('rosa', 'verde', 'ciano')[rs.randint(0, 3)]]                          # grafite
            F.put((F.d >= 0.4) & (F.d < 1.3) & (np.abs(F.v.z - 12 - 5 * np.sin((F.u - u0) / 3.2)) < 1.3) & (F.u > u0 + 6) & (F.u < u0 + 26), F.mat(lum(g, 0.8), 0, 0.1), True)
        elif s == 'cartaz':
            for j in range(2):
                a = u0 + 4 + j * 13
                c = (('c23a5a', 'f0d0a0'), ('2a6f9f', 'd8f0ff'))[j]
                F.box(a, a + 10, 0, 0.8, 8, 23, c[0])
                F.box(a + 2, a + 8, 0.8, 1.1, 15, 21, c[1]); F.box(a + 1.5, a + 8.5, 0.8, 1.1, 10, 11.5, c[1]); F.box(a + 1.5, a + 6, 0.8, 1.1, 12.5, 13.5, c[1])
        elif s == 'grade':
            F.box(u0 + 7, u0 + 25, 0, 1.4, 9, 21, '3a3d49')
            for t in np.arange(10, 21, 2):
                F.box(u0 + 8, u0 + 24, 1.4, 1.9, t, t + 0.9, '7a7f8d')
        elif s == 'cano':
            for j, (a, c) in enumerate(((8, '8a5a3a'), (13, '6d7482'), (19, '8d93a1'))):
                F.box(u0 + a, u0 + a + 2.4, 0, 2.4, 2 + j * 3, 28, c)
                F.box(u0 + a - 0.6, u0 + a + 3, 0, 3, 12 + j * 2, 13.6 + j * 2, lum(hexc(c), 0.7))
        else:
            F.box(u0 + 15.6, u0 + 16.2, -0.6, 0, 4, 28, None)
            if fam == 'tijolo':
                for z in range(4, 28, 3):
                    F.box(u0, u0 + 32, -0.6, 0, z, z + 0.6, None)
    if fam == 'lata' or fam == 'porto':
        F.put((F.d >= -0.6) & (F.d < 0) & ((F.u % 4) < 1.2) & (F.v.m == F.mat(f['wall'])), None)
    return F.strip(f['wall'])


def corner_piece(fam, piece, ground=False):
    """'corner' (quina SE: as duas faces à vista), 'pole' (NW), 'ne' (ponta leste da parede norte), 'sw' (ponta sul da oeste)."""
    f = FAM[fam]
    v = Vox(-1, 34, -1, 34, 33)                                               # 1 px a mais para trás: emenda sem fresta com o trecho vizinho
    w, w2, sl = f['wall'], f['wall2'], f['slab']
    if piece in ('corner', 'sw'):
        v.box(24, 32, -1, 32, 0, 33, w)
    if piece in ('corner', 'ne'):
        v.box(-1, 32, 24, 32, 0, 33, w)
    if piece == 'pole':
        v.box(24, 32, 24, 32, 0, 33, w)
    # pilastra da quina com filete; a laje dá a volta
    v.box(25, 33, 25, 33, 0, 33, w2)
    if piece in ('corner', 'sw'):
        v.box(32, 33.5, -1, 33, 0, 2.2, sl); v.box(32, 32.8, -1, 25, 30, 31.5, w2)
    if piece in ('corner', 'ne'):
        v.box(-1, 33, 32, 33.5, 0, 2.2, sl); v.box(-1, 25, 32, 32.8, 30, 31.5, w2)
    v.box(32, 33.5, 32, 33.5, 0, 2.2, sl)
    n = v.mat(NEON[f['neon']], 0.9)
    if piece == 'corner':
        v.box(33, 33.7, 28.5, 29.5, 2.5, 32, n)
        v.box(28.5, 29.5, 33, 33.7, 2.5, 32, n)
        if ground:
            v.box(-1, 33, 32, 34, 28, 31, sl); v.box(32, 34, -1, 33, 28, 31, sl)
    return render(v, 2, 2, outline=False)


def quina(fam, piece, tipo='f'):
    """quina sudoeste ('sw') ou nordeste ('ne') do prédio. A parede sobe na diagonal e deixava à mostra, nesse quadro, um triângulo do
    piso de dentro. Como cada andar recua um quadro no oeste e no norte, a fachada continua até a borda do quadro (é o plano inclinado que
    liga um andar ao outro, visto de topo) e a silhueta fecha reta. Um quadro só, com os mesmos padrões da fachada: emenda sem costura.
    tipo: 'f' andar de cima (4 posições x 4 andares), 'g' vitrine, 'l' parede de serviço (4 posições)."""
    ax = 'x' if piece == 'sw' else 'y'; f = FAM[fam]
    faixas = [upper(fam, ax, z) for z in range(NZ)] if tipo == 'f' else [base(fam, ax, 'loja' if tipo == 'g' else 'lisa')]
    pil, luz_, esc_ = lum(hexc(f['wall2']), 1.0), lum(hexc(f['wall2']), 1.28), lum(hexc(f['wall']), .55); out = []
    for fx in faixas:
        for i in range(NX):
            a, b = np.asarray(fx[i]), np.asarray(fx[(i + 1) % NX]); eu = a[32:, 32:].copy(); viz = b[32:, :32] if ax == 'x' else b[:32, 32:]
            t = np.where(eu[..., 3:] > 0, eu, viz); furo = t[..., 3] == 0; t[furo, :3] = hexc(f['wall']); t[..., 3] = 255
            q = t if ax == 'x' else t.transpose(1, 0, 2)                      # pilastra da borda: traço escuro, luz, corpo e sombra
            k = 1.0 if ax == 'x' else .74
            for c, cor in ((0, (12, 12, 20)), (1, lum(luz_, k)), (2, lum(pil, k)), (3, lum(pil, k)), (4, lum(esc_, k))): q[:, c, :3] = cor
            out.append(Image.fromarray((q if ax == 'x' else q.transpose(1, 0, 2)).copy(), 'RGBA'))
    return out


def quina_reta(fam):
    """pilastra da quina de torre que sobe reta (sem recuo): o quadro fica sem piso e o que está embaixo aparece por trás."""
    f = FAM[fam]; v = Vox(0, 34, 0, 34, 33); v.box(24, 33, 24, 33, 0, 33, f['wall2']); v.box(32, 33.6, 24, 33.6, 0, 2.2, f['slab']); v.box(24, 33.6, 32, 33.6, 0, 2.2, f['slab'])
    return render(v, 2, 2, outline=False)


def platibanda(piece, color='ciano', tone='4a4e5c'):
    """platibanda das bordas norte e oeste: encosta na borda de FORA do quadro (y 0..7 / x 0..7), no prumo da fachada. Peças: 'h' (norte),
    'v' (oeste), cantos 'nw' 'ne' 'sw' e as emendas de planta recortada 'c_nw' 'c_ne' 'c_sw' (só o pilarete)."""
    v = Vox(-2, 34, -2, 34, 16); H = 9; cap = lum(hexc(tone), 1.55); n = v.mat(NEON[color], 1.0)
    N, O, S_, L_ = (0, 32, 0, 7), (0, 7, 0, 32), (0, 32, 25, 32), (25, 32, 0, 32)
    seg = {'h': (N,), 'v': (O,), 'nw': (N, O), 'ne': (N, L_), 'sw': (O, S_)}.get(piece, ())
    post = {'nw': (0, 0), 'ne': (24, 0), 'sw': (0, 24), 'c_nw': (0, 0), 'c_ne': (24, 0), 'c_sw': (0, 24)}.get(piece)
    for q in seg: v.box(q[0], q[1], q[2], q[3], 0, H, tone); v.box(q[0], q[1], q[2], q[3], H, H + 1.5, cap)
    for q in seg:                                                             # o filete corre pela face que se vê
        if q in (N, S_): v.box(q[0] if post is None or q is S_ else 0, q[1], q[3], q[3] + .8, H - 3, H - 1.6, n)
        else: v.box(q[1], q[1] + .8, q[2], q[3], H - 3, H - 1.6, n)
    if post:
        a, b = post; v.box(a, a + 8, b, b + 8, 0, H + 3, tone); v.box(a, a + 8, b, b + 8, H + 3, H + 4, cap); v.box(a + 2, a + 6, b + 2, b + 6, H + 4, H + 5, n)
    return render(v, 2, 2, outline=False)


def parapet(piece, color='ciano', tone='4a4e5c'):
    """platibanda do telhado: mureta grossa de 9 px com chapa clara no topo, face interna em sombra e filete de neon
    por fora. É o que separa 'telhado' de 'chão' para quem olha da rua ao norte."""
    v = Vox(0, 34, 0, 34, 16)
    H = 9
    cap = lum(hexc(tone), 1.55)
    seg = []
    if piece in ('v', 'corner', 'sw'):
        seg.append((25, 32, 0, 32))
    if piece in ('h', 'corner', 'ne'):
        seg.append((0, 32, 25, 32))
    if piece == 'pole':
        seg.append((25, 32, 25, 32))
    for (a, b, c, d) in seg:
        v.box(a, b, c, d, 0, H, tone)
        v.box(a - 0.5, b + 0.5, c, d + (0.5 if d == 32 else 0), H, H + 1.5, cap)
    n = v.mat(NEON[color], 1.0)
    if piece in ('v', 'corner', 'sw'):
        v.box(32, 32.8, 0, 32, H - 3, H - 1.6, n)
    if piece in ('h', 'corner', 'ne'):
        v.box(0, 32, 32, 32.8, H - 3, H - 1.6, n)
    if piece in ('corner', 'pole', 'ne', 'sw'):
        v.box(24, 33, 24, 33, 0, H + 3, tone); v.box(24, 33, 24, 33, H + 3, H + 4, cap)
        v.box(26.5, 30.5, 26.5, 30.5, H + 4, H + 5, n)
    return render(v, 2, 2, outline=False)


# ------------------------------------------------------------------ paredes internas (norte, oeste e divisórias)
TOPO = '4d5362'         # topo de toda parede interna: visto da rua, a borda norte/oeste de qualquer prédio tem a mesma cor
INT = {
    'claro': dict(nome='parede', wall='aeb4c0', wall2='c3c9d4', trim='6f7685', base='4b505d', luz=None),
    'escuro': dict(nome='parede', wall='3b3f4e', wall2='474c5e', trim='23262f', base='1b1d25', luz='ciano'),
    'rosa': dict(nome='parede', wall='3d2b46', wall2='4a3456', trim='241a2b', base='1a1220', luz='rosa'),
    'metal': dict(nome='parede de metal', wall='5c6470', wall2='6b7482', trim='373c46', base='2b2f38', luz=None),
    'tijolo': dict(nome='parede de tijolo', wall='6a3a34', wall2='7a463e', trim='3b2320', base='2b1c1a', luz=None),
    'madeira': dict(nome='parede de madeira', wall='7a5436', wall2='8c6342', trim='4a3120', base='3a2618', luz=None),
    'azulejo': dict(nome='parede de azulejo', wall='8fb0b4', wall2='a6c6c9', trim='5a7d82', base='3d5a5f', luz=None),
    'papel': dict(nome='parede', wall='5a4a34', wall2='6b5940', trim='3a2f20', base='2c2318', luz='quente'),
    'mx': dict(nome='parede da simulacao', wall='1a2020', wall2='222b2a', trim='0c1010', base='080b0b', luz='verde'),
    'shoji': dict(nome='painel shoji', wall='d9cfb4', wall2='e6dec8', trim='4a3322', base='3a2618', luz=None),
}


def inner_wall(fam, axis, n=4):
    f = INT[fam]
    rs = np.random.RandomState(31 + sorted(INT).index(fam) + (9 if axis == 'y' else 0))
    F = Face(axis, n, out=4)
    L = 32 * n
    F.box(0, L, -8, 0, 0, 32, f['wall'])
    if fam == 'tijolo':
        for z in range(0, 32, 3):
            F.box(0, L, -0.6, 0, z, z + 0.6, None); F.box(0, L, -1.2, -0.6, z, z + 0.6, lum(hexc(f['wall']), 0.62))
        F.put((F.d >= -0.6) & (F.d < 0) & (((F.u + 4 * (np.floor(F.v.z / 3) % 2)) % 8) < 0.6) & (F.v.m != 0), F.mat(lum(hexc(f['wall']), 0.66)))
    elif fam == 'azulejo':
        F.put((F.d >= -0.6) & (((F.u % 6) < 0.6) | ((F.v.z % 6) < 0.6)) & (F.v.m != 0), F.mat(f['trim']))
    elif fam == 'madeira':
        F.put((F.d >= -0.6) & ((F.u % 8) < 0.8) & (F.v.m != 0), F.mat(f['trim']))
    elif fam == 'shoji':
        F.put((F.d >= -0.6) & (((F.u % 16) < 1.4) | ((F.v.z % 10) < 1.0)) & (F.v.m != 0), F.mat(f['trim']))
    elif fam == 'metal':
        for i in range(n * 2):
            F.box(i * 16 + 1, i * 16 + 15, 0, 0.7, 6, 27, f['wall2'])
            for (a, z) in ((2.2, 7.2), (13, 7.2), (2.2, 25.2), (13, 25.2)):
                F.box(i * 16 + a, i * 16 + a + 0.8, 0.7, 1.1, z, z + 0.8, f['trim'])
    else:
        for i in range(n):
            F.box(i * 32 + 1, i * 32 + 31, 0, 0.6, 8, 26, f['wall2'])
    F.box(0, L, 0, 1.2, 0, 4, f['base'])
    F.box(0, L, 0, 1.0, 28.5, 31, f['trim'])
    if f['luz']:
        F.box(0, L, 1.0, 1.7, 27.2, 28.2, F.mat(NEON[f['luz']], 0.9))
    F.box(0, L, -8, 1, 31, 32, TOPO)
    return F.strip()


def inner_piece(fam, piece):
    f = INT[fam]
    v = Vox(0, 34, 0, 34, 32)
    if piece in ('corner', 'sw'):
        v.box(24, 32, 0, 32, 0, 32, f['wall']); v.box(32, 33, 0, 32, 0, 4, f['base']); v.box(32, 32.8, 0, 32, 28.5, 31, f['trim'])
    if piece in ('corner', 'ne'):
        v.box(0, 32, 24, 32, 0, 32, f['wall']); v.box(0, 32, 32, 33, 0, 4, f['base']); v.box(0, 32, 32, 32.8, 28.5, 31, f['trim'])
    v.box(24, 32.5, 24, 32.5, 0, 32, f['trim'])
    v.box(24, 32.5, 24, 32.5, 31, 32, TOPO)
    for (a, b, c, d) in (((0, 24, 24, 32),) if piece in ('corner', 'ne') else ()) + (((24, 32, 0, 24),) if piece in ('corner', 'sw') else ()):
        v.box(a, b, c, d, 31, 32, TOPO)
    return render(v, 2, 2, outline=False)


# ------------------------------------------------------------------ portas (sempre abertas: o jogador passa)
def door(axis, kind='vidro', color='ciano', wall='353c54'):
    """vão com batente iluminado. 'vidro' = folhas recolhidas; 'noren' = cortina curta; 'aco' = comporta; 'neon' = arco."""
    F = Face(axis, 1, out=5)
    n = F.mat(NEON[color], 1.0)
    F.box(0, 32, -8, 0, 24, 33, wall)
    F.box(0, 4, -8, 0, 0, 24, wall); F.box(28, 32, -8, 0, 0, 24, wall)
    F.box(3, 4.5, -7, 1, 0, 25, '8d95a8'); F.box(27.5, 29, -7, 1, 0, 25, '8d95a8'); F.box(3, 29, -7, 1, 24, 25.6, '8d95a8')
    F.box(3, 29, 1, 1.7, 25.8, 27.4, n)
    if kind == 'vidro':
        F.box(4.5, 9, -4, -3, 0, 24, '4f86a8'); F.box(23, 27.5, -4, -3, 0, 24, '4f86a8')
        F.box(8.4, 9, -4.2, -2.8, 0, 24, 'c9d3e2'); F.box(23, 23.6, -4.2, -2.8, 0, 24, 'c9d3e2')
    elif kind == 'noren':
        for i in range(4):
            F.box(5 + i * 5.8, 10.2 + i * 5.8, -1, 0, 13 + (i % 2), 24, ('a3283a', '8d2132')[i % 2])
            F.box(6.8 + i * 5.8, 8.4 + i * 5.8, 0, 0.4, 17, 20, 'f0e2c4')
    elif kind == 'aco':
        F.box(4.5, 7.5, -6, -1, 0, 24, '6d7482'); F.box(24.5, 27.5, -6, -1, 0, 24, '6d7482')
        F.put((F.d >= -1.6) & (F.d < -0.9) & (((F.u + F.v.z) % 6) < 3) & (F.v.z < 24) & ((F.u < 7.5) & (F.u > 4.5) | (F.u > 24.5) & (F.u < 27.5)), F.mat('d8a52a'), True)
    elif kind == 'neon':
        F.box(4.5, 5.3, 0.6, 1.4, 0, 24, n); F.box(26.7, 27.5, 0.6, 1.4, 0, 24, n)
    return F.strip()[0]


PORTA = {'corp': ('vidro', 'ciano'), 'urbano': ('neon', 'rosa'), 'mega': ('aco', 'laranja'), 'tijolo': ('noren', 'vermelho'),
         'chuva': ('vidro', 'amarelo'), 'lata': ('aco', 'verde'), 'porto': ('aco', 'ciano'), 'mx': ('vidro', 'verde'), 'vila': ('noren', 'quente')}
PORTA_INT = {'claro': ('vidro', 'branco'), 'escuro': ('vidro', 'ciano'), 'rosa': ('neon', 'rosa'), 'metal': ('aco', 'laranja'),
             'tijolo': ('noren', 'quente'), 'madeira': ('noren', 'quente'), 'azulejo': ('vidro', 'branco'), 'papel': ('noren', 'quente'),
             'mx': ('vidro', 'verde'), 'shoji': ('noren', 'quente')}
LUZ = {'ciano': 35, 'rosa': 184, 'verde': 30, 'amarelo': 210, 'vermelho': 180, 'roxo': 149, 'laranja': 198, 'branco': 215, 'azul': 17, 'quente': 206}


if __name__ == '__main__':
    import sys, time
    from PIL import Image
    t = time.time()
    fams = sys.argv[2:] or list(FAM)
    W, H, NF = 9, 7, 5
    sh = Image.new('RGBA', (len(fams[:4]) * (W + 3) * 32, ((len(fams) + 3) // 4) * (H + 5) * 32), (58, 62, 72, 255))
    for k, fam in enumerate(fams):
        ups = {a: [upper(fam, a, i) for i in range(NZ)] for a in 'xy'}
        bs = {a: base(fam, a) for a in 'xy'}
        cor = corner_piece(fam, 'corner'); corg = corner_piece(fam, 'corner', True)
        ox, oy = (k % 4) * (W + 3) * 32 + 64, (k // 4) * (H + 5) * 32 + 64

        def at(im, x, y, l):
            sh.alpha_composite(im, (max(0, ox + (x - l) * 32 - 32), max(0, oy + (y - l) * 32 - 32)))
        for l in range(NF):
            for y in range(l, H + 1):
                if y == H:
                    for x in range(l, W):
                        at(bs['x'][x % 4] if l == 0 else ups['x'][l % NZ][x % 4], x, y, l)
                    at(corg if l == 0 else cor, W, y, l)
                else:
                    if y > l:
                        at(bs['y'][y % 4] if l == 0 else ups['y'][l % NZ][y % 4], W, y, l)
        for y in range(NF, H + 1):
            for x in range(NF, W + 1):
                sh.paste((70, 74, 84, 255), (ox + (x - NF) * 32, oy + (y - NF) * 32, ox + (x - NF) * 32 + 32, oy + (y - NF) * 32 + 32))
        P = {p: parapet(p, FAM[fam]['neon']) for p in ('h', 'v', 'corner', 'pole', 'ne', 'sw')}
        l = NF
        at(P['pole'], NF, NF, l)
        for x in range(NF + 1, W):
            at(P['h'], x, NF, l)
        at(P['ne'], W, NF, l)
        for y in range(NF + 1, H):
            at(P['v'], NF, y, l); at(P['v'], W, y, l)
        at(P['sw'], NF, H, l)
        for x in range(NF + 1, W):
            at(P['h'], x, H, l)
        at(P['corner'], W, H, l)
    sh.convert('RGB').save(sys.argv[1]); print(sh.size, round(time.time() - t, 1), 's')
