"""Pisos da v12: texturas de 128x128 px (padrão 4x4 quadros no dat), que se repetem sem emenda e sem xadrez.

tex(nome) -> matriz float 128x128x3. VAR = chaves com variantes de sombra de contato (_n, _w, _nw), usadas no quadro
que encosta numa parede ao norte e/ou a oeste (citykit.finalize escolhe sozinho)."""
import numpy as np
from scipy.ndimage import gaussian_filter
from vox9 import tilenoise, hexc, NEON, to_img, wall_shadow

S = 128
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
GRANDE = {'asfalto', 'pedra'}          # têm reflexo e poça: textura de 256 px (8x8 quadros), para o desenho não se repetir a olho


class lado:
    """with lado(256): as funções deste módulo desenham em 256 x 256 px."""
    def __init__(self, n): self.n = n
    def __enter__(self): self.v = S; _tamanho(self.n)
    def __exit__(self, *a): _tamanho(self.v)


def _tamanho(n):
    global S, yy, xx
    S = n; yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)


def padrao(nome):
    """quadros por lado da textura (px e py do dat)."""
    return 8 if nome in GRANDE else 4


def flat(c):
    return np.zeros((S, S, 3), np.float32) + np.array(hexc(c) if isinstance(c, str) else c, np.float32)


def add(a, n, k):
    a += ((n - 0.5) * 2 * k)[..., None]
    return a


def fine(a, k, seed):
    a += (np.random.RandomState(seed).randn(S, S).astype(np.float32) * k)[..., None]
    return a


def blend(a, m, c, k=1.0):
    m = np.clip(m, 0, 1)[..., None] * k
    return a * (1 - m) + np.array(hexc(c) if isinstance(c, str) else c, np.float32) * m


def slab_tone(w, h, seed, k, off=0):
    """tom sorteado por placa de w x h (fileiras alternadas deslocadas off px)."""
    r = np.floor(yy / h).astype(int); cx = np.floor(((xx + r * off) % S) / w).astype(int)
    t = np.random.RandomState(seed).randn(64, 64)
    return (t[r % 64, cx % 64] * k).astype(np.float32)


def joints(a, w, h, dark=0.62, light=1.16, off=0, t=1):
    """junta escura com o filete claro logo abaixo/à direita (bisel)."""
    r = np.floor(yy / h).astype(int); x = (xx + r * off) % w; y = yy % h
    j = (x < t) | (y < t); l = ((x >= t) & (x < t + 1) | (y >= t) & (y < t + 1)) & ~j
    a[j] *= dark; a[l] *= light
    return a


def smears(a, seed, n, k, cols=('ciano', 'rosa', 'quente', 'roxo'), length=30, mask=None):
    """reflexos de letreiro no piso molhado: borrões verticais de neon."""
    rs = np.random.RandomState(seed)
    acc = np.zeros((S, S, 3), np.float32)
    for i in range(n):
        c = np.array(NEON[cols[i % len(cols)]], np.float32)
        x0, y0, w, h = rs.randint(0, S), rs.randint(0, S), rs.randint(2, 6), rs.randint(length // 2, length)
        dx = np.minimum(np.abs(xx - x0), S - np.abs(xx - x0)); dy = (yy - y0) % S
        m = np.exp(-(dx / w) ** 2) * np.clip(1 - dy / h, 0, 1) * (dy < h)
        m *= 0.55 + 0.45 * (np.sin(yy * 1.9 + rs.rand() * 6 + xx * 0.4) > -0.2)
        acc += c * m[..., None]
    if mask is not None:
        acc *= mask[..., None]
    return a + acc * k


def asfalto(seed=3):
    a = flat((35, 37, 46))
    a = add(a, tilenoise(S, 9, seed), 5); a = fine(a, 2.6, seed + 1)
    g = np.random.RandomState(seed + 2).rand(S, S)
    a[g > 0.985] += 16; a[g < 0.02] -= 9
    wet = np.clip((tilenoise(S, 12, seed + 5) - 0.56) * 7, 0, 1)
    a = blend(a, wet, (22, 25, 36), 0.65)
    a = smears(a, seed + 7, 6 * (S // 128) ** 2, 0.32, mask=0.12 + 0.88 * wet)
    c = np.abs(tilenoise(S, 7, seed + 9) - 0.5) < 0.006                      # trincas
    a[c & (tilenoise(S, 20, seed + 4) > 0.55)] *= 0.6
    return a


def calcada(seed=11):
    a = flat((88, 92, 105))
    a += slab_tone(32, 32, seed, 3.2)[..., None]
    a = add(a, tilenoise(S, 10, seed), 6); a = fine(a, 1.8, seed + 1)
    a = joints(a, 32, 32, 0.66, 1.12)
    st = np.clip((tilenoise(S, 6, seed + 3) - 0.72) * 6, 0, 1)
    a = blend(a, st, (62, 66, 78), 0.3)
    wet = np.clip((tilenoise(S, 11, seed + 6) - 0.66) * 7, 0, 1)
    a = blend(a, wet, (64, 70, 88), 0.3)
    return smears(a, seed + 8, 3, 0.10, mask=wet)


def granito(seed=21):
    a = flat((58, 62, 75))
    a += slab_tone(64, 64, seed, 3.0)[..., None]
    a = add(a, tilenoise(S, 14, seed), 5); a = fine(a, 2.8, seed + 1)
    a = joints(a, 64, 64, 0.55, 1.2)
    d = np.abs(((xx % 64) + (yy % 64)) - 64) < 0.8
    a[d] *= 0.86
    lx, ly = (xx + 32) % 64 - 32, (yy + 32) % 64 - 32
    dot = np.abs(lx - 0.5) + np.abs(ly - 0.5) < 3.2
    a[dot] = (150, 164, 186)
    return a


def led(seed=25, cor='ciano'):
    a = flat((30, 34, 47))
    a = add(a, tilenoise(S, 16, seed), 4); a = fine(a, 1.6, seed)
    a = joints(a, 32, 32, 0.7, 1.1)
    c = np.array(NEON[cor], np.float32)
    ln = np.zeros((S, S), np.float32)
    ln[63:65, :] = 1; ln[:, 63:65] = 1
    glow = gaussian_filter(ln, 3.2, mode='wrap')
    a = a + c * (glow * 0.85)[..., None]
    a[ln > 0] = c * 0.62 + 60
    return a


def placa(seed=31):
    a = flat((54, 74, 84))
    a += slab_tone(64, 32, seed, 2.6, off=32)[..., None]
    a = add(a, tilenoise(S, 18, seed), 5); a = fine(a, 1.3, seed)
    a = joints(a, 64, 32, 0.6, 1.2, off=32)
    r = ((xx + yy * 0.7) % 64) < 5
    a[r] += 5
    return a


def metal(seed=41):
    a = flat((74, 80, 94))
    a += slab_tone(32, 32, seed, 3.4)[..., None]
    a = add(a, tilenoise(S, 5, seed), 4); a = fine(a, 1.6, seed)
    q = (np.floor(xx / 32) + np.floor(yy / 32)) % 2 == 0
    tr = (((xx + yy) % 8 < 1.6) & (((xx - yy) % 16) < 7)) | (((xx - yy) % 8 < 1.6) & (((xx + yy) % 16) > 8))
    a[tr & q] += 9
    a = joints(a, 32, 32, 0.6, 1.18)
    rx, ry = xx % 32, yy % 32
    rv = ((np.abs(rx - 4) < 1) | (np.abs(rx - 28) < 1)) & ((np.abs(ry - 4) < 1) | (np.abs(ry - 28) < 1))
    a[rv] += 26
    return a


def grade(seed=43):
    a = flat((22, 24, 31))
    b = ((xx % 6) < 1.6) | ((yy % 6) < 1.6)
    a[b] = (92, 98, 112)
    a[((xx % 6) < 1) & ((yy % 6) < 1)] = (124, 131, 147)
    f = ((xx % 64) < 3) | ((yy % 64) < 3)
    a[f] = (70, 75, 88); a[((xx % 64) < 1) | ((yy % 64) < 1)] = (44, 48, 58)
    return fine(a, 2.0, seed)


def madeira(seed=51, c=(112, 74, 46)):
    a = flat(c)
    a += slab_tone(64, 8, seed, 7.0, off=24)[..., None]
    g = tilenoise(S, 1, seed)
    g = gaussian_filter(g, (0.4, 9), mode='wrap'); g = (g - g.min()) / (g.max() - g.min())
    a = add(a, g, 12)
    return joints(a, 64, 8, 0.6, 1.1, off=24)


def tatame(seed=53):
    a = flat((160, 150, 98))
    a[(xx % 2) < 1] *= 0.93
    a = add(a, tilenoise(S, 8, seed), 5); a = fine(a, 2, seed)
    r = np.floor(yy / 32).astype(int)
    x = (xx + r * 32) % 64; y = yy % 32
    b = (y < 2.5) | (y > 29.5)
    a[b] = (46, 58, 52); a[(x < 1)] *= 0.6
    return a


def azulejo(seed=55, c=(172, 190, 196)):
    a = flat(c)
    a += slab_tone(16, 16, seed, 3.0)[..., None]
    a = fine(a, 1.2, seed); a = add(a, tilenoise(S, 14, seed), 5)
    return joints(a, 16, 16, 0.76, 1.06)


def xadrez(seed=57):
    q = (np.floor(xx / 32) + np.floor(yy / 32)) % 2 == 0
    a = np.where(q[..., None], np.array((178, 176, 168), np.float32), np.array((38, 38, 42), np.float32))
    a = add(a, tilenoise(S, 7, seed), 9); a = fine(a, 2.0, seed)
    return joints(a, 32, 32, 0.8, 1.05)


def carpete(seed=61, c=(92, 28, 44), c2=(128, 52, 58)):
    a = flat(c)
    hx = np.abs(((xx + 16) % 32) - 16) + np.abs(((yy + 16) % 32) - 16)
    a[(hx > 13) & (hx < 15.5)] = c2
    a[hx < 4] = c2
    a[((xx + yy) % 2) < 1] *= 0.94
    return fine(a, 2.2, seed)


def concreto(seed=71, c=(100, 103, 112)):
    a = flat(c)
    a = add(a, tilenoise(S, 13, seed), 8); a = add(a, tilenoise(S, 4, seed + 1), 4); a = fine(a, 1.7, seed)
    a = joints(a, 64, 64, 0.7, 1.08)
    cr = np.abs(tilenoise(S, 8, seed + 3) - 0.5) < 0.004
    a[cr & (tilenoise(S, 18, seed + 5) > 0.5)] *= 0.72
    return a


def terra(seed=81):
    a = flat((74, 64, 54))
    a = add(a, tilenoise(S, 9, seed), 5); a = add(a, tilenoise(S, 2, seed + 1), 10); a = fine(a, 3, seed)
    rs = np.random.RandomState(seed + 2)
    for _ in range(90):                                                       # pedrisco e cacos
        x, y, r = rs.randint(0, S), rs.randint(0, S), rs.choice((1, 1, 2))
        k = rs.choice((26, 34, -22)); c = np.array((k, k, k + 4), np.float32)
        for dx in range(r):
            for dy in range(r):
                a[(y + dy) % S, (x + dx) % S] += c
        a[(y + r) % S, (x + 1) % S] -= 22
    st = np.clip((tilenoise(S, 8, seed + 6) - 0.68) * 6, 0, 1)
    return blend(a, st, (48, 44, 44), 0.18)


def pedra(seed=91):
    """paralelepípedo molhado das vielas."""
    a = flat((64, 66, 79))
    a += slab_tone(16, 8, seed, 6.5, off=8)[..., None]
    a = fine(a, 2.4, seed)
    a = joints(a, 16, 8, 0.52, 1.24, off=8)
    wet = np.clip((tilenoise(S, 10, seed + 3) - 0.5) * 6, 0, 1)
    a = blend(a, wet, (40, 44, 60), 0.5)
    return smears(a, seed + 4, 7 * (S // 128) ** 2, 0.32, mask=0.15 + 0.85 * wet, length=26)


def grama(seed=95):
    a = flat((40, 88, 56))
    a = add(a, tilenoise(S, 7, seed), 10); a = add(a, tilenoise(S, 1, seed + 1), 16); a = fine(a, 4, seed)
    g = np.random.RandomState(seed + 5).rand(S, S)
    a[g > 0.975] = (86, 150, 88); a[g < 0.02] = (22, 56, 38)
    return a


def brita(seed=101):
    """cobertura de brita: o telhado nunca usa a textura do chão."""
    a = flat((66, 66, 74))
    a = fine(a, 9, seed); a = add(a, tilenoise(S, 12, seed), 3)
    g = np.random.RandomState(seed + 1).rand(S, S)
    a[g > 0.965] += 30; a[g < 0.05] -= 20
    m = np.clip((tilenoise(S, 9, seed + 3) - 0.66) * 6, 0, 1)
    return blend(a, m, (44, 44, 54), 0.14)


def manta(seed=103):
    """manta asfáltica: rolos emendados na horizontal, remendos e poça."""
    a = flat((52, 53, 63))
    a = add(a, tilenoise(S, 10, seed), 6); a = fine(a, 2.0, seed)
    y = yy % 32
    a[y < 1] *= 0.6; a[(y >= 1) & (y < 3)] *= 1.18
    for (x, yv, w, h) in ((14, 38, 26, 18), (84, 70, 30, 20)):
        r = (xx >= x) & (xx < x + w) & (yy >= yv) & (yy < yv + h)
        a[r] *= 0.84
        e = r & ((xx < x + 1) | (yy < yv + 1) | (xx >= x + w - 1) | (yy >= yv + h - 1))
        a[e] *= 1.3
    wet = np.clip((tilenoise(S, 9, seed + 4) - 0.72) * 8, 0, 1)
    return smears(blend(a, wet, (34, 38, 56), 0.7), seed + 6, 4, 0.3, mask=wet)


def zinco(seed=105):
    """telha metálica de nervuras."""
    a = flat((84, 90, 104))
    x = xx % 8
    a[x < 1] *= 0.55; a[(x >= 1) & (x < 2)] *= 1.28; a[(x >= 6)] *= 0.88
    a[(yy % 64) < 1] *= 0.7
    r = np.clip((tilenoise(S, 7, seed) - 0.66) * 5, 0, 1)
    a = blend(a, r, (112, 74, 54), 0.5)
    return fine(a, 2, seed)


def mxgrid(seed=111):
    a = flat((22, 27, 27))
    a = add(a, tilenoise(S, 16, seed), 3); a = fine(a, 1.4, seed)
    ln = ((xx % 32) < 1) | ((yy % 32) < 1)
    m = ((xx % 128) < 1) | ((yy % 128) < 1)
    g = gaussian_filter(m.astype(np.float32), 3, mode='wrap')
    a += np.array((20, 120, 58), np.float32) * (g * 2.2)[..., None]
    a[ln] = (24, 74, 44); a[m] = (52, 190, 96)
    return a


def mxlaje(seed=113):
    a = flat((30, 34, 35))
    a = fine(a, 3.5, seed); a = add(a, tilenoise(S, 9, seed), 5)
    a = joints(a, 32, 32, 0.66, 1.1)
    a[((xx % 64) < 1) & ((yy % 4) < 2)] = (28, 96, 52)
    return a


def agua(frame=0, seed=121):
    """água escura do canal com reflexo de neon (4 quadros)."""
    t = frame * 2 * np.pi / 4
    n1, n2 = tilenoise(S, 6, seed), tilenoise(S, 6, seed + 1)
    w = np.sin((yy / S * 2 * np.pi * 9) + n1 * 9 + t) + 0.8 * np.sin((xx / S * 2 * np.pi * 3) + (yy / S * 2 * np.pi * 6) + n2 * 8 - t)
    a = flat((12, 30, 48))
    a += (w * 4.5)[..., None] * np.array((0.6, 1.0, 1.3), np.float32)
    a[w > 1.35] += np.array((16, 40, 54), np.float32)
    rs = np.random.RandomState(seed + 2)
    for i, c in enumerate(('ciano', 'rosa', 'roxo', 'quente', 'ciano', 'rosa')):
        x0, y0, l = rs.randint(0, S), rs.randint(0, S), rs.randint(30, 60)
        dx = np.abs(((xx + 2.6 * np.sin(yy * 0.55 + t + i) - x0 + S / 2) % S) - S / 2); dy = (yy - y0) % S
        m = (dx < 2.4) * np.clip(1 - dy / l, 0, 1) * (np.sin(yy * 1.3 + t * 2 + i) > -0.1)
        a += np.array(NEON[c], np.float32) * (m * 0.42)[..., None]
    return a


TEX = dict(asfalto=asfalto, calcada=calcada, granito=granito, led=led, placa=placa, metal=metal, grade=grade, madeira=madeira,
           madeira_clara=lambda: madeira(52, (146, 108, 70)), tatame=tatame, azulejo=azulejo, azulejo_verde=lambda: azulejo(56, (108, 146, 136)),
           xadrez=xadrez, carpete_vinho=carpete, carpete_azul=lambda: carpete(62, (30, 40, 78), (54, 74, 128)),
           carpete_cinza=lambda: carpete(63, (62, 64, 74), (74, 77, 89)), concreto=concreto,
           concreto_escuro=lambda: concreto(73, (66, 68, 78)), terra=terra, pedra=pedra, grama=grama, brita=brita, manta=manta,
           zinco=zinco, mxgrid=mxgrid, mxlaje=mxlaje)
NOME = dict(asfalto='asfalto', calcada='calcada', granito='piso de granito', led='piso de led', placa='piso polido', metal='chapa de metal',
            grade='grade de metal', madeira='assoalho', madeira_clara='assoalho', tatame='tatame', azulejo='azulejo', azulejo_verde='azulejo',
            xadrez='piso xadrez', carpete_vinho='carpete', carpete_azul='carpete', carpete_cinza='carpete', concreto='concreto',
            concreto_escuro='concreto', terra='terra batida', pedra='paralelepipedo', grama='grama sintetica', brita='brita', manta='manta asfaltica',
            zinco='telha de zinco', mxgrid='piso da simulacao', mxlaje='laje')
# variantes de luz de cada piso: contato com parede ao norte (n) e/ou a oeste (w) e a sombra que o prédio joga para
# leste (a luz vem de oeste): sa = quadro inteiro na sombra, sb = a sombra termina no meio do quadro
SUF = ('', '_n', '_w', '_nw', '_sa', '_sb', '_san', '_sbn')


def sombra(a, tipo, n=False, k=0.50):
    f = np.ones((S, S), np.float32)
    X, Y = xx % 32, yy % 32
    if tipo == 'a':
        f *= k
    elif tipo == 'b':
        f *= k + (1 - k) * np.clip((X - 13) / 7, 0, 1)
    f *= 1 - 0.40 * np.clip(1 - X / 7, 0, 1) ** 1.4                       # contato com a parede a oeste
    if n:
        f *= 1 - 0.52 * np.clip(1 - Y / 11, 0, 1) ** 1.4
    from vox9 import SHADOW_TINT
    return to_img(a * f[..., None] + SHADOW_TINT * (1 - f)[..., None] * 0.55)


def variante(a, suf):
    if suf in ('', '_n', '_w', '_nw'):
        return to_img(a) if not suf else wall_shadow(a, n='n' in suf, w='w' in suf)
    return sombra(a, suf[2], suf.endswith('n'))


def quadros(im):
    """imagem (128 ou 256 px) -> quadros na ordem do dat (py, px)."""
    return [im.crop((x * 32, y * 32, x * 32 + 32, y * 32 + 32)) for y in range(im.height // 32) for x in range(im.width // 32)]


def pat(nome, suf=''):
    with lado(32 * padrao(nome)):
        return quadros(variante(TEX[nome](), suf))


def pat_rua(kind):
    with lado(32 * padrao('asfalto')):
        return quadros(to_img(rua(kind)))


def pat_meiofio(edges, suf=''):
    return quadros(variante(meiofio(edges), suf))


def pat_bico(c):
    return quadros(to_img(bico(c)))


def pat_agua():
    return [q for f in range(4) for q in quadros(to_img(agua(f)))]


# ------------------------------------------------------------------ marcas de rua e meio-fio sobre as mesmas texturas
def rua(kind):
    """asfalto com a marca pintada em cada quadro: dash_h/dash_v (faixa), zebra_h/zebra_v, bueiro, linha de parada."""
    a = asfalto()
    X, Y = xx % 32, yy % 32
    wear = tilenoise(S, 2, 5) > 0.24
    if kind == 'dash_h':
        m = (np.abs(Y - 15.5) < 1.6) & (X > 5) & (X < 27)
        a[m & wear] = (212, 168, 58)
    elif kind == 'dash_v':
        m = (np.abs(X - 15.5) < 1.6) & (Y > 5) & (Y < 27)
        a[m & wear] = (212, 168, 58)
    elif kind in ('zebra_h', 'zebra_v'):
        q = Y if kind == 'zebra_h' else X
        m = ((q % 16) >= 4) & ((q % 16) < 12)
        a[m & wear] = a[m & wear] * 0.12 + np.array((188, 194, 206), np.float32)
    elif kind == 'manhole':
        d = np.hypot(X - 15.5, Y - 15.5)
        a[d < 10] = (58, 61, 72); a[(d < 10) & (d > 8.6)] = (92, 97, 110)
        a[(d < 8) & (((X + Y) % 5) < 1.5)] = (34, 36, 44)
        a[(d >= 10) & (d < 11)] *= 0.55
    elif kind.startswith('drain_'):
        s = kind[-1]
        q, p = (Y, X) if s in 'NS' else (X, Y)
        near = q < 6 if s in 'NW' else q > 25
        m = near & (p > 6) & (p < 26)
        a[m] = (20, 22, 28); a[m & ((p % 4) < 1.4)] = (84, 89, 102)
    elif kind.startswith('vaga_'):                                            # baia: linha branca do lado da pista (a letra diz onde ela está)
        s = kind[-1]; q = Y if s in 'NS' else X
        m = (q < 2.6) if s in 'NW' else (q > 28.4)
        a[m & wear] = a[m & wear] * 0.15 + np.array((176, 182, 194), np.float32)
    return a


def meiofio(edges, seed=11):
    """calçada com guia clara nos lados que dão para a rua ('N', 'SE'...)."""
    a = calcada(seed)
    X, Y = xx % 32, yy % 32
    for s in edges:
        q = {'N': Y, 'S': 31 - Y, 'W': X, 'E': 31 - X}[s]
        a[q < 5] = a[q < 5] * 0.35 + np.array((108, 113, 126), np.float32)
        a[q < 1] *= 0.62 if s in 'NW' else 0.8
        a[(q >= 4) & (q < 5)] *= 0.72
        j = (q < 5) & (((X if s in 'NS' else Y) % 16) < 1)
        a[j] *= 0.7
    return a


def bico(c, seed=11):
    """quina interna da guia (só o canto encosta na rua)."""
    a = calcada(seed)
    X, Y = xx % 32, yy % 32
    m = ((Y if 'N' in c else 31 - Y) < 5) & ((X if 'W' in c else 31 - X) < 5)
    a[m] = a[m] * 0.35 + np.array((108, 113, 126), np.float32)
    return a


if __name__ == '__main__':
    import sys
    from PIL import Image, ImageDraw
    ks = list(TEX) + ['agua', 'dash_h', 'zebra_v', 'manhole', 'drain_N', 'meiofio']
    cols = 8; sh = Image.new('RGB', (cols * 140, ((len(ks) + cols - 1) // cols) * 154), (20, 20, 20)); d = ImageDraw.Draw(sh)
    for i, k in enumerate(ks):
        a = TEX[k]() if k in TEX else agua() if k == 'agua' else meiofio('SE') if k == 'meiofio' else rua(k)
        x, y = (i % cols) * 140, (i // cols) * 154
        sh.paste((wall_shadow(a, True, False) if k == 'metal' else to_img(a)).convert('RGB'), (x, y + 12)); d.text((x + 2, y), k, fill=(255, 255, 0))
    sh.save(sys.argv[1]); print(sh.size)
