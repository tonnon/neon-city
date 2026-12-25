"""assentos, mesas, balcões, estantes, quarto, cozinha, banheiro e enfeites de parede."""
import numpy as np
from objetos import ob, linha, D, NEON, lum, mixc, hexc, MAD, MADC, MADE, MET, ACO, CRO, PRE, GRA, BRA, CREME, CONC, FER, OURO, VID, TELA, VERDE, FOLHA, TERRA, COURO

esc = lambda c, k: lum(hexc(c) if isinstance(c, str) else c, k)

# ------------------------------------------------------------------ assentos (não bloqueiam: o jogador senta)
def poltrona(q, c, L=32):
    for x in (5, L - 7):
        for y in (7, 26): q.b(x, x + 2, y, y + 2, 0, 3, MADE)
    q.b(3, L - 3, 4, 29, 3, 8, c)
    n = max(1, round(L / 32)); w = (L - 14) / n
    for i in range(n): q.b(7 + i * w + .5, 7 + (i + 1) * w - .5, 9, 30, 8, 11, esc(c, 1.18))
    q.b(3, L - 3, 3, 9, 3, 24, c); q.t((5, 5, 24), (L - 5, 5, 24), 3, esc(c, 1.12))
    for i in range(n):
        for k in (1, 2, 3): q.b(7 + i * w + k * w / 4 - .5, 7 + i * w + k * w / 4 + .5, 8.5, 9.5, 15, 21, esc(c, .6))
    for x in (3, L - 8): q.b(x, x + 5, 5, 29, 3, 13, c); q.t((x + 2.5, 6, 13.5), (x + 2.5, 28, 13.5), 2.6, esc(c, 1.12))
for k, c in (('verm', COURO['verm']), ('preta', COURO['preta']), ('creme', COURO['creme']), ('verde', COURO['verde'])):
    ob('poltrona_' + k, 'poltrona de couro', 'Funda e gasta. Boa para ouvir verdades dificeis.', 'FLOAT', 'snew', h=30)(lambda q, c=c: poltrona(q, c))
for k in ('preta', 'verm', 'creme', 'azul'):
    ob('sofa_' + k, 'sofa', 'Alguem dormiu aqui mais de uma vez.', 'FLOAT', 'snew', (2, 1), h=30)(lambda q, c=COURO[k]: poltrona(q, c, 64))

@ob('cadeira', 'cadeira', 'Metal frio e encosto reto.', 'FLOAT', 'snew', h=28)
def _(q):
    for x in (9, 21):
        for y in (11, 23): q.t((x + 1, y + 1, 0), (x + 1, y + 1, 10), 1, MET)
    q.b(8, 24, 10, 26, 10, 12, ACO); q.b(9, 23, 11, 25, 12, 13, PRE)
    q.b(8, 10, 9, 11, 10, 26, MET); q.b(22, 24, 9, 11, 10, 26, MET); q.b(8, 24, 9, 11, 18, 26, ACO)

@ob('cadeira_mad', 'cadeira de madeira', 'Rangeu a noite inteira.', 'FLOAT', 'snew', h=28)
def _(q):
    for x in (9, 21):
        for y in (11, 23): q.b(x, x + 2, y, y + 2, 0, 10, MADE)
    q.b(8, 24, 10, 26, 10, 12, MADC)
    q.b(8, 10, 9, 11, 10, 27, MAD); q.b(22, 24, 9, 11, 10, 27, MAD)
    for z in (15, 19, 23): q.b(8, 24, 9, 10.5, z, z + 2, MADC)

@ob('cad_esc', 'cadeira de escritorio', 'Ainda quente.', 'FLOAT', 'snew', h=30)
def _(q):
    for a in range(5): q.t((16, 17, 2), (16 + 7 * np.cos(a * 1.257), 17 + 7 * np.sin(a * 1.257), 1.5), 1, PRE)
    q.c(16, 17, 1.5, 2, 9, ACO); q.b(8, 24, 10, 26, 9, 12, GRA); q.b(9, 23, 7, 10, 13, 27, GRA); q.b(10, 22, 9.5, 10.5, 15, 25, '#4a5263')
    for x in (6, 24): q.b(x, x + 2, 12, 22, 15, 16.5, PRE); q.b(x, x + 2, 16, 18, 10, 15, PRE)

for k in ('ciano', 'rosa', 'verm'):
    @ob('banqueta_' + k, 'banqueta de bar', 'Giratoria. O dono conhece cada arranhao.', 'FLOAT', h=20)
    def _(q, k=k):
        q.c(16, 16, 6, 0, 1.5, MET); q.c(16, 16, 1.6, 1, 11, CRO); q.r(16, 16, 5, 1.2, 4, 5.2, CRO)
        q.c(16, 16, 7, 11, 14, {'ciano': '#1f5f70', 'rosa': '#7d2658', 'verm': COURO['verm']}[k]); q.r(16, 16, 7.4, 1, 11, 12, q.v.mat(NEON['vermelho' if k == 'verm' else k], .9))

@ob('puff', 'almofada', 'Para sentar no chao sem cerimonia.', 'FLOAT', h=12)
def _(q): q.e(16, 16, 4, 10, '#6b3a7a', 5); q.b(14, 18, 14, 18, 8, 9.5, '#8f58a0')

@linha('banco_led', 'banco de concreto', 'Frio, com um filete de LED embaixo.', 'FLOAT', h=14)
def _(q, a, b, ts):
    q.b(a + 2, b - 2, 9, 25, 6, 10, '#8d919c'); q.b(a + 4, b - 4, 11, 23, 0, 6, '#4a4e59'); q.b(a + 3, b - 3, 24, 25, 4.5, 6, 'ciano')

@linha('assento', 'banco estofado', 'Couro sintetico colado na parede.', 'FLOAT', h=26)
def _(q, a, b, ts):
    c = COURO['verm']
    q.b(a, b, 6, 26, 0, 4, PRE); q.b(a, b, 5, 27, 4, 10, c); q.b(a, b, 2, 8, 4, 24, c); q.b(a, b, 7.5, 8.5, 21, 22, esc(c, 1.4))
    for x0, i in ts: q.b(x0, x0 + 1, 5, 27, 9, 10.5, esc(c, .6)); q.b(x0, x0 + 1, 7.5, 8.5, 10, 24, esc(c, .6)); q.b(x0 + 16, x0 + 17, 7.5, 8.5, 10, 24, esc(c, .6))

@linha('igreja', 'banco de oracao', 'Madeira gasta por joelhos.', 'FLOAT', h=22)
def _(q, a, b, ts):
    q.b(a + 1, b - 1, 10, 24, 7, 9, MADC); q.b(a + 1, b - 1, 7, 10, 7, 20, MAD)
    for x0, i in ts: q.b(x0 + 2, x0 + 4, 8, 24, 0, 8, MADE)

# ------------------------------------------------------------------ mesas
def tampo(q, c, r=13, z=15):
    q.c(16, 16, 6, 0, 1.5, PRE); q.c(16, 16, 2, 1, z - 2, MET); q.c(16, 16, r, z - 2, z, c)
@ob('mesa_mad', 'mesa redonda', 'Marcas de copo por toda parte.', h=24)
def _(q): tampo(q, MADC); q.c(12, 14, 2, 15, 19, VID); q.c(20, 18, 2.4, 15, 17, CREME)
@ob('mesa_neon', 'mesa de bar', 'O tampo acende quando alguem apoia o copo.', h=26, light=(2, 'ciano'))
def _(q):
    tampo(q, '#27303f'); q.r(16, 16, 13.3, 1.2, 13.5, 15, 'ciano'); q.c(11, 15, 1.8, 15, 21, q.v.mat('#c56a2a', .4)); q.c(19, 12, 1.8, 15, 20, VID); q.c(19, 20, 3, 15, 16, ACO)
@ob('mesa_rest', 'mesa posta', 'Toalha branca, talheres certos. Causa e efeito.', h=28)
def _(q):
    q.c(16, 16, 13, 6, 15, BRA); q.c(16, 16, 11, 0, 7, '#c4c9d4'); q.c(10, 16, 3.4, 15, 15.8, '#f4f6fa'); q.c(22, 16, 3.4, 15, 15.8, '#f4f6fa')
    q.c(16, 13, 1, 15, 21, CRO); q.e(16, 13, 23, 2, 'quente'); q.c(12, 21, 1.4, 15, 19, q.v.mat('#8c1f2f', .2)); q.c(21, 10, 1.4, 15, 19, VID)
@ob('mesa_centro', 'mesa de centro', 'Vidro escuro, uma revista e um cinzeiro.', h=14)
def _(q):
    for x in (5, 25):
        for y in (8, 23): q.b(x, x + 2, y, y + 2, 0, 7, CRO)
    q.b(3, 29, 6, 27, 7, 9, '#31404c'); q.b(8, 15, 11, 18, 9, 9.6, '#b9543f'); q.c(22, 20, 2.4, 9, 10.5, ACO)
@ob('mesa_pilulas', 'as duas pilulas', 'Um copo de agua, uma pilula vermelha e uma azul. Depois daqui nao ha volta.', h=24, light=(2, 'branco'))
def _(q):
    q.c(16, 16, 7, 0, 1.5, MADE); q.c(16, 16, 2, 1, 12, MAD); q.c(16, 16, 12, 12, 14, MADC); q.r(16, 16, 12.4, 1.4, 12, 14, OURO)
    q.c(16, 10, 2.6, 14, 21, q.v.mat('#8fc6da', .35)); q.c(16, 10, 1.8, 14, 19, q.v.mat('#d7f1fa', .5))
    q.c(10, 19, 3.8, 14, 14.6, BRA); q.c(22, 19, 3.8, 14, 14.6, BRA)
    q.t((8.4, 19, 16), (11.6, 19, 16), 1.5, 'vermelho'); q.t((20.4, 19, 16), (23.6, 19, 16), 1.5, 'azul')
@linha('mesa_longa', 'mesa comprida', 'Cabem todos. Quase nunca vem todos.', h=26)
def _(q, a, b, ts):
    q.b(a, b, 4, 28, 13, 15, MADC); q.b(a, b, 5, 27, 11, 13, MAD)
    for x0, i in ts:
        q.b(x0 + 14, x0 + 18, 13, 19, 0, 11, MADE)
        q.c(x0 + 9, 9, 3, 15, 15.8, BRA); q.c(x0 + 23, 23, 3, 15, 15.8, BRA); q.c(x0 + 15, 22, 1.3, 15, 19, VID)
        if i % 2: q.c(x0 + 16, 15, 1, 15, 20, CRO); q.e(x0 + 16, 15, 21.5, 1.6, 'quente')
        else: q.c(x0 + 16, 15, 4, 15, 17, '#b06a33'); q.e(x0 + 16, 15, 17.5, 2.6, '#8f3b2a')
@linha('mesa_reuniao', 'mesa de reuniao', 'Vidro negro. As decisoes que afundam bairros saem daqui.', h=24, light=(2, 'ciano'))
def _(q, a, b, ts):
    q.b(a, b, 3, 29, 12, 15, '#262b38'); q.b(a, b, 28, 29.5, 12.5, 13.5, 'ciano')
    for x0, i in ts:
        q.b(x0 + 12, x0 + 20, 10, 22, 0, 12, PRE)
        q.b(x0 + 5, x0 + 13, 6, 11, 15, 15.6, q.v.mat(lum(NEON['ciano'], .5), .7)); q.b(x0 + 18, x0 + 27, 21, 26, 15, 15.6, BRA)
        if i == 1: q.e(x0 + 16, 16, 19, 3, q.v.mat(NEON['ciano'], .8))
@ob('mesa_xadrez', 'tabuleiro de xadrez', 'Partida imortal: a dama foi sacrificada. Mate em um.', h=24)
def _(q):
    q.b(7, 25, 7, 25, 0, 2, MADE); q.c(16, 16, 3, 2, 11, MAD); q.b(4, 28, 4, 28, 11, 13, MAD)
    for i in range(8):
        for j in range(8): q.b(5 + i * 2.75, 7.75 + i * 2.75, 5 + j * 2.75, 7.75 + j * 2.75, 13, 13.5, CREME if (i + j) % 2 else '#3a2418')
    for i, j, c, hh in ((0, 0, PRE, 5), (3, 1, PRE, 3), (6, 0, PRE, 4), (1, 6, BRA, 3), (4, 5, BRA, 5), (6, 7, BRA, 4), (2, 3, BRA, 3), (5, 2, PRE, 3)):
        q.c(6.4 + i * 2.75, 6.4 + j * 2.75, 1.1, 13.5, 13.5 + hh, c)

def pc(q, x0, x1, cor, seed, tipo='codigo'):
    q.b((x0 + x1) / 2 - 2, (x0 + x1) / 2 + 2, 7, 10, 15, 18, PRE); q.b(x0, x1, 6, 9, 17, 28, PRE); q.tela(x0 + 1, x1 - 1, 10, 18, 27, cor, seed, tipo=tipo)
@ob('mesa_pc', 'estacao de trabalho', 'O cursor pisca. Alguem saiu no meio da frase.', dirs='snew', h=32, light=(2, 'verde'))
def _(q):
    q.b(1, 31, 3, 27, 13, 15, '#5d6472'); q.b(2, 4, 5, 26, 0, 13, GRA); q.b(22, 30, 5, 26, 0, 13, GRA); q.b(23, 29, 26, 27, 4, 11, '#666f80')
    pc(q, 5, 21, 'verde', 3); q.b(7, 19, 16, 21, 15, 16, GRA); q.b(8, 18, 17, 20, 16, 16.4, ACO); q.c(26, 12, 1.8, 15, 19, BRA); q.b(23, 29, 18, 24, 15, 15.6, BRA)
@ob('mesa_chefe', 'mesa do chefe', 'Madeira de verdade, coisa rara. Uma placa sem nome.', dirs='sn', n=(2, 1), h=32, light=(2, 'quente'))
def _(q):
    q.b(2, 62, 3, 28, 14, 17, MAD); q.b(4, 18, 5, 26, 0, 14, MADE); q.b(46, 60, 5, 26, 0, 14, MADE); q.b(18, 46, 24, 26, 3, 14, MADE)
    for x in (6, 48):
        for z in (3, 8): q.b(x, x + 10, 26, 27, z, z + 4, MAD); q.b(x + 4, x + 6, 27, 28, z + 1.5, z + 2.5, OURO)
    pc(q, 24, 42, 'ciano', 5, 'graf'); q.c(10, 11, 2.6, 17, 18, OURO); q.t((10, 11, 18), (10, 11, 25), .8, OURO); q.b(6, 14, 8, 14, 25, 28, '#2f7a4a'); q.b(7, 13, 14, 14.5, 25, 27, 'quente')
    q.b(46, 58, 10, 19, 17, 18, BRA); q.b(28, 38, 20, 23, 17, 19, OURO)
@ob('escrivaninha', 'escrivaninha', 'Papeis, cartas antigas e um abajur.', dirs='sn', h=30, light=(3, 'quente'))
def _(q):
    q.b(2, 30, 4, 26, 13, 15, MAD); q.b(3, 11, 6, 25, 0, 13, MADE); q.b(27, 29, 6, 25, 0, 13, MADE); q.b(4, 10, 25, 26, 7, 11, MAD)
    q.c(25, 9, 2, 15, 16, OURO); q.c(25, 9, .8, 16, 22, OURO); q.c(25, 9, 4, 22, 26, 'quente'); q.b(6, 14, 9, 17, 15, 15.6, CREME); q.b(9, 18, 15, 22, 15.6, 16.2, BRA); q.b(5, 9, 18, 22, 15, 18, '#7a2f2a')

# ------------------------------------------------------------------ balcões (contínuos)
@linha('balcao_bar', 'balcao', 'Cotovelos ja poliram a madeira.', h=30, light=(2, 'rosa'))
def _(q, a, b, ts):
    q.b(a, b, 9, 25, 0, 17, MADE); q.b(a, b, 6, 28, 17, 20, MAD); q.b(a, b, 27.5, 28.5, 18, 19, OURO); q.b(a, b, 25, 26, 14.5, 16, 'rosa'); q.t((a, 27, 4), (b, 27, 4), .9, OURO)
    for x0, i in ts:
        q.b(x0 + 1, x0 + 15, 25, 25.7, 3, 13, MAD); q.b(x0 + 17, x0 + 31, 25, 25.7, 3, 13, MAD)
        if i == 0: q.c(x0 + 9, 18, 2, 20, 25, q.v.mat('#d08a2a', .4)); q.c(x0 + 9, 18, 2, 25, 26, BRA)
        if i == 1: q.c(x0 + 20, 14, 1.6, 20, 28, '#2c5a35'); q.c(x0 + 24, 20, 1.8, 20, 23, VID)
        if i == 2: q.c(x0 + 12, 20, 3.2, 20, 21.4, CREME); q.c(x0 + 25, 13, 1.7, 20, 25, VID)
        if i == 3: q.c(x0 + 17, 11, 2.4, 20, 26, CRO); q.t((x0 + 17, 11, 25), (x0 + 17, 16, 25), .9, CRO)
@linha('balcao_loja', 'balcao de vitrine', 'Vidro trincado, etiqueta sem preco.', h=30, light=(3, 'ciano'))
def _(q, a, b, ts):
    q.b(a, b, 8, 26, 0, 5, GRA); q.b(a, b, 8, 11, 5, 18, GRA); q.b(a, b, 11, 25, 5, 6, q.v.mat(lum(NEON['branco'], .7), .6)); q.b(a, b, 8, 26, 18, 20, ACO); q.b(a, b, 12, 24, 19, 20.2, VID); q.b(a, b, 25, 26, 4, 5.5, 'ciano')
    for x0, i in ts:
        q.b(x0, x0 + 1, 24.5, 26, 5, 18, ACO)
        if i == 0: q.b(x0 + 5, x0 + 14, 14, 22, 6, 11, '#3b4252'); q.b(x0 + 6, x0 + 13, 22, 22.6, 7, 10, 'ciano'); q.t((x0 + 19, 18, 8), (x0 + 28, 18, 8), 1.6, CRO)
        if i == 1: q.e(x0 + 9, 18, 10, 3.6, CREME); q.e(x0 + 21, 18, 9, 3, 'verde')
        if i == 2: q.b(x0 + 4, x0 + 28, 15, 21, 6, 8, '#6d2d3a'); q.t((x0 + 7, 18, 10), (x0 + 24, 18, 10), 1.3, ACO); q.b(x0 + 8, x0 + 12, 17, 19, 7, 11, PRE)
        if i == 3: q.frascos(x0 + 4, x0 + 28, 19, 6, 8, 5, passo=4)
@linha('balcao_metal', 'bancada de inox', 'Lavada mil vezes, ainda cheira a gengibre.', h=30)
def _(q, a, b, ts):
    q.b(a, b, 7, 26, 0, 16, ACO); q.b(a, b, 5, 28, 16, 18, CRO); q.b(a, b, 25.5, 26.5, 2, 3, MET)
    for x0, i in ts:
        q.b(x0 + 2, x0 + 30, 26, 26.6, 4, 14, '#9da7b6'); q.b(x0 + 13, x0 + 19, 26.6, 27.4, 11, 12, PRE)
        if i == 0: q.c(x0 + 11, 15, 5.5, 18, 26, MET); q.c(x0 + 11, 15, 4.6, 25, 26.2, q.v.mat('#d9913a', .3))
        if i == 1: q.b(x0 + 6, x0 + 24, 9, 23, 18, 19, MADC); q.b(x0 + 9, x0 + 13, 11, 20, 19, 20.5, '#3f8a45'); q.t((x0 + 17, 12, 20), (x0 + 21, 21, 20), .9, CRO)
        if i == 2: q.b(x0 + 7, x0 + 25, 9, 22, 17, 18.2, '#3a4350'); q.path([(x0 + 16, 7, 18), (x0 + 16, 7, 26), (x0 + 16, 13, 26)], .9, CRO)
        if i == 3:
            for k in range(3): q.c(x0 + 8 + k * 8, 17, 3.2, 18, 20 + k, BRA)
@linha('balcao_recep', 'recepcao', 'Um sorriso treinado mora do outro lado.', h=30, light=(3, 'branco'))
def _(q, a, b, ts):
    q.b(a, b, 8, 26, 0, 18, '#c9ced8'); q.b(a, b, 6, 28, 18, 20, '#3a4252'); q.b(a, b, 26, 27, 2, 3.5, 'branco'); q.b(a, b, 26, 27, 15, 16, 'ciano')
    for x0, i in ts:
        q.b(x0, x0 + 1, 26, 26.5, 4, 15, '#9aa2b1')
        if i in (0, 2): q.b(x0 + 9, x0 + 11, 12, 14, 20, 23, PRE); q.b(x0 + 3, x0 + 17, 11, 13, 22, 30, GRA); q.b(x0 + 22, x0 + 28, 16, 23, 20, 20.6, BRA)
        if i == 1: q.c(x0 + 16, 17, 2.5, 20, 23, OURO); q.e(x0 + 16, 17, 23, 1.6, OURO)
        if i == 3: q.c(x0 + 20, 15, 3, 20, 23, BRA); q.e(x0 + 20, 15, 26, 4, FOLHA)
@linha('bancada', 'bancada de oficina', 'Ferramentas, solda e uma peca que sobrou.', h=32, light=(2, 'laranja'))
def _(q, a, b, ts):
    q.b(a, b, 5, 27, 13, 16, MADC); q.b(a, b, 7, 25, 3, 4.5, MET)
    for x0, i in ts:
        for y in (7, 23): q.b(x0 + 1, x0 + 3, y, y + 2, 0, 13, MET)
        if i == 0: q.b(x0 + 7, x0 + 17, 9, 19, 16, 22, '#b5542c'); q.b(x0 + 10, x0 + 14, 19, 20, 18, 20, PRE); q.t((x0 + 21, 10, 17), (x0 + 28, 21, 17), 1, CRO)
        if i == 1: q.c(x0 + 10, 15, 4.4, 16, 21, MET); q.c(x0 + 10, 15, 2, 21, 25, ACO); q.b(x0 + 19, x0 + 28, 11, 21, 16, 17, '#2c6b45'); q.b(x0 + 22, x0 + 25, 14, 17, 17, 18, PRE)
        if i == 2: q.path([(x0 + 9, 9, 16), (x0 + 9, 9, 28), (x0 + 16, 14, 28)], 1, ACO); q.c(x0 + 16, 14, 3, 25, 28, 'laranja'); q.b(x0 + 21, x0 + 29, 13, 22, 16, 20, '#a02c2c')
        if i == 3: q.r(x0 + 11, 15, 5, 2, 16, 18.5, ACO); q.b(x0 + 21, x0 + 25, 9, 22, 16, 19, PRE)
        q.b(x0 + 8, x0 + 24, 9, 23, 4.5, 10, '#59483a' if i % 2 else GRA)

# ------------------------------------------------------------------ estantes e armários (encostados na parede norte/oeste)
def caixa(q, a, b, d, h, c, prats, fundo=PRE):
    q.b(a, b, 1, d, 0, h, c); q.b(a + 1.5, b - 1.5, 3, d, 2, h - 2, None); q.b(a + 1.5, b - 1.5, 2, 3, 2, h - 2, fundo)
    for z in prats: q.b(a + 1.5, b - 1.5, 2, d - .5, z - 1.5, z, c)
@linha('estante_livros', 'estante de livros', 'Papel de verdade. Vale mais que o predio.', h=42)
def _(q, a, b, ts):
    caixa(q, a, b, 12, 40, MAD, (14, 27))
    for x0, i in ts:
        q.b(x0 - 1, x0 + 1, 2, 12, 0, 40, MAD)
        for k, z in enumerate((2, 14, 27)): q.livros(x0 + 2, x0 + 31, 4, 10, z, 9, 11 * i + k)
@linha('estante_bar', 'prateleira de garrafas', 'Sinteticos, importados e um que ninguem pede.', h=42, light=(3, 'rosa'))
def _(q, a, b, ts):
    caixa(q, a, b, 10, 40, MADE, (14, 27), '#3a1f38'); q.b(a, b, 2.5, 3.5, 38, 39, 'rosa')
    for x0, i in ts:
        for k, z in enumerate((2, 14, 27)): q.frascos(x0 + 1, x0 + 32, 6.5, z, 11, 7 * i + k)
@linha('estante_loja', 'estante de mercadorias', 'Tudo tem dono. Tudo tem preco.', h=42, light=(2, 'branco'))
def _(q, a, b, ts):
    caixa(q, a, b, 13, 38, ACO, (13, 25), '#2a313d'); q.b(a, b, 12, 13.5, 37, 38, 'ciano')
    cores = ('#b5542c', '#2f6f8a', '#c9a13a', '#6b8a3a', '#8a3a6b', '#d5d9e2')
    for x0, i in ts:
        rs = np.random.RandomState(40 + i)
        for z in (2, 13, 25):
            x = x0 + 1.5
            while x < x0 + 28:
                w = rs.choice((4, 5, 7)); hh = rs.choice((5, 7, 8.5)); c = cores[rs.randint(6)]
                q.b(x, x + w, 5, 11, z, z + hh, c); q.b(x + 1, x + w - 1, 11, 11.5, z + 2, z + 4, esc(c, 1.5)); x += w + 1
@linha('estante_pecas', 'estante de pecas', 'Servomotores, placas e parafusos em potes.', h=42)
def _(q, a, b, ts):
    caixa(q, a, b, 13, 38, MET, (13, 25), '#23262e')
    for x0, i in ts:
        rs = np.random.RandomState(80 + i)
        for z in (2, 13, 25):
            for k in range(3):
                x = x0 + 2 + k * 10; t = rs.randint(4)
                if t == 0: q.b(x, x + 8, 5, 12, z, z + 6, '#c07a2a'); q.b(x + 1, x + 7, 6, 11, z + 5, z + 7, ACO)
                elif t == 1: q.c(x + 4, 8, 3.5, z, z + 6, MET); q.c(x + 4, 8, 1.6, z + 6, z + 8, CRO)
                elif t == 2: q.b(x, x + 8, 5, 11, z, z + 7, '#2c6b45'); q.b(x + 2, x + 6, 11, 11.5, z + 2, z + 5, OURO)
                else: q.r(x + 4, 8, 4, 1.8, z, z + 5, FER)
@linha('arquivo', 'arquivo de aco', 'Fichas em papel: ninguem invade papel.', h=34)
def _(q, a, b, ts):
    q.b(a, b, 2, 15, 0, 30, '#6d7686')
    for x0, i in ts:
        for w in (0, 16):
            for z in (1, 11, 21): q.b(x0 + w + 1, x0 + w + 15, 15, 16, z, z + 8.5, '#828c9d'); q.b(x0 + w + 6, x0 + w + 10, 16, 17, z + 5, z + 6, PRE); q.b(x0 + w + 6, x0 + w + 10, 16, 16.4, z + 2, z + 4, BRA)
@linha('armario_metal', 'armarios', 'Cadeados, adesivos e um amassado antigo.', h=40)
def _(q, a, b, ts):
    q.b(a, b, 2, 14, 0, 36, '#3c5a6e')
    for x0, i in ts:
        for k, w in enumerate((0, 10.7, 21.3)):
            c = '#47708a' if (i + k) % 3 else '#8a4a47'; q.b(x0 + w + .7, x0 + w + 10, 14, 15, 1, 35, c)
            for z in (28, 30, 32): q.b(x0 + w + 3, x0 + w + 8, 15, 15.4, z, z + .8, PRE)
            q.b(x0 + w + 7.5, x0 + w + 9, 15, 16, 16, 19, CRO)
@linha('guarda_roupa', 'guarda-roupa', 'Dois casacos pretos e um terno.', h=42, eixos='h')
def _(q, a, b, ts):
    q.b(a, b, 2, 15, 0, 40, MAD)
    for x0, i in ts:
        for w in (0, 16): q.b(x0 + w + 1, x0 + w + 15, 15, 16, 2, 38, MADC); q.b(x0 + w + 3, x0 + w + 13, 16, 16.4, 22, 35, MAD); q.b(x0 + w + 3, x0 + w + 13, 16, 16.4, 5, 18, MAD)
        q.e(x0 + 14, 17, 20, 1, OURO); q.e(x0 + 18, 17, 20, 1, OURO)

# ------------------------------------------------------------------ cozinha, lavanderia e banheiro
@ob('geladeira', 'geladeira', 'Um ima em forma de coelho segura um bilhete.', dirs='se', h=42)
def _(q):
    q.b(4, 28, 3, 22, 0, 38, '#c6ccd6'); q.b(4, 28, 22, 23.5, 1, 23, '#d8dde5'); q.b(4, 28, 22, 23.5, 24, 37, '#d8dde5'); q.b(6, 7.5, 23.5, 25, 14, 22, MET); q.b(6, 7.5, 23.5, 25, 25, 31, MET)
    q.b(16, 21, 23.5, 24, 27, 33, '#f0d060'); q.b(22, 24, 23.5, 24.2, 30, 32, 'vermelho')
@ob('fogao', 'fogao', 'A chaleira nunca esfria.', dirs='se', h=30, light=(2, 'laranja'))
def _(q):
    q.b(3, 29, 4, 26, 0, 17, '#c9ced7'); q.b(3, 29, 3, 6, 17, 22, '#aeb5c1'); q.b(4, 28, 6, 25, 17, 18, PRE); q.b(6, 26, 26, 26.7, 3, 12, '#2a2d36'); q.b(8, 24, 26.7, 27, 5, 10, q.v.mat('#d0702a', .5)); q.b(6, 26, 26.7, 28, 13, 14, MET)
    for x, y in ((10, 11), (22, 11), (10, 20), (22, 20)): q.r(x, y, 3.6, 1.2, 18, 18.8, MET)
    q.c(22, 11, 4, 18.5, 24, '#9c2f2c'); q.t((22, 11, 24), (22, 11, 25.5), 1, PRE)
@ob('lava_roupa', 'maquina de lavar', 'Roda ha tres dias. Ninguem reclama a roupa.', dirs='se', h=28)
def _(q):
    q.b(4, 28, 4, 26, 0, 23, BRA); q.b(5, 27, 26, 26.6, 18, 22, '#b7bfcc'); v = q.v
    m = (v.y >= 26) & (v.y < 27); r = (v.x - 16) ** 2 + (v.z - 9.5) ** 2; q.put(m & (r <= 49), MET); q.put(m & (r <= 27), v.mat('#3f7f9c', .4)); q.b(8, 11, 26.6, 27, 19, 21, 'ciano')
@ob('vaso_sanitario', 'vaso sanitario', 'Funciona. Isso ja e muito.', 'SOLID', 'se', h=26)
def _(q): q.b(9, 23, 3, 9, 6, 20, BRA); q.c(16, 17, 7, 3, 9, BRA, 8.5); q.c(16, 17, 5, 8.5, 10, '#b9c1cd', 6.5); q.c(16, 15, 5, 0, 4, '#cfd5de')
@ob('pia_banheiro', 'pia e espelho', 'O espelho esta quebrado em sete.', dirs='se', h=38)
def _(q):
    q.b(5, 27, 1, 2.5, 18, 36, MET); q.b(6.5, 25.5, 2, 3.2, 19.5, 34.5, '#9fc3cf'); q.b(12, 13, 3, 3.6, 21, 33, '#5d7f8a'); q.b(14, 18, 4, 9, 0, 11, '#c5cbd5'); q.b(6, 26, 3, 17, 11, 15, BRA); q.b(8.5, 23.5, 6, 15, 14, 15.2, '#8fa3ad'); q.path([(16, 4, 15), (16, 4, 19), (16, 8, 19)], .9, CRO)
@ob('banheira', 'banheira', 'Agua parada, ainda morna.', dirs='sne', n=(2, 1), h=20)
def _(q): q.b(4, 60, 5, 27, 0, 13, BRA); q.b(7, 57, 8, 24, 6, 13, '#a9b4c0'); q.b(7, 57, 8, 24, 5, 9.5, q.v.mat('#4f94a8', .15)); q.path([(8, 16, 13), (8, 16, 18), (12, 16, 18)], 1, CRO)
@ob('chuveiro', 'box de banho', 'Agua reciclada, trinta segundos por ficha.', dirs='se', h=42)
def _(q):
    q.b(3, 29, 3, 29, 0, 2, BRA); q.b(3, 29, 2, 4, 2, 38, '#a8c2cc'); q.b(3, 4.5, 4, 29, 2, 38, '#8fb0bd'); q.path([(16, 5, 14), (16, 5, 36), (16, 11, 36)], .9, CRO); q.c(16, 12, 3, 34.5, 36, CRO)
    q.b(14, 18, 14, 18, 1.5, 2.4, MET)

# ------------------------------------------------------------------ quarto e sala
def cama(q, w, c, trav=1):
    q.b(3, w - 3, 2, 5, 0, 20, MADE); q.b(3, w - 3, 4, 61, 0, 7, MAD); q.b(4, w - 4, 5, 60, 7, 11, BRA); q.b(4, w - 4, 20, 61, 7, 12.5, c); q.b(4, w - 4, 20, 24, 12, 13.5, esc(c, 1.35)); s = (w - 8) / trav
    for i in range(trav): q.b(6 + i * s, 2 + (i + 1) * s, 7, 16, 11, 14, '#f3f5f8')
for k, c in (('azul', '#33507d'), ('verm', '#8d3139'), ('cinza', '#5b616d')):
    ob('cama_' + k, 'cama', 'Desarrumada, com marca de cabo no travesseiro.', dirs='sne', n=(1, 2), h=22)(lambda q, c=c: cama(q, 32, c))
ob('cama_casal', 'cama de casal', 'Lencol de seda sintetica.', dirs='sne', n=(2, 2), h=22)(lambda q: cama(q, 64, '#7a2f55', 2))
@ob('beliche', 'beliche', 'Dois andares de sono emprestado.', dirs='se', n=(1, 2), h=40)
def _(q):
    for x in (3, 27):
        for y in (3, 58): q.b(x, x + 2, y, y + 2, 0, 34, MET)
    for z, c in ((6, '#4f6b52'), (24, '#6b5a3c')): q.b(3, 29, 3, 60, z, z + 2, ACO); q.b(4, 28, 5, 59, z + 2, z + 5, BRA); q.b(4, 28, 20, 59, z + 3, z + 5.8, c); q.b(8, 24, 6, 15, z + 5, z + 7, '#eef0f4')
    for z in range(8, 26, 4): q.b(29, 30, 46, 54, z, z + 1, ACO)
@ob('criado', 'criado-mudo', 'Um despertador e um copo pela metade.', dirs='se', h=28, light=(2, 'quente'))
def _(q): q.b(7, 25, 4, 20, 0, 13, MAD); q.b(9, 23, 20, 20.7, 2, 6, MADC); q.b(9, 23, 20, 20.7, 7.5, 11.5, MADC); q.c(13, 11, 2, 13, 14, OURO); q.c(13, 11, .8, 14, 19, OURO); q.c(13, 11, 4, 19, 24, 'quente'); q.b(18, 23, 9, 14, 13, 17, PRE); q.b(18.5, 22.5, 14, 14.5, 14, 16, 'vermelho')
@ob('tv_velha', 'televisor antigo', 'Estatica verde. As vezes ela mostra voce.', dirs='sew', h=32, light=(3, 'verde'), fases=2)
def _(q, f):
    q.b(5, 27, 6, 26, 0, 8, MADE); q.b(6, 26, 25.5, 26.4, 1.5, 6.5, MAD); q.b(5, 27, 7, 25, 8, 25, '#6b4a2e'); q.b(6.5, 20.5, 25, 26, 10, 23.5, PRE); q.tela(7.5, 19.5, 26.5, 11, 22.5, 'verde', 9 + f, .75)
    for z in (13, 17, 21): q.c(23.5, 26, 1.2, z - 1, z + 1, OURO)
    q.t((14, 14, 25), (7, 9, 31), .6, CRO); q.t((16, 14, 25), (23, 9, 31), .6, CRO)
@ob('tv_plana', 'tela de sala', 'Propaganda em looping, sem som.', dirs='sew', n=(2, 1), h=34, light=(3, 'ciano'), fases=2)
def _(q, f): q.b(4, 60, 6, 22, 0, 9, '#2c303b'); q.b(6, 58, 22, 22.7, 2, 7, '#3d4352'); q.b(28, 36, 11, 15, 9, 13, PRE); q.b(8, 56, 11, 14, 12, 32, PRE); q.tela(9.5, 54.5, 15, 13.5, 30.5, 'ciano', 21 + f, tipo='graf'); q.b(9.5, 54.5, 14, 15, 13.5, 16, 'rosa')
@ob('abajur', 'luminaria de pe', 'Luz quente, sombra comprida.', h=40, light=(4, 'quente'))
def _(q): q.c(16, 16, 5, 0, 1.5, PRE); q.c(16, 16, .9, 1, 28, OURO); q.c(16, 16, 6.5, 27, 35, 'quente'); q.r(16, 16, 7, 1, 27, 28, OURO); q.r(16, 16, 7, 1, 34, 35, OURO)
@ob('estante_som', 'aparelho de som', 'Jazz antigo, chiado novo.', dirs='se', h=30, light=(2, 'ciano'))
def _(q):
    q.b(3, 29, 5, 21, 0, 18, MADE); q.b(4.5, 11, 21, 21.7, 2, 16, PRE); q.b(21, 27.5, 21, 21.7, 2, 16, PRE)
    for x in (7.7, 24.2):
        for z, r in ((6, 2.6), (12, 1.6)): v = q.v; q.put((v.y >= 21.5) & (v.y < 22.3) & ((v.x - x) ** 2 + (v.z - z) ** 2 <= r * r), MET)
    q.b(12, 20, 21, 21.8, 9, 15, GRA); q.b(13, 19, 21.8, 22.3, 12, 14, 'ciano'); q.b(8, 24, 7, 19, 18, 20, GRA); q.c(15, 13, 4.6, 20, 20.6, PRE); q.c(15, 13, 1.4, 20.6, 21, 'vermelho')
@ob('piano', 'piano de cauda curta', 'Fotos antigas sobre a tampa. Alguem sonhou com um unicornio.', dirs='s', n=(2, 2), h=36)
def _(q):
    v = q.v; pr = '#171820'
    for x, y in ((8, 40), (54, 40), (30, 10)): q.b(x, x + 3, y, y + 3, 0, 12, pr)
    corpo = (v.y < 46) & (v.y > 6) & (v.x > 5) & (v.x < 59) & ((v.x < 34) | (v.y > 18 + (v.x - 34) * .5))
    q.put(corpo & (v.z >= 12) & (v.z < 19), pr); q.b(5, 59, 46, 54, 12, 15, pr); q.b(8, 56, 48, 54, 15, 16.2, BRA)
    for i in range(20):
        if i % 7 not in (2, 6): q.b(10 + i * 2.35, 11.2 + i * 2.35, 48, 51.5, 16.2, 17, PRE)
    q.b(12, 52, 44, 46, 19, 24, pr); q.b(24, 38, 45.5, 46.2, 20, 26, CREME)
    for x, c in ((14, OURO), (20, ACO), (44, OURO)): q.b(x, x + 5, 30, 31, 19, 25, c); q.b(x + 1, x + 4, 31, 31.5, 20, 24, CREME)
@ob('banco_piano', 'banqueta do piano', 'Regulada para alguem mais alto.', 'FLOAT', h=14)
def _(q):
    for x in (8, 22):
        for y in (11, 20): q.b(x, x + 2, y, y + 2, 0, 9, PRE)
    q.b(7, 25, 10, 23, 9, 12, COURO['preta'])
def planta(q, r, tipo):
    q.c(16, 17, 5, 0, 9, '#7a5a48'); q.c(16, 17, 5.6, 7.5, 9, '#94705a'); q.c(16, 17, 4.4, 8.5, 9.4, TERRA)
    if tipo == 0:
        for a in range(9): an = a * .7; q.path([(16, 17, 9), (16 + 4 * np.cos(an), 17 + 4 * np.sin(an), 20 + a % 3), (16 + 10 * np.cos(an), 17 + 10 * np.sin(an), 17 + 3 * (a % 3))], 1.2, FOLHA if a % 2 else VERDE)
    elif tipo == 1: q.c(16, 17, 1.2, 9, 20, MAD); q.e(16, 17, 25, 8, VERDE, 7); q.e(13, 20, 27, 4.5, FOLHA); q.e(20, 15, 28, 4, FOLHA)
    else:
        for a in range(5): an = a * 1.257 + .4; q.t((16, 17, 9), (16 + 5 * np.cos(an), 17 + 5 * np.sin(an), 30 - a), 1.6, FOLHA if a % 2 else '#5cae58')
for i, (nm, ds) in enumerate((('samambaia', 'Sintetica. Ate a poeira e falsa.'), ('arvorezinha', 'Podada com carinho.'), ('espada', 'Dizem que espanta mau-olhado.'))):
    ob('planta_%d' % i, nm, ds, h=38)(lambda q, i=i: planta(q, 5, i))
@ob('bonsai', 'bonsai', 'Setenta anos num vaso. Mais velho que o distrito.', h=30)
def _(q): q.b(5, 27, 9, 24, 0, 11, MADE); q.b(7, 25, 11, 22, 11, 14, '#33506b'); q.path([(16, 17, 14), (13, 17, 18), (18, 16, 22)], 1.4, MAD); q.e(11, 17, 21, 4.5, VERDE, 2.6); q.e(20, 16, 25, 5.5, FOLHA, 3)
@ob('tapete_persa', 'tapete persa', 'Gasto no caminho entre a porta e a poltrona.', 'CHAO', '', (3, 2), h=2, contorno=False)
def _(q):
    v = q.v; q.b(2, 94, 2, 62, 0, 1, '#7d1f2b'); q.b(5, 91, 5, 59, 0, 1, '#c2954a'); q.b(7, 89, 7, 57, 0, 1, '#6b1824')
    d = np.abs(v.x - 48) / 34 + np.abs(v.y - 32) / 21; q.put((d < 1) & (v.z < 1), '#a5343f'); q.put((d < .72) & (v.z < 1), '#23375c'); q.put((d < .42) & (v.z < 1), '#c2954a'); q.put((d < .25) & (v.z < 1), '#7d1f2b')
    for x in range(10, 88, 6):
        for y in (9, 53): q.b(x, x + 3, y, y + 2, 0, 1, '#d9b56a')
@ob('tapete_redondo', 'tapete felpudo', 'Macio demais para esta cidade.', 'CHAO', '', (2, 2), h=2, contorno=False)
def _(q): q.c(32, 32, 28, 0, 1, '#4c3a6b'); q.r(32, 32, 28, 3, 0, 1, '#7d63a8'); q.r(32, 32, 16, 2, 0, 1, '#7d63a8')
@ob('lareira2', 'lareira', 'Fogo de verdade: um luxo ilegal.', dirs='s', n=(2, 1), h=40, light=(5, 'laranja'), fases=2)
def _(q, f):
    p = '#6f7078'; q.b(4, 60, 2, 16, 0, 26, p); q.b(2, 62, 2, 19, 26, 30, '#8f9099'); q.b(16, 48, 6, 17, 0, 18, None); q.b(16, 48, 5, 7, 0, 18, '#1a0f0c'); rs = np.random.RandomState(f)
    for x in (22, 32, 42): q.t((x - 6, 12, 2), (x + 6, 13, 3), 1.8, MADE)
    for x in range(19, 46, 3): hh = rs.uniform(5, 14); q.c(x, 12, 1.6, 3, 3 + hh, 'laranja'); q.c(x, 12.5, 1, 3, 3 + hh * .55, 'amarelo')
    q.c(12, 10, 2, 30, 37, OURO); q.c(52, 10, 2, 30, 37, OURO); q.b(26, 38, 8, 10, 30, 38, MAD); q.b(27.5, 36.5, 10, 10.6, 31.5, 36.5, CREME)

# ------------------------------------------------------------------ colados na parede
def quadro(q, x0, x1, z0, z1, mold, fn):
    q.b(x0, x1, 32, 33.5, z0, z1, mold); q.b(x0 + 1.5, x1 - 1.5, 33, 34, z0 + 1.5, z1 - 1.5, CREME); fn(x0 + 1.5, x1 - 1.5, 34, z0 + 1.5, z1 - 1.5)
@ob('quadro_a', 'quadro', 'Uma cidade antiga, com ceu azul.', parede=True)
def _(q): quadro(q, 5, 27, 9, 26, OURO, lambda a, b, y, c, d: (q.b(a, b, y - 1, y, c, d, '#6f9cc2'), q.b(a, b, y - 1, y, c, c + 5, '#4c7a4a'), q.b(a + 4, a + 8, y - 1, y, c + 4, c + 11, '#8d7f70'), q.b(a + 10, a + 13, y - 1, y, c + 4, c + 9, '#a08f7d')))
@ob('quadro_b', 'retrato', 'Ninguem sabe quem e. Ninguem tira.', parede=True)
def _(q): quadro(q, 8, 24, 7, 28, MADE, lambda a, b, y, c, d: (q.b(a, b, y - 1, y, c, d, '#3a3f35'), q.b(a + 3, b - 3, y - 1, y, c, c + 7, PRE), q.b(a + 4.5, b - 4.5, y - 1, y, c + 7, c + 13, '#c79a78')))
CART = (('rosa', 'cartaz', 'Procura-se: replicante. Recompensa apagada.'), ('ciano', 'cartaz de show', 'O show foi ontem. Ou em outra vida.'), ('amarelo', 'cartaz rasgado', 'Resista, diz a metade que sobrou.'), ('verde', 'cartaz', 'Siga o coelho branco.'))
for i, (c, nm, ds) in enumerate(CART):
    @ob('cartaz_%d' % i, nm, ds, parede=True, contorno=False)
    def _(q, i=i, c=c):
        q.b(8, 24, 32, 33, 6, 28, lum(NEON[c], .45)); q.b(9, 23, 32, 33.4, 15, 26, lum(NEON[c], .2)); q.glifo(11, 34, 16, 10, c, i, .5)
        for z in (8, 10.5, 13): q.b(10, 22 - 3 * (i % 3), 32, 33.4, z, z + 1, BRA)
@ob('relogio', 'relogio de parede', 'Parado as 3:03.', parede=True)
def _(q): v = q.v; r = (v.x - 16) ** 2 + (v.z - 19) ** 2; m = (v.y >= 32); q.put(m & (v.y < 34) & (r < 64), PRE); q.put(m & (v.y < 34.6) & (r < 42), BRA); q.b(15.5, 16.5, 34, 35, 19, 24, PRE); q.b(16, 20, 34, 35, 18.5, 19.5, PRE)
@ob('ar_parede', 'condensadora', 'Pinga na cabeca de quem passa.', parede=True)
def _(q):
    v = q.v; q.b(6, 26, 32, 36, 6, 22, '#b9c0ca'); m = (v.y >= 35.5); r = (v.x - 14) ** 2 + (v.z - 14) ** 2; q.put(m & (r < 36), GRA); q.put(m & (r < 5), ACO); q.b(21, 25, 35.5, 36, 9, 19, '#8b95a4')
@ob('chaves_parede', 'painel de chaves', 'Centenas. Uma delas abre a porta certa.', parede=True)
def _(q):
    q.b(2, 30, 32, 33, 3, 30, MADE)
    for i in range(6):
        for z in (7, 15, 23): x = 5 + i * 4.4; q.b(x, x + 1, 33, 34, z, z + 4, OURO if (i + z) % 2 else CRO); q.b(x - .7, x + 1.7, 33, 34, z + 4, z + 6, OURO if (i + z) % 2 else CRO)
@ob('cortina', 'cortina', 'Pesada. Sempre fechada.', parede=True)
def _(q):
    q.b(1, 31, 32, 35, 29, 30.5, OURO)
    for i in range(10): q.b(2 + i * 2.8, 4.8 + i * 2.8, 32, 34 + (i % 2), 2, 29, '#7d2030' if i % 2 else '#972b3b')
@ob('prat_temperos', 'prateleira', 'Potes sem rotulo.', parede=True)
def _(q): q.b(3, 29, 32, 36, 12, 13.5, MAD); q.b(3, 29, 32, 36, 21, 22.5, MAD); q.frascos(4, 29, 34, 13.5, 6, 3, emit=.15); q.frascos(4, 29, 34, 22.5, 6, 6, emit=.15)
