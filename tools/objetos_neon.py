"""tecnologia, clínica, bar e boate, lojas, oficina, dojo, delegacia, templo e as peças das homenagens."""
import numpy as np
from objetos import ob, linha, D, NEON, lum, mixc, hexc, MAD, MADC, MADE, MET, ACO, CRO, PRE, GRA, BRA, CREME, CONC, FER, OURO, VID, TELA, VERDE, FOLHA, TERRA, COURO

esc = lambda c, k: lum(hexc(c) if isinstance(c, str) else c, k)
PELE = '#c99a78'

# ------------------------------------------------------------------ tecnologia
@linha('racks', 'racks de servidores', 'Milhares de mentes rodando aqui dentro.', h=42, light=(2, 'verde'))
def _(q, a, b, ts):
    q.b(a, b, 2, 18, 0, 38, '#1b1f2a')
    for x0, i in ts:
        rs = np.random.RandomState(60 + i); q.b(x0 + 1, x0 + 31, 18, 18.6, 1, 37, '#2a3040')
        for z in np.arange(3, 36, 3):
            q.b(x0 + 2, x0 + 30, 18.6, 19, z, z + 2, '#141823')
            for x in range(4, 28, 3):
                if rs.rand() < .45: q.b(x0 + x, x0 + x + 1.5, 19, 19.6, z + .5, z + 1.5, ('verde', 'ciano', 'verde', 'laranja')[rs.randint(4)])
        q.b(x0, x0 + 1, 17, 19.5, 0, 38, MET)
@linha('monitores', 'parede de monitores', 'Todas as escolhas, em todas as telas.', h=44, light=(4, 'verde'), eixos='hv')
def _(q, a, b, ts):
    q.b(a, b, 1, 9, 0, 42, PRE)
    for x0, i in ts:
        for k in range(3):
            for w in (0, 16): q.tela(x0 + w + 1.5, x0 + w + 14.5, 10.5, 3 + k * 13, 14 + k * 13, ('verde', 'verde', 'ciano')[(i + k + w) % 3], i * 7 + k * 3 + w, tipo=('codigo', 'rosto', 'graf', 'olho')[(i + 2 * k + w // 16) % 4])
@ob('console', 'console de matriz', 'Um deck, dois eletrodos e uma cidade inteira do outro lado.', dirs='snew', h=32, light=(3, 'ciano'))
def _(q):
    q.b(2, 30, 5, 27, 12, 15, GRA); q.b(4, 7, 8, 25, 0, 12, MET); q.b(25, 28, 8, 25, 0, 12, MET); q.b(6, 26, 13, 24, 15, 18, PRE); q.b(7, 25, 14, 22, 18, 18.6, q.v.mat(lum(NEON['ciano'], .5), .6))
    for x in range(8, 24, 2): q.b(x, x + 1.2, 19, 21, 18.6, 19, BRA)
    q.b(6, 26, 7, 9, 17, 30, PRE); q.tela(7, 25, 10, 18.5, 29, 'ciano', 12, .8); q.path([(26, 20, 16), (30, 24, 12), (29, 27, 2)], .8, 'rosa')
@ob('holo_globo', 'holograma da cidade', 'A cidade girando, sem gente.', h=44, light=(5, 'ciano'), fases=3)
def _(q, f):
    q.c(16, 16, 11, 0, 6, GRA); q.r(16, 16, 11.4, 2, 4, 6, 'ciano'); v = q.v; d = (v.x - 16) ** 2 + (v.y - 16) ** 2 + (v.z - 25) ** 2; an = np.arctan2(v.y - 16, v.x - 16) + f * .35
    casca = (d < 110) & (d > 80); q.put(casca & ((np.abs(((v.z - 25) / 4) % 1 - .5) > .36) | (np.abs((an / .785) % 1 - .5) > .4)), v.mat(NEON['ciano'], .9)); q.put((d < 14), v.mat(lum(NEON['ciano'], .6), .8))
@ob('mesa_holo', 'mesa tatica', 'O bairro inteiro em luz: ruas, alvos e saidas.', n=(2, 2), h=34, light=(5, 'ciano'))
def _(q):
    q.b(5, 59, 5, 59, 9, 13, '#2b3140'); q.b(16, 48, 16, 48, 0, 9, PRE); q.b(5, 59, 58, 59.6, 10, 11.5, 'ciano'); q.b(58, 59.6, 5, 59, 10, 11.5, 'ciano'); q.b(8, 56, 8, 56, 13, 13.6, q.v.mat(lum(NEON['ciano'], .25), .5)); rs = np.random.RandomState(4)
    for i in range(6):
        for j in range(6):
            if (i + j) % 3 != 1: x, y = 11 + i * 7.6, 11 + j * 7.6; q.b(x, x + 5, y, y + 5, 13.6, 14 + rs.randint(2, 15), q.v.mat(lum(NEON['ciano'], rs.uniform(.35, .75)), .8))
    q.c(38, 26, 1.2, 14, 33, 'vermelho')
@ob('terminal_pub', 'terminal publico', 'Insira credito ou identidade.', dirs='se', h=36, light=(3, 'ciano'))
def _(q): q.b(9, 23, 6, 16, 0, 30, '#37506b'); q.b(8, 24, 5, 17, 30, 33, GRA); q.tela(10, 22, 17.5, 18, 28, 'ciano', 31, tipo='texto'); q.b(9, 23, 16, 21, 12, 14, ACO); q.b(11, 21, 17, 20, 14, 14.6, PRE); q.b(9, 23, 16, 16.8, 1, 3, 'ciano')
@ob('caixa_eletronico', 'caixa eletronico', 'Saldo: insuficiente para a felicidade.', dirs='se', h=38, light=(3, 'verde'))
def _(q): q.b(5, 27, 3, 17, 0, 34, '#2d5a4a'); q.b(5, 27, 17, 17.8, 29, 34, 'verde'); q.tela(8, 24, 18, 18, 27, 'verde', 33, tipo='texto'); q.b(7, 25, 16, 21, 11, 14, ACO); q.b(9, 16, 17, 20, 14, 14.8, PRE); q.b(18, 24, 21, 21.6, 12, 13, PRE); q.b(9, 23, 17, 17.6, 4, 7, PRE)
@ob('cofre_dados', 'cofre de dados', 'Le a sua mao em qualquer cidade. O que voce guardou esta aqui.', 'DEPOT', h=44, light=(3, 'ciano'))
def _(q):
    q.b(1, 31, 3, 29, 0, 3, PRE); q.b(1, 31, 3, 29, 3, 24, '#34445c'); q.b(0, 32, 2, 30, 24, 27, '#51678a'); q.b(.5, 31.5, 29.4, 30, 25, 26, 'ciano'); q.b(31.4, 32, 2.5, 29.5, 25, 26, 'ciano')
    q.b(4, 28, 29, 29.7, 5, 22, '#1c2433'); q.b(5, 27, 29.7, 30, 6, 21, '#2b384e'); q.b(5, 27, 30, 30.4, 12.6, 13.4, PRE); q.b(20, 25, 30, 31, 15, 18, CRO); q.b(7, 16, 30, 30.5, 15, 18, 'amarelo')      # gaveta de baixo e porta, com puxador e etiqueta acesa
    q.b(31, 31.5, 6, 26, 6, 21, '#26324a'); [q.b(31.5, 32, 8, 24, z, z + 1, PRE) for z in (9, 12, 15, 18)]
    q.b(4, 28, 14, 28, 27, 27.8, PRE); q.b(6, 26, 16, 26, 27.8, 28.2, q.v.mat(lum(NEON['ciano'], .34), .5)); q.r(16, 21, 4.4, 1.1, 28.2, 28.8, 'ciano'); q.e(16, 21, 28.3, 1.6, 'ciano', .8)                 # leitor de palma no tampo
    q.b(4, 28, 5, 11, 27, 40, '#3f5272'); q.b(4, 28, 5, 11, 40, 41, '#6d86ad'); q.tela(6, 26, 12, 29, 38, 'ciano', 7, tipo='codigo')
@ob('catraca', 'catraca', 'Bip. Passe. Bip. Passe.', 'FLOAT', 'se', h=22, light=(2, 'verde'))
def _(q): q.b(2, 8, 5, 27, 0, 17, ACO); q.b(2, 8, 5, 27, 17, 18.5, GRA); q.b(3, 7, 22, 26, 18.5, 19.2, 'verde'); q.t((8, 16, 12), (20, 16, 9), 1, CRO); q.t((8, 16, 12), (17, 16, 17), 1, CRO)
@ob('cabos', 'cabos no chao', 'Grossos como pulsos. Ainda quentes.', 'CHAO', h=5, contorno=False)
def _(q): q.path([(0, 9, 1), (9, 12, 1), (18, 8, 1), (32, 14, 1)], 1.4, '#3a2030'); q.path([(0, 20, 1), (12, 17, 1), (22, 23, 1), (32, 18, 1)], 1.3, '#1f3a44'); q.path([(8, 32, 1), (13, 22, 1), (20, 14, 1), (18, 0, 1)], 1.2, '#44401f')
@ob('antena_int', 'transmissor', 'Escuta tudo. Inclusive isto.', h=44, light=(2, 'vermelho'))
def _(q): q.b(9, 23, 10, 24, 0, 10, GRA); q.b(11, 21, 24, 24.6, 4, 8, 'verde'); q.c(16, 17, 1.2, 10, 36, ACO); [q.t((16 - w, 17, z), (16 + w, 17, z), .8, ACO) for w, z in ((8, 22), (6, 27), (4, 32))]; q.e(16, 17, 38, 1.8, 'vermelho')

# ------------------------------------------------------------------ clínica e corpo
def maca(q, corpo=False, cor='#4e8f9a'):
    q.c(16, 34, 4, 0, 9, MET); q.b(9, 23, 26, 42, 0, 2, PRE); q.b(6, 26, 4, 60, 9, 12, CRO); q.b(7, 25, 5, 59, 12, 14.5, cor); q.b(9, 23, 6, 14, 14, 17, BRA)
    if corpo: q.e(16, 11, 18, 4, PELE); q.b(10, 22, 16, 58, 14, 18, BRA); q.b(9, 23, 30, 58, 14, 18.5, '#bfd7dd')
ob('maca', 'maca', 'Lencol de papel, trocado ontem. Ou anteontem.', n=(1, 2), dirs='sne', h=22)(lambda q: maca(q))
ob('maca_paciente', 'paciente sedado', 'Respira. O resto e negociavel.', n=(1, 2), dirs='sne', h=24)(lambda q: maca(q, True))
@ob('cadeira_ripper', 'cadeira do ripperdoc', 'Couro remendado, garras de precisao e um cheiro de ozonio.', n=(1, 2), dirs='sne', h=44, light=(3, 'vermelho'))
def _(q):
    c = '#8c2f33'; q.b(9, 23, 22, 40, 0, 3, PRE); q.c(16, 31, 4, 3, 10, ACO); q.b(7, 25, 14, 46, 10, 13, c); q.b(8, 24, 46, 60, 7, 10, c)
    for k in range(7): q.b(7, 25, 14 - k * 1.5, 16 - k * 1.5, 11 + k * 2, 14 + k * 2, esc(c, 1.1))
    for x in (3, 25): q.b(x, x + 4, 20, 40, 15, 17, PRE); q.b(x + 1, x + 3, 28, 32, 10, 15, MET)
    q.path([(29, 6, 0), (29, 6, 34), (22, 18, 38), (18, 26, 30)], 1.5, ACO); q.c(18, 26, 2.6, 27, 30, PRE); q.c(18, 26, 1.6, 25.5, 27, 'vermelho')
@linha('armario_med', 'armario de remedios', 'Vidro, frascos e rotulos arrancados.', h=42, light=(2, 'verde'))
def _(q, a, b, ts):
    q.b(a, b, 2, 12, 0, 38, '#d3dae2'); q.b(a + 1, b - 1, 4, 12, 12, 36, None); q.b(a + 1, b - 1, 3, 4, 12, 36, '#7fa39a')
    for z in (12, 20, 28): q.b(a, b, 3, 12, z - 1, z, '#aeb9c4')
    for x0, i in ts:
        q.b(x0, x0 + 1, 3, 12.5, 0, 38, '#aeb9c4'); q.b(x0 + 2, x0 + 15, 12, 12.8, 1, 10, '#e6ebf0'); q.b(x0 + 17, x0 + 31, 12, 12.8, 1, 10, '#e6ebf0')
        for k, z in enumerate((12, 20, 28)): q.frascos(x0 + 2, x0 + 31, 8, z, 6.5, 17 * i + k, emit=.3)
        if i == 1: q.b(x0 + 21, x0 + 27, 12.8, 13.3, 4.5, 6.5, 'vermelho'); q.b(x0 + 23, x0 + 25, 12.8, 13.3, 2.5, 8.5, 'vermelho')
@ob('monitor_vital', 'monitor de sinais', 'Bip... bip... bip.', dirs='sew', h=42, light=(2, 'verde'), fases=2)
def _(q, f): q.c(16, 15, 6, 0, 2, PRE); q.c(16, 15, 1, 2, 22, ACO); q.b(6, 26, 11, 17, 21, 36, BRA); q.b(7.5, 24.5, 17, 17.5, 22.5, 34.5, TELA); q.path([(8, 18, 28), (12, 18, 28), (13.5, 18, 32 - f * 2), (15.5, 18, 25 + f), (17, 18, 28), (24, 18, 28)], .7, 'verde'); q.path([(24, 14, 36), (24, 14, 40)], .8, ACO); q.b(22, 26, 13, 15.5, 37, 41, q.v.mat('#9fd7e6', .3))
@ob('tanque_bio', 'tanque de cultivo', 'Um corpo novo, esperando dono.', h=52, light=(5, 'verde'), fases=2)
def _(q, f):
    q.c(16, 18, 13, 0, 5, GRA); q.c(16, 18, 13, 40, 45, GRA); q.r(16, 18, 13.4, 1.5, 4, 5.5, 'verde'); q.r(16, 18, 13.4, 1.5, 39, 40.5, 'verde')
    v = q.v; d = (v.x - 16) ** 2 + (v.y - 18) ** 2; an = np.arctan2(v.y - 18, v.x - 16); dentro = (d < 121) & (v.z >= 5) & (v.z < 40); q.put(dentro, v.mat(lum(NEON['verde'], .32), .5))
    fr = (d < 121) & (d > 85); s = lambda cx, cz, rx, rz: ((v.x - v.y * -1 - (34 + cx * 1.4)) ** 2 / (rx * 1.4) ** 2 + (v.z - cz) ** 2 / rz ** 2 <= 1)
    pele = v.mat('#b9d9b0', .5)
    for cx, cz, rx, rz in ((0, 33, 2.8, 3.2), (0, 24, 3.6, 6.5), (-2, 13, 1.7, 7), (2, 13, 1.7, 7), (-4.6, 23, 1.2, 6), (4.6, 23, 1.2, 6)): q.put(fr & (v.z > 5) & (v.z < 40) & s(cx, cz, rx, rz), pele)
    for k in range(5): q.e(9 + k * 3.5, 27, 9 + ((k * 7 + f * 4) % 28), 1, v.mat(BRA, .8))
    q.path([(16, 18, 45), (16, 10, 50), (6, 6, 50)], 1.4, PRE)
@linha('membros', 'prateleira de implantes', 'Bracos, maos e um olho que ainda pisca.', h=42, light=(2, 'ciano'))
def _(q, a, b, ts):
    q.b(a, b, 2, 4, 0, 38, '#39414f'); q.b(a, b, 2, 14, 0, 3, MET); q.b(a, b, 2, 12, 17, 18.5, MET); q.b(a, b, 11.5, 12.5, 17, 18, 'ciano')
    for x0, i in ts:
        for k, x in enumerate((x0 + 8, x0 + 23)):
            t = (i * 2 + k) % 4
            if t < 2: c = CRO if t else '#c98a5c'; q.t((x, 8, 36), (x, 8, 29), 2.2, c); q.e(x, 8, 28, 2.4, PRE); q.t((x, 8, 27), (x + 1, 9, 21), 1.8, c); q.e(x + 1, 9, 20, 1.6, PRE)
            elif t == 2: q.b(x - 4, x + 4, 5, 11, 18.5, 19.5, PRE); q.e(x, 8, 23, 3.4, BRA); q.e(x + 1, 10.5, 23.5, 1.6, 'azul')
            else: q.t((x, 8, 19), (x, 8, 34), 2.6, ACO); q.b(x - 2, x + 3, 6, 13, 18.5, 21, PRE)
        q.b(x0 + 4, x0 + 13, 6, 12, 3, 9, '#5a6472'); q.b(x0 + 18, x0 + 28, 6, 12, 3, 7, '#7a4a3a')
@linha('cabide_androides', 'corpos sem dono', 'Iguais, desligados, em fila. O numero de serie esta na nuca.', h=50, light=(2, 'branco'))
def _(q, a, b, ts):
    q.b(a, b, 12, 14, 46, 48, MET)
    for x0, i in ts:
        for x in (x0 + 8, x0 + 24):
            c = '#d8d2cb'; q.t((x, 13, 46), (x, 13, 42), .7, ACO); q.e(x, 14, 38, 3.4, c, 4); q.t((x, 14, 34), (x, 14, 22), 4, c)
            for s in (-1, 1): q.t((x + s * 4.5, 14, 32), (x + s * 5.5, 15, 19), 1.4, c); q.t((x + s * 2, 14, 21), (x + s * 2, 14, 6), 1.8, c)
            q.b(x - 1.5, x + 1.5, 17.5, 18.5, 28, 30, 'ciano')
@ob('mesa_olhos', 'bancada de olhos', 'Se voce visse o que eu vi com os seus olhos.', dirs='s', n=(2, 1), h=34, light=(3, 'azul'))
def _(q):
    q.b(2, 62, 5, 27, 12, 15, CRO); q.b(4, 7, 8, 25, 0, 12, MET); q.b(57, 60, 8, 25, 0, 12, MET); q.b(20, 23, 9, 13, 15, 26, BRA); q.t((21.5, 11, 26), (25, 18, 28), 2, PRE); q.t((25, 18, 28), (25, 18, 20), 1.8, PRE); q.b(20, 30, 14, 22, 15, 17, GRA)
    for x in (8, 14, 38, 45, 52): q.c(x, 13, 3, 15, 23, q.v.mat('#7fb7d6', .4)); q.e(x, 15.5, 18.5, 1.9, BRA); q.e(x + .3, 17.2, 18.8, .9, ('azul', 'verde', 'amarelo')[int(x) % 3])
    q.b(38, 56, 20, 25, 15, 16, '#4b6b7d')
@ob('mesa_vk', 'maquina do teste de empatia', 'Um tartaruga de costas no deserto. Por que voce nao ajuda?', dirs='s', n=(2, 1), h=36, light=(3, 'laranja'))
def _(q):
    q.b(2, 62, 6, 26, 13, 15.5, MAD); q.b(5, 9, 9, 24, 0, 13, MADE); q.b(55, 59, 9, 24, 0, 13, MADE); q.b(20, 38, 10, 22, 15.5, 20, PRE)
    for i in range(5): q.b(21 + i * 2, 22 + i * 2, 9.5, 22.5, 20, 25, '#5a5f6b')
    q.path([(36, 14, 20), (40, 14, 30), (33, 17, 33)], 1.1, ACO); q.e(32, 18, 32, 2.6, PRE); q.e(31.5, 20.2, 31.8, 1.4, 'laranja'); q.tela(23, 31, 23, 16.5, 19.5, 'laranja', 8, tipo='olho'); q.c(48, 16, 2.6, 15.5, 21, VID); q.b(8, 15, 12, 20, 15.5, 16.2, BRA)

# ------------------------------------------------------------------ bar, boate e jogos
def arcade(q, c, t, seed, f):
    q.b(5, 27, 4, 20, 0, 17, esc(c, .55)); q.b(5, 27, 4, 14, 17, 38, esc(c, .55)); q.b(5, 27, 4, 19, 33, 39, c); q.b(6, 26, 19, 19.8, 34, 38, NEON['branco']); q.glifo(9, 20.3, 34, 4, PRE, seed); q.glifo(18, 20.3, 34, 4, PRE, seed + 1)
    q.tela(7.5, 24.5, 15.5, 19, 31, t, seed + 40 * f, tipo=('barras', 'graf', 'codigo', 'rosto')[seed % 4]); q.b(6, 26, 14, 22, 15, 18, PRE); q.c(12, 18.5, .7, 18, 21, CRO); q.e(12, 18.5, 21.5, 1.2, 'vermelho')
    for x in (17, 20, 23): q.c(x, 18.5, .9, 18, 18.8, ('amarelo', 'verde', 'ciano')[x % 3])
    q.b(11, 21, 20, 20.6, 3, 11, PRE); q.b(13, 14, 20.6, 21, 7, 9, 'laranja'); q.b(18, 19, 20.6, 21, 7, 9, 'laranja')
for i, (c, t, nm, ds) in enumerate((('#c2334a', 'ciano', 'motos de luz', 'Dois rastros, uma saida. Recorde: K.F.'), ('#2f6fc2', 'rosa', 'fliperama', 'Naves descem em fila. Ninguem passou da fase 99.'),
                                    ('#8a3fc2', 'verde', 'fliperama', 'O chefe final e um espelho.'), ('#c28a2f', 'laranja', 'fliperama', 'Labirinto amarelo com fantasmas.'))):
    ob('arcade_%d' % i, nm, ds, dirs='sew', h=42, light=(3, t), fases=2)(lambda q, f, c=c, t=t, i=i: arcade(q, c, t, i, f))
@ob('jukebox', 'jukebox', 'Toca a mesma cancao desde a chuva passada.', dirs='se', h=40, light=(4, 'rosa'))
def _(q):
    q.b(5, 27, 5, 18, 0, 22, MAD); v = q.v; arco = (v.y >= 5) & (v.y < 18) & ((v.x - 16) ** 2 + (v.z - 22) ** 2 <= 121) & (v.z >= 22); q.put(arco, MAD); m = (v.y >= 18) & (v.y < 19); r = (v.x - 16) ** 2 + (v.z - 22) ** 2
    q.put(m & (((r < 121) & (r > 72) & (v.z >= 22)) | ((v.z < 22) & (v.z > 2) & (np.abs(np.abs(v.x - 16) - 9.8) < 1.2))), v.mat(NEON['rosa'], 1)); q.put(m & (r < 60) & (v.z >= 20), v.mat(NEON['amarelo'], .7)); q.b(9, 23, 18, 19.6, 15, 19, CRO); q.b(9, 23, 18, 19, 4, 13, PRE)
    for x in range(10, 23, 3): q.b(x, x + 1, 19, 19.6, 4, 13, 'ciano')
@ob('mesa_dj', 'cabine do DJ', 'O grave chega antes da musica.', n=(3, 1), dirs='s', h=34, light=(5, 'roxo'), fases=2)
def _(q, f):
    q.b(3, 93, 6, 26, 0, 18, PRE); q.b(2, 94, 5, 27, 18, 20, GRA); rs = np.random.RandomState(f)
    for i in range(14): h = rs.uniform(3, 15); q.b(6 + i * 6, 10 + i * 6, 26, 26.8, 1.5, 1.5 + h, ('roxo', 'rosa', 'ciano')[i % 3])
    for x in (24, 72): q.c(x, 15, 7.5, 20, 21, '#15161d'); q.c(x, 15, 2.2, 21, 21.5, 'rosa'); q.t((x + 9, 9, 22), (x + 4, 16, 22), .7, CRO)
    q.b(38, 58, 9, 23, 20, 22, ACO)
    for i in range(5): q.b(40 + i * 3.6, 41.5 + i * 3.6, 11, 21, 22, 22.6, ('verde', 'amarelo', 'ciano')[i % 3])
@ob('caixa_som', 'torre de som', 'Se encostar, o peito vibra.', dirs='se', h=46, light=(2, 'roxo'))
def _(q):
    v = q.v; q.b(5, 27, 4, 20, 0, 42, '#1a1c25'); m = (v.y >= 20) & (v.y < 21)
    for z, r in ((10, 8), (26, 6), (37, 3.4)): d = (v.x - 16) ** 2 + (v.z - z) ** 2; q.put(m & (d < r * r), GRA); q.put(m & (d < (r - 1.4) ** 2), '#0c0d13'); q.put(m & (d < 5), ACO); q.put(m & (d < r * r) & (d > (r - .9) ** 2), v.mat(NEON['roxo'], .9))
for i, c in enumerate(('roxo', 'rosa', 'ciano')):
    @ob('pista_%d' % i, 'pista de danca', 'O chao pulsa no ritmo.', 'CHAO', h=2, light=(3, c), fases=2, contorno=False)
    def _(q, f, c=c, i=i): q.b(0, 32, 0, 32, 0, 1, '#10121a'); q.b(1.5, 30.5, 1.5, 30.5, 0, 1, q.v.mat(lum(NEON[c], .75 if (f + i) % 2 else .28), .8)); q.b(6, 26, 6, 26, 0, 1, q.v.mat(lum(NEON[c], 1 if (f + i) % 2 else .4), .9))
@ob('globo_luz', 'globo de espelhos', 'Mil cidades minusculas girando.', 'ARCH', h=60, light=(6, 'roxo'))
def _(q):
    v = q.v; d = (v.x - 26) ** 2 + (v.y - 26) ** 2 + (v.z - 46) ** 2; rs = v.noise(3); k = (np.floor(v.x / 2) * 7 + np.floor(v.z / 2) * 13 + np.floor(v.y / 2) * 5) % 5; q.put(d < 50, CRO); q.put((d < 50) & (k == 0), v.mat(NEON['branco'], .9)); q.put((d < 50) & (k == 2), '#7f8aa0'); q.put((d < 50) & (k == 3), v.mat(NEON['rosa'], .7)); q.c(26, 26, .6, 53, 60, ACO)
@ob('mastro', 'mastro de danca', 'Cromado e frio.', h=60, light=(3, 'rosa'))
def _(q): q.c(16, 16, 14, 0, 3, PRE); q.r(16, 16, 14.4, 1.4, 1.5, 3, 'rosa'); q.c(26, 26, 1, 3, 60, CRO)
@ob('sinuca', 'mesa de sinuca', 'Feltro remendado. A bola oito sumiu.', n=(2, 1), dirs='se', h=22)
def _(q):
    for x in (5, 55):
        for y in (4, 25): q.b(x, x + 4, y, y + 4, 0, 11, MADE)
    q.b(2, 62, 2, 31, 11, 16, MAD); q.b(5, 59, 5, 28, 14.5, 16, None); q.b(5, 59, 5, 28, 14, 14.7, '#1f7a4a')
    for x, y, c in ((44, 16, 'vermelho'), (47, 14, 'amarelo'), (47, 18, 'azul'), (50, 12, '#7a2f7d'), (50, 16, '#20222b'), (50, 20, 'verde'), (16, 17, BRA)): q.e(x, y, 16, 1.4, c if c not in NEON else lum(NEON[c], .85))
    q.t((10, 22, 17), (32, 12, 17), .6, MADC)
@ob('garra', 'maquina de garra', 'O unicornio de papel esta sempre no fundo.', dirs='s', h=44, light=(4, 'amarelo'))
def _(q):
    q.b(4, 28, 4, 24, 0, 13, '#c23a5a'); q.b(4, 28, 4, 24, 36, 41, '#c23a5a'); q.b(4, 28, 4, 6, 13, 36, '#33254a'); q.b(5, 27, 24, 24.7, 37, 40, 'amarelo')
    for x in (4, 26): q.b(x, x + 2, 22, 24, 13, 36, CRO)
    for i in range(9): q.e(8 + (i * 5) % 17, 10 + (i * 7) % 12, 15 + i % 2, 3, ('#f08ac0', '#7ad0f0', '#f0d060', BRA)[i % 4])
    q.t((17, 14, 36), (17, 14, 27), .6, CRO); q.path([(14, 14, 24), (17, 14, 27), (20, 14, 24)], .8, CRO); q.b(8, 14, 24, 24.8, 3, 9, PRE); q.c(20, 25, 1.4, 9, 11, 'verde')

# ------------------------------------------------------------------ lojas e feira
@ob('arara', 'arara de roupas', 'Casacos compridos. Todos pretos.', dirs='se', n=(2, 1), h=38)
def _(q):
    for x in (6, 56): q.b(x, x + 2, 9, 23, 0, 2, MET); q.t((x + 1, 16, 1), (x + 1, 16, 33), 1, CRO)
    q.t((6, 16, 33), (58, 16, 33), 1, CRO)
    for i, c in enumerate(('#23242e', '#7a2f2a', '#2b3a57', '#23242e', '#5b5140', '#3a2b4a', '#23242e', '#c0a060')): x = 11 + i * 6; q.b(x, x + 4, 9, 23, 9 + i % 3, 31, c); q.b(x, x + 4, 10, 12, 14, 31, esc(c, 1.3))
for i, (c, l) in enumerate((('#23242e', 'ciano'), ('#8e2a3c', 'rosa'))):
    @ob('manequim_%d' % i, 'manequim', 'Veste melhor que voce.', h=48, light=(2, l))
    def _(q, c=c, l=l):
        q.c(16, 17, 8, 0, 2, PRE); q.r(16, 17, 8.4, 1, .5, 2, l); p = '#cfd3db'
        for s in (-1, 1): q.t((16 + s * 2.4, 17, 2), (16 + s * 2.4, 17, 18), 2, '#2d2f3a'); q.t((16 + s * 6, 17, 31), (16 + s * 7, 19, 19), 1.6, c)
        q.t((16, 17, 18), (16, 17, 31), 5, c); q.t((16, 18, 9), (16, 17, 20), 5.4, c); q.e(16, 17, 38.5, 3.5, p, 4.2); q.b(15, 17, 21.5, 23, 20, 32, l)
@linha('frutas', 'caixas de frutas', 'Macas de laboratorio, laranjas de verdade (jura ele).', h=22)
def _(q, a, b, ts):
    for x0, i in ts:
        for k, w in enumerate((0, 16)):
            q.b(x0 + w + 1, x0 + w + 15, 6, 27, 4, 13, MADC); q.b(x0 + w + 2.5, x0 + w + 13.5, 7.5, 25.5, 10, 13, None); c = ('#c2392f', '#e08a2a', '#6fae3a', '#d9c23a', '#7a3f8f', '#e0705a')[(i * 2 + k) % 6]
            for m in range(4):
                for n in range(6): q.e(x0 + w + 4 + m * 2.7, 9 + n * 3, 12 + (m + n) % 2, 1.8, c)
        q.b(x0 + 1, x0 + 31, 7, 26, 0, 4, MADE)
@linha('peixe_gelo', 'peixe no gelo', 'Um deles tem tres olhos. E desconto.', h=22, light=(2, 'branco'))
def _(q, a, b, ts):
    q.b(a, b, 5, 27, 0, 12, '#5f7f8f'); q.b(a, b, 6.5, 25.5, 11, 13, '#cfe6ef')
    for x0, i in ts:
        for k in range(3): x, y = x0 + 6 + k * 10, 11 + (k + i) % 3 * 4; c = ('#c8d2dc', '#e07a5a', '#7f9fc0')[(k + i) % 3]; q.e(x, y, 14, 3.6, c, 1.6, 2); q.b(x + 3, x + 6, y - 2, y + 2, 13.5, 14.5, c); q.e(x - 2.2, y + 1, 14.8, .6, PRE)
@linha('gaiolas', 'gaiolas', 'Serpentes, corujas, um gato que nao mia. Tudo artificial.', h=44, light=(2, 'amarelo'))
def _(q, a, b, ts):
    q.b(a, b, 4, 24, 0, 3, MADE); q.b(a, b, 4, 24, 20, 22, MADE)
    for x0, i in ts:
        for k, z in enumerate((3, 22)):
            for x in np.arange(x0 + 3, x0 + 31, 6.5): q.t((x, 23, z), (x, 23, z + 15), .45, OURO)
            q.b(x0 + 1, x0 + 31, 4, 24, z + 15, z + 16.5, OURO); q.b(x0 + 1, x0 + 2, 4, 24, z, z + 15, OURO); t = (i * 2 + k) % 4
            if t == 0: q.e(x0 + 16, 14, z + 6, 4, '#c9bfae', 5.5); q.e(x0 + 14.5, 17.6, z + 9, 1, 'amarelo'); q.e(x0 + 17.5, 17.6, z + 9, 1, 'amarelo')
            elif t == 1: q.path([(x0 + 7, 15, z + 1.5), (x0 + 14, 11, z + 2), (x0 + 22, 16, z + 1.5), (x0 + 24, 14, z + 7)], 1.7, '#4f9a4a'); q.e(x0 + 24, 14.5, z + 8, 2, '#5fb35a')
            elif t == 2: q.e(x0 + 11, 14, z + 9, 2, 'ciano'); q.e(x0 + 20, 14, z + 9, 2, 'rosa'); q.t((x0 + 4, 14, z + 7), (x0 + 28, 14, z + 7), .7, MAD)
            else: q.e(x0 + 15, 14, z + 4, 6, '#d0b088', 3.6); q.e(x0 + 22, 15, z + 7, 3, '#d0b088')
@linha('aquario', 'aquario', 'Carpas holograficas nadam em circulos perfeitos.', h=40, light=(4, 'azul'))
def _(q, a, b, ts):
    q.b(a, b, 4, 22, 0, 10, '#262b38'); q.b(a, b, 5, 21, 10, 32, q.v.mat('#1d5a85', .45)); q.b(a, b, 4, 22, 32, 35, '#262b38'); q.b(a, b, 21, 22, 31, 32.5, 'azul'); q.b(a, b, 20, 21.4, 10, 12, '#c9b27a')
    for x0, i in ts:
        for k in range(3): x, z = x0 + 6 + k * 10, 16 + ((k * 5 + i * 3) % 13); c = ('laranja', 'branco', 'vermelho')[(i + k) % 3]; m = q.v.mat(NEON[c], .8); q.e(x, 21, z, 3, m, 1.6, 1); q.b(x + 2.5, x + 5, 20.5, 21.6, z - 1.5, z + 1.5, m)
        for k in range(4): x = x0 + 3 + k * 8; q.t((x, 20.5, 11), (x + (k % 3) - 1, 20.8, 17 + (k * 3) % 6), .8, '#3f9a55')
@linha('armas_parede', 'armas na parede', 'Muitas armas. Fileiras e fileiras.', h=42, light=(2, 'branco'))
def _(q, a, b, ts):
    q.b(a, b, 2, 5, 0, 38, '#cfd3da'); q.b(a, b, 4, 9, 0, 3, MET)
    for x0, i in ts:
        for z in (9, 17, 25, 33):
            c = GRA if (i + z) % 2 else '#4a3a2c'; q.t((x0 + 4, 6, z), (x0 + 28, 6, z), .9, PRE); q.b(x0 + 4, x0 + 13, 5, 7, z - 2, z + 1.2, c); q.b(x0 + 14, x0 + 16, 5, 7, z - 4, z, PRE); q.b(x0 + 17, x0 + 24, 5, 7, z - .4, z + 1.8, GRA)
@ob('exo', 'exoesqueleto', 'Placas de ceramica e um visor apagado.', h=50, light=(2, 'laranja'))
def _(q):
    c = '#54606f'; q.b(6, 26, 8, 26, 0, 3, PRE)
    for s in (-1, 1): q.t((16 + s * 4, 17, 3), (16 + s * 4, 17, 19), 3, c); q.b(16 + s * 4 - 3, 16 + s * 4 + 3, 15, 22, 3, 6, PRE); q.e(16 + s * 8.5, 17, 32, 4, '#8a3a2a'); q.t((16 + s * 9, 17, 30), (16 + s * 10, 19, 17), 2.2, c); q.e(16 + s * 10, 19, 16, 2.4, PRE)
    q.b(9, 23, 12, 22, 19, 34, c); q.b(11, 21, 22, 23, 22, 32, '#8a3a2a'); q.b(14, 18, 23, 23.6, 26, 29, 'laranja'); q.e(16, 17, 39, 4.6, c); q.b(12.5, 19.5, 20, 22, 38, 40.5, 'laranja')
@ob('caixote', 'caixote', 'Carimbo raspado. Origem: nenhuma.', h=26)
def _(q):
    q.b(5, 27, 5, 27, 0, 21, MADC)
    for a, b_, c, d in ((5, 27, 0, 3), (5, 27, 18, 21), (5, 8, 0, 21), (24, 27, 0, 21)): q.b(a, b_, 26.5, 27.6, c, d, MAD); q.b(26.5, 27.6, a, b_, c, d, MAD)
    q.t((8, 27, 3), (24, 27, 18), 1, MAD)
@ob('caixa_carga', 'carga lacrada', 'Lacre eletronico. Alguem ja tentou abrir.', h=26, light=(1, 'laranja'))
def _(q): q.b(3, 29, 5, 28, 0, 20, '#44566b'); q.b(3, 29, 5, 28, 8.5, 10, PRE); q.b(6, 10, 28, 28.8, 0, 20, '#5d738c'); q.b(22, 26, 28, 28.8, 0, 20, '#5d738c'); q.b(14, 18, 28, 29, 8, 12, 'laranja'); q.b(28.5, 29.5, 13, 20, 4, 14, '#5d738c')
@ob('sacos', 'sacos empilhados', 'Farinha de grilo, 50 kg.', h=22)
def _(q): [q.e(x, y, z, 9, c, 4, 6) for x, y, z, c in ((12, 12, 4, '#b8a67c'), (20, 21, 4, '#a99770'), (15, 17, 11, '#c6b48a'))]; q.b(12, 18, 21, 24, 9, 12, '#7a2f2a')

# ------------------------------------------------------------------ oficina e indústria
@ob('elevador_carro', 'elevador de oficina', 'Motor aberto, dono sumido.', n=(3, 2), dirs='s', h=48, light=(3, 'laranja'))
def _(q):
    for x in (4, 86): q.b(x, x + 6, 26, 34, 0, 44, '#c9a12a'); q.b(x - 1, x + 7, 24, 36, 0, 2, PRE)
    q.b(10, 86, 20, 23, 18, 20, MET); q.b(10, 86, 40, 43, 18, 20, MET); v = q.v; c = '#7d2b2b'
    q.b(14, 82, 17, 46, 22, 29, c); q.put((v.x > 28) & (v.x < 66) & (v.y > 19) & (v.y < 44) & (v.z >= 29) & (v.z < 37 - np.abs(v.x - 47) * .12), '#26303c'); q.b(33, 62, 20, 43, 35, 36.5, c); q.b(66, 80, 20, 43, 28, 29.6, None); q.b(66, 80, 21, 42, 26, 29.5, ACO)
    for x in (24, 72):
        for y in (18, 44): q.t((x, y - 1, 20), (x, y + 2, 20), 5, PRE)
    q.b(81.5, 82.6, 20, 26, 24, 26, 'amarelo'); q.b(81.5, 82.6, 37, 43, 24, 26, 'amarelo')
@ob('motor', 'motor no cavalete', 'Falta uma peca. Sempre falta uma peca.', h=34)
def _(q):
    for x in (6, 24): q.t((x, 8, 0), (16, 16, 26), 1, '#c9a12a'); q.t((x, 25, 0), (16, 16, 26), 1, '#c9a12a')
    q.b(9, 23, 10, 23, 8, 18, MET)
    for x in (10, 14, 18): q.c(x + 2, 14, 1.8, 18, 21, ACO); q.path([(x + 2, 22, 15), (x + 2, 25, 13)], 1, FER)
    q.t((16, 16, 26), (16, 16, 21), .8, CRO)
@ob('caixa_ferramentas', 'carrinho de ferramentas', 'A chave de 13 sumiu.', dirs='se', h=30)
def _(q):
    q.b(5, 27, 6, 22, 3, 21, '#b0342c'); q.b(5, 27, 6, 22, 21, 22.5, PRE)
    for z in (5, 10, 15): q.b(6, 26, 22, 22.8, z, z + 4, '#c9463c'); q.b(12, 20, 22.8, 23.6, z + 2, z + 3, CRO)
    for x in (7, 23): q.c(x + 1, 9, 1.8, 0, 3, PRE); q.c(x + 1, 19, 1.8, 0, 3, PRE)
    q.t((9, 12, 23), (20, 16, 23), .9, CRO); q.b(21, 25, 9, 14, 22.5, 26, '#d8a02a')
@ob('gerador', 'gerador', 'Treme, fuma e segura o quarteirao inteiro.', h=30, light=(2, 'laranja'))
def _(q): q.b(3, 29, 6, 26, 2, 20, '#c98a2a'); q.b(3, 29, 6, 26, 9, 11, PRE); q.b(6, 17, 26, 26.6, 4, 17, PRE); [q.b(7, 16, 26.6, 27, z, z + 1, ACO) for z in (6, 9, 12, 15)]; q.b(20, 26, 26, 26.8, 11, 16, 'laranja'); q.c(23, 11, 2.2, 20, 28, MET); q.b(5, 27, 8, 24, 0, 2, PRE)
@ob('tubos', 'maquina de vapor', 'Valvulas no vermelho.', h=44, light=(2, 'vermelho'))
def _(q): q.c(14, 16, 9, 0, 28, '#57707a'); q.e(14, 16, 28, 9, '#57707a', 5); q.r(14, 16, 9.6, 1.4, 7, 9, FER); q.r(14, 16, 9.6, 1.4, 20, 22, FER); q.path([(23, 18, 8), (28, 20, 8), (28, 20, 34), (20, 10, 36)], 1.8, FER); v = q.v; q.c(16, 25.5, 2.6, 13, 17, CRO); q.b(15, 17, 27, 28, 14, 16, 'vermelho')
@linha('esteira', 'linha de montagem', 'Bracos roboticos montam bracos roboticos.', h=36, light=(2, 'ciano'))
def _(q, a, b, ts):
    q.b(a, b, 7, 25, 0, 9, GRA); q.b(a, b, 6, 26, 9, 12, PRE); q.b(a, b, 26, 26.8, 10, 11, 'ciano')
    for x0, i in ts:
        for x in range(0, 32, 4): q.b(x0 + x, x0 + x + .8, 8, 24, 12, 12.4, MET)
        if i % 2: q.t((x0 + 5, 13, 14), (x0 + 22, 18, 14), 2, '#d8d2cb'); q.e(x0 + 24, 18.5, 14, 2, PRE)
        else: q.b(x0 + 12, x0 + 20, 4, 9, 12, 20, '#c98a2a'); q.path([(x0 + 16, 7, 20), (x0 + 18, 9, 32), (x0 + 24, 16, 26)], 1.7, '#c98a2a'); q.e(x0 + 24, 16, 24, 1.6, 'ciano')
@ob('empilhadeira', 'empilhadeira', 'Chave na ignicao. Tentador.', n=(2, 1), dirs='se', h=42, light=(2, 'amarelo'))
def _(q):
    c = '#d0a02a'; q.b(6, 36, 6, 26, 4, 16, c); q.b(6, 14, 7, 25, 16, 20, PRE); q.b(20, 28, 9, 23, 15, 19, PRE)
    for x in (12, 32): q.t((x, 5, 4.5), (x, 27, 4.5), 4.4, PRE)
    for x in (12, 34):
        for y in (7, 24): q.t((x, y, 16), (x, y, 35), .9, PRE)
    q.b(10, 36, 5, 26, 35, 37, c); q.b(38, 41, 8, 11, 2, 38, ACO); q.b(38, 41, 21, 24, 2, 38, ACO); q.b(41, 60, 9, 11, 4, 5.5, ACO); q.b(41, 60, 21, 23, 4, 5.5, ACO); q.b(42, 58, 7, 25, 5.5, 16, MADC); q.e(23, 16, 38.5, 1.5, 'amarelo')
@linha('porta_palete', 'porta-paletes', 'Quatro andares de caixas sem etiqueta.', h=58)
def _(q, a, b, ts):
    for z in (0, 19, 38): q.b(a, b, 3, 24, z, z + 2, '#c06a2a')
    for x0, i in ts:
        q.b(x0, x0 + 1.6, 22, 24, 0, 56, '#2f4f7d'); q.b(x0, x0 + 1.6, 3, 5, 0, 56, '#2f4f7d'); cs = (MADC, '#44566b', '#b08a5a', '#6d2f2f', '#8a8f9c')
        for k, z in enumerate((2, 21, 40)): c = cs[(i * 2 + k) % 5]; q.b(x0 + 4, x0 + 17, 6, 22, z, z + 11 + (i + k) % 4, c); q.b(x0 + 18, x0 + 30, 7, 21, z, z + 8 + (i * k) % 5, cs[(i + k * 2 + 1) % 5]); q.b(x0 + 7, x0 + 12, 22, 22.6, z + 4, z + 8, BRA)

# ------------------------------------------------------------------ dojo, academia e ringue
@ob('saco_pancada', 'saco de pancada', 'Remendado com fita prateada.', h=52)
def _(q): q.b(3, 6, 14, 18, 0, 46, MET); q.b(1, 12, 10, 22, 0, 2, PRE); q.b(3, 20, 14, 17, 44, 46, MET); q.t((18, 16, 44), (18, 16, 38), .5, CRO); q.c(18, 16, 5, 12, 38, '#8c2f2f'); q.c(18, 16, 5.2, 22, 26, ACO)
@ob('boneco_madeira', 'boneco de madeira', 'Tres bracos, uma perna, paciencia infinita.', h=48)
def _(q): q.b(6, 26, 10, 24, 0, 3, MADE); q.c(16, 17, 4, 3, 42, MADC); [q.t((16, 17, z), (16 + dx, 28, z + 1), 1.2, MAD) for dx, z in ((-7, 32), (7, 32), (0, 24))]; q.path([(16, 20, 14), (17, 27, 13), (17, 27, 5)], 1.4, MAD)
@linha('katanas', 'suporte de katanas', 'Laminas sem fio. Quase todas.', h=36, eixos='hv')
def _(q, a, b, ts):
    q.b(a, b, 2, 10, 0, 6, MADE)
    for x0, i in ts:
        for x in (4, 27): q.b(x0 + x, x0 + x + 2, 4, 8, 6, 32, MAD)
        for k, z in enumerate((11, 19, 27)): c = (PRE, '#7a2030', '#23375c')[(i + k) % 3]; q.path([(x0 + 2, 8, z), (x0 + 16, 8, z + 1.6), (x0 + 24, 8, z)], 1, c); q.t((x0 + 24, 8, z), (x0 + 31, 8, z - 1.4), 1.1, CREME)
@linha('biombo', 'biombo de papel', 'Sombras se mexem do outro lado.', h=42, light=(1, 'quente'))
def _(q, a, b, ts):
    q.b(a, b, 14, 18, 0, 2, MADE); q.b(a, b, 14, 18, 34, 36, MADE); q.b(a, b, 15, 17, 2, 34, q.v.mat('#e9dfc3', .25))
    for x0, i in ts:
        q.b(x0 - 1, x0 + 1, 14, 18, 0, 36, MADE)
        for x in (11, 21): q.b(x0 + x, x0 + x + 1, 14.5, 17.5, 2, 34, MAD)
        for z in (10, 18, 26): q.b(x0, x0 + 32, 14.5, 17.5, z, z + 1, MAD)
@ob('halteres', 'halteres', 'O maior tem poeira.', dirs='se', h=20)
def _(q):
    q.b(3, 29, 8, 24, 0, 2, PRE); q.b(4, 28, 9, 12, 2, 12, MET); q.b(4, 28, 17, 20, 2, 7, MET)
    for y, z in ((10.5, 14), (18.5, 9)):
        for x in (8, 18): q.t((x, y, z), (x + 6, y, z), .8, CRO); q.t((x - 1, y, z), (x + 1, y, z), 2.6, PRE); q.t((x + 5, y, z), (x + 7, y, z), 2.6, PRE)
@ob('esteira_corrida', 'esteira de corrida', 'Correr sem sair do lugar: resumo da cidade.', dirs='se', n=(1, 2), h=36, light=(2, 'ciano'))
def _(q): q.b(5, 27, 10, 60, 0, 5, GRA); q.b(8, 24, 12, 58, 5, 6, PRE); [q.t((x, 12, 5), (x, 8, 28), 1.1, ACO) for x in (6, 26)]; q.b(5, 27, 6, 10, 26, 33, PRE); q.tela(7, 25, 11, 27, 32, 'ciano', 4, tipo='graf'); [q.t((x, 9, 24), (x, 26, 20), .9, ACO) for x in (6, 26)]
RING = '#c23a3a'
def corda(q, a, b):
    for z, c in ((9, BRA), (16, RING), (23, BRA)): q.t((a, 16, z), (b, 16, z), .9, c)
@linha('corda', 'cordas do ringue', 'Queimam as costas.', 'RAIL', h=30)
def _(q, a, b, ts): corda(q, a, b); q.b(a, b, 14, 18, 0, 3, '#28324a')
@ob('corner_ringue', 'corner', 'Sangue velho na almofada.', 'RAIL', h=34)
def _(q): q.b(12, 20, 12, 20, 0, 28, PRE); q.b(11, 21, 11, 21, 7, 25, RING); q.e(16, 16, 28, 4, ACO, 3)

# ------------------------------------------------------------------ delegacia e prisão
@linha('grade', 'grade', 'Barras de titanio com campo eletrico.', 'SOLID', h=42, light=(1, 'azul'))
def _(q, a, b, ts):
    q.b(a, b, 14, 18, 0, 2, MET); q.b(a, b, 14, 18, 34, 37, MET); q.b(a, b, 17.5, 18.5, 35, 36, 'azul')
    for x0, i in ts:
        for x in range(2, 32, 5): q.c(x0 + x, 16, 1, 2, 34, ACO)
@ob('mesa_interrog', 'mesa de interrogatorio', 'Algemas soldadas no tampo. Uma luz na cara.', dirs='se', n=(2, 1), h=44, light=(5, 'branco'))
def _(q): q.b(6, 58, 6, 26, 12, 14.5, ACO); q.b(9, 12, 9, 23, 0, 12, MET); q.b(52, 55, 9, 23, 0, 12, MET); q.r(24, 16, 3, 1, 14.5, 16, CRO); q.r(31, 16, 3, 1, 14.5, 16, CRO); q.b(40, 50, 11, 20, 14.5, 15.2, CREME); q.path([(56, 8, 14), (56, 8, 34), (46, 14, 38)], 1, PRE); q.c(46, 14, 4, 34, 37, PRE); q.c(46, 14, 3.2, 33, 34.4, 'branco')
@ob('quadro_caso', 'quadro da investigacao', 'Fotos, barbante vermelho e um nome circulado tres vezes.', parede=True)
def _(q):
    q.b(1, 31, 32, 33.4, 4, 30, '#8a6a45'); pt = [(6, 24), (15, 26), (25, 23), (9, 14), (20, 15), (27, 9), (14, 7)]
    for i, (x, z) in enumerate(pt): q.b(x - 2.5, x + 2.5, 33, 34, z - 2.5, z + 2.5, (BRA, '#c9d2c0', '#e0c9a0')[i % 3]); q.b(x - 1.2, x + 1.2, 33.4, 34.4, z - 1.6, z + 1.4, '#5a4a44')
    for i, j in ((0, 4), (1, 4), (2, 4), (3, 4), (4, 5), (4, 6)): q.t((pt[i][0], 34.4, pt[i][1]), (pt[j][0], 34.4, pt[j][1]), .45, 'vermelho')
@ob('espelho_falso', 'espelho falso', 'Alguem toma cafe do outro lado.', parede=True)
def _(q): q.b(0, 32, 32, 33.5, 8, 28, PRE); q.b(1.5, 30.5, 33, 34, 9.5, 26.5, '#22343d'); q.t((6, 34, 11), (16, 34, 25), 1, '#3f5a66'); q.t((12, 34, 11), (22, 34, 25), .6, '#3f5a66')
@ob('arsenal', 'armario do arsenal', 'Registro obrigatorio. Ninguem registra.', dirs='se', h=42, light=(2, 'azul'))
def _(q): q.b(3, 29, 3, 16, 0, 38, '#2c3a57'); q.b(5, 27, 14, 16, 3, 35, None); q.b(5, 27, 13, 14, 3, 35, '#141a28'); [q.b(x, x + 2, 14, 15.6, 6, 32, PRE) for x in (7, 12, 17, 22)]; [q.b(x - .5, x + 2.5, 14.5, 16, 14, 20, '#5a4434') for x in (7, 12, 17, 22)]; q.b(3, 29, 16, 16.8, 35.5, 37, 'azul')

# ------------------------------------------------------------------ templo e memória
@ob('santuario', 'santuario', 'Incenso, uma foto e tres moedas.', dirs='se', h=44, light=(4, 'vermelho'))
def _(q):
    q.b(5, 27, 5, 24, 0, 13, '#7a2420'); q.b(8, 24, 6, 18, 13, 29, '#5a1a18'); q.b(10, 22, 8, 19, 15, 27, None); q.b(10, 22, 7.5, 8.5, 15, 27, OURO); v = q.v; q.put((v.z >= 29) & (v.z < 37 - np.abs(v.x - 16) * .5) & (v.y > 3) & (v.y < 21) & (np.abs(v.x - 16) < 14), '#2d6b58'); q.e(16, 13, 18, 3, OURO); q.e(16, 13, 22.5, 2, OURO)
    for x in (8, 24): q.c(x, 21.5, 1.1, 13, 18, 'vermelho'); q.e(x, 21.5, 19.5, 1, 'amarelo')
    q.c(16, 21, 1.8, 13, 15, OURO); [q.t((16 + d, 21, 15), (16 + d * 2, 21, 20), .4, FER) for d in (-1, 0, 1)]
@linha('nichos', 'nichos de memoria', 'Cada luz, um nome. O seu tambem cabe aqui.', h=44, light=(2, 'azul'))
def _(q, a, b, ts):
    q.b(a, b, 1, 10, 0, 42, '#3b404d')
    for x0, i in ts:
        for w in range(2):
            for k in range(3):
                x, z = x0 + 2 + w * 15, 2 + k * 13; q.b(x, x + 13, 7, 10, z, z + 11, None); q.b(x, x + 13, 6, 7, z, z + 11, '#23262f'); q.b(x + 1, x + 12, 9.4, 10, z + 8, z + 10, CREME if (i + w + k) % 3 else 'azul')
                if (i * 5 + w * 3 + k) % 4 != 1: q.c(x + 4, 8.5, 1, z, z + 3, BRA); q.e(x + 4, 8.5, z + 4, 1, 'amarelo'); q.e(x + 9, 8.5, z + 2, 1.7, ('#c2394f', '#d9c23a', '#7a4fc2')[(i + k) % 3])
@ob('altar', 'altar', 'Velas pela metade.', dirs='s', n=(2, 1), h=40, light=(5, 'amarelo'))
def _(q):
    q.b(4, 60, 5, 24, 0, 16, '#8a8d96'); q.b(2, 62, 4, 26, 16, 18, BRA); q.b(18, 46, 4, 26.6, 9, 18.6, '#7a2030'); q.t((32, 10, 18), (32, 10, 38), 1.4, OURO); q.t((26, 10, 32), (38, 10, 32), 1.4, OURO)
    for x in (8, 13, 51, 56): q.c(x, 15, 1.3, 18, 22 + x % 4, BRA); q.e(x, 15, 24 + x % 4, 1.2, 'amarelo')
@ob('buda', 'estatua dourada', 'Sorri para quem deve e para quem cobra.', h=40, light=(3, 'amarelo'))
def _(q): q.b(5, 27, 8, 27, 0, 7, '#7a2420'); q.e(16, 17, 11, 10, OURO, 5, 7); q.e(16, 15, 18, 6.4, OURO, 8); q.e(16, 15, 28, 4.6, OURO); q.e(16, 15, 33, 2, OURO); q.e(16, 20, 14, 3, '#e8c060')

# ------------------------------------------------------------------ Matrix
@ob('casulo', 'casulo', 'Liquido rosa, cabos na espinha. O corpo nunca abriu os olhos.', n=(1, 2), dirs='s', h=34, light=(4, 'rosa'), fases=2)
def _(q, f):
    v = q.v; q.b(4, 28, 4, 60, 0, 5, '#20242e'); d = ((v.x - 16) / 13) ** 2 + ((v.y - 32) / 28) ** 2 + ((v.z - 8) / 15) ** 2; q.put((d < 1) & (v.z >= 5), v.mat(lum(NEON['rosa'], .42 + .05 * f), .5)); q.r(16, 32, 14, 1.5, 4, 6, MET)
    corpo = v.mat('#e6b8b0', .5); sup = (d < 1) & (d > .62) & (v.z > 9)
    for cx, cy, rx, ry in ((16, 14, 4, 4.4), (16, 29, 5.5, 11), (13, 48, 2.6, 9), (19, 48, 2.6, 9)): q.put(sup & (((v.x - v.z * .0 - cx) / rx) ** 2 + ((v.y - cy) / ry) ** 2 < 1), corpo)
    for y in (20, 28, 36): q.path([(16, y, 22), (24, y - 2, 24), (30, y - 4, 10), (31, y - 4, 0)], 1, PRE)
@ob('cadeira_plug', 'cadeira de conexao', 'O plugue entra na nuca. Respire fundo.', n=(1, 2), dirs='snew', h=34, light=(2, 'verde'))
def _(q):
    c = '#4a4038'; q.b(8, 24, 20, 44, 0, 3, PRE); q.b(12, 20, 24, 38, 3, 9, MET); q.b(7, 25, 14, 44, 9, 12, c); q.b(8, 24, 44, 60, 6, 9, c); [q.b(7, 25, 14 - k * 1.6, 16 - k * 1.6, 10 + k * 1.6, 13 + k * 1.6, esc(c, 1.15)) for k in range(6)]
    q.b(11, 21, 3, 7, 20, 27, PRE); q.path([(16, 3, 24), (16, 0, 26), (28, 1, 20), (30, 6, 0)], 1.2, PRE); q.b(12, 20, 7, 8, 22, 24, 'verde')
@ob('operador', 'estacao do operador', 'Oito telas, um codigo. Loira, morena, ruiva...', n=(3, 2), dirs='s', h=48, light=(6, 'verde'), fases=2)
def _(q, f):
    q.b(6, 90, 4, 24, 0, 15, '#2a2f38'); q.b(4, 92, 4, 30, 15, 17, GRA); q.b(4, 20, 24, 56, 0, 15, '#2a2f38'); q.b(3, 22, 24, 58, 15, 17, GRA); s = 0
    for x in (8, 29, 50, 71):
        for z in (19, 33): q.b(x, x + 19, 5, 11, z, z + 13, PRE); q.tela(x + 1, x + 18, 12, z + 1, z + 12, 'verde', s + 50 * f, .85); s += 1
    q.b(34, 62, 18, 26, 17, 18.6, PRE); q.b(36, 60, 19, 25, 18.6, 19, ACO); q.b(7, 17, 30, 44, 17, 18.4, PRE); q.c(12, 50, 2, 17, 21, BRA)
    q.b(44, 58, 42, 54, 9, 12, COURO['preta']); q.b(44, 58, 53, 56, 12, 25, COURO['preta']); q.c(51, 48, 1.4, 0, 9, ACO); q.c(51, 48, 6, 0, 1.5, PRE)
@ob('sentinela', 'sentinela', 'Tentaculos recolhidos, dezenas de olhos vermelhos. Desligada (por enquanto).', n=(2, 2), dirs='s', h=44, light=(5, 'vermelho'), fases=2)
def _(q, f):
    c = '#3a3d47'; rs = np.random.RandomState(5)
    for k in range(9): an = k * .7 + .3; x, y = 32 + 24 * np.cos(an), 34 + 22 * np.sin(an); q.path([(32, 32, 18), (32 + 14 * np.cos(an), 34 + 13 * np.sin(an), 14 + 4 * (k % 2)), (x, y, 2), (x + 4 * np.cos(an + 1), y + 4 * np.sin(an + 1), 1)], 1.7, ACO if k % 2 else MET)
    q.e(32, 30, 22, 15, c, 11, 13); q.e(32, 26, 27, 11, '#4b4f5b', 8)
    for k in range(11): an = k * .55 - .4; r = 9 if k % 2 else 5.5; q.e(32 + r * np.cos(an) * 1.1, 42, 22 + r * np.sin(an) * .8, 1.7 if (k + f) % 3 else 2.2, 'vermelho')
@ob('telefone_fixo', 'telefone preto', 'Toca uma vez. E a saida.', h=26, light=(2, 'verde'))
def _(q): q.b(9, 23, 9, 23, 0, 13, MAD); q.b(7, 25, 7, 25, 13, 15, MADC); q.b(11, 21, 12, 21, 15, 18, PRE); q.t((9, 14, 21), (23, 14, 21), 1.6, PRE); q.e(9, 14, 20, 2.4, PRE); q.e(23, 14, 20, 2.4, PRE); q.c(16, 19, 3, 18, 18.8, CREME)
@ob('mesa_raio_x', 'esteira de raio-x', 'Chaves, moedas, oculos escuros.', n=(3, 1), dirs='s', h=40, light=(3, 'verde'))
def _(q): q.b(3, 93, 8, 25, 0, 11, ACO); q.b(3, 93, 8, 25, 11, 12.5, PRE); q.b(32, 64, 5, 27, 11, 32, '#c9ced8'); q.b(36, 60, 27, 27.6, 12, 22, PRE); q.b(40, 56, 27, 27.8, 25, 29, 'verde'); q.b(64, 64.8, 9, 24, 12.5, 22, PRE); q.b(10, 22, 11, 21, 12.5, 16, GRA); q.b(72, 84, 11, 21, 12.5, 15, '#7a5a3a'); q.b(50, 62, 6, 12, 32, 39, PRE); q.tela(51, 61, 12.5, 33, 38, 'verde', 3, tipo='graf')
@ob('bancada_chaveiro', 'bancada do chaveiro', 'Cada chave abre uma porta. Cada porta, um lugar.', n=(3, 1), dirs='s', h=36, light=(4, 'quente'))
def _(q):
    q.b(3, 93, 6, 27, 12, 15, MAD); [q.b(x, x + 4, 8, 25, 0, 12, MADE) for x in (6, 46, 84)]; q.b(12, 26, 10, 21, 15, 24, '#3f6b5a'); q.c(19, 21, 3, 17, 22, CRO); q.t((26, 15, 20), (31, 15, 20), 1, CRO)
    for i in range(12): x = 36 + (i * 11) % 36; y = 10 + (i * 5) % 14; q.t((x, y, 15.6), (x + 4, y, 15.6), .6, OURO if i % 2 else CRO); q.r(x, y, 1.6, .8, 15, 16, OURO if i % 2 else CRO)
    q.path([(84, 10, 15), (84, 10, 29), (76, 15, 30)], .9, OURO); q.c(76, 15, 3.4, 26, 29.5, 'quente')
@ob('pata', 'pegada de coelho', 'Uma pegada branca que brilha. Siga.', 'CHAO', 'snew', h=2, light=(1, 'branco'), contorno=False)
def _(q): m = q.v.mat(NEON['branco'], .9); q.c(12, 19, 2.6, 0, 1, m, 4); q.c(20, 13, 2.6, 0, 1, m, 4); [q.c(12 + d, 24.4 - abs(d), 1.1, 0, 1, m) for d in (-2.4, 0, 2.4)]; [q.c(20 + d, 18.4 - abs(d), 1.1, 0, 1, m) for d in (-2.4, 0, 2.4)]
@ob('coelho_neon', 'coelho branco', 'Neon em forma de coelho. A orelha pisca.', parede=True, light=(5, 'branco'), h=40, fases=2)
def _(q, f):
    v = q.v; q.b(3, 29, 32, 33, 1, 33, '#141620'); m = (v.y >= 33) & (v.y < 34.4); c = v.mat(NEON['branco'], 1); an = lambda cx, cz, a, b: ((v.x - cx) / a) ** 2 + ((v.z - cz) / b) ** 2
    for cx, cz, a, b in ((16, 10, 8, 7), (12.4, 23, 2.6, 8), (19.6 + f * 1.5, 23, 2.6, 8)): d = an(cx, cz, a, b); q.put(m & (d < 1) & (d > .62), c)
    q.b(12, 14, 33, 34.4, 10, 12, 'rosa'); q.b(18, 20, 33, 34.4, 10, 12, 'rosa'); q.b(15, 17, 33, 34.4, 7, 8, 'rosa')

# ------------------------------------------------------------------ Blade Runner, Neuromancer, 2077, Ghost in the Shell
@ob('coruja', 'coruja', 'Artificial? Claro que e. Os olhos brilham em laranja.', h=46, light=(2, 'laranja'))
def _(q): q.c(16, 17, 5, 0, 2, OURO); q.c(16, 17, 1, 2, 24, OURO); q.t((9, 17, 24), (23, 17, 24), 1, OURO); q.e(16, 17, 30, 4.4, '#8a7358', 6.4); q.e(16, 17, 37, 4, '#a08a6c'); q.e(14.4, 20.4, 37.5, 1.2, 'laranja'); q.e(17.6, 20.4, 37.5, 1.2, 'laranja'); q.t((13, 17, 40), (12, 17, 42.5), .8, '#8a7358'); q.t((19, 17, 40), (20, 17, 42.5), .8, '#8a7358')
@ob('unicornio', 'unicornio de origami', 'Alguem esteve aqui. Alguem sabe.', h=24)
def _(q): q.b(9, 23, 10, 24, 0, 12, MAD); q.b(8, 24, 9, 25, 12, 13.5, MADC); p = '#e6ebf5'; q.t((13, 17, 17), (19, 17, 17), 1.6, p); [q.t((x, 17, 13.5), (x, 17, 17), .7, p) for x in (12.5, 19.5)]; q.t((19, 17, 17), (21, 17, 20), 1, p); q.t((21, 17, 20), (23.5, 17, 23.5), .5, p)
@ob('bonecos', 'brinquedos vivos', 'Boa noite, J.F.! O urso e o soldado montam guarda.', n=(2, 1), dirs='s', h=36)
def _(q):
    q.b(3, 61, 6, 26, 0, 4, MADE); q.e(14, 16, 12, 6, '#8a5a34', 7); q.e(14, 16, 22, 4.6, '#9a6a40'); q.e(10.6, 16, 26, 1.8, '#8a5a34'); q.e(17.4, 16, 26, 1.8, '#8a5a34'); q.b(9, 19, 19, 22, 6, 9, '#23375c')
    q.b(28, 36, 12, 20, 4, 17, '#8e2a3c'); q.e(32, 16, 21, 3.6, PELE); q.b(28.5, 35.5, 12.5, 19.5, 23, 30, '#23242e'); q.b(31, 33, 20, 20.6, 7, 15, OURO)
    q.t((48, 16, 4), (48, 16, 14), 6, '#c98ab0'); q.e(48, 16, 19, 4, PELE); q.e(48, 15, 21, 4.6, OURO, 3.4); q.e(46.6, 19.6, 19.4, .7, PRE); q.e(49.4, 19.6, 19.4, .7, PRE)
@ob('guarda_chuva', 'guarda-chuva de luz', 'O cabo e um tubo de neon.', h=50, light=(4, 'branco'))
def _(q): q.c(24, 24, 1, 2, 38, 'branco'); v = q.v; d = np.sqrt((v.x - 24) ** 2 + (v.y - 24) ** 2); q.put((d < 13) & (v.z < 46 - d * .55) & (v.z > 44 - d * .55), '#2a2d3a'); q.c(24, 24, 4, 0, 2, PRE)
@ob('gelo_net', 'banheira de gelo', 'Netrunner em mergulho profundo. Nao desligue.', n=(1, 2), dirs='sne', h=30, light=(5, 'ciano'), fases=2)
def _(q, f):
    q.b(3, 29, 4, 60, 0, 14, '#4b5564'); q.b(6, 26, 7, 57, 6, 14, None); q.b(6, 26, 7, 57, 3, 11, q.v.mat(lum(NEON['ciano'], .45), .5)); rs = np.random.RandomState(3)
    for k in range(16): x, y = rs.uniform(8, 24), rs.uniform(24, 55); q.b(x, x + 3, y, y + 3, 10, 12 + (k + f) % 2, '#dff3fb')
    q.e(16, 14, 12, 4, PELE); q.b(12, 20, 15, 18, 12, 15, PRE); q.b(13, 19, 18, 18.6, 13, 14, 'vermelho'); q.path([(16, 9, 12), (16, 3, 20), (4, 2, 16), (2, 2, 0)], 1.1, PRE)
@ob('tanque_pensante', 'tanque pensante', 'Azul, quatro pernas com rodas e curiosidade de crianca.', n=(3, 3), dirs='s', h=56, light=(4, 'ciano'))
def _(q):
    c = '#2f6fd0'; cc = '#4b8ae8'
    for x, y in ((14, 24), (82, 24), (14, 78), (82, 78)): s = -1 if x < 48 else 1; q.path([(48 + s * 14, 48 + (y - 50) * .4, 24), (48 + s * 30, 50 + (y - 50) * .8, 30), (x, y, 6)], 5, c); q.t((x - 4, y, 5), (x + 4, y, 5), 5.4, PRE); q.t((x - 4.6, y, 5), (x + 4.6, y, 5), 2, ACO)
    q.e(48, 52, 26, 19, c, 11, 16); q.e(48, 30, 32, 17, cc, 13, 15); q.b(40, 56, 14, 16, 26, 36, PRE)
    for x, y, z in ((36, 64, 28), (48, 68, 25), (60, 64, 28)): q.e(x, y, z, 4, BRA); q.e(x, y + 2.6, z, 2.4, PRE); q.e(x, y + 4, z, 1.1, 'ciano')
    for s in (-1, 1): q.path([(48 + s * 12, 64, 20), (48 + s * 18, 78, 18), (48 + s * 12, 84, 14)], 2, ACO); q.e(48 + s * 12, 84, 14, 3, PRE)
@ob('moto_verm', 'moto vermelha', 'Ceramica, freio digital e adesivos no para-lama. Nem pense.', n=(3, 1), dirs='s', h=36, light=(4, 'vermelho'))
def _(q):
    c = '#c8202c'; [q.t((x, 13, 9), (x, 20, 9), 9, PRE) for x in (16, 78)]; [q.t((x, 12.5, 9), (x, 20.6, 9), 5, ACO) for x in (16, 78)]; [q.t((x, 20.6, 9), (x, 21.2, 9), 2, 'vermelho') for x in (16, 78)]; v = q.v
    q.put((v.x > 14) & (v.x < 84) & (v.y > 9) & (v.y < 24) & (v.z > 7) & (v.z < 14 + 10 * np.exp(-((v.x - 64) / 15) ** 2) + 3 * np.exp(-((v.x - 26) / 12) ** 2)) & (((v.x - 16) ** 2 + (v.z - 9) ** 2 > 110) & ((v.x - 78) ** 2 + (v.z - 9) ** 2 > 110)), c)
    q.b(30, 48, 11, 22, 15, 18, PRE); q.b(26, 30, 10, 23, 16, 25, c); q.b(66, 76, 11, 22, 22, 28, VID); q.b(84, 86, 13, 20, 12, 15, 'branco'); q.b(8, 11, 13, 20, 14, 16, 'vermelho'); q.b(50, 58, 23.6, 24.4, 11, 15, BRA); q.b(34, 40, 23.6, 24.4, 9, 13, 'amarelo')
@ob('tanque_golfinho', 'o golfinho', 'Veterano de guerra. Farejador de segredos. Quer peixe.', n=(3, 2), dirs='s', h=48, light=(6, 'azul'), fases=2)
def _(q, f):
    q.b(3, 93, 5, 58, 0, 7, GRA); q.b(5, 91, 7, 56, 7, 36, q.v.mat('#1d5f8f', .45)); q.b(3, 93, 5, 58, 36, 40, GRA); [q.b(x, x + 2, 56, 58, 7, 36, MET) for x in (3, 47, 91)]; q.b(4, 92, 58, 59, 6, 7.5, 'azul'); g = q.v.mat('#a9c4d6', .5); z = 20 + f
    q.e(44, 56, z, 22, g, 6, 2); q.e(68, 56, z + 1, 6, g, 3.4, 2); q.e(75, 56, z, 4, g, 1.6, 2); q.b(20, 26, 55, 57.4, z - 4, z + 6, g); q.b(40, 48, 55, 57.4, z + 5, z + 10, g); q.e(69, 57.6, z + 2, .9, PRE); q.b(50, 62, 56.5, 58, z + 3, z + 7, '#6d7686'); q.b(54, 57, 57.6, 58.6, z + 4, z + 6, 'vermelho')
@ob('robo_cobrador', 'robo de seguranca', 'Voce tem 20 segundos para obedecer. O contador parou no 1.', n=(2, 2), dirs='s', h=58, light=(3, 'vermelho'))
def _(q):
    c = '#525a68'
    for s in (-1, 1): q.b(32 + s * 13 - 6, 32 + s * 13 + 6, 34, 56, 0, 5, PRE); q.path([(32 + s * 13, 42, 5), (32 + s * 14, 34, 17), (32 + s * 9, 40, 28)], 4, ACO); q.path([(32 + s * 16, 38, 38), (32 + s * 22, 44, 34)], 3.6, c); q.t((32 + s * 22, 42, 32), (32 + s * 22, 60, 31), 3.2, PRE); [q.t((32 + s * 22 + d, 56, 32), (32 + s * 22 + d, 62, 31.6), .9, ACO) for d in (-1.6, 1.6)]
    q.b(18, 46, 30, 50, 26, 42, c); q.b(20, 44, 50, 52, 28, 32, PRE); q.b(22, 42, 32, 54, 42, 50, '#6b7484'); q.b(24, 40, 54, 55, 44, 48, PRE); [q.b(x, x + 1, 55, 55.6, 44, 48, ACO) for x in range(25, 40, 3)]; q.b(30, 34, 52, 53, 34, 37, 'vermelho')
@ob('trono', 'trono da chefe', 'Feito de para-choques e respeito.', 'FLOAT', 's', h=46, light=(3, 'roxo'))
def _(q): q.b(4, 28, 6, 28, 0, 9, '#3a2b4a'); q.b(6, 26, 10, 29, 9, 12, COURO['roxo']); q.b(4, 28, 3, 9, 9, 38, '#3a2b4a'); [q.t((x, 5, 36), (x + (x - 16) * .35, 4, 45), 1.3, CRO) for x in (6, 11, 16, 21, 26)]; [q.b(x, x + 4, 8, 28, 9, 17, CRO) for x in (3, 25)]; q.b(9, 23, 9, 9.8, 16, 33, COURO['roxo'])
@ob('cofre', 'porta do cofre', 'Trinta centimetros de aco. Tres chaves, tres donos, um defunto.', n=(2, 1), dirs='s', h=48, light=(3, 'verde'))
def _(q):
    v = q.v; q.b(2, 62, 2, 14, 0, 46, '#4d5564'); m = (v.y >= 14); r = (v.x - 32) ** 2 + (v.z - 22) ** 2; q.put(m & (v.y < 19) & (r < 380), ACO); q.put(m & (v.y < 20.4) & (r < 300), CRO); q.put(m & (v.y < 21) & (r < 150), '#7d8797')
    for k in range(10): an = k * .628; q.e(32 + 16 * np.cos(an), 20, 22 + 16 * np.sin(an), 1.4, PRE)
    for k in range(3): an = k * 1.047; q.t((32 - 9 * np.cos(an), 23, 22 - 9 * np.sin(an)), (32 + 9 * np.cos(an), 23, 22 + 9 * np.sin(an)), 1.2, OURO)
    q.b(53, 59, 14, 15, 20, 28, PRE); q.b(54, 58, 15, 15.6, 24, 27, 'verde')
@linha('cofres', 'cofres de aluguel', 'Numeros de laton. O 101 nunca foi aberto.', h=42)
def _(q, a, b, ts):
    q.b(a, b, 2, 10, 0, 38, MET)
    for x0, i in ts:
        for w in range(3):
            for k in range(5): x, z = x0 + 1 + w * 10.5, 1 + k * 7.4; q.b(x, x + 9.4, 10, 11, z, z + 6.4, '#a8935a' if (i + w * 2 + k) % 7 else '#c9b06a'); q.b(x + 6.4, x + 8, 11, 11.6, z + 2.4, z + 4, PRE); q.b(x + 1.4, x + 4, 11, 11.4, z + 3.6, z + 5, PRE)
@linha('capsulas_hotel', 'capsulas', 'Um metro por um metro por dois. Cortina, luz e um travesseiro.', h=54, light=(3, 'ciano'))
def _(q, a, b, ts):
    q.b(a, b, 1, 22, 0, 50, '#c8cdd6')
    for x0, i in ts:
        for k, z in enumerate((2, 26)):
            on = (i + k) % 3; q.b(x0 + 3, x0 + 29, 21, 22.5, z, z + 21, '#9aa3b2'); q.b(x0 + 5, x0 + 27, 14, 22.6, z + 2, z + 19, None); q.b(x0 + 5, x0 + 27, 13, 14.5, z + 2, z + 19, q.v.mat('#2b5f70' if on else '#5a3a24', .4)); q.b(x0 + 5, x0 + 27, 14, 21, z + 2, z + 5, BRA)
            if on == 0: q.b(x0 + 5, x0 + 27, 20, 21.5, z + 3, z + 19, '#7a3040')
            else: q.b(x0 + 7, x0 + 13, 15, 20, z + 5, z + 7, '#e8ecf2'); q.b(x0 + 15, x0 + 25, 14.5, 15.2, z + 9, z + 16, 'ciano' if on == 1 else 'laranja')
            q.b(x0 + 27.4, x0 + 28.6, 22.4, 23, z + 8, z + 12, 'verde' if on else 'vermelho')
        q.b(x0 + 14, x0 + 18, 22.5, 24, 0, 25, MET)
@linha('gavetas_frias', 'gavetas frias', 'Antes eram do necroterio. Agora guardam reservas VIP.', h=42, light=(2, 'ciano'))
def _(q, a, b, ts):
    q.b(a, b, 1, 10, 0, 40, '#7f8b98')
    for x0, i in ts:
        for k in range(3): z = 1.5 + k * 13; q.b(x0 + 1.5, x0 + 30.5, 10, 11.4, z, z + 11.5, '#a5b1be'); q.b(x0 + 12, x0 + 20, 11.4, 13, z + 5, z + 6.4, PRE); q.b(x0 + 3, x0 + 8, 11.4, 12, z + 7, z + 10, BRA); q.b(x0 + 26, x0 + 28.6, 11.4, 12, z + 8, z + 10, 'ciano' if (i + k) % 3 else 'vermelho')
@ob('mesa_cartas', 'mesa de cartas', 'Fichas, fumaca e uma cadeira virada.', h=24, light=(2, 'verde'))
def _(q): q.c(16, 16, 5, 0, 2, PRE); q.c(16, 16, 2, 2, 12, MAD); q.c(16, 16, 14, 12, 14, MADE); q.c(16, 16, 12, 14, 14.8, '#1f6a45'); [q.c(x, y, 1.6, 14.8, 14.8 + h, c) for x, y, h, c in ((12, 14, 4, 'vermelho'), (15, 13, 2.5, 'azul'), (20, 20, 3, 'amarelo'))]; [q.b(x, x + 2.5, y, y + 3.5, 14.8, 15.2, BRA) for x, y in ((9, 20), (12, 21), (21, 10), (23.5, 11))]
@ob('gato_preto2', 'gato preto', 'Um gato preto passou... e passou de novo.', 'FLOAT', 'ew', h=26)
def _(q): p = '#1a1b22'; q.e(15, 18, 10, 7, p, 4, 3.6); [q.t((x, y, 0), (x, y, 8), 1.1, p) for x, y in ((10, 16), (11, 20), (19, 16), (20, 20))]; q.e(16, 23, 15, 3.4, p); q.t((14, 23, 17), (13.4, 23, 20), 1, p); q.t((18, 23, 17), (18.6, 23, 20), 1, p); q.e(14.8, 26, 15.6, .8, 'verde'); q.e(17.6, 26, 15.6, .8, 'verde'); q.path([(9, 15, 11), (5, 12, 15), (6, 10, 21)], 1, p)
