"""rua, letreiros e telões, peças suspensas, telhados, porto, sprawl, escadas."""
import numpy as np
from PIL import Image, ImageDraw
from objetos import _reg_unid, _add, GRUPO, ob, linha, troca, D, NEON, lum, mixc, hexc, MAD, MADC, MADE, MET, ACO, CRO, PRE, GRA, BRA, CREME, CONC, FER, OURO, VID, TELA, VERDE, FOLHA, TERRA, COURO

esc = lambda c, k: lum(hexc(c) if isinstance(c, str) else c, k)

# ================================================================== mobiliário de rua (arte nova nas chaves antigas)
@troca('streetlight', h=64, ext=8)
def _(q): q.c(25, 25, 3, 0, 3, PRE); q.c(25, 25, 1.7, 3, 54, '#39414f'); q.path([(25, 25, 54), (24, 25, 59), (17, 25, 61), (8, 25, 60)], 1.4, '#39414f'); q.b(4, 15, 23, 27, 57.5, 59.5, PRE); q.b(5, 14, 23.6, 26.4, 56.5, 58, 'branco'); q.b(24, 27, 26, 27.4, 14, 20, 'ciano')
@troca('bench', h=20)
def _(q): [q.b(x, x + 3, 10, 25, 0, 8, '#4a4e59') for x in (5, 24)]; [q.b(2, 30, y, y + 3.4, 8, 10, MADC) for y in (10, 14.5, 19, 23)]; q.b(2, 30, 8, 9.6, 11, 18, MADC); q.b(3, 29, 25.8, 26.6, 5, 6.2, 'ciano')
@troca('trash_bin', h=26)
def _(q): q.c(16, 18, 7, 0, 18, '#3f5560'); q.c(16, 18, 7.6, 16, 19, PRE); q.c(16, 18, 4.4, 18.5, 19.5, '#0c0d12'); q.b(13, 19, 24.4, 25.6, 7, 12, 'verde')
@troca('hydrant', h=26)
def _(q): q.c(16, 18, 5.4, 0, 2, PRE); q.c(16, 18, 4, 2, 14, '#c2302c'); q.e(16, 18, 14, 4.4, '#d23a34'); q.c(16, 18, 1.4, 17, 20, OURO); q.t((9, 18, 9), (23, 18, 9), 2, '#a82824'); q.t((16, 21, 8), (16, 24.6, 8), 2.2, OURO)
@troca('planter', h=44, ext=8, suave=.6)
def _(q):
    q.b(5, 27, 6, 28, 0, 11, '#6d717c'); q.b(6.5, 25.5, 7.5, 26.5, 10, 11.4, TERRA); q.b(5, 27, 28, 28.8, 8, 9.4, 'ciano'); q.c(16, 17, 1.6, 11, 22, MADE); folhagem(q, tufos(16, 17, 30, 12, 9, 7), FOLHAS, 4, .7, 1.2)
for c in ('ciano', 'rosa'):
    @troca('bollard_' + c, h=22)
    def _(q, c=c): q.c(16, 18, 4, 0, 13, '#4b505c'); q.c(16, 18, 4.2, 9, 11.4, c); q.e(16, 18, 13, 4, '#5d626f', 2)
def semaforo(q, f, k):
    q.c(25, 25, 2.4, 0, 2, PRE); q.c(25, 25, 1.4, 2, 42, '#39414f'); q.b(20, 30, 21, 27, 26, 44, PRE); t = f if k == 'a' else (f + 6) % 12
    on = 0 if t < 5 else 1 if t < 6 else 2
    for i, (c, z) in enumerate((('verde', 28), ('amarelo', 33.6), ('vermelho', 39.2))): q.b(22.6, 27.4, 27, 28.4, z, z + 4, c if i == on else esc('#%02x%02x%02x' % NEON[c], .22))
for k in 'ab':
    troca('tlight_' + k, h=48, fases=12, ext=8)(lambda q, f, k=k: semaforo(q, f, k))
@troca('phone', h=52, ext=6)
def _(q):
    q.b(5, 27, 4, 26, 0, 2, PRE); q.b(5, 27, 4, 26, 40, 45, '#23563f'); [q.b(x, x + 2, y, y + 2, 2, 40, '#23563f') for x in (5, 25) for y in (4, 24)]; q.b(7, 25, 5, 6, 2, 40, VID); q.b(5.4, 6.4, 6, 24, 2, 40, VID)
    q.b(11, 21, 6, 11, 16, 30, PRE); q.b(12, 14, 11, 13, 18, 28, GRA); q.b(16, 20, 11, 11.8, 22, 28, 'verde'); q.b(7, 25, 26, 27, 41, 44, 'verde'); q.texto('PHONE', 0, 27.6, 41, 8, PRE, 0, 'consolab.ttf', centro=16)
for c, t in (('ciano', '飲料'), ('rosa', '玩具'), ('amarelo', '食品')):
    @troca('vending_' + c, h=44, ext=6)
    def _(q, c=c, t=t):
        q.b(4, 28, 4, 22, 0, 38, esc('#%02x%02x%02x' % NEON[c], .42)); q.b(5.5, 20, 22, 22.8, 12, 30, '#101820'); q.b(5.5, 20, 22, 22.8, 9.6, 11, c); rs = np.random.RandomState(len(c))
        for z in (13, 18.6, 24.2): [q.b(x, x + 2.4, 22.6, 23.4, z, z + 4, ('vermelho', 'verde', 'azul', 'amarelo', 'branco')[rs.randint(5)]) for x in (6.4, 9.6, 12.8, 16)]
        q.b(22, 26, 22, 22.8, 16, 28, GRA); q.b(22.8, 25.2, 22.8, 23.4, 24, 27, 'verde'); q.b(6, 26, 22, 22.8, 3, 8, PRE); q.b(5, 27, 22, 23, 31, 37.4, c); q.texto(t, 0, 23.8, 31.6, 6 if False else 8, PRE, 0, centro=16)
@troca('terminal', h=36, fases=3)
def _(q, f): q.b(9, 23, 6, 16, 0, 28, '#31455c'); q.b(8, 24, 5, 17, 28, 31, GRA); q.tela(10, 22, 17.4, 16, 27, 'verde', 70 + f, tipo='texto'); q.b(9, 23, 16, 21, 11, 13, ACO); q.b(11, 21, 17, 20, 13, 13.6, PRE); q.b(9, 23, 16, 16.8, 1, 3, 'verde')
@troca('ramen_cart', h=48, ext=8)
def _(q):
    q.b(3, 29, 7, 25, 6, 18, MAD); q.b(2, 30, 6, 27, 18, 20, MADC); [q.t((x, 25.4, 5), (x, 27, 5), 5, PRE) for x in (8, 24)]; [q.c(x, y, .9, 20, 38, MADE) for x in (4, 28) for y in (8, 24)]; q.c(11, 14, 4.4, 20, 26, MET); q.c(11, 14, 3.6, 25, 26.4, '#d9913a'); [q.c(x, 19, 2.4, 20, 22, BRA) for x in (19, 24)]
    v = q.v; q.put((v.z > 38 - (v.y - 16) * .25) & (v.z < 41 - (v.y - 16) * .25) & (v.x > 1) & (v.x < 31) & (v.y > 4) & (v.y < 28), '#a8302c'); q.b(3, 29, 25.6, 26.6, 9, 16, '#c23a34'); q.texto('麺', 0, 27.4, 8.6, 9, BRA, .6, centro=16); q.c(29, 28, 2.4, 27, 33, 'vermelho')
@troca('trash', h=20)
def _(q): q.e(12, 14, 4, 8, '#23252f', 7); q.e(21, 21, 4, 7, '#2c2f3b', 6); q.e(12, 14, 11, 2, '#2f3340'); q.e(21, 21, 10, 1.6, '#383c4a'); q.b(5, 12, 22, 28, 0, 5, '#8a6a45')
@troca('ar_cond', h=26)
def _(q): v = q.v; q.b(3, 29, 6, 26, 2, 19, '#aeb5c0'); q.b(4, 28, 7, 25, 0, 2, PRE); r = (v.x - 16) ** 2 + (v.y - 16) ** 2; q.put((r < 72) & (v.z >= 18) & (v.z < 19.6), GRA); q.put((r < 10) & (v.z >= 18) & (v.z < 20.4), ACO); [q.b(5, 27, 26, 26.7, z, z + 1, '#7c8593') for z in (5, 8, 11, 14)]
@troca('caixa_agua', h=48, ext=8, suave=.8)
def _(q):
    v = q.v; d = np.hypot(v.x - 16, v.y - 17); an = np.arctan2(v.y - 17, v.x - 16); [q.t((x, y, 0), (16 + (x - 16) * .8, 17 + (y - 17) * .8, 9), 1.3, FER) for x in (6, 26) for y in (7, 27)]; q.b(4, 28, 5, 29, 8, 10, MADE)
    q.put((d < 12.6) & (v.z >= 10) & (v.z < 25), '#8f6a45'); q.put((d < 12.8) & (v.z >= 10) & (v.z < 25) & ((an / .392) % 1 < .16), '#5e432b'); [q.r(16, 17, 13.2, 1, z, z + 1.3, ACO) for z in (12, 17.4, 22.6)]
    q.put((v.z >= 25) & (v.z < 36 - d * .78) & (d < 14), '#6f7b8c'); q.put((v.z >= 25) & (v.z < 36 - d * .78) & (d < 14) & ((an / .785) % 1 < .14), '#515b69'); q.e(16, 17, 36, 1.4, 'vermelho'); q.t((28, 26, 0), (27, 25, 24), .8, ACO)
@troca('antena', h=64, fases=2, ext=8)
def _(q, f): q.b(20, 30, 20, 30, 0, 3, PRE); [q.t((25 + dx, 25 + dy, 2), (25, 25, 40), .8, ACO) for dx, dy in ((-5, -4), (5, -4), (0, 5))]; q.c(25, 25, 1, 30, 60, ACO); [q.t((25 - w, 25, z), (25 + w, 25, z), .8, ACO) for w, z in ((8, 44), (6, 49), (4, 54))]; q.e(25, 25, 61, 2, 'vermelho' if f else '#5a1a1a')
@troca('claraboia', h=16, ext=4)
def _(q): q.b(3, 29, 3, 29, 0, 6, '#5d6472'); v = q.v; q.put((v.z >= 6) & (v.z < 11 - np.abs(v.y - 16) * .3) & (v.x > 4) & (v.x < 28) & (v.y > 4) & (v.y < 28), v.mat('#8fd0e0', .45)); [q.b(x, x + 1, 4, 28, 6, 11.4, MET) for x in (10, 21)]
@troca('chafariz', h=44, fases=2, ext=30, suave=.7)
def _(q, f):
    """fonte redonda; a bacia passa do quadro só para cima e para a esquerda (à direita e abaixo o cliente não desenha a peça)."""
    x, y = 8, 8; agua, jato = q.v.mat('#2f7fa3', .3), q.v.mat('#a9e4f7', .6)
    q.c(x, y, 23.5, 0, 8, '#8d919c'); q.c(x, y, 20.5, 5, 8.2, agua); q.c(x, y, 4, 6, 22, '#a7abb6'); q.c(x, y, 11, 20, 23, '#a7abb6'); q.c(x, y, 9.4, 22.4, 23.4, q.v.mat('#4fa3c6', .4))
    for k in range(8): an = k * .785 + f * .3; q.path([(x, y, 32), (x + 6 * np.cos(an), y + 6 * np.sin(an), 33), (x + 14 * np.cos(an), y + 14 * np.sin(an), 9)], .8, jato)

# ================================================================== verde, praça e serviços
def folhagem(q, bolas, cores, seed, furo=.55, grao=1.5):
    """copa de árvore: união de tufos (x, y, z, r, ry, rz) com a casca furada por ruído e folhas em 4 tons (escuro -> claro)."""
    from scipy.ndimage import gaussian_filter
    v = q.v; n = gaussian_filter(np.random.RandomState(seed).rand(*v.m.shape).astype(np.float32), grao); n = (n - n.mean()) / n.std()
    d = np.full(v.m.shape, 9, np.float32)
    for x, y, z, r, ry, rz in bolas: d = np.minimum(d, ((v.x - x) / r) ** 2 + ((v.y - y) / ry) ** 2 + ((q.z - z) / rz) ** 2)
    m = (d < 1) & ~((d > .62) & (n < -furo)); z0 = min(b[2] - b[5] for b in bolas); z1 = max(b[2] + b[5] for b in bolas)
    t = n * .55 + (q.z - z0) / (z1 - z0) * 1.5 - .75 - (v.x * 0 + v.y * 0)
    for k, c in enumerate(cores): v.put(m & (t > (-9, -.45, .25, .95)[k]), v.mat(c))
def tufos(cx, cy, z, r, seed, n=9, achata=.74):
    rs = np.random.RandomState(seed); b = [(cx, cy, z, r * .8, r * .8, r * .62)]
    for k in range(n): an, e = k * 6.283 / n + rs.uniform(-.2, .2), r * rs.uniform(.5, .72); k2 = r * rs.uniform(.36, .5); b.append((cx + e * np.cos(an), cy + e * np.sin(an), z + rs.uniform(-r * .28, r * .22), k2, k2, k2 * .8))
    for k in range(4): an = k * 1.57 + .6; k2 = r * rs.uniform(.34, .44); b.append((cx + r * .3 * np.cos(an), cy + r * .3 * np.sin(an), z + r * .42, k2, k2, k2 * .8))
    return b
CEREJA, FOLHAS = ('#9c3f6e', '#cc6798', '#ea96bd', '#ffd0e3'), ('#1d4f2f', '#2f7a44', '#4a9e58', '#79c873')
@ob('cerejeira', 'cerejeira', 'As petalas caem para cima em dia de tempestade eletrica.', h=78, ext=36, suave=.5, light=(2, 'rosa'))
def _(q): q.path([(26, 26, 0), (24, 25, 14), (27, 26, 30)], 2.6, '#4a2f2a'); q.path([(24, 25, 16), (12, 21, 36)], 1.6, '#4a2f2a'); q.path([(26, 26, 22), (40, 31, 38)], 1.6, '#4a2f2a'); folhagem(q, tufos(27, 27, 50, 25, 2), CEREJA, 3); [q.e(x, y, .6, 1.1, '#f2a8c8', .7) for x, y in ((6, 28), (12, 22), (22, 31), (29, 20), (3, 18), (16, 30), (30, 29))]
@ob('arvore', 'arvore', 'Uma das ultimas de verdade. Tem ate numero de serie.', h=80, ext=36, suave=.5)
def _(q): q.path([(26, 26, 0), (26, 26, 34)], 3, MAD); q.path([(26, 26, 20), (14, 23, 36)], 1.6, MAD); q.path([(26, 26, 24), (38, 29, 38)], 1.5, MAD); [q.t((26, 26, 2), (26 + dx, 26 + dy, 0), 1.6, MAD) for dx, dy in ((-6, 2), (5, 3), (1, 6))]; folhagem(q, tufos(27, 27, 52, 25, 5), FOLHAS, 6)


def arvore_holo(fases=2):
    """a mesma árvore, só que é luz: base com projetor aceso e a copa em linhas de varredura."""
    from vox9 import Vox, render_grid
    v = Vox(-36, 68, -36, 68, 80); q = D(v); q.path([(26, 26, 4), (26, 26, 34)], 2.4, MAD); q.path([(26, 26, 20), (14, 23, 36)], 1.5, MAD); q.path([(26, 26, 24), (38, 29, 38)], 1.5, MAD); folhagem(q, tufos(27, 27, 52, 25, 5), FOLHAS, 6)
    a = np.asarray(render_grid(v, 1, 1, 4, 4, False, (.4, 1.), smooth=.5)[0]).astype(float); l = a[..., :3].max(-1) / 255; m = a[..., 3] > 0; l = np.clip(l * 1.25 - .1, 0, 1)
    b = Vox(-4, 36, -4, 36, 12); p = D(b); p.c(26, 26, 7, 0, 3, GRA); p.r(26, 26, 7.4, 1.4, 1.4, 3, 'verde'); p.c(26, 26, 3.4, 3, 4.4, 'verde'); base = render_grid(b, 1, 1, 4, 4, True, (.4, 1.))[0]; fs = []
    for f in range(fases):
        im = _holo((l, m), 'verde', f); im.alpha_composite(base, (im.width - base.width, im.height - base.height)); fs.append(im)
    return [fs]


@linha('canteiro', 'canteiro', 'Terra trocada a cada estacao que nao vem.', h=26)
def _(q, a, b, ts):
    q.b(a, b, 7, 26, 0, 9, '#6d717c'); q.b(a, b, 9, 24, 8, 10, TERRA); q.b(a, b, 26, 26.8, 6.5, 7.6, 'ciano')
    for x0, i in ts:
        for k in range(5): x = x0 + 4 + k * 6; q.e(x, 13 + (k * 5 + i * 3) % 8, 13, 4, ('#2f7a45', '#3d9455', '#348a4c')[(k + i) % 3], 4); q.e(x + 2, 12 + (k * 7 + i) % 9, 17, 1.3, ('#e589b3', '#e0c040', '#d0d8f0', '#c95f93')[(k + i) % 4])
@linha('cerca_viva', 'cerca viva', 'Aparada a laser.', h=24)
def _(q, a, b, ts): q.b(a, b, 8, 24, 0, 17, '#2a6b3c'); [q.e(x0 + 4 + k * 5.4, 10 + (k * 7 + i * 5) % 13, 16, 3.4, ('#37854b', '#449a58', '#2f7543')[(k + i) % 3]) for x0, i in ts for k in range(6)]; [q.e(x0 + 3 + k * 6, 23.6, 4 + (k * 5 + i) % 10, 2.4, ('#37854b', '#2f7543')[k % 2]) for x0, i in ts for k in range(5)]
@ob('banca', 'banca de jornal', 'Revistas em papel e chips de bilhete. O dono sabe de tudo.', n=(3, 1), dirs='s', h=50, light=(4, 'amarelo'), ext=8)
def _(q):
    q.b(3, 93, 3, 22, 0, 40, '#2f4a5e'); q.b(8, 88, 14, 22, 12, 34, None); q.b(8, 88, 13, 14, 12, 34, q.v.mat('#e8c27a', .5)); q.b(6, 90, 14, 27, 9, 12, MADC); q.b(1, 95, 2, 28, 40, 43, '#c23a34'); q.b(6, 90, 22, 23, 35, 40, 'amarelo'); q.texto('新聞 雑誌', 0, 23.6, 35, 8, PRE, 0, centro=48); rs = np.random.RandomState(8)
    for x in range(9, 86, 7): q.b(x, x + 5, 20, 26, 12, 13 + rs.randint(3), ('#c23a5a', '#3a7ac2', '#d8c040', '#e6e6e6', '#6a3ac2')[rs.randint(5)])
    for x in range(10, 86, 9): q.b(x, x + 6, 14, 14.8, 20, 32, ('#c23a5a', '#3a7ac2', '#d8c040', '#7ac23a')[rs.randint(4)])
@ob('ponto_onibus', 'ponto de onibus', 'Proximo: 3 min. Diz isso desde ontem.', n=(3, 1), dirs='se', h=48, light=(4, 'branco'), ext=8, kind='SOLID')
def _(q):
    q.b(3, 93, 4, 5.4, 4, 36, VID); [q.b(x, x + 2, 3, 6, 0, 40, MET) for x in (3, 34, 62, 91)]; q.b(1, 95, 2, 26, 40, 42.4, GRA); q.b(4, 92, 25, 26.4, 40.4, 42, 'branco'); q.b(12, 60, 8, 18, 7, 9, MADC); [q.b(x, x + 2, 9, 17, 0, 7, MET) for x in (16, 54)]
    q.b(70, 90, 6, 9, 8, 34, PRE); q.figura(anuncio(18, 24, 'lamen'), 71, 10, 9)
@ob('cacamba', 'cacamba', 'Tem coisa boa no fundo. E coisa ruim tambem.', n=(2, 1), dirs='se', h=34)
def _(q):
    v = q.v; q.put((v.x > 4 - v.z * .12) & (v.x < 60 + v.z * .12) & (v.y > 6) & (v.y < 26) & (v.z >= 3) & (v.z < 22), '#2f6b4a'); q.b(6, 58, 8, 24, 17, 22.2, None); [q.e(x, 15 + x % 5, 18, 6, c, 4) for x, c in ((14, '#23252f'), (26, '#8a6a45'), (38, '#2c2f3b'), (50, '#5a5f6b'))]; [q.b(x, x + 2, 26, 27, 4, 21, '#245539') for x in (12, 26, 40, 52)]; [q.c(x, y, 2, 0, 3, PRE) for x in (9, 55) for y in (9, 23)]; q.b(2, 62, 3, 8, 22, 25, '#245539')
@ob('totem', 'totem de direcoes', 'Depot e banco a oeste, mercado a leste, treino ao sul, torre ao norte.', h=52, light=(4, 'ciano'), ext=6)
def _(q):
    q.b(7, 25, 9, 23, 0, 3, PRE); q.b(9, 23, 12, 20, 3, 44, '#2a3140'); q.b(9, 23, 20, 20.8, 38, 44, 'ciano')
    for z, c in ((31, 'ciano'), (24, 'amarelo'), (17, 'verde'), (10, 'rosa')): q.b(10.5, 21.5, 20, 20.8, z, z + 5, lum(NEON[c], .3)); q.b(12, 18, 20.4, 21.2, z + 2, z + 3, c); q.b(18, 19, 20.4, 21.2, z + 1, z + 4, c); q.b(19, 20.4, 20.4, 21.2, z + 2, z + 3, c)
for c in ('ciano', 'amarelo', 'verde', 'rosa', 'roxo'):
    @ob('guia_' + c, 'linha-guia', 'Siga a cor: %s.' % {'ciano': 'depot', 'amarelo': 'banco', 'verde': 'mercado', 'rosa': 'dojo', 'roxo': 'torre'}[c], 'CHAO', h=2, light=(1, c), contorno=False)
    def _(q, c=c): q.c(16, 16, 5, 0, 1, '#1b202b'); q.r(16, 16, 4.6, 1.6, 0, 1, c); q.c(16, 16, 1.4, 0, 1, c)
@ob('fonte_carpas', 'espelho d\'agua', 'Carpas de luz nadam em circulos. Faca um pedido, pague depois.', n=(3, 3), h=22, light=(5, 'azul'), fases=2)
def _(q, f):
    q.c(48, 48, 45, 0, 8, '#7f8490'); q.c(48, 48, 41, 3, 8.4, None); q.c(48, 48, 41, 0, 5.4, q.v.mat('#1d5a85', .4)); q.r(48, 48, 45.4, 1.6, 5, 6.6, 'azul')
    for k in range(5): an = k * 1.257 + f * .22; x, y = 48 + 26 * np.cos(an), 48 + 26 * np.sin(an); m = q.v.mat(NEON[('laranja', 'branco', 'vermelho')[k % 3]], .9); q.e(x, y, 5.6, 4, m, 1.2, 2.4); q.e(x - 5 * np.sin(-an), y - 5 * np.cos(an), 5.4, 2, m, 1)
    q.c(48, 48, 9, 0, 11, '#6d717c'); q.e(48, 48, 12, 7, '#2f7a45', 4); q.e(45, 51, 14, 2, '#e589b3'); q.e(52, 46, 14.4, 2, '#e589b3')
@ob('anel_holo', 'anel holografico', 'Gira devagar sobre a praca. Dizem que conta quantos voltaram.', 'ARCH', n=(5, 5), h=22, light=(6, 'ciano'), fases=2, contorno=False)
def _(q, f):
    v = q.v; d = np.sqrt((v.x - 80) ** 2 + (v.y - 80) ** 2); an = np.arctan2(v.y - 80, v.x - 80) + f * .13; q.put((np.abs(d - 74) < 1.4) & (np.abs(v.z - 8) < 1), v.mat(NEON['ciano'], 1)); q.put((np.abs(d - 68) < .8) & (np.abs(v.z - 8) < .8) & ((an / .26) % 1 < .6), v.mat(NEON['rosa'], 1))
    q.put((np.abs(d - 74) < 1) & (v.z > 9) & (v.z < 17) & ((an / .131) % 1 < .5) & ((np.floor(an / .131) * 7) % 3 != 0), v.mat(lum(NEON['ciano'], .7), .9))
@ob('coluna_luz', 'coluna de luz', 'Marca o limite da zona segura.', h=64, light=(5, 'ciano'), ext=6)
def _(q): q.b(18, 30, 18, 30, 0, 6, '#4b505c'); q.b(20, 28, 20, 28, 6, 52, '#2a3140'); q.b(21, 27, 28, 28.8, 9, 50, 'ciano'); q.b(28, 28.8, 21, 27, 9, 50, 'ciano'); q.b(18, 30, 18, 30, 52, 56, '#4b505c')
@ob('escorregador', 'escorregador', 'Plastico desbotado. Ninguem brinca depois das seis.', n=(3, 1), dirs='s', h=40)
def _(q): [q.c(x, y, 1.1, 0, 30, '#c9a12a') for x in (10, 26) for y in (8, 24)]; q.b(8, 28, 6, 26, 19, 21, '#3a7ac2'); [q.t((9, 7, z), (9, 25, z), .8, '#c23a34') for z in (4, 9, 14)]; v = q.v; q.put((v.x > 27) & (v.x < 86) & (v.y > 9) & (v.y < 23) & (np.abs(v.z - (20 - (v.x - 27) * .33)) < 1.2), '#e0c040'); q.put((v.x > 27) & (v.x < 86) & ((np.abs(v.y - 9) < 1) | (np.abs(v.y - 23) < 1)) & (np.abs(v.z - (22 - (v.x - 27) * .33)) < 2.6), '#c2a030')
@ob('balanco', 'balanco', 'Um dos lados range sozinho.', n=(2, 1), dirs='s', h=44)
def _(q): [q.t((x + dx, y, 0), (x, 16, 38), 1.1, '#c23a34') for x in (6, 58) for dx, y in ((0, 6), (0, 27))]; q.t((6, 16, 38), (58, 16, 38), 1.2, '#c23a34'); [q.t((x, 16, 38), (x + (4 if x > 32 else 0), 16, 10), .5, ACO) for x in (17, 25, 39, 47)]; q.b(16, 26, 13, 19, 9, 10.4, PRE); q.b(42, 52, 13, 19, 9, 10.4, PRE)
@ob('torii', 'portal torii', 'Atravesse devagar. O barulho fica do lado de fora.', 'ARCH', n=(5, 1), dirs='s', h=60, light=(3, 'vermelho'), ext=8)
def _(q): c = '#c2342c'; [q.c(x, 18, 3.4, 0, 48, c) for x in (24, 136)]; [q.c(x, 18, 4.2, 0, 5, PRE) for x in (24, 136)]; q.b(14, 146, 15, 21, 36, 40, c); q.b(76, 84, 14, 22, 40, 48, c); v = q.v; q.put((v.x > 4) & (v.x < 156) & (v.y > 13) & (v.y < 23) & (v.z > 46 + ((v.x - 80) / 40) ** 2) & (v.z < 51 + ((v.x - 80) / 40) ** 2), PRE); q.b(77, 83, 22, 22.8, 41, 47, 'amarelo')
@ob('lanterna_pedra', 'lanterna de pedra', 'A chama e um LED tremulo.', h=36, light=(4, 'quente'))
def _(q): p = '#7f848c'; q.c(16, 17, 7, 0, 3, p); q.c(16, 17, 2.8, 3, 13, p); q.c(16, 17, 6.4, 13, 15, p); q.b(11, 21, 12, 22, 15, 22, 'quente'); [q.b(x, x + 2, y, y + 2, 15, 22, p) for x in (10, 20) for y in (11, 21)]; v = q.v; q.put((v.z >= 22) & (v.z < 28 - np.maximum(np.abs(v.x - 16), np.abs(v.y - 17)) * .5) & (np.abs(v.x - 16) < 10) & (np.abs(v.y - 17) < 10), p)
@ob('pedra_zen', 'pedra do jardim', 'Tres pedras. De qualquer lado, voce so ve duas.', h=22)
def _(q): q.e(13, 14, 4, 9, '#6d727b', 11, 8); q.e(23, 21, 2, 6, '#7d828b', 7); q.e(8, 24, 1, 4, '#5f646d', 4); q.e(12, 12, 13, 3, '#3f7a4c', 1.6)
@ob('bambu', 'bambuzal', 'Range com o vento que nao existe.', h=60, ext=20)
def _(q): rs = np.random.RandomState(6); [(q.t((x, y, 0), (x + rs.uniform(-2, 2), y, 48 + rs.uniform(-6, 4)), 1.3, ('#5f9a4a', '#4b8540')[k % 2]), [q.e(x + rs.uniform(-6, 6), y + rs.uniform(-4, 4), z, 3.2, ('#3f8a45', '#58a855')[k % 2], 1.4) for z in (28, 36, 44, 50)]) for k, (x, y) in enumerate(((8, 10), (15, 20), (22, 9), (26, 22), (11, 27), (19, 14)))]

# ================================================================== suspensas (vão nos andares de cima, sem piso: não escondem nada)
@linha('lanternas', 'cordao de lanternas', 'Papel vermelho, luz quente.', 'FLOAT', h=26, light=(4, 'vermelho'), ext=6, arq=True)
def _(q, a, b, ts):
    for x0, i in ts: q.path([(x0, 16, 20), (x0 + 16, 16, 17), (x0 + 32, 16, 20)], .6, PRE); [(q.e(x, 16, 10, 5.4, c, 6), q.b(x - 2.4, x + 2.4, 13.6, 18.4, 15, 16.6, PRE), q.b(x - 2, x + 2, 14, 18, 3.4, 4.6, OURO)) for x, c in ((x0 + 8, 'vermelho'), (x0 + 24, 'laranja' if i % 2 else 'vermelho'))]
@linha('fios', 'fios', 'Metade nao leva a lugar nenhum.', 'FLOAT', h=20, contorno=False, arq=True)
def _(q, a, b, ts): [q.path([(x0, y, z), (x0 + 16, y + .5, z - 3), (x0 + 32, y, z)], r, PRE) for x0, i in ts for y, z, r in ((12, 14, .7), (16, 16, .9), (21, 12, .6))]
@linha('varal', 'varal', 'Camisas, um lencol e um uniforme da Secao 6.', 'FLOAT', h=26, ext=4, arq=True)
def _(q, a, b, ts):
    for x0, i in ts:
        q.path([(x0, 16, 22), (x0 + 16, 16, 20), (x0 + 32, 16, 22)], .6, CREME)
        for k, w in enumerate((3, 17)): c = ('#d9dde4', '#8e2a3c', '#3a5a8a', '#c9b06a', '#4a7a5a', '#6d727b', '#c95f93', '#d9dde4')[i * 2 + k]; q.b(x0 + w, x0 + w + 11, 15.4, 16.8, 8 if k else 5, 20, c); (i + k) % 2 and (q.b(x0 + w - 2, x0 + w + 13, 15.4, 16.8, 15, 20, c))
@linha('bandeirolas', 'bandeirolas', 'Sobraram da ultima festa.', 'FLOAT', h=20, contorno=False, arq=True)
def _(q, a, b, ts):
    v = q.v
    for x0, i in ts:
        q.path([(x0, 16, 16), (x0 + 16, 16, 14), (x0 + 32, 16, 16)], .6, PRE)
        for k in range(4): x = x0 + 4 + k * 8; c = ('rosa', 'ciano', 'amarelo', 'verde')[(k + i) % 4]; q.put((np.abs(v.y - 16) < .8) & (v.z < 15) & (v.z > 6) & (np.abs(v.x - x) < (v.z - 6) * .4), v.mat(lum(NEON[c], .8), .5))
for k, (c1, c2) in {'verm': ('#c2342c', '#e8e2d2'), 'azul': ('#2f5fa8', '#e8e2d2'), 'verde': ('#2f7a55', '#e8d9a0'), 'roxo': ('#6b3a9a', '#e0b84a')}.items():
    @linha('toldo_' + k, 'toldo', 'Pinga nas pontas.', 'ARCH', h=34, ext=6, arq=True)
    def _(q, a, b, ts, c1=c1, c2=c2):
        v = q.v
        for x0, i in ts: [q.put((v.x >= x0 + w) & (v.x < x0 + w + 8) & (v.y > -1) & (v.y < 17) & (np.abs(v.z - (31 - (v.y + 1) * .5)) < 1), c1 if (w // 8) % 2 else c2) for w in (0, 8, 16, 24)]; [q.b(x0 + w, x0 + w + 8, 16, 17.4, 18, 23, c1 if (w // 8) % 2 else c2) for w in (0, 8, 16, 24)]
    @ob('lona_' + k, 'lona da barraca', 'Remendada com fita e fe.', 'FLOAT', n=(3, 2), h=16, ext=4, arq=True)
    def _(q, c1=c1, c2=c2):
        v = q.v; alt = 9 - np.abs(v.y - 32) * .22
        for w in range(12): q.put((v.x >= w * 8) & (v.x < w * 8 + 8) & (v.y > 2) & (v.y < 62) & (np.abs(v.z - alt) < 1), c1 if w % 2 else c2)
        [q.b(w * 8, w * 8 + 8, 61, 62.4, -1, 3, c1 if w % 2 else c2) for w in range(12)]; [q.b(94.6, 96, w * 8, w * 8 + 8, 0, 4, c1 if w % 2 else c2) for w in range(1, 8)]
@ob('dirigivel', 'dirigivel publicitario', 'Uma nova vida espera por voce nas colonias. Comece de novo.', 'FLOAT', n=(8, 3), h=46, light=(6, 'laranja'), fases=2, ext=4, suave=1, arq=True)
def _(q, f):
    v = q.v; d = ((v.x - 128) / 122) ** 2 + ((v.y - 46) / 34) ** 2 + ((v.z - 26) / 17) ** 2; q.put(d < 1, '#5d6472'); q.put((d < 1) & (np.floor(v.x / 20) % 2 == 0), '#686f7e'); q.put((d < 1) & (d > .9) & (np.abs(v.z - 26) < 1), v.mat(NEON['laranja'], .9)); q.b(4, 26, 44, 48, 8, 44, '#4b505c'); q.b(4, 26, 26, 66, 24, 28, '#4b505c')
    q.b(66, 196, 76, 80, 6, 36, PRE); q.figura(anuncio(126, 28, 'colonia', f), 68, 81, 7); [q.e(x, 60, 41 - abs(x - 128) * .05, 1.6, 'vermelho' if (i + f) % 2 else 'branco') for i, x in enumerate((60, 100, 140, 180))]

# ================================================================== letreiros
def anuncio(w, h, tipo, f=0):
    """arte dos telões (PIL, desenhada em 4x e reduzida)."""
    k = 4; W, H = w * k, h * k; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
    def grad(a, b):
        for y in range(H): d.line((0, y, W, y), fill=mixc(a, b, y / H))
    if tipo == 'gueixa':
        grad((40, 8, 60), (200, 30, 90)); cx, cy = W * .5, H * .52; r = H * .4
        d.ellipse((cx - r * 1.35, cy - r * 1.25, cx + r * 1.35, cy + r * .9), fill=(14, 12, 22)); d.ellipse((cx - r * .5, cy - r * 1.65, cx + r * .5, cy - r * .8), fill=(14, 12, 22)); d.ellipse((cx - r * .78, cy - r * .92, cx + r * .78, cy + r * 1.1), fill=(248, 232, 226)); d.pieslice((cx - r * .86, cy - r * 1.05, cx + r * .86, cy + r * .5), 180, 360, fill=(14, 12, 22)); d.ellipse((cx - r * .7, cy - r * .55, cx + r * .7, cy + r * .9), fill=(248, 232, 226))
        for s in (-1, 1): x = cx + s * r * .34; d.ellipse((x - r * .2, cy - r * .1, x + r * .2, cy + r * (.02 if f else .1)), fill=(20, 16, 30)); d.line((x - r * .24 * s, cy - r * .2, x + r * .3 * s, cy - r * .32), fill=(190, 30, 60), width=int(k * 1.4)); d.ellipse((x + s * r * .1 - r * .22, cy + r * .12, x + s * r * .1 + r * .22, cy + r * .42), fill=(246, 190, 190))
        d.polygon([(cx - r * .24, cy + r * .6), (cx, cy + r * .5), (cx + r * .24, cy + r * .6), (cx, cy + r * .76)], fill=(214, 16, 40)); [d.ellipse((cx + dx * r - r * .14, cy - r * 1.25 + dy * r - r * .14, cx + dx * r + r * .14, cy - r * 1.25 + dy * r + r * .14), fill=(255, 210, 60)) for dx, dy in ((-.8, .1), (.8, .1), (0, -.3))]
    elif tipo == 'olho':
        grad((6, 20, 34), (10, 60, 80)); cx, cy = W / 2, H / 2; a, b = W * .44, H * .4; d.ellipse((cx - a, cy - b, cx + a, cy + b), fill=(226, 238, 244)); r = H * .34; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(28, 150, 190)); [d.line((cx, cy, cx + r * np.cos(t), cy + r * np.sin(t)), fill=(120, 230, 240), width=2) for t in np.arange(0, 6.28, .3)]; d.ellipse((cx - r * .45, cy - r * .45, cx + r * .45, cy + r * .45), fill=(4, 6, 12)); d.ellipse((cx - r * .5, cy - r * .55, cx - r * .15, cy - r * .2), fill=(255, 255, 255)); d.arc((cx - a, cy - b * 1.2, cx + a, cy + b * 1.1), 190, 350, fill=(12, 16, 26), width=k * 3)
    elif tipo == 'lamen':
        grad((60, 14, 14), (190, 60, 20)); cx, cy = W / 2, H * .6; a, b = min(W * .42, H * .62), H * .2; d.pieslice((cx - a, cy - a * .9, cx + a, cy + a * .9), 0, 180, fill=(188, 32, 36)); d.ellipse((cx - a, cy - b, cx + a, cy + b), fill=(240, 226, 200)); d.ellipse((cx - a * .88, cy - b * .8, cx + a * .88, cy + b * .8), fill=(222, 150, 62)); [d.arc((cx - a * .8 + i * a * .22, cy - b * .7, cx - a * .2 + i * a * .22, cy + b * .7), 0, 300, fill=(250, 226, 140), width=k) for i in range(5)]; d.ellipse((cx + a * .2, cy - b * .5, cx + a * .6, cy + b * .3), fill=(250, 246, 236)); d.ellipse((cx + a * .32, cy - b * .3, cx + a * .5, cy + b * .1), fill=(250, 170, 40)); d.line((cx - a * .9, cy - H * .5, cx - a * .1, cy), fill=(120, 60, 30), width=k * 2); d.line((cx - a * .7, cy - H * .52, cx + a * .02, cy), fill=(120, 60, 30), width=k * 2)
    elif tipo == 'colonia':
        grad((18, 10, 50), (240, 110, 30)); d.ellipse((W * .74, H * .12, W * .74 + H * .7, H * .82), fill=(230, 190, 120)); d.arc((W * .7, H * .3, W * .78 + H * .7, H * .62), 0, 360, fill=(255, 230, 170), width=k); [d.point((int(x), int(y)), fill=(255, 255, 255)) for x, y in zip(np.random.RandomState(1).uniform(0, W, 90), np.random.RandomState(2).uniform(0, H * .5, 90))]
        from PIL import ImageFont
        ft = ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc', int(H * .42)); d.text((W * .04, H * .02), '新しい人生', fill=(255, 255, 255) if not f else (120, 240, 255), font=ft); d.text((W * .04, H * .5), 'COLONIAS', fill=(255, 220, 90), font=ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', int(H * .42)))
    elif tipo == 'carpa':
        grad((4, 14, 44), (8, 60, 90)); [(d.ellipse((x - 16 * k, y - 5 * k, x + 12 * k, y + 5 * k), fill=c), d.polygon([(x + 10 * k, y), (x + 20 * k, y - 6 * k), (x + 20 * k, y + 6 * k)], fill=c), d.ellipse((x - 8 * k, y - 4 * k, x - 1 * k, y + 3 * k), fill=(250, 250, 250)), d.ellipse((x - 14 * k, y - 2 * k, x - 12 * k, y), fill=(0, 0, 0))) for x, y, c in ((W * .3 - f * 6 * k, H * .35, (255, 90, 30)), (W * .68 - f * 6 * k, H * .66, (255, 60, 60)))]; [d.arc((W * .1 * i, H * .8, W * .1 * i + W * .12, H), 180, 360, fill=(60, 220, 240), width=k) for i in range(10)]
    elif tipo == 'marca':
        grad((10, 12, 24), (16, 40, 70)); cx = W * .26; d.regular_polygon((cx, H / 2, H * .36), 6, fill=(40, 220, 240)); d.regular_polygon((cx, H / 2, H * .22), 6, fill=(10, 20, 40)); from PIL import ImageFont; d.text((W * .46, H * .16), 'TESSIER', fill=(240, 250, 255), font=ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', int(H * .34))); d.text((W * .46, H * .54), '未来 ' + ('所有' if f else '私有'), fill=(255, 60, 160), font=ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc', int(H * .3)))
    return im.resize((w, h), Image.LANCZOS)

def telao(key, nx, andares, tipo, cor):
    """tela de LED de vários andares: a parte p vai na fachada do andar p (0 = embaixo)."""
    for p in range(andares):
        @ob('%s_%d' % (key, p), 'telao', 'Anuncios sem fim, dia e noite.', n=(nx, 1), parede=True, h=33, light=(5, cor), fases=2, dz=-32 * p, contorno=False)
        def _(q, f): q.b(0, 32 * nx, 32, 34, 1, 32 * andares - 1, PRE); q.figura(anuncio(32 * nx - 4, 32 * andares - 6, tipo, f), 2, 35, 3, .85, 40)
telao('telao_gueixa', 4, 2, 'gueixa', 'rosa'); telao('telao_olho', 3, 1, 'olho', 'ciano'); telao('telao_lamen', 2, 2, 'lamen', 'laranja'); telao('telao_marca', 4, 1, 'marca', 'ciano'); telao('telao_carpa', 4, 2, 'carpa', 'azul'); telao('telao_colonia', 5, 1, 'colonia', 'laranja')

# placas compridas sobre a vitrine (o texto diz o que funciona ali)
PLACAS = dict(lamen=('ラーメン', 'vermelho'), bar=('酒場', 'rosa'), decks=('電脳', 'ciano'), farmacia=('薬局', 'verde'), penhor=('質屋', 'amarelo'), implantes=('義体', 'vermelho'), hotel=('ホテル', 'roxo'), capsula=('カプセル', 'ciano'),
              jogos=('ゲーム', 'rosa'), oficina=('修理', 'laranja'), banho=('銭湯', 'azul'), cambio=('両替', 'amarelo'), vidente=('占い', 'roxo'), acougue=('肉', 'vermelho'), cha=('茶館', 'verde'), escola=('道場', 'vermelho'), mercado=('市場', 'verde'), roupa=('洋服', 'rosa'),
              boate=('CLUB', 'roxo'), delegacia=('POLICE', 'azul'), metro=('METRO', 'verde'), fliper=("FLIN'S", 'ciano'), olho=('眼科', 'azul'), animais=('動物', 'amarelo'), armas=('武器', 'laranja'), lavanderia=('洗濯', 'ciano'), templo=('寺', 'amarelo'), aluga=('空室', 'verde'))
for k, (t, c) in PLACAS.items():
    @ob('placa_' + k, 'letreiro', 'Neon zumbindo sobre a porta.', n=(2, 1), parede=True, h=36, light=(4, c), contorno=False)
    def _(q, t=t, c=c):
        q.b(2, 62, 32, 35, 12, 33, '#10121a'); [q.b(2, 62, 34, 35, z, z + 1, c) for z in (12, 32)]; [q.b(x, x + 1, 34, 35, 12, 33, c) for x in (2, 61)]
        q.texto(t, 0, 35, 15 if len(t) < 4 else 16, 16 if len(t) < 4 or t.isascii() else 13, 'branco' if c in ('azul', 'roxo') else c, 1, centro=32)
# lâminas: letreiro vertical saindo da fachada (uma por andar, empilham). _s = na fachada leste (lê de frente), _e = na sul
LAMINAS = (('酒場', 'rosa'), ('電脳', 'ciano'), ('薬品', 'verde'), ('質屋', 'amarelo'), ('義体', 'vermelho'), ('旅館', 'roxo'), ('龍門', 'vermelho'), ('夜市', 'amarelo'), ('未来', 'ciano'), ('自由', 'rosa'), ('眼鏡', 'azul'), ('麺類', 'laranja'))
for i, (t, c) in enumerate(LAMINAS):
    @ob('lamina_%d' % i, 'letreiro vertical', 'O neon falha numa letra.', 'FLOAT', 'se', h=33, light=(4, c), contorno=False, arq=True)
    def _(q, t=t, c=c): q.b(0, 18, 15, 18, 0, 32, '#10121a'); q.b(0, 1, 17, 18, 0, 32, c); q.b(17, 18, 17, 18, 0, 32, c); [q.texto(ch, 0, 18, z, 14, 'branco' if c in ('azul', 'roxo') else c, 1, centro=9) for ch, z in zip(t, (17, 1.5))]
for i in range(4):
    @ob('grafite_%d' % i, 'grafite', ('Acorde.', 'A cidade sonha com ovelhas eletricas.', 'Lo-Tek', 'Ninguem e dono do ceu')[i], n=(2, 1), parede=True, h=33, contorno=False)
    def _(q, i=i):
        rs = np.random.RandomState(i + 20); c = ('rosa', 'ciano', 'verde', 'laranja')[i]; im = Image.new('RGBA', (240, 112), (0, 0, 0, 0)); d = ImageDraw.Draw(im); from PIL import ImageFont; f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 78); t = ('WAKE', '夢', 'LO-TK', 'NEON')[i]
        if i == 1: f = ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc', 92)
        a, b = NEON[c], NEON[('ciano', 'rosa', 'amarelo', 'roxo')[i]]; [d.text((14 + dx, 4 + dy), t, fill=(12, 12, 20, 255), font=f) for dx in range(-5, 6, 2) for dy in range(-5, 6, 2)]; d.text((14, 4), t, fill=lum(a, .85) + (255,), font=f); d.text((14, 1), t, fill=lum(b, .8) + (255,), font=f) if i % 2 else None; [d.line((x, 88, x, 88 + rs.randint(6, 22)), fill=lum(a, .7) + (255,), width=5) for x in rs.randint(20, 200, 5)]
        q.figura(im.resize((60, 28), Image.LANCZOS), 2, 33.6, 2, .12, 10)
@ob('cruz_neon', 'cruz de farmacia', 'Verde, sempre acesa.', 'FLOAT', 'se', h=33, light=(4, 'verde'), contorno=False, arq=True)
def _(q): q.b(0, 2, 15.5, 17.5, 14, 18, MET); q.b(3, 19, 15, 18, 11, 21, '#14161f'); q.b(6, 16, 15, 18, 8, 24, '#14161f'); q.b(4, 18, 17.6, 18.8, 14, 18, 'verde'); q.b(9, 13, 17.6, 18.8, 9, 23, 'verde')
@ob('dragao_neon', 'dragao de neon', 'O corpo pisca em ondas. O melhor lamen fica embaixo dele.', n=(4, 1), parede=True, h=40, light=(6, 'vermelho'), fases=2, contorno=False)
def _(q, f):
    q.b(2, 126, 32, 33, 8, 36, '#14161f'); pts = [(8 + i * 5.4, 35, 21 + 6 * np.sin(i * .62 + f * .5)) for i in range(20)]; [q.t(pts[i], pts[i + 1], 1.7, 'vermelho' if i % 2 else 'laranja') for i in range(19)]; [q.t((p[0], 35, p[2] + 2), (p[0] + 2, 35, p[2] + 6), .8, 'amarelo') for p in pts[2:18:2]]; x, z = pts[-1][0], pts[-1][2]
    q.e(x + 6, 35, z + 2, 5.4, 'vermelho', 4.4, 1.4); q.t((x + 9, 35, z), (x + 15, 35, z + 1), 1.6, 'laranja'); q.t((x + 4, 35, z + 5), (x - 1, 35, z + 11), .9, 'amarelo'); q.t((x + 8, 35, z + 5), (x + 5, 35, z + 12), .9, 'amarelo'); q.e(x + 7, 36, z + 3.4, 1, 'branco'); [q.t((pts[i][0], 35, pts[i][2]), (pts[i][0] + 3, 35, pts[i][2] - 7), .9, 'laranja') for i in (5, 9, 13)]

# ================================================================== telhados
for i, (t, c) in enumerate((('gueixa', 'rosa'), ('colonia', 'laranja'), ('carpa', 'azul'), ('marca', 'ciano'))):
    @ob('outdoor_%d' % i, 'outdoor', 'Virado para a avenida. A luz entra pela janela do vizinho.', 'CAIXA', 's', (4, 1), h=62, light=(6, c), fases=2, ext=6, arq=False)
    def _(q, f, t=t): [q.t((x, 20, 0), (x, 20, 20), 1.6, MET) for x in (16, 64, 112)]; [q.t((x, 8, 0), (x, 19, 26), 1.2, MET) for x in (16, 64, 112)]; q.b(2, 126, 18, 22, 16, 60, PRE); q.figura(anuncio(120, 40, t, f), 4, 23, 18, .85, 40); [q.t((x, 22, 15), (x, 28, 14), .7, MET) for x in (24, 64, 104)]
@linha('painel_solar', 'paineis solares', 'O sol nao aparece ha anos, mas a esperanca esta instalada.', h=26)
def _(q, a, b, ts):
    v = q.v; q.put((v.x > a) & (v.x < b) & (v.y > 5) & (v.y < 28) & (np.abs(v.z - (16 - (v.y - 5) * .55)) < 1), '#1c3f6e')
    for x0, i in ts: q.put((np.floor((v.x - x0) / 8) % 1 == 0) & (np.abs((v.x - x0) % 8 - .5) < .5) & (v.y > 5) & (v.y < 28) & (np.abs(v.z - (16.3 - (v.y - 5) * .55)) < .8) & (v.x >= x0) & (v.x < x0 + 32), '#6fa3d0'); q.b(x0 + 14, x0 + 16, 7, 9, 0, 14, MET); q.b(x0 + 1, x0 + 2.4, 5, 28, 2, 3.4, MET)
@ob('parabolica', 'antena parabolica', 'Capta um canal que saiu do ar em 2019.', h=44, ext=8, suave=.9)
def _(q): v = q.v; q.b(11, 21, 12, 22, 0, 3, PRE); q.c(16, 17, 1.6, 3, 18, MET); u = ((v.x - 16) * .3 + (v.y - 17) * .55 + (v.z - 26) * .78); w2 = (v.x - 16) ** 2 + (v.y - 17) ** 2 + (v.z - 26) ** 2 - u ** 2; q.put((w2 < 190) & (np.abs(u - w2 * .035) < 1), '#c9ced8'); q.t((16, 17, 26), (20, 24, 36), .8, MET); q.e(20, 24, 36, 1.8, PRE)
@ob('exaustor', 'exaustor', 'A sombra das pas gira sobre a rua inteira.', n=(2, 2), h=26, light=(3, 'laranja'), fases=2)
def _(q, f): q.b(3, 61, 3, 61, 0, 13, '#565d6b'); q.c(32, 32, 26, 13, 18, '#6d7484'); q.c(32, 32, 23, 13, 18.4, None); q.c(32, 32, 23, 11, 13.4, q.v.mat('#7a4a1a', .45)); v = q.v; an = np.arctan2(v.y - 32, v.x - 32) + f * .55; r = np.sqrt((v.x - 32) ** 2 + (v.y - 32) ** 2); q.put((r < 22) & (v.z > 14) & (v.z < 16) & ((an / 1.257) % 1 < .5), '#2b303c'); q.c(32, 32, 5, 13, 19, MET); q.b(8, 56, 61, 61.8, 4, 6, 'laranja')
@linha('dutos', 'dutos', 'Bufam ar quente e cheiro de fritura.', h=24)
def _(q, a, b, ts): q.b(a, b, 9, 23, 3, 16, '#8b93a0'); [(q.b(x0 + 1, x0 + 3, 8, 24, 2, 17, '#6d7484'), q.b(x0 + 14, x0 + 17, 11, 21, 0, 3, PRE)) for x0, i in ts]
@linha('horta', 'horta de telhado', 'Tomates sob luz roxa.', h=26, light=(3, 'roxo'))
def _(q, a, b, ts): q.b(a, b, 7, 26, 0, 8, MAD); q.b(a, b, 9, 24, 7, 9, TERRA); [(q.t((x0 + 4 + k * 8, 16, 8), (x0 + 4 + k * 8, 16, 19), .7, MADC), q.e(x0 + 4 + k * 8, 16, 14, 4, ('#3d9455', '#48a862')[k % 2], 5), q.e(x0 + 6 + k * 8, 19.4, 13, 1.6, '#d2342c'), q.e(x0 + 2 + k * 8, 19, 17, 1.4, '#e08a2a')) for x0, i in ts for k in range(4)]; q.t((a, 16, 24), (b, 16, 24), .9, 'roxo')
@ob('casa_maquinas', 'casa de maquinas', 'Zumbido de elevador.', n=(2, 2), h=44, light=(2, 'amarelo'))
def _(q): q.b(3, 61, 3, 60, 0, 34, '#6d717c'); q.b(1, 63, 1, 62, 34, 38, '#838894'); q.b(12, 28, 60, 61, 0, 25, '#3b4a5e'); q.b(24, 26, 61, 62, 11, 13, CRO); q.b(13, 27, 60, 62, 28, 30, 'amarelo'); [q.b(38, 56, 60, 60.8, z, z + 1.4, PRE) for z in (12, 16, 20, 24)]; q.c(46, 24, 6, 38, 42, MET)
@ob('heliponto', 'heliponto', 'Vento das helices, cheiro de ozonio.', 'CHAO', n=(5, 5), h=2, light=(4, 'amarelo'), contorno=False)
def _(q): c = q.v.mat('#e0b02a', .3); q.c(80, 80, 76, 0, 1, '#30343f'); q.r(80, 80, 76, 5, 0, 1, c); q.r(80, 80, 60, 2, 0, 1, BRA); [q.b(x, x + 8, 50, 110, 0, 1, BRA) for x in (56, 96)]; q.b(56, 104, 76, 84, 0, 1, BRA); [q.c(80 + 70 * np.cos(k * .785), 80 + 70 * np.sin(k * .785), 2.4, 0, 1, 'vermelho') for k in range(8)]
@ob('churrasco', 'churrasqueira', 'Domingo no telhado. Proteina misteriosa.', h=30, light=(3, 'laranja'))
def _(q): [q.t((x, y, 0), (16, 17, 12), 1, MET) for x, y in ((8, 10), (24, 10), (16, 27))]; q.e(16, 17, 14, 9, '#33363f', 6); q.b(5, 27, 6, 28, 16, 22, None); q.c(16, 17, 8.4, 15, 16.4, q.v.mat('#d0561a', .7)); [q.b(8 + k * 4, 9 + k * 4, 10, 24, 16.6, 17.2, ACO) for k in range(5)]; q.b(10, 15, 13, 17, 17, 18.6, '#7a3a24'); q.b(17, 22, 17, 21, 17, 18.6, '#7a3a24')
@ob('cadeira_praia', 'cadeira de praia', 'De frente para o fim do mundo.', 'FLOAT', 'sne', h=26)
def _(q): v = q.v; [q.t((x, 10, 0), (x, 26, 10), 1, ACO) for x in (8, 24)]; [q.t((x, 26, 0), (x, 12, 11), 1, ACO) for x in (8, 24)]; [q.b(8 + w, 12 + w, 10, 27, 9, 10.4, ('#c2342c', BRA)[(w // 4) % 2]) for w in (0, 4, 8, 12)]; [q.put((v.x >= 8 + w) & (v.x < 12 + w) & (v.z > 9) & (v.z < 24) & (np.abs(v.y - (11 - (v.z - 9) * .4)) < 1), ('#c2342c', BRA)[(w // 4) % 2]) for w in (0, 4, 8, 12)]
@ob('pomba', 'pomba branca', 'Pousou agora ha pouco. Como lagrimas na chuva.', 'FLOAT', h=20)
def _(q): q.e(16, 18, 6, 5, BRA, 3.4, 3.4); q.e(20, 18, 10, 2.6, BRA); q.t((12, 18, 6), (7, 18, 7), 1.6, '#c9ced8'); q.e(22.6, 18.4, 9.8, .9, OURO); q.e(21, 20.2, 10.4, .6, PRE)

# ================================================================== porto
for k, c in (('verm', '#a5342c'), ('azul', '#2f5a94'), ('verde', '#2f7a55'), ('amar', '#c2902a'), ('cinza', '#6d7484')):
    @ob('conteiner_' + k, 'conteiner', 'Lacre rompido. Alguem morou aqui.', 'CAIXA', 'se', (4, 2), h=34)
    def _(q, c=c):
        q.b(1, 127, 3, 61, 0, 32, c); [q.b(x, x + 2, 61, 62, 2, 30, esc(c, .72)) for x in range(5, 124, 6)]; [q.b(x, x + 2, 6, 58, 32, 32.6, esc(c, .85)) for x in range(5, 124, 6)]; [q.b(127, 128, y, y + 1.6, 3, 29, esc(c, .7)) for y in (17, 31, 33, 47)]; [q.b(a, a + 3, 60, 62.4, 0, 32, esc(c, 1.25)) for a in (1, 124)]; q.b(1, 127, 60.6, 62.4, 30, 32.4, esc(c, 1.25)); q.b(1, 127, 60.6, 62.4, 0, 2, esc(c, 1.25)); q.b(48, 80, 62, 62.8, 11, 21, BRA); q.texto('NEON', 0, 63.4, 13, 10, c, 0, 'consolab.ttf', centro=64)
@ob('cabeco', 'cabeco de amarracao', 'A corda ainda esta molhada.', h=18)
def _(q): q.c(16, 17, 7, 0, 2, PRE); q.c(16, 17, 4.4, 2, 10, FER); q.c(16, 17, 6.4, 10, 13, FER); q.r(16, 17, 7.4, 2.4, 2, 5, CREME)
@ob('bobina', 'bobina de cabo', 'Fibra otica furtada, vendida por metro.', h=36)
def _(q): v = q.v; r = (v.x - 16) ** 2 + (v.z - 14) ** 2; q.put((r < 196) & (((v.y > 6) & (v.y < 9)) | ((v.y > 24) & (v.y < 27))), MADC); q.put((r < 120) & (v.y >= 9) & (v.y <= 24), '#c06a2a'); q.put((r < 12) & (v.y > 5) & (v.y < 28), PRE)
@ob('paletes', 'paletes', 'Empilhados as pressas.', h=22)
def _(q): [([q.b(3, 29, y, y + 4, z + 3, z + 5, MADC if (k + y) % 2 else MAD) for y in (4, 10, 16, 22)], [q.b(x, x + 3, 4, 26, z, z + 3, MADE) for x in (4, 14.5, 25)]) for k, z in enumerate((0, 5, 10))]
@ob('caixa_peixe', 'caixas de peixe', 'Fresco (de cativeiro, de tanque, de laboratorio).', h=22)
def _(q): [(q.b(3, 29, 5, 27, z, z + 8, '#3a6f9a'), q.b(5, 27, 7, 25, z + 5, z + 8, None), q.b(5, 27, 7, 25, z + 4, z + 6, '#dfeef4')) for z in (0, 8)]; [q.e(x, y, 14.4, 3.6, c, 1.2, 1.7) for x, y, c in ((10, 12, '#b9c6d2'), (19, 16, '#d0805a'), (13, 21, '#8fa9c0'))]
def barco(q, L, c, cab):
    v = q.v; w = 26 * np.sqrt(np.clip(1 - np.clip((v.x - L * .62) / (L * .38), 0, 1) ** 2.2, 0, 1)); casco = (np.abs(v.y - 32) < w * np.clip(.7 + v.z * .02, 0, 1)) & (v.x > 6) & (v.x < L - 2); q.put(casco & (v.z < 13), c); q.put(casco & (v.z >= 11) & (v.z < 13), BRA); q.put((np.abs(v.y - 32) < w * .9 - 3) & (v.x > 10) & (v.x < L - 10) & (v.z >= 9) & (v.z < 13), None); q.put((np.abs(v.y - 32) < w * .9 - 3) & (v.x > 10) & (v.x < L - 10) & (v.z >= 7) & (v.z < 9.4), MADC)
    if cab: q.b(26, 66, 18, 46, 9, 32, BRA); q.b(24, 68, 16, 48, 32, 35, c); [q.b(x, x + 9, 46, 46.8, 19, 28, 'ciano') for x in (30, 42, 54)]; q.b(66, 66.8, 21, 43, 19, 28, VID); q.c(40, 28, 1, 35, 52, ACO); q.e(40, 28, 53, 1.8, 'vermelho')
ob('barco_pesca', 'barco de pesca', 'Range com a mare. O radio repete a mesma mensagem.', n=(5, 2), dirs='s', h=56, light=(4, 'ciano'))(lambda q: barco(q, 160, '#2f5a7a', True))
ob('lancha', 'lancha', 'Motor quente. Alguem acabou de chegar.', n=(3, 2), dirs='s', h=26, light=(3, 'rosa'))(lambda q: (barco(q, 96, '#8e2a5a', False), q.b(34, 44, 22, 42, 9, 17, COURO['preta']), q.b(50, 54, 20, 44, 13, 20, VID), q.b(6, 14, 24, 40, 9, 19, PRE), q.b(14, 80, 56, 57, 9, 10.4, 'rosa')))
@ob('boia', 'boia de sinalizacao', 'Pisca a cada tres ondas.', h=34, light=(4, 'vermelho'), fases=2)
def _(q, f): q.c(16, 17, 10, 0, 5, '#c2342c'); v = q.v; d = np.sqrt((v.x - 16) ** 2 + (v.y - 17) ** 2); q.put((v.z >= 5) & (v.z < 24) & (d < 8 - (v.z - 5) * .3), '#d9dde4'); q.put((v.z >= 11) & (v.z < 16) & (d < 8 - (v.z - 5) * .3), '#c2342c'); q.e(16, 17, 26, 2.6, 'vermelho' if f else '#5a1a1a')
@ob('guindaste', 'guindaste do porto', 'O gancho balanca sem vento.', n=(3, 3), h=58, light=(3, 'amarelo'), arq=True)
def _(q): c = '#d0902a'; [q.b(x, x + 6, y, y + 6, 0, 46, c) for x in (6, 84) for y in (6, 84)]; [q.t((x, 9, z), (x, 87, z + 16), 1.4, c) for x in (9, 87) for z in (4, 22)]; [q.t((9, y, z), (87, y, z + 16), 1.4, c) for y in (9, 87) for z in (4, 22)]; q.b(3, 93, 3, 93, 44, 48, esc(c, .85)); q.b(24, 72, 24, 66, 48, 57, '#3b4a5e'); q.b(28, 68, 66, 66.8, 50, 55, 'amarelo')
@linha('lanca_guindaste', 'lanca do guindaste', 'Trinta metros de aco sobre a agua.', 'FLOAT', h=20, eixos='v', arq=True)
def _(q, a, b, ts): c = '#d0902a'; [q.b(a, b, y, y + 3, 4, 7, c) for y in (6, 24)]; q.b(a, b, 15, 18, 14, 17, c); [(q.t((x0, 7.5, 5), (x0 + 16, 16.5, 15), 1, c), q.t((x0 + 16, 16.5, 15), (x0 + 32, 7.5, 5), 1, c), q.t((x0, 25.5, 5), (x0 + 16, 16.5, 15), 1, c), q.t((x0 + 16, 16.5, 15), (x0 + 32, 25.5, 5), 1, c)) for x0, i in ts]
@ob('farol_luz', 'lanterna do farol', 'Gira, conta ate sete e procura quem falta voltar.', n=(2, 2), h=48, light=(9, 'amarelo'), fases=4, suave=.85)
def _(q, f):
    q.c(32, 32, 24, 0, 5, MET); q.c(32, 32, 9, 5, 12, PRE); [q.c(32 + 22 * np.cos(k * .785), 32 + 22 * np.sin(k * .785), 1, 5, 34, MET) for k in range(8)]; q.c(32, 32, 25, 34, 37, '#a5342c'); v = q.v; d = np.sqrt((v.x - 32) ** 2 + (v.y - 32) ** 2); q.put((v.z >= 37) & (v.z < 46 - d * .36), '#a5342c'); an = f * np.pi / 2 + .4; q.e(32, 32, 20, 8, 'amarelo'); q.t((32, 32, 20), (32 + 19 * np.cos(an), 32 + 19 * np.sin(an), 20), 4, 'branco')

# ================================================================== sprawl
@ob('trailer_a', 'trailer', 'Rodas no bloco, luz acesa. Ha quem chame de lar.', 'CAIXA', n=(4, 2), dirs='s', h=44, light=(3, 'quente'))
def _(q):
    v = q.v; q.b(6, 118, 6, 56, 7, 36, '#b9bec8'); q.put((v.x > 6) & (v.x < 118) & (v.y > 6) & (v.y < 56) & (v.z >= 36) & (v.z < 39), '#8f95a1'); q.b(6, 118, 56, 56.8, 12, 17, '#c2603a'); q.b(70, 86, 56, 57, 7, 30, '#7d4a34'); q.b(82, 84, 57, 58, 17, 19, OURO); [(q.b(x, x + 18, 56, 57, 19, 31, PRE), q.b(x + 1.5, x + 16.5, 56.6, 57.6, 20.5, 29.5, 'quente')) for x in (14, 42)]; q.b(94, 110, 56, 57, 19, 31, '#26303c'); [q.t((x, 54, 5), (x, 58, 5), 6, PRE) for x in (28, 98)]; q.b(68, 88, 57, 62, 0, 4, MADC); q.c(100, 24, 4, 39, 44, ACO)
@ob('trailer_b', 'trailer velho', 'Ferrugem, adesivos e uma antena de garfos.', 'CAIXA', n=(4, 2), dirs='s', h=48, light=(3, 'verde'))
def _(q):
    v = q.v; q.put((v.x > 5) & (v.x < 122) & (v.y > 7) & (v.y < 56) & (v.z >= 6) & (v.z < 38 - ((v.x - 63) / 60) ** 6 * 10), '#5f8a80'); q.b(5, 122, 56, 56.8, 8, 14, FER); q.b(20, 36, 56, 57, 6, 30, '#3a4f4a'); [(q.b(x, x + 20, 56, 57, 18, 30, PRE), q.b(x + 1.5, x + 18.5, 56.6, 57.6, 19.5, 28.5, c)) for x, c in ((46, 'verde'), (76, 'amarelo'))]; [q.t((x, 54, 5), (x, 58, 5), 6, PRE) for x in (54, 92)]; q.t((84, 24, 38), (84, 24, 47), .8, ACO); [q.t((84 - w, 24, z), (84 + w, 24, z), .6, ACO) for w, z in ((7, 41), (5, 44))]; q.b(18, 38, 57, 62, 0, 3.4, MET)
@ob('fogueira_tambor', 'tambor em chamas', 'Aquece as maos. Nao pergunte o que queima.', h=42, light=(6, 'laranja'), fases=2)
def _(q, f): q.c(16, 17, 8, 0, 19, FER); [q.r(16, 17, 8.5, 1, z, z + 1.4, '#6d3a20') for z in (1, 9, 17)]; rs = np.random.RandomState(f + 1); [q.c(16 + rs.uniform(-5, 5), 17 + rs.uniform(-5, 5), 1.8, 18, 18 + rs.uniform(6, 17), 'laranja' if k % 3 else 'amarelo') for k in range(12)]; [q.b(12 + k * 4, 13.6 + k * 4, 24.6, 25.4, 5, 8, 'laranja') for k in range(3)]
@ob('fogueira', 'fogueira', 'Historias de estrada e cafe requentado.', h=30, light=(7, 'laranja'), fases=2)
def _(q, f): [q.e(16 + 11 * np.cos(k * .7), 17 + 11 * np.sin(k * .7), 1.6, 3, '#6d727b', 2.6) for k in range(9)]; [q.t((16 + 8 * np.cos(k * 1.05), 17 + 8 * np.sin(k * 1.05), 1), (16, 17, 7), 1.7, MADE) for k in range(6)]; rs = np.random.RandomState(f + 4); [q.c(16 + rs.uniform(-4, 4), 17 + rs.uniform(-4, 4), 1.9, 4, 7 + rs.uniform(4, 16), 'laranja' if k % 3 else 'amarelo') for k in range(12)]
@ob('barraca_camping', 'barraca', 'Lona de para-quedas.', n=(2, 2), dirs='se', h=34, light=(2, 'quente'), suave=.8)
def _(q):
    v = q.v; d = ((v.x - 32) / 27) ** 2 + ((v.y - 32) / 26) ** 2 + (v.z / 25) ** 2; an = np.arctan2(v.y - 32, v.x - 32); q.put(d < 1, '#3f7d72'); q.put((d < 1) & (np.floor((an + .39) / .785) % 2 == 0), '#c9803a')
    for a in (.785, 2.356): q.path([(32 + 27.6 * np.cos(e) * np.cos(a), 32 + 26.6 * np.cos(e) * np.sin(a), 25.6 * np.sin(e)) for e in np.linspace(0, np.pi, 13)], .9, PRE)
    porta = (((v.x - 32) / 10) ** 2 + ((v.z) / 17) ** 2 < 1) & (v.y > 40); q.put(porta & (d < 1.01) & (d > .8), v.mat(NEON['quente'], .75)); q.put((np.abs(v.x - 32) < .7) & (v.y > 40) & (d < 1.02) & (d > .85) & (v.z < 17), PRE)
    [q.t((x, y, 6), (x2, y2, 0), .5, CREME) for x, y, x2, y2 in ((10, 48, 2, 60), (54, 48, 62, 60), (54, 14, 63, 6))]
@ob('sucata_a', 'monte de sucata', 'Canos, placas e meio androide.', n=(2, 2), h=36)
def _(q):
    rs = np.random.RandomState(11); q.e(32, 32, 0, 28, '#5a4636', 14)
    for k in range(26): x, y = rs.uniform(10, 54), rs.uniform(10, 54); z = 13 * (1 - ((x - 32) ** 2 + (y - 32) ** 2) / 900); c = (FER, MET, '#7a6a55', ACO, '#a5542c', '#3f5560')[rs.randint(6)]; t = rs.randint(3); an = rs.uniform(0, 3.1); (q.t((x - 8 * np.cos(an), y - 8 * np.sin(an), max(1, z)), (x + 8 * np.cos(an), y + 8 * np.sin(an), max(1, z + rs.uniform(0, 7))), 1.3, c) if t == 0 else q.b(x - 5, x + 5, y - 4, y + 4, max(0, z - 2), z + 4, c) if t == 1 else q.r(x, y, 5.5, 2.4, max(0, z - 1), z + 3, PRE))
    q.e(40, 46, 13, 3.6, '#d8d2cb'); q.e(41, 49, 13.4, .9, 'vermelho')
@ob('sucata_b', 'pilha de carcacas', 'Tres carros viraram um so.', n=(2, 2), h=48)
def _(q): v = q.v; [(q.b(5 + o, 59 + o, 14, 50, z, z + 9, c), q.b(18 + o, 46 + o, 17, 47, z + 9, z + 14, esc(c, .7)), [q.t((x + o, 49, z + 2), (x + o, 51.6, z + 2), 3.6, PRE) for x in (15, 48)]) for z, c, o in ((0, '#7a4a34', 0), (14, '#4a6a7a', 3), (28, '#8a7a3a', -2))]
@ob('pneus', 'pilha de pneus', 'Bom esconderijo.', h=32)
def _(q): [q.r(16 + o, 17, 10.5, 5.5, z, z + 6, PRE if k % 2 else '#262932') for k, (z, o) in enumerate(((0, 0), (6, 1.4), (12, -1), (18, .8)))]
@ob('sofa_rua', 'sofa rasgado', 'Molas a mostra. Melhor vista do bairro.', 'FLOAT', 'sn', (2, 1), h=26)
def _(q): c = '#7a6a45'; q.b(3, 61, 5, 29, 2, 9, c); q.b(3, 61, 3, 9, 2, 21, c); q.b(8, 31, 10, 30, 9, 11.4, esc(c, 1.15)); q.b(33, 56, 10, 30, 9, 10.6, esc(c, .9)); [q.b(x, x + 5, 5, 29, 2, 13, esc(c, .85)) for x in (3, 56)]; q.e(44, 18, 11, 3, CREME, 1.4); q.b(12, 18, 8.6, 9.6, 13, 18, '#4a3f2a')
@ob('ima', 'eletroima', 'Zumbe. Segure firme sua armadura.', 'FLOAT', n=(2, 2), h=40, light=(3, 'amarelo'), arq=True)
def _(q): q.c(32, 32, 20, 2, 9, '#4b505c'); q.r(32, 32, 20.6, 2, 4, 6, 'amarelo'); q.c(32, 32, 6, 9, 14, PRE); [q.t((32 + dx, 32 + dy, 12), (32, 32, 30), .9, ACO) for dx, dy in ((-12, -8), (12, -8), (0, 14))]; q.t((32, 32, 30), (32, 32, 40), 1.1, ACO); q.b(22, 40, 26, 40, -2, 3, '#7a4a34')

# ================================================================== escadas (a troca de andar vem do floorchange no items.xml)
def buraco(q, bordo, quina=(150, 158, 172)):
    """abertura no piso com os degraus descendo para o sul: moldura, poço escuro e a quina de cada degrau mais apagada."""
    q.b(0, 32, 0, 32, 0, 3, bordo); q.b(3, 29, 2, 30, 0, 3, None); q.b(3, 29, 2, 30, 0, .6, '#05060a')
    for k in range(7):
        c = mixc(quina, (6, 7, 12), k / 6.4); y = 3 + k * 3.8; q.b(4, 28, y, y + 1.5, 0, 1, c); q.b(4, 28, y - 1.6, y, 0, .8, mixc(c, (6, 7, 12), .55))
def lance(q, c, piso_, luz=None):
    for k in range(8): q.b(4, 28, 28 - k * 4, 32 - k * 4, 0, 4 + k * 4, c); q.b(4, 28, 28 - k * 4, 32 - k * 4, 3 + k * 4, 4 + k * 4, piso_); luz and q.b(5, 27, 31.4 - k * 4, 32 - k * 4, 2 + k * 4, 3 + k * 4, luz)
@ob('esc_lance_sobe', 'escada', 'Degraus de aco. Sobe.', 'SOBE', h=48)
def _(q): lance(q, '#4b505c', '#8b93a0'); [(q.t((x, 31, 13), (x, 1, 43), .8, ACO), q.t((x, 31, 0), (x, 31, 13), .8, ACO)) for x in (4, 28)]
@ob('esc_lance_desce', 'escada', 'Degraus de aco. Desce.', 'DESCE', h=8, contorno=False)
def _(q): buraco(q, '#6d7484'); q.b(0, 32, 30.6, 32, 2, 4, 'amarelo')
@ob('esc_madeira_sobe', 'escada de madeira', 'O terceiro degrau range.', 'SOBE', h=48)
def _(q): lance(q, MADE, MADC); [(q.t((x, 31, 13), (x, 1, 43), 1.1, MAD), q.b(x - 1.4, x + 1.4, 29.6, 32, 0, 16, MAD)) for x in (4, 28)]
@ob('esc_madeira_desce', 'escada de madeira', 'Desce rangendo.', 'DESCE', h=8, contorno=False)
def _(q): buraco(q, MAD, (176, 126, 74)); q.b(0, 32, 30.6, 32, 2, 4, MADC)
@ob('esc_rolante_sobe', 'escada rolante', 'Mantenha a direita.', 'SOBE', h=48, light=(3, 'ciano'))
def _(q): lance(q, '#3a4252', '#9aa3b2', 'ciano'); v = q.v; [q.put((np.abs(v.x - x) < 1.6) & (v.z < 45 - v.y) & (v.z > 30 - v.y) & (v.y > 0) & (v.y < 32), VID) for x in (3, 29)]; [q.t((x, 31, 14), (x, 1, 44), 1.4, PRE) for x in (3, 29)]
@ob('esc_rolante_desce', 'escada rolante', 'Mantenha a direita.', 'DESCE', h=12, light=(3, 'ciano'), contorno=False)
def _(q): buraco(q, '#4b5568'); [q.b(4, 28, 3 + k * 3.8, 3.8 + k * 3.8, 0, 1.2, q.v.mat(lum(NEON['ciano'], .95 - k * .13), .8)) for k in range(7)]; [q.b(x, x + 1.4, 1, 31, 0, 8, VID) for x in (1, 29.6)]
@ob('esc_elevador_sobe', 'elevador', 'Plataforma magnetica. Pise e suba.', 'SOBE', h=24, light=(5, 'ciano'), fases=2, ext=2)
def _(q, f):
    q.c(16, 16, 15.6, 0, 3, '#4b5568'); q.c(16, 16, 12.6, 2.4, 3.4, '#123845'); q.r(16, 16, 15.8, 1.6, 1.4, 3.4, 'ciano'); v = q.v
    for k in range(2): z0 = 8 + k * 7 + f * 3; q.put((np.abs(v.y - (z0 - 3 + np.abs(v.x - 16))) < 1.5) & (np.abs(v.x - 16) < 7) & (v.z > 3) & (v.z < 4), v.mat(NEON['ciano'], 1))
    for a in (.785, 2.356, 3.927, 5.498): x, y = 16 + 14.6 * np.cos(a), 16 + 14.6 * np.sin(a); q.c(x, y, 1.6, 3, 13, ACO); q.c(x, y, 1.7, 13, 16, 'ciano')
@ob('esc_elevador_desce', 'elevador', 'Plataforma magnetica. Pise e desca.', 'DESCE', h=16, light=(4, 'laranja'), fases=2, contorno=False)
def _(q, f):
    q.b(0, 32, 0, 32, 0, 1, '#565d6b'); q.c(16, 16, 14, 0, 1.4, '#080a10'); q.c(16, 16, 11, 0, 1.6, q.v.mat('#3a2410', .4)); q.r(16, 16, 15, 1.6, 0, 2.4, 'laranja'); v = q.v
    for k in range(2): z0 = 8 + k * 7 + f * 3; q.put((np.abs(v.y - (z0 + 4 - np.abs(v.x - 16))) < 1.5) & (np.abs(v.x - 16) < 6) & (v.z < 2.2), v.mat(NEON['laranja'], 1))
    for x, y in ((2.6, 2.6), (29.4, 2.6), (2.6, 29.4), (29.4, 29.4)): q.c(x, y, 1.5, 0, 8, ACO); q.c(x, y, 1.6, 8, 10, 'laranja')
@ob('esc_alcapao_desce', 'alcapao', 'Escada de marinheiro. Cuidado com a cabeca.', 'DESCE', h=20, light=(2, 'quente'), contorno=False)
def _(q): q.b(0, 32, 0, 32, 0, 1, '#4a4e59'); q.b(4, 28, 4, 29, 0, 3.4, '#7f8490'); q.b(6.5, 25.5, 6.5, 26.5, 0, 3.6, None); q.b(6.5, 25.5, 6.5, 26.5, 0, 1, q.v.mat('#5a4420', .35)); [q.b(10, 22, y, y + 1.6, 0, 1.4, ACO) for y in (9, 13.5, 18, 22.5)]; [q.b(x, x + 1.4, 7, 26, 0, 1.6, ACO) for x in (9.6, 21)]; q.t((10, 3, 14), (10, 7, 2), .8, 'amarelo'); q.t((22, 3, 14), (22, 7, 2), .8, 'amarelo'); q.t((10, 3, 14), (22, 3, 14), .8, 'amarelo')
@ob('esc_alcapao_sobe', 'escada de marinheiro', 'Leva ao telhado.', 'SOBE', h=48)
def _(q): [q.t((x, 20, 0), (x, 6, 42), 1.2, ACO) for x in (9, 23)]; [q.t((9, 20 - z * .333, z), (23, 20 - z * .333, z), .9, ACO) for z in range(4, 42, 5)]; q.b(8, 24, 18, 23, 0, 1.4, PRE)

def espiral(q, r, n, passo, giro, topo, lado, ini):
    """degraus em leque em volta do eixo (16, 16): n degraus, cada um passo px acima do anterior."""
    v = q.v; d = np.hypot(v.x - 16, v.y - 16); an = np.arctan2(v.y - 16, v.x - 16)
    for k in range(n):
        leque = (np.mod(an - ini - k * giro, 2 * np.pi) < giro * 1.06) & (d < r); z = passo * (k + 1)
        q.put(leque & (v.z >= max(0, z - 4.4)) & (v.z < z), lado); q.put(leque & (v.z >= z - 1.2) & (v.z < z), topo)
@ob('esc_caracol_sobe', 'escada em caracol', 'Pedra gasta por seculos de passos. Sobe.', 'SOBE', h=60, suave=.3)
def _(q):
    n, g, p, r, a0 = 11, .47, 3.6, 15.4, -.5; q.c(16, 16, 15.6, 0, 1, '#6d6759'); espiral(q, r, n, p, g, '#e0d8c4', '#857d6b', a0); q.c(16, 16, 2.6, 0, 50, '#b9b19d'); q.e(16, 16, 51, 3, OURO)
    mao = [(16 + (r - .6) * np.cos(a0 + (k + .5) * g), 16 + (r - .6) * np.sin(a0 + (k + .5) * g), p * (k + 1)) for k in range(n)]
    q.path([(x, y, z + 9) for x, y, z in mao], .9, OURO); [q.t((x, y, z), (x, y, z + 9), .5, '#8c6a24') for x, y, z in mao[::2]]
@ob('esc_caracol_desce', 'escada em caracol', 'Desce em espiral. Segure no corrimao.', 'DESCE', h=12, contorno=False)
def _(q):
    v = q.v; d = np.hypot(v.x - 16, v.y - 16); an = np.arctan2(v.y - 16, v.x - 16); q.b(0, 32, 0, 32, 0, 2, '#8f8774'); q.b(1, 31, 1, 31, 1.6, 2.2, '#aca48f'); q.put((d < 14) & (v.z < 3), None); q.put((d < 14) & (v.z < .6), '#05060a')
    for k in range(9): f = 1 - k / 9; q.put((np.mod(an - 1.1 + k * .6, 2 * np.pi) < .57) & (d < 13.4) & (v.z < 1), tuple(int(c * f ** 1.3) for c in (206, 198, 178)))
    q.c(16, 16, 2.4, 0, 6, '#b9b19d'); q.e(16, 16, 7, 2.4, OURO); q.r(16, 16, 15, 1.2, 1.6, 3, OURO)

# ================================================================== gente parada no tempo (o programa de treino): roupas do próprio Tibia, no meio de um passo
GENTE = {'pedestre_0': (128, (78, 114, 114, 114), 'Terno preto, pasta na mao. Nao pisca.'), 'pedestre_1': (132, (95, 95, 114, 114), 'Parou no meio de uma frase.'),
         'pedestre_2': (516, (39, 114, 95, 114), 'Todos aqui estao ligados ao sistema.'), 'pedestre_3': (136, (58, 114, 114, 114), 'O cafe na mao dela nao esfria.'),
         'pedestre_4': (138, (114, 95, 114, 114), 'Parada no tempo. Ela vai chegar atrasada.'), 'dama_verm': (140, (79, 94, 94, 94), 'A mulher de vermelho. Olhe de novo.')}
_ROUPAS = []


def pessoa(look, cores, dire, passo):
    if not _ROUPAS:
        import otpaths; from outfit import Outfits; _ROUPAS.append(Outfits(otpaths.DAT, otpaths.SPR))
    im, _ = _ROUPAS[0].image(look, dire, passo, cores); q = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); q.alpha_composite(im, (64 - im.width - 8, 64 - im.height - 8)) if im.width <= 56 else q.alpha_composite(im.crop((8, 8, 64, 64)), (0, 0)); return q


for k, (look, cores, d) in GENTE.items():
    _reg_unid(k, lambda look=look, cores=cores: [[pessoa(look, cores, di, 1 + di % 2)] for di in (2, 0, 1, 3)], pessoa, look, cores)
    for i, s in enumerate('snew'): _add('%s_%s' % (k, s), 'pedestre' if k != 'dama_verm' else 'mulher de vermelho', d, 'CAIXA', None, None, (1, 1, 1), k, (i,))

# ================================================================== hologramas gigantes (camada suspensa): pontilhado, porque o Tibia não tem meia transparência
def _holo(a, tom, fase, passo=3):
    """imagem (lum 0..1, máscara) -> holograma: linhas de varredura que andam com a fase, contorno aceso e miolo vazado."""
    lum_, m = a; h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w]
    viz = np.pad(m, 1)[:-2, 1:-1] & np.pad(m, 1)[2:, 1:-1] & np.pad(m, 1)[1:-1, :-2] & np.pad(m, 1)[1:-1, 2:]
    borda = m & ~viz; linha_ = (yy + fase * 2) % 6 < 2
    cheio = m & (((xx + yy) % 2 == 0) | (lum_ > .55) & (yy % 2 == 0) | linha_ & (xx % 2 == 0) | (lum_ > .8))
    base = np.array(NEON[tom], float); out = np.zeros((h, w, 4), np.uint8)
    k = np.clip(.35 + lum_ * .75 + linha_ * .12, 0, 1.25)[..., None]
    out[..., :3] = np.clip(base * k + 255 * np.clip(lum_ - .62, 0, 1)[..., None] * .9, 0, 255); out[..., 3] = cheio * 255
    out[borda] = (*np.clip(base * 1.1 + 40, 0, 255).astype(int), 255)
    return Image.fromarray(out, 'RGBA')


def _fatia(im, nx, ny):
    q = Image.new('RGBA', (nx * 32, ny * 32), (0, 0, 0, 0)); q.alpha_composite(im, ((q.width - im.width) // 2, q.height - im.height))
    return [q.crop((i * 32, j * 32, i * 32 + 32, j * 32 + 32)) for j in range(ny) for i in range(nx)]


def bailarina(pose):
    """silhueta sombreada (lum, máscara) de 128 x 160: 'quinta' = braços em arco e pé no joelho; 'arabesque' = de perfil, perna estendida."""
    yy, xx = np.mgrid[0:160, 0:128]; L_ = np.zeros((160, 128))
    def disco(x, y, r, ry, l):
        d = ((xx - x) / r) ** 2 + ((yy - y) / ry) ** 2; m = d <= 1; L_[m] = np.clip(l + .3 * (-(xx - x) / r * .6 - (yy - y) / ry * .5) - .12 * d, .06, 1)[m]
    def membro(pts, rs, l):
        for (x0, y0), (x1, y1), r0, r1 in zip(pts, pts[1:], rs, rs[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5) + 1
            for i in range(n + 1): t = i / n; r = r0 + (r1 - r0) * t; disco(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, l)
    def saia(cx, cy, rx, ry, giro):
        c, s_ = np.cos(giro), np.sin(giro); u, v = (xx - cx) * c + (yy - cy) * s_, -(xx - cx) * s_ + (yy - cy) * c; d = (u / rx) ** 2 + (v / ry) ** 2; m = d <= 1 + .12 * np.sin(np.arctan2(v / ry, u / rx) * 18)
        L_[m] = np.clip(.5 + .28 * np.sin(np.arctan2(v / ry, u / rx) * 18) + .25 * d, .1, 1)[m]
    if pose == 'quinta':
        membro([(57, 60), (36, 40), (38, 22), (57, 9)], (4.2, 3.4, 2.8, 2), .55); membro([(71, 60), (92, 40), (90, 22), (71, 9)], (4.2, 3.4, 2.8, 2), .5)
        membro([(68, 94), (96, 110), (68, 126)], (7.5, 5.6, 2.6), .42); membro([(61, 94), (62, 124), (64, 148), (64, 158)], (7.8, 5.4, 3.6, 2), .55)
        saia(64, 92, 46, 11, 0); membro([(64, 88), (64, 72), (64, 62)], (7, 9.5, 11), .55); membro([(64, 60), (64, 48)], (4, 3.4), .6); disco(64, 25, 5.4, 4.6, .3); disco(64, 38, 8.6, 10.6, .7)
        for x in (60, 68): L_[37, x - 2:x + 2] = .08
        L_[44, 62:67] = .1; L_[29:33, 56:73] *= .55
    else:
        membro([(60, 62), (84, 54), (106, 58)], (3.8, 3, 1.8), .42); membro([(72, 92), (98, 82), (126, 62)], (7.6, 5, 2), .45); membro([(66, 94), (65, 124), (62, 148), (61, 158)], (7.8, 5.4, 3.6, 2), .55)
        saia(70, 90, 34, 9, -.28); membro([(68, 88), (60, 72), (55, 62)], (7.4, 8.6, 9), .55); membro([(52, 62), (30, 52), (6, 42)], (4, 3, 1.8), .6); membro([(54, 58), (48, 48)], (4, 3.4), .6); disco(57, 31, 5, 4.6, .3); disco(47, 38, 8.4, 9.6, .7)
        L_[38, 40:44] = .08; L_[44, 39:43] = .12
    return L_, L_ > 0


def holo_pessoa(pose, tom, fases=2):
    fs = [_fatia(_holo(bailarina(pose), tom, f), 4, 5) for f in range(fases)]; return [[f[i] for f in fs] for i in range(20)]


def holo_carpa(tom, fases=2):
    """carpa vista de cima, nadando no ar."""
    fs = []
    for f in range(fases):
        im = Image.new('L', (160, 64), 0); d = ImageDraw.Draw(im); s = (-1) ** f * 3
        d.polygon([(118, 32 + s), (156, 10 + 2 * s), (146, 32 + s), (156, 56 + s), (118, 36 + s)], fill=130)
        d.polygon([(52, 20), (74, 2 + s), (84, 20)], fill=120); d.polygon([(52, 44), (74, 62 + s), (84, 44)], fill=120)
        d.polygon([(8, 32), (18, 20), (44, 14), (84, 17), (124, 29 + s), (124, 37 + s), (84, 47), (44, 50), (18, 44)], fill=150)
        for x, y, r in ((38, 27, 9), (66, 38, 8), (92, 28, 6)): d.ellipse((x - r, y - r * .7, x + r, y + r * .7), fill=245)
        d.line([(30, 32), (120, 33 + s)], fill=205); d.ellipse((15, 24, 19, 28), fill=255); d.ellipse((15, 36, 19, 40), fill=255); d.line([(8, 30), (1, 24)], fill=200); d.line([(8, 34), (1, 41)], fill=200)
        l = np.asarray(im) / 255.; fs.append(_fatia(_holo((l, l > 0), tom, f), 5, 2))
    return [[f[i] for f in fs] for i in range(10)]


for k, (pose, tom, d) in {'holo_gigante': ('quinta', 'rosa', 'Voce parece solitario. Eu posso consertar isso.'), 'holo_bailarina': ('arabesque', 'ciano', 'Ela danca desde que o teatro faliu. Ninguem achou o interruptor.')}.items():
    _reg_unid(k, lambda pose=pose, tom=tom: holo_pessoa(pose, tom), holo_pessoa, pose, tom); GRUPO[k] = (4, 5)
    for i in range(20): _add('%s_%d' % (k, i), 'bailarina holografica', d, 'FLOAT', (5, tom) if i == 13 else None, None, (1, 1, 1), k, (i,))
for tom in ('laranja', 'ciano'):
    k = 'holo_carpa_' + tom; _reg_unid(k, lambda tom=tom: holo_carpa(tom), holo_carpa, tom); GRUPO[k] = (5, 2)
    for i in range(10): _add('%s_%d' % (k, i), 'carpa holografica', 'Nada no ar, contra a corrente.', 'FLOAT', (4, tom) if i == 5 else None, None, (1, 1, 1), k, (i,))


_reg_unid('arvore_holo', arvore_holo, arvore_holo); _add('arvore_holo', 'arvore holografica', 'Folhas de luz. A sombra tambem e projetada.', 'SOLID', (5, 'verde'), None, (1, 1, 1), 'arvore_holo', (0,))


# ================================================================== quadra de rua, bicicletas, cavaletes
def quadra():
    im = Image.new('RGBA', (32 * 7, 32 * 6), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (226, 228, 214, 255)
    d.rectangle((3, 3, 220, 188), outline=c, width=2); d.rectangle((80, 3, 143, 92), outline=c, width=2); d.arc((80, 60, 143, 124), 0, 180, fill=c, width=2); d.arc((26, -72, 197, 140), 14, 166, fill=c, width=2); d.arc((86, 164, 137, 212), 180, 360, fill=c, width=2)
    a = np.asarray(im).copy(); rs = np.random.RandomState(5); a[rs.rand(*a.shape[:2]) < .16] = 0
    return [[q] for q in _fatia(Image.fromarray(a, 'RGBA'), 7, 6)]


_reg_unid('quadra', quadra, quadra); GRUPO['quadra'] = (7, 6)
for i in range(42): _add('quadra_%d' % i, 'quadra de rua', 'Tres contra tres. Quem perde paga o lamen.', 'CHAO', None, None, (1, 1, 1), 'quadra', (i,))


@ob('cesta', 'cesta de basquete', 'O aro ja viu dias melhores.', dirs='s', h=74, ext=10, light=(2, 'laranja'))
def _(q): q.c(16, 8, 5, 0, 3, PRE); q.c(16, 8, 2, 2, 52, ACO); q.t((16, 8, 50), (16, 16, 54), 1.8, ACO); q.b(1, 31, 15, 17, 46, 68, BRA); q.b(1, 31, 16.4, 17.4, 46, 47.4, 'laranja'); q.b(1, 31, 16.4, 17.4, 66.6, 68, 'laranja'); q.b(9, 23, 16.6, 17.6, 50, 51.4, 'laranja'); q.b(9, 23, 16.6, 17.6, 58, 59.4, 'laranja'); q.b(9, 10.4, 16.6, 17.6, 50, 59, 'laranja'); q.b(21.6, 23, 16.6, 17.6, 50, 59, 'laranja'); q.r(16, 23, 6, 1.6, 49, 50.6, 'laranja'); [q.t((16 + 5.4 * np.cos(a), 23 + 5.4 * np.sin(a), 49), (16 + 3 * np.cos(a), 23 + 3 * np.sin(a), 42), .5, BRA) for a in np.arange(0, 6.28, .9)]
@ob('bola', 'bola de basquete', 'Alguem saiu correndo no meio do jogo.', 'FLOAT', h=12, suave=1)
def _(q): q.e(18, 20, 4.6, 4.6, '#c86a24'); q.r(18, 20, 4.8, .7, 4.2, 5, PRE)
@ob('bicicleta', 'bicicleta', 'Presa com tres cadeados. Falta uma roda na outra.', 'FLOAT', 'se', (2, 1), h=34)
def _(q):
    c = '#2f8f9a'
    for x in (12, 46): q.v.put((np.abs(q.v.y - 16) < 1) & (np.abs(np.hypot(q.v.x - x, q.z - 9) - 8) < 1.2), PRE); q.b(x - 1, x + 1, 14.6, 17.4, 8, 10, CRO)
    q.path([(12, 16, 9), (26, 16, 9), (40, 16, 21), (20, 16, 21), (12, 16, 9)], 1, c); q.path([(26, 16, 9), (19, 16, 25)], 1, c); q.path([(46, 16, 9), (40, 16, 21), (39, 16, 28)], 1, c); q.b(15, 23, 14, 18, 25, 27, PRE); q.t((38, 11, 28), (38, 21, 28), .9, CRO); q.b(44, 47, 15, 17, 20, 22, 'branco'); q.b(8, 10, 15, 17, 18, 20, 'vermelho')
for _k, (_t, _c, _d) in enumerate((('麺', 'laranja', 'Hoje: lamen de proteina. Amanha tambem.'), ('酒', 'rosa', 'Dose dupla ate as tres da manha.'), ('珈', 'ciano', 'Cafe de verdade. Quase.'))):
    @ob('cavalete_%d' % _k, 'cavalete', _d, h=30, light=(2, _c))
    def _(q, t=_t, c=_c): q.t((7, 24, 0), (7, 17, 24), 1.3, MADE); q.t((25, 24, 0), (25, 17, 24), 1.3, MADE); q.t((7, 10, 0), (7, 17, 24), 1.2, MADE); q.t((25, 10, 0), (25, 17, 24), 1.2, MADE); q.b(6, 26, 21, 23.4, 4, 24, '#14181f'); q.texto(t, 0, 23.6, 6, 14, c, 1.0, centro=16); q.b(6, 26, 21, 23.8, 23.6, 24.8, c)
