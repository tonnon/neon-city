"""peças que só existem por causa de um lugar: o drive-in, o racha de motos, o columbário, a pista de skate, o domo das memórias,
as pilhas de trailers, a fila da arena, os portões fechados pela Seção 6 e o barco de lámen que voa."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from objetos import troca, ob, linha, NEON, lum, mixc, hexc, MAD, MADC, MADE, MET, ACO, CRO, PRE, GRA, BRA, CREME, CONC, FER, OURO, VID, VERDE, FOLHA, TERRA
from objetos_rua import esc, folhagem, tufos, barco, FOLHAS

FT = 'C:/Windows/Fonts/'


# ================================================================== drive-in
def filme(w, h, f):
    """o plano que todo mundo já viu: dois vultos sob um guarda-chuva, a cidade acesa atrás, chuva na contraluz e legenda."""
    k = 4; W, H = w * k, h * k; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); rs = np.random.RandomState(3)
    for y in range(H): d.line((0, y, W, y), fill=mixc((34, 66, 118), (255, 146, 84), min(1, (y / H) ** 1.1 * 1.2)))
    d.ellipse((W * .58, H * .16, W * .58 + H * .62, H * .78), fill=(255, 214, 150))
    for i in range(26):                                            # skyline em duas distâncias
        x = i * W / 25 - W * .02; t = H * rs.uniform(.3, .62); c = (96, 74, 112) if i % 2 else (58, 50, 88)
        d.rectangle((x, t, x + W * .05, H), fill=c)
        for _ in range(4): a, b = x + rs.uniform(.004, .042) * W, rs.uniform(t + H * .03, H * .86); d.rectangle((a, b, a + k * 1.2, b + k * 1.4), fill=((255, 210, 120), (90, 230, 240), (255, 90, 170))[rs.randint(3)])
    p = (10, 10, 18); cx, b = W * .4, H * .9                        # o casal
    for dx, a in ((-H * .13, .5), (H * .15, .44)):
        x = cx + dx; t = b - H * a; d.ellipse((x - H * .055, t - H * .06, x + H * .055, t + H * .06), fill=p); d.polygon([(x - H * .1, t + H * .08), (x + H * .1, t + H * .08), (x + H * .15, b), (x - H * .15, b)], fill=p)
    d.pieslice((cx - H * .42, H * .1, cx + H * .46, H * .72), 180, 360, fill=(214, 34, 84)); d.line((cx + H * .02, H * .4, cx + H * .02, H * .66), fill=p, width=k)
    [d.line((x, y, x - H * .02, y + H * .09), fill=(200, 226, 250), width=2) for x, y in zip(rs.uniform(0, W, 80), (rs.uniform(0, H, 80) + f * H * .11) % H)]
    d.rectangle((0, H * .88, W, H), fill=(4, 4, 8)); d.rectangle((0, 0, W, H * .07), fill=(4, 4, 8))
    return im.resize((w, h), Image.LANCZOS)


@ob('tela_cinema', 'tela do drive-in', 'Sessao dupla: o cacador e a replicante, dublado. O final muda toda noite.', 'CAIXA', 's', (7, 1), h=92, light=(7, 'branco'), fases=2, ext=8, arq=False)
def _(q, f):
    [(q.b(x, x + 5, 15, 20, 0, 34, MET), q.t((x + 2, 2, 0), (x + 2, 15, 34), 1.6, MET)) for x in (14, 78, 142, 206)]
    q.b(2, 222, 14, 20, 24, 90, PRE); q.b(2, 222, 20, 21, 24, 26, 'rosa'); q.b(2, 222, 20, 21, 88, 90, 'rosa'); q.figura(filme(212, 58, f), 6, 21.6, 28, .95, 56)
@ob('falante_poste', 'alto-falante do drive-in', 'Encaixe na janela do carro. Chia no grave.', h=40, light=(1, 'verde'))
def _(q): q.c(16, 16, 5, 0, 2, CONC); q.c(16, 16, 1.4, 2, 30, ACO); [q.b(x, x + 8, 13, 20, 18, 28, '#5d6472') for x in (5, 19)]; [q.b(x + 1, x + 7, 20, 20.6, 20, 26, PRE) for x in (5, 19)]; q.b(12, 20, 14, 18, 30, 34, '#c2342c'); q.b(15, 17, 18, 18.8, 31, 33, 'verde')


def caminhao_comida(q, c, c2, txt, luz, prato):
    v = q.v; [q.t((x, 52, 6), (x, 58, 6), 6.4, PRE) for x in (24, 98)]; [q.t((x, 57, 6), (x, 58.6, 6), 2.6, CRO) for x in (24, 98)]
    q.b(4, 100, 8, 54, 7, 42, c); q.b(4, 100, 8, 54, 42, 43.4, lum(hexc(c), 1.2)); q.b(4, 100, 54, 54.6, 9, 13, c2); q.b(100, 122, 10, 53, 7, 24, c); q.put((v.x >= 100) & (v.x < 118 - (v.z - 24) * .5) & (v.y > 11) & (v.y < 52) & (v.z >= 24) & (v.z < 37), VID); q.b(100, 114, 12, 51, 36, 38, c)
    q.b(121, 123, 14, 20, 11, 15, 'branco'); q.b(121, 123, 43, 49, 11, 15, 'branco')
    q.b(18, 78, 53, 54.8, 19, 38, None); q.b(18, 78, 50, 52, 19, 38, v.mat(NEON['quente'], .75)); q.b(20, 76, 50, 52.6, 27, 28.4, MAD); [q.c(x, 52, 1.8, 28.4, 33, cc) for x, cc in ((26, '#c23a34'), (33, '#3d8a4a'), (40, '#d8c040'), (62, '#c23a34'), (69, BRA))]; q.b(48, 57, 50.4, 53, 19, 32, BRA); q.e(52.5, 52, 34, 3.4, '#d9a98a')
    q.b(14, 82, 54, 62, 17, 19, CRO); [q.c(x, 58, 2.4, 19, 21, prato) for x in (24, 36, 60, 72)]
    for w in range(9): q.put((v.x >= 13 + w * 8) & (v.x < 21 + w * 8) & (v.y > 53) & (v.y < 66) & (np.abs(v.z - (43 - (v.y - 53) * .42)) < 1), c2 if w % 2 else BRA)
    q.b(84, 97, 54, 55.2, 16, 36, PRE); [q.b(86, 95, 55, 55.8, z, z + 1, cor) for z, cor in ((32, luz), (28, BRA), (25, BRA), (22, BRA), (19, luz))]; q.b(22, 74, 28, 31, 43.4, 57, PRE); q.texto(txt, 0, 31.8, 44.6, 11, luz, 1, centro=48); q.c(88, 22, 4, 43, 48, MET)
for _k, (_c, _c2, _t, _l, _p, _d) in dict(lamen=('#b0322e', '#c23a34', 'ラーメン', 'amarelo', BRA, 'Lamen de rodovia. O motor nunca esfria: e nele que o caldo ferve.'), taco=('#1f7f86', '#d2703a', 'タコス', 'rosa', '#d8b04a', 'Tacos de proteina. O molho verde nao e uma escolha, e um teste.')).items():
    ob('food_truck_' + _k, 'caminhao de comida', _d, n=(4, 2), dirs='s', h=60, light=(5, _l))(lambda q, a=(_c, _c2, _t, _l, _p): caminhao_comida(q, *a))

# ================================================================== Kowloon: casas de lata que se empilham (32 px = um andar exato)
def barraco(q, L, corpo, telhas, remendos=(), janelas=(), porta=None, ar=()):
    """caixa de chapa ondulada de L px por 2 quadros: remendos (x0, x1, z0, z1, cor), janelas (x, larg, z0, z1, luz), porta (x, cortina) e ar-condicionado (x, z)."""
    v = q.v; q.b(4, L - 4, 6, 56, 0, 30, corpo); esc2 = esc(corpo, .8); lisa = (v.z < 30) & (v.z >= 0)
    q.put(lisa & (v.x > 4) & (v.x < L - 4) & (v.y >= 55) & (v.y < 56) & (np.floor(v.x / 1.5) % 2 == 0), esc2); q.put(lisa & (v.y > 6) & (v.y < 56) & (v.x >= L - 5) & (v.x < L - 4) & (np.floor(v.y / 1.5) % 2 == 0), esc2)
    [q.b(x0, x1, 55.4, 56.6, z0, z1, c) for x0, x1, z0, z1, c in remendos]
    for x, luz in ((L - 4, 'amarelo'), (4, 'quente')):                     # janelinhas e canos das laterais (a oeste vira a face sul da versão '_e')
        q.b(x - 1, x + 1, 16, 27, 13, 24, PRE); q.b(x - 1.6, x + 1.6, 17, 26, 14, 23, v.mat(NEON[luz], .7)); q.b(x - 2, x + 2, 21, 21.7, 14, 23, PRE); q.b(x - 1, x + 1, 34, 50, 0, 11, FER); q.t((x + (1.4 if x > 9 else -1.4), 31, 0), (x + (1.4 if x > 9 else -1.4), 31, 30), 1, '#7d8794')
    for x, w, z0, z1, luz in janelas:
        q.b(x, x + w, 56, 57, z0, z1, PRE); q.b(x + 1, x + w - 1, 56.6, 57.6, z0 + 1, z1 - 1, v.mat(NEON.get(luz, luz), .8)); [q.b(x + k, x + k + .6, 57.5, 58, z0 + 1, z1 - 1, ACO) for k in range(3, w - 1, 3)]; q.b(x - 1, x + w + 1, 56, 59.5, z1, z1 + 1.2, FER)
    if porta:
        x, c = porta; q.b(x, x + 12, 56, 56.8, 0, 24, PRE); [q.b(x + 1 + k * 2, x + 3 + k * 2, 56.6, 57.4, 2, 23, c if k % 2 else esc(c, .75)) for k in range(5)]; q.b(x - 1, x + 13, 56, 61, 0, 2, CONC)
    for x, z in ar: q.b(x, x + 11, 56, 62, z, z + 8, BRA); q.b(x + 1.5, x + 7, 61.6, 62.6, z + 1.5, z + 6.5, PRE); q.b(x + 8, x + 10, 61.6, 62.6, z + 4, z + 6, 'verde'); q.t((x + 5, 61, z), (x + 5, 61, max(0, z - 9)), .4, '#7d8794')
    n = len(telhas); p = (L - 2) / n
    for i, c in enumerate(telhas):
        x0 = 1 + i * p; h = i % 2; q.b(x0, x0 + p + 1, 2, 61, 30 + h, 32 + h, c); q.put((v.x > x0) & (v.x < x0 + p) & (v.y > 2) & (v.y < 61) & (v.z >= 31 + h) & (v.z < 32 + h) & (np.floor(v.x / 2) % 2 == 0), esc(c, .82))


@ob('barraco_a', 'barraco de lata', 'Seis metros quadrados, quatro pessoas, um gato. O aluguel sobe com o andar.', 'CAIXA', n=(3, 2), dirs='se', h=50, light=(3, 'quente'))
def _(q):
    barraco(q, 96, '#7d5a48', ('#8c4f2c', '#6d7a80', '#a0603a', '#5d6b70'), ((30, 46, 0, 13, '#4f7f86'), (74, 90, 14, 27, '#9a8a5a')), ((30, 20, 13, 25, 'quente'),), (10, '#c23a50'), ((58, 14),))
    q.r(70, 22, 8, 4, 33, 37, PRE); [q.b(x, x + 6, y, y + 3.5, 33, 35.4, '#a5542c') for x, y in ((14, 48), (40, 12), (84, 44))]; q.t((24, 18, 32), (24, 18, 48), .8, ACO); [q.t((24 - w, 18, z), (24 + w, 18, z), .6, ACO) for w, z in ((7, 41), (5, 45))]; q.b(62, 70, 56, 58, 3, 9, '#a5542c'); q.e(66, 57, 11, 4, FOLHA)
@ob('barraco_b', 'barraco remendado', 'Lona, compensado e fe. A janela da para a janela do vizinho.', 'CAIXA', n=(3, 2), dirs='se', h=46, light=(3, 'verde'))
def _(q):
    barraco(q, 96, '#5f7078', ('#2f6fa8', '#2f6fa8', '#8c4f2c'), ((6, 24, 2, 28, '#8a6a42'), (62, 92, 0, 10, '#8c4f2c')), ((28, 14, 13, 25, 'verde'), (66, 16, 13, 25, 'amarelo')), (47, '#3a7a5a'))
    [q.t((x, y, 33), (x + 7, y + 2, 33), .8, CREME) for x, y in ((6, 10), (6, 50), (50, 10), (50, 50))]; q.b(74, 90, 10, 24, 33, 35, MAD); [q.e(77 + k * 5, 17, 38, 3.2, FOLHA if k % 2 else VERDE) for k in range(3)]; q.c(20, 30, 7, 33, 44, '#3a5a7a'); q.c(20, 30, 7.4, 43, 45, '#2a4258'); q.t((27, 34, 34), (40, 60, 31), .8, MET)
@ob('barraco_c', 'vendinha', 'Cigarro solto, cartao de credito clonado e balas de gengibre.', 'CAIXA', n=(2, 2), dirs='se', h=50, light=(4, 'rosa'))
def _(q):
    barraco(q, 64, '#4d5a50', ('#7a4a34', '#5d6b70', '#8c4f2c')); v = q.v; q.b(8, 42, 54, 57, 11, 27, None); q.b(8, 42, 52, 54, 11, 27, v.mat(NEON['quente'], .75)); [q.b(8, 42, 53, 56, z, z + 1, MAD) for z in (11, 19)]; q.frascos(9, 41, 55, 12, 6, 5); q.livros(9, 41, 54, 56, 20, 5, 6, ('#c23a34', '#d8b04a', '#3d8a6a', '#dfe3ea', '#8a4a9a'))
    q.b(6, 44, 56, 62, 9, 11, MADC); [q.b(10 + k * 9, 16 + k * 9, 58, 61.5, 11, 13, c) for k, c in enumerate(('#c23a34', '#e0b040', '#3d8a4a'))]; q.b(47, 58, 56, 56.8, 0, 24, PRE); q.b(48, 57, 56.4, 57.2, 2, 23, '#7d5a48'); q.b(8, 56, 54, 56, 34, 47, PRE); q.texto('雑貨', 0, 56.6, 35.4, 10, 'rosa', 1, centro=32); [q.b(x, x + 1.4, 53, 55, 31, 35, ACO) for x in (14, 48)]
    for w in range(6): q.put((v.x >= 5 + w * 6.5) & (v.x < 11.5 + w * 6.5) & (v.y > 55) & (v.y < 63) & (np.abs(v.z - (30.5 - (v.y - 55) * .35)) < .9), '#c23a34' if w % 2 else BRA)
@ob('barraco_d', 'barraco de tapume', 'Mora aqui quem conserta o que voce joga fora.', 'CAIXA', n=(2, 2), dirs='se', h=48, light=(3, 'ciano'))
def _(q):
    barraco(q, 64, '#7a6a4a', ('#5d6b70', '#8c4f2c', '#6d7a80'), ((36, 58, 0, 9, '#5d6b70'),), ((36, 18, 13, 25, 'ciano'),), (12, '#b8862f'))
    q.c(46, 20, 1.2, 32, 40, ACO); q.e(48, 23, 42, 7, '#c3ccd8', 6, 3); q.t((48, 24, 42), (52, 32, 45), .7, ACO); [q.b(x, x + 6, y, y + 3.5, 33, 35.2, '#a5542c') for x, y in ((10, 12), (20, 46))]; q.b(8, 26, 20, 34, 33, 38, '#4a5a6a'); q.b(10, 24, 22, 32, 38, 38.8, PRE)

# ================================================================== portões, bilheterias e filas
@ob('guarita', 'guarita', 'Documento, digital e uma boa desculpa.', n=(2, 2), dirs='se', h=52, light=(3, 'laranja'))
def _(q):
    q.b(3, 61, 3, 61, 0, 3, CONC); q.b(7, 57, 7, 57, 3, 38, '#3b4a5e'); [q.b(7, 57, 56.6, 57.6, z, z + 1, '#2a3444') for z in (8, 13)]; [q.b(56.6, 57.6, 7, 57, z, z + 1, '#2a3444') for z in (8, 13)]
    q.b(12, 40, 56, 57.8, 17, 33, PRE); q.b(13.5, 38.5, 57, 58, 18.5, 31.5, q.v.mat(NEON['quente'], .8)); q.b(22, 30, 57.4, 58.4, 18.5, 26, '#2a3140'); q.e(26, 57.6, 28, 2.6, '#2a3140'); q.b(11, 41, 57, 61, 15, 17, CRO); q.b(56, 57.8, 14, 50, 17, 33, PRE); q.b(57, 58, 15.5, 48.5, 18.5, 31.5, q.v.mat(NEON['quente'], .6))
    q.b(44, 54, 56.8, 57.6, 3, 31, '#2a3444'); q.b(45, 47, 57.4, 58.2, 15, 17, OURO); q.b(3, 61, 3, 61, 38, 42, '#232a38'); q.b(3, 61, 60.4, 61.4, 39, 41, 'laranja'); q.b(60.4, 61.4, 3, 61, 39, 41, 'laranja'); q.c(16, 16, 4, 42, 48, 'laranja'); q.t((46, 20, 42), (46, 20, 51), .8, ACO)
@linha('cancela', 'cancela', 'Fechado por ordem da Secao 6. Nem adianta sorrir.', 'RAIL', h=26, light=(2, 'vermelho'))
def _(q, a, b, ts):
    [q.b(x, x + 8, 14.6, 17.6, 17, 20, '#c2342c' if (x // 8) % 2 else BRA) for x in range(int(a), int(b), 8)]; [q.b(x, x + .9, 15.6, 16.6, 5, 17, ACO) for x in range(int(a) + 3, int(b), 6)]; q.b(a, b, 15.4, 16.8, 4, 5.4, ACO); [q.e(x0 + 16, 17, 21, 1.5, 'vermelho') for x0, i in ts]
    q.b(182, 191, 9, 23, 0, 23, '#c9a12a'); q.b(182, 191, 23, 23.6, 8, 12, PRE)
@linha('barreira', 'barreira de concreto', 'Veio da guerra e ficou.', h=24)
def _(q, a, b, ts):
    v = q.v; q.put((v.x >= a + .5) & (v.x < b - .5) & (np.abs(v.y - 16) < np.maximum(4.4, 10 - v.z * .62)) & (v.z < 20), CONC); [q.b(x0, x0 + 1, 5, 27, 0, 20.4, '#5d6068') for x0, i in ts]; [q.b(x0 + 4 + w * 8, x0 + 8 + w * 8, 20.2, 21, 11, 16, 'laranja' if w % 2 else PRE) for x0, i in ts for w in range(3)]
@ob('placar_apostas', 'placar de apostas', 'Rex 1.7, Rino 2.4, o novato paga 40 para 1. Ninguem apostou no novato.', n=(3, 1), dirs='s', h=66, light=(5, 'amarelo'), fases=2, ext=6)
def _(q, f):
    [q.b(x, x + 4, 14, 18, 0, 26, MET) for x in (10, 82)]; q.b(3, 93, 12, 19, 22, 62, PRE); q.b(3, 93, 19, 20, 60.4, 62, 'amarelo'); q.texto('今夜 ARENA', 0, 20.6, 52, 9, 'rosa', 1, centro=48); q.b(8, 88, 19, 19.8, 50, 50.8, 'roxo')
    for i, (n, o, c) in enumerate((('REX', '1.7', 'verde'), ('RINO', '2.4', 'amarelo'), ('NOVATO', '40', 'vermelho'))): z = 41 - i * 9; q.texto(n, 9, 20.6, z, 9, 'branco' if (f + i) % 2 else 'ciano', 1, 'consolab.ttf'); q.texto(o, 0, 20.6, z, 9, c, 1, 'consolab.ttf', centro=78)

# ================================================================== o racha
@ob('linha_chegada', 'linha de chegada', 'Quem cruza primeiro escolhe a rua de amanha.', 'CHAO', h=2, contorno=False)
def _(q): [q.b(i * 8, i * 8 + 8, j * 8, j * 8 + 8, 0, 1, BRA if (i + j) % 2 else PRE) for i in range(4) for j in range(4)]
@ob('linha_largada', 'linha de largada', 'Marca de pneu em cima de marca de pneu.', 'CHAO', h=2, contorno=False)
def _(q): q.b(13, 19, 0, 32, 0, 1, BRA); [q.b(x, x + 1.6, y, y + w, 0, 1, '#15171d') for x, y, w in ((2, 6, 20), (6, 2, 14), (24, 9, 18), (28, 4, 12))]
@ob('semaforo_largada', 'semaforo de largada', 'Amarelo, amarelo, amarelo... reze.', h=52, light=(4, 'amarelo'), fases=4)
def _(q, f):
    q.c(16, 17, 6, 0, 3, PRE); q.b(13, 19, 14, 20, 3, 46, '#2b303c'); q.b(10, 22, 13, 21, 14, 48, PRE)
    for i, (c, z) in enumerate((('amarelo', 41), ('amarelo', 34), ('verde', 27), ('vermelho', 20))): on = c if i == f else lum(NEON[c], .25); q.e(16, 21.4, z, 2.7, on, None, 1.4); q.e(22.4, 17, z, 2.4, on, None, 2.4)

# ================================================================== skate, mahjong e pescaria
@ob('halfpipe', 'halfpipe', 'Madeira de porta, joelhos de garoto. Os dois quebram.', n=(6, 3), dirs='s', h=46, livre=(2, 3, 8, 9, 14, 15), suave=.8)
def _(q):
    v = q.v; d = np.abs(v.x - 96); r = 42.; s = np.where(d < 44, 1.2, np.where(d < 86, r + 1 - np.sqrt(np.clip(r * r - (d - 44) ** 2, 0, None)), 40))
    m = (v.y > 5) & (v.y < 91) & (d < 95) & (v.z < s); q.put(m, MAD); q.put(m & (v.z > s - 2.4), MADC); q.put(m & (v.z > s - 2.4) & (np.floor(v.x / 11) % 2 == 0), '#8a6136'); q.put(m & (v.y > 88), MADE); q.put(m & (v.y > 88) & (v.z > s - 3), MADC)
    [q.t((96 + k * 86, 5, 40.4), (96 + k * 86, 91, 40.4), 1.6, CRO) for k in (-1, 1)]; [q.b(x, x + 1.6, 6, 90, 40, 45, None) for x in (1, 189)]
    im = Image.new('RGBA', (52, 22), (0, 0, 0, 0)); g = ImageDraw.Draw(im); g.text((1, -3), 'LO-TK', fill=(255, 60, 160, 255), font=ImageFont.truetype(FT + 'impact.ttf', 20)); q.figura(im, 130, 91.8, 6, .4, 6)
@ob('mesa_mahjong', 'mesa de mahjong', 'A mesma partida desde 1994. Ninguem lembra quem deve a quem.', h=24)
def _(q):
    [q.b(x, x + 2.4, y, y + 2.4, 0, 11, MADE) for x in (5, 24.6) for y in (6, 24.6)]; q.b(3, 29, 4, 28, 11, 13, MAD); q.b(4.6, 27.4, 5.6, 26.4, 12.4, 13.4, '#2f7a4c')
    [(q.b(8 + k * 2.3, 9.9 + k * 2.3, 7, 8.6, 13.4, 16.4, BRA), q.b(8 + k * 2.3, 9.9 + k * 2.3, 23.6, 25.2, 13.4, 16.4, BRA), q.b(6, 7.6, 8.6 + k * 2.1, 10.3 + k * 2.1, 13.4, 16.4, CREME), q.b(24.4, 26, 8.6 + k * 2.1, 10.3 + k * 2.1, 13.4, 16.4, CREME)) for k in range(7)]
    rs = np.random.RandomState(4); [q.b(x, x + 1.8, y, y + 1.4, 13.4, 14.2, (BRA, CREME, '#c2342c', '#3a9a58')[k % 4]) for k, (x, y) in enumerate(zip(rs.uniform(10, 21, 14), rs.uniform(11, 20, 14)))]
@ob('vara_pesca', 'vara de pesca', 'Dizem que o que se pesca aqui ja vem com numero de serie.', 'FLOAT', 'sew', h=34, ext=18)
def _(q): q.c(9, 13, 4.4, 0, 8, '#3a6f9a'); q.c(9, 13, 3.6, 7, 8.2, '#a9d4e6'); q.e(9, 13, 8.6, 2, '#d0805a', 1, 1.2); q.b(19, 25, 10, 22, 0, 5, '#5d6472'); q.t((22, 14, 5), (23, 29, 32), .8, MADE); q.t((23, 29, 32), (23, 31.4, 1), .35, BRA); q.e(22, 16, 7, 1.6, 'verde')

# ================================================================== domo das memórias
@ob('domo', 'domo das memorias', 'Dentro do vidro voa inseto, cai folha, e e sempre a primeira manha de alguem que nunca existiu.', n=(5, 5), h=58, light=(8, 'verde'), fases=2, ext=6, suave=.6)
def _(q, f):
    v = q.v; q.c(80, 80, 78, 0, 9, CONC); q.c(80, 80, 72, 5, 9.4, None); q.c(80, 80, 72, 0, 6, '#2c6a3c'); q.r(80, 80, 78.4, 1.4, 5, 7.4, 'verde'); q.r(80, 80, 74, 3, 9, 10.4, '#c9d6de')
    q.put((np.abs(v.x - v.y * .3 - 62) < 5) & (np.hypot(v.x - 80, v.y - 80) < 70) & (v.z < 6.6), '#8a7a5a')
    for x, y, h, r, s in ((50, 66, 12, 17, 2), (104, 58, 14, 19, 5), (96, 108, 11, 15, 8), (52, 112, 9, 12, 4)): q.t((x, y, 5), (x, y, h + 4), 2.2, MAD); folhagem(q, tufos(x, y, h + 9, r, s, 7), FOLHAS, s)
    [q.e(x, y, 8, 3.4, c, 2.4) for x, y, c in ((30, 88, '#4a9e58'), (124, 92, '#e589b3'), (74, 128, '#4a9e58'), (128, 72, '#3d9455'), (78, 40, '#e0c040'))]; rs = np.random.RandomState(9 + f)
    [q.e(80 + a * np.cos(b), 80 + a * np.sin(b), z, 1.5, ('rosa', 'ciano', 'amarelo')[k % 3]) for k, (a, b, z) in enumerate(zip(rs.uniform(14, 58, 13), rs.uniform(0, 6.28, 13), rs.uniform(14, 34, 13)))]
    pt = lambda e, a, R=74, H=43: (80 + R * np.cos(e) * np.cos(a), 80 + R * np.cos(e) * np.sin(a), 10 + H * np.sin(e)); es = np.linspace(0, np.pi / 2, 10)
    for k in range(10): q.path([pt(e, k * np.pi / 5 + .2) for e in es], .8, '#b9d3dc')
    for e in (.36, .74, 1.14): q.r(80, 80, 74 * np.cos(e) + .8, 1.5, 9.4 + 43 * np.sin(e), 10.6 + 43 * np.sin(e), '#b9d3dc')
    q.c(80, 80, 5, 52, 55, MET); [q.path([pt(e, a, 75, 44) for e in np.linspace(b, b + c, 6)], 1.3, 'branco') for a, b, c in ((.95, .2, .42), (1.13, .28, .28), (-.5, .5, .3))]


# ================================================================== as pilhas, o columbário e o barco que voa
@ob('andaime', 'andaime', 'Range a cada andar. Suba quem tiver coragem ou sono.', 'CAIXA', h=36)
def _(q): [q.b(x, x + 2.2, y, y + 2.2, 0, 33, FER) for x in (2, 27.6) for y in (3, 27)]; q.b(1, 31, 2, 30, 30, 32, MADC); [q.b(1, 31, y, y + 1, 31.4, 32.2, MADE) for y in (8, 15, 22)]; q.t((3, 29, 1), (29, 29, 29), 1, FER); [q.b(28, 29.4, 11, 21, z, z + 1.3, ACO) for z in range(3, 30, 5)]; [q.b(28, 29.4, y, y + 1.4, 0, 32, ACO) for y in (10, 21)]
@ob('flores', 'flores e vela', 'Alguem ainda vem toda semana.', 'FLOAT', h=20, light=(2, 'quente'))
def _(q): [q.e(x, y, z, 2, c) for x, y, z, c in ((9, 20, 7, '#e589b3'), (13, 17, 8, '#d8dde8'), (12, 22, 6, '#c95f93'), (16, 21, 7.4, '#e0c040'), (8, 16, 7, '#d8dde8'))]; [q.t((12, 19, 0), (x, y, 6), .7, FOLHA) for x, y in ((9, 20), (13, 17), (16, 21))]; q.c(24, 20, 1.8, 0, 7, CREME); q.e(24, 20, 9, 1.4, 'quente', 2.2)
@ob('barco_lamen', 'junco de lamen', 'O restaurante vem ate a janela. Dois do de sempre?', 'FLOAT', n=(5, 2), h=70, light=(6, 'laranja'), fases=2, ext=6, suave=.6)
def _(q, f):
    v = q.v; barco(q, 160, '#7a3f26', False); q.put((np.abs(v.y - 32) < 24) & (v.x > 8) & (v.x < 118) & (v.z >= 5) & (v.z < 6.6), '#d0902a')
    [(q.c(x, y, 7, 0, 4, PRE), q.c(x, y, 5, 0, 1.4 + f, 'ciano')) for x in (24, 108) for y in (12, 54)]; [q.c(x, y, 1.2, 9, 38, MADE) for x in (22, 104) for y in (14, 50)]
    q.b(30, 96, 40, 48, 9, 19, MAD); q.b(28, 98, 38, 50, 19, 21, MADC); [q.c(x, 45, 2.6, 21, 23, BRA) for x in (36, 48, 82, 92)]; q.c(62, 26, 6, 9, 22, MET); q.c(62, 26, 5, 21, 23, '#d9913a'); q.e(76, 30, 30, 4, '#d9a98a'); q.b(71, 81, 26, 34, 12, 27, BRA)
    q.put((v.x > 14) & (v.x < 112) & (v.y > 4) & (v.y < 60) & (np.abs(v.z - (52 - np.abs(v.y - 32) * .5)) < 1.4), '#a8302c'); q.put((v.x > 14) & (v.x < 112) & (v.y > 4) & (v.y < 60) & (np.abs(v.z - (52 - np.abs(v.y - 32) * .5)) < 1.4) & (np.floor(v.x / 7) % 2 == 0), '#c8453a'); q.t((12, 32, 53), (114, 32, 53), 1.6, OURO)
    [(q.e(x, 61, 31 + (k + f) % 2, 4, 'vermelho' if k % 2 else 'laranja', 4.6), q.b(x - .5, x + .5, 60.5, 61.5, 35, 39, PRE)) for k, x in enumerate((22, 40, 58, 76, 94, 110))]; q.b(122, 126, 28, 36, 13, 62, MADE); q.put((v.x > 122) & (v.x < 150 - np.abs(v.z - 40) * .5) & (np.abs(v.y - 31) < 1) & (v.z > 20) & (v.z < 60), '#c2602c'); [q.put((v.x > 122) & (v.x < 150 - np.abs(v.z - 40) * .5) & (np.abs(v.y - 31) < 1.4) & (np.abs(v.z - z) < .8), MADE) for z in (26, 34, 42, 50)]
    q.texto('麺', 0, 62.6, 9, 9, 'amarelo', 1, centro=134)

# ================================================================== arte nova das peças de pedra e do lobby (chaves antigas da v8 e da v10)
MARM, MARM2, MARM3 = '#d9d4c8', '#bdb6a6', '#8f8878'
def pedestal(q):
    q.b(3, 29, 6, 30, 0, 3, MARM3); q.b(5, 27, 8, 28, 3, 10, MARM2); q.b(4, 28, 7, 29, 10, 12, MARM); q.b(9, 23, 28, 28.6, 5, 8, OURO)
def cabeca(q, x, y, z, r, c, cabelo):
    q.e(x, y, z, r, c, r * 1.18); q.e(x, y - 1.2, z + 1.4, r * 1.08, cabelo, r); q.b(x - .5, x + .5, y + r - .4, y + r + .7, z - 1, z + .8, c)
    for dx in (-1.5, 1.5): q.b(x + dx - .6, x + dx + .6, y + r - .9, y + r - .1, z + .4, z + 1.4, '#6f6a5e')
@troca('estatua_marmore', h=56, suave=.6)
def _(q):
    """deusa de túnica: o manto cai em pregas, um braço segura uma tocha apagada e o outro prende o pano."""
    pedestal(q); v = q.v; an = np.arctan2(v.y - 18, v.x - 16)
    r = 8.4 - (v.z - 12) * .13 + .55 * np.sin(an * 11); q.put((np.hypot(v.x - 16, (v.y - 18) * 1.12) < r) & (v.z >= 12) & (v.z < 31), MARM); q.put((np.hypot(v.x - 16, (v.y - 18) * 1.12) < r) & (np.sin(an * 11) < -.35) & (v.z >= 12) & (v.z < 31), MARM2)
    q.e(16, 18, 34, 6.2, MARM, 6.4, 5); q.e(13.4, 21.6, 36, 2.4, MARM); q.e(18.6, 21.6, 36, 2.4, MARM); q.r(16, 18, 6.6, 1.2, 29.6, 31.4, OURO)
    q.path([(9.6, 18, 38), (6.4, 20, 41), (6, 21, 47)], 2, MARM); q.c(6, 21, 1.3, 44, 51, MARM2); q.c(6, 21, 2.4, 50, 52, OURO)
    q.path([(22.4, 18, 38), (25, 21, 33), (20.6, 24, 30)], 2, MARM); q.t((23, 23, 30), (24, 23, 17), 2, MARM2); q.c(16, 18, 2.1, 39, 42, MARM); cabeca(q, 16, 18.4, 45, 3.7, MARM, MARM2); q.e(16, 14.4, 46, 2.4, MARM2)
@troca('estatua_lanca', h=62, suave=.6)
def _(q):
    """hoplita: escudo redondo, elmo com crista e a lança de verdade."""
    pedestal(q); [q.path([(x, 18, 24), (x + dx, 19 + dy, 18), (x + dx, 18 + dy, 12)], 2.5, MARM) for x, dx, dy in ((12.6, -1, 2), (19.4, 1, 0))]
    v = q.v; q.put((np.hypot(v.x - 16, (v.y - 18) * 1.2) < 7.6 - (v.z - 22) * .16) & (v.z >= 22) & (v.z < 28), MARM2); [q.b(x, x + 1.6, 23.4, 24.6, 21, 27, MARM) for x in (10, 13, 16, 19, 21.6)]
    q.e(16, 18, 33, 6.6, MARM, 7, 5); q.b(11, 21, 22, 23.4, 31, 32, MARM2); q.b(15.4, 16.6, 22, 23.4, 29, 37, MARM2); q.path([(23, 18, 38), (26, 21, 34), (27, 22, 38)], 2.1, MARM)
    q.c(27, 22.6, .9, 10, 57, MADE); q.e(27, 22.6, 58, 1.8, ACO, 3.6)
    esc_ = (v.x - 8) ** 2 + (v.z - 29) ** 2; q.put((esc_ < 64) & (v.y >= 23) & (v.y < 25), MARM2); q.put((esc_ < 64) & (esc_ > 44) & (v.y >= 23) & (v.y < 26), OURO); q.e(8, 25, 29, 2.4, OURO)
    q.c(16, 18, 2.1, 38, 41, MARM); q.e(16, 18, 44.4, 4.2, MARM2, 5); q.b(13, 19, 21.2, 22.6, 42.6, 45, '#4c483f'); q.b(15.5, 16.5, 21.2, 23, 40, 46, MARM2); q.put((np.abs(v.x - 16) < 1.2) & (((v.y - 17.4) / 7) ** 2 + ((v.z - 47) / 6) ** 2 < 1) & (v.z > 46.6), '#a3282a')
@troca('armadura', h=54, suave=.5)
def _(q):
    """armadura de placas em pé, sem ninguém dentro (dizem), com a alabarda."""
    q.b(4, 28, 8, 29, 0, 4, MADE); q.b(5, 27, 9, 28, 4, 5, MAD); P1, P2, P3 = '#aab4c4', '#7c8798', '#d6deea'
    for x in (12, 20): q.t((x, 18, 7), (x, 18, 22), 2.6, P1); q.e(x, 20, 15, 2.8, P3); q.b(x - 2.4, x + 2.4, 16, 23.6, 5, 7.4, P2)
    q.c(16, 18, 6.6, 20, 25, P2, 5); q.e(16, 18, 32, 7, P1, 8, 5.4); q.b(15.5, 16.5, 22.4, 24, 26, 38, P3); q.b(10, 22, 17, 23.4, 24.4, 25.6, OURO)
    for x, s_ in ((8, -1), (24, 1)): q.e(x, 18, 37.4, 3.8, P3); q.path([(x, 18, 36), (x + s_, 20, 30), (x + s_, 22, 26)], 2, P1); q.e(x + s_, 22.4, 25.4, 2.3, P2)
    q.c(16, 18, 2.2, 38, 41, P2); q.e(16, 18, 44, 4.4, P1, 4.8); q.b(12.6, 19.4, 21, 22.8, 43.6, 45, '#14161c'); q.b(15.4, 16.6, 21, 23, 40.4, 48, P3); q.path([(16, 17, 48), (16, 13, 51), (16, 9, 47)], 1.7, '#b3202f')
    q.c(26, 23, 1, 5, 48, MADE); q.e(26, 23, 50, 1.1, P3, 4); q.b(21.6, 26, 22.6, 23.4, 41, 47, P3); q.b(26, 28.6, 22.6, 23.4, 43, 45, P2)
@troca('coluna_lobby', h=52)
def _(q):
    """pilar quadrado do saguão: placas de mármore com filete, base e capitel, e as marcas de bala da entrada mais famosa do cinema."""
    q.b(1, 31, 2, 32, 0, 5, '#5f6672'); q.b(3, 29, 4, 30, 5, 44, '#a9b0ae'); q.b(1, 31, 2, 32, 44, 49, '#7d8583'); q.b(2, 30, 3, 31, 49, 50, '#c4cac8')
    for z in (17, 30.5): q.b(3, 29, 4, 30.4, z, z + .8, '#6c7472', True)
    q.b(15.6, 16.4, 29, 30.4, 5, 44, '#6c7472'); q.b(28, 29.4, 16.6, 17.4, 5, 44, '#6c7472'); q.b(1, 31, 32, 32.6, 2, 3.2, 'verde'); rs = np.random.RandomState(9)
    for k in range(13): x, z = rs.uniform(5, 27), rs.uniform(9, 40); a = rs.uniform(.8, 1.7); q.e(x, 30, z, a + .7, '#d3d8d6'); q.e(x, 30.4, z, a, '#3f4543')
    for k in range(5): y, z = rs.uniform(7, 27), rs.uniform(9, 40); q.e(29, y, z, 1.6, '#3f4543')
@troca('coluna_codigo', h=56, fases=4)
def _(q, f):
    """tubo de vidro com o código escorrendo: cada fase desce um passo."""
    v = q.v; q.c(16, 17, 12, 0, 4, PRE); q.r(16, 17, 12.4, 1.2, 2, 3.4, 'verde'); q.c(16, 17, 12, 46, 52, PRE); q.r(16, 17, 12.4, 1.2, 47, 48.4, 'verde')
    q.c(16, 17, 10, 4, 46, q.v.mat('#07140d', .25)); d = np.hypot(v.x - 16, v.y - 17); an = np.arctan2(v.y - 17, v.x - 16); col = np.floor(an / .196).astype(int); rs = np.random.RandomState(4); base = rs.randint(0, 24, 64); comp = rs.randint(7, 15, 64)
    fase = (np.floor(v.z / 2) + base[col % 64] + f * 6) % 24; casca = (d > 8.8) & (d <= 10.2) & (v.z >= 4) & (v.z < 46) & (np.floor((v.z * 1.0) % 2) == 0)
    q.put(casca & (fase < comp[col % 64]), v.mat(lum(NEON['verde'], .55), .7)); q.put(casca & (fase < 3), v.mat('#c9ffd8', 1.))
@troca('detector', h=54, ext=6)
def _(q):
    """pórtico de detector de metais: dois painéis, a trave com o visor e a esteira de borracha no meio."""
    q.b(5, 27, 4, 30, 0, 1, '#23262e')
    for x in (0, 27): q.b(x, x + 5, 8, 26, 0, 44, '#8b95a4'); q.b(x + .8, x + 4.2, 26, 26.7, 6, 40, '#5d6675'); q.b(x + 1.8, x + 3.2, 26.6, 27.2, 8, 38, 'verde')
    q.b(0, 32, 8, 26, 44, 51, '#59626f'); q.b(9, 23, 26, 26.8, 45.4, 49.6, PRE); q.texto('OK', 0, 27.4, 45.6, 5, 'verde', centro=16)
@troca('colher', h=40)
def _(q):
    """a colher que não existe: torta, sobre um pano, na mesinha do apartamento."""
    q.c(16, 18, 7, 0, 2, MADE); q.c(16, 18, 2.2, 2, 14, MAD); q.c(16, 18, 11, 14, 16.4, MADC); q.c(16, 18, 7.4, 16.4, 17.2, '#7d2030'); q.c(16, 18, 2.6, 17, 18.6, OURO)
    q.path([(16, 18, 18), (16, 18, 25), (18.6, 18, 29), (16, 18, 32)], 1.1, CRO); q.e(14, 18.4, 34.6, 3.2, '#e8eef7', 2.6, 1.6)
@troca('barrier_amarelo', h=34)
def _(q):
    for x in (4, 26): q.b(x, x + 2.4, 10, 26, 0, 2, PRE); q.t((x + 1.2, 17, 1), (x + 1.2, 17, 24), 1.3, ACO)
    v = q.v
    for z in (9, 18): q.b(1, 31, 17, 20, z, z + 6, '#e8b92a'); q.put((v.y >= 17) & (v.y < 20) & (v.z >= z) & (v.z < z + 6) & (((v.x + v.z) % 8) < 4), PRE)
    q.e(5.4, 18, 27, 2.6, 'laranja'); q.e(26.6, 18, 27, 2.6, 'laranja')
