"""Neon City v12 - a cidade principal (Tibia 8.60 / OTX, town 104, 260x260 em 15380,15380).

Estrutura (ver .claude/skills/level-design):
  - Hub: templo ao ar livre no centro de uma praça octogonal. Ao norte a Torre Tessier (marco), a oeste os serviços
    (depot, banco, hotel) com a fachada e a porta viradas para a praça, a leste o mercado de barracas, ao sul o dojo-jardim.
  - Anel interno em cruz (os cantos recortados viram largos de entrada dos distritos) e anel externo que contorna a baía.
    Quatro avenidas radiais chegam em T no anel interno, desencontradas entre si.
  - Bordas fortes: canal em diagonal (oeste x leste), baía com costa diagonal, muralha da Cidade Murada.
  - Cada distrito tem padrão de quadra, família de fachada, piso e tema próprios.
Regra de câmera (v12): o cliente desenha cada andar 32 px mais para cima-esquerda, então só as faces SUL e LESTE de um
prédio aparecem. Porta e vitrine ficam nessas faces; quando a rua passa a norte ou a oeste, o prédio ganha um pátio de
entrada recortado na quina (entrada()) para a porta continuar visível. Nenhum andar cobre a rua (citykit.erode).
O recheio de cada lugar (cenas com motivo para estar ali) fica em tools/cenas.py; aqui é só o urbanismo.
A API exportada (tiles, edges, doors, inside, keep_clear, landmarks, TEMPLE_POS, TOWNS, BOUNDS, ZONES, ROUTES, FLEET,
RAIN_BOX, district_at, post_streets...) é usada por neon5/neon_streets/server5/build5/ld_audit."""
import os, json, random
from citykit import *          # noqa: F401,F403  (estado e primitivas compartilhadas)
import citykit as K

R = random.Random(7007)
K.rng.seed(7077)
VERSION = 13
NPC_ANCHOR = {}      # âncoras explícitas de NPC (nome -> (x, y, z) local) onde o landmark mais próximo enganaria a busca

# ======================================================================= traçado
OR = [(4, 4), (255, 4), (255, 172), (226, 172), (226, 190), (136, 190), (136, 255), (4, 255)]
IR = [(102, 90), (156, 90), (156, 98), (166, 98), (166, 162), (156, 162), (156, 172), (102, 172), (102, 162),
      (92, 162), (92, 98), (102, 98)]
AVENUES = {'norte': [(129, -6), (129, 90)], 'oeste': [(-6, 126), (92, 126)], 'leste': [(166, 118), (N - 1 + OUT, 118)],
           'sul': [(136, 172), (136, 190)]}
STREETS = {
    'matrix_kabuki': [(4, 98), (92, 98)],        # continua o lado K-L do anel interno
    'matrix_chiba': [(102, 4), (102, 90)],       # continua o lado L-A
    'decks': [(102, 46), (129, 46)],             # Rua dos Decks (Chiba oeste), T no eixo norte
    'chiba_leste': [(129, 62), (180, 62)],       # T desencontrado do outro lado do eixo, termina no canal
    'arena': [(60, 126), (60, 180)],             # Rua da Arena (Kabuki)
    'mega_norte': [(4, 180), (66, 180)],         # cotovelo: chega por x=60, segue por x=66
    'mega_leste': [(66, 180), (66, 255)],
    'chuva': [(226, 4), (226, 118)],             # rua dos canais (Chuva)
}
CANAL = [(210, -6), (210, 22), (190, 42), (190, 58), (177, 71), (177, 140), (188, 151), (188, 206)]
BRANCH = [(177, 84), (219, 84)]


def sea(x, y):
    return (x >= 142 and y >= 224) or (x + y >= 434)


ROADS = set()
WATERS = set()
PLAZA = set()


def road(poly, w, closed=False):
    pts = band(poly, w, closed)
    for (x, y) in pts:
        if -OUT <= x < N + OUT and -OUT <= y < N + OUT:
            ground(x, y, ROAD)
            ROADS.add((x, y))
            WATERS.discard((x, y))
    return pts


def water(pts):
    for (x, y) in pts:
        if -OUT <= x < N + OUT and -OUT <= y < N + OUT and (x, y) not in ROADS:
            ground(x, y, WATER)
            WATERS.add((x, y))


def reserve(pts, m=0):
    for (x, y) in pts:
        for dx in range(-m, m + 1):
            for dy in range(-m, m + 1):
                reserved.add((x + dx, y + dy))


def plaza(pts, g):
    for (x, y) in pts:
        if gnd(x, y) is not None and (x, y) not in ROADS and (x, y) not in WATERS:
            ground(x, y, g)
            PLAZA.add((x, y))
    reserve(pts)


def footbridge(pts, g=None):
    for (x, y) in pts:
        if (x, y) in WATERS:
            ground(x, y, g or BRIDGE)
            WATERS.discard((x, y))
            PLAZA.add((x, y))
    reserve(pts, 1)


def canal_x(y):
    """x do eixo do canal na linha y (para zonas)."""
    for (ax, ay), (bx, by) in zip(CANAL, CANAL[1:]):
        if min(ay, by) <= y <= max(ay, by):
            return ax if ay == by else ax + (bx - ax) * (y - ay) / (by - ay)
    return CANAL[-1][0]


def public(x, y):
    t = tiles.get(key(x, y, 7))
    return (t is not None and t['ground'] is not None and t['ground'] not in WATER and (x, y, 7) not in inside
            and key(x, y, 7) not in edges and not t['items'])


def front(x, y):
    """nota da frente de um prédio: 3 = rua/praça/cais por perto, 1 = beco, 0 = sem saída."""
    if not public(x, y) and (x, y) not in ROADS:
        return 0
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            p = (x + dx, y + dy)
            if p in ROADS or p in PLAZA:
                return 3
    return 1


def entrada(x0, y0, x1, y1, lado, larg=7, prof=6):
    """planta com pátio de entrada: a rua passa a norte ('N') ou a oeste ('W'), faces que a câmera não mostra; o recorte
    na quina abre um pátio para a rua e a porta fica numa parede visível dele. Devolve (retângulos, porta)."""
    if lado == 'W':
        return [(x0, y0, x1, y1 - prof), (x0 + larg, y1 - prof - 1, x1, y1)], ('S', x0 + larg // 2)
    return [(x0, y0, x1 - larg, y1), (x1 - larg - 1, y0 + prof, x1, y1)], ('E', y0 + prof // 2)


def named(name, rects, door, zone, ref, floors=1, floor=IRON, kind='shop', lm=None, doors_more=(), roof=ROOF_IRON,
          sign_text=None, pz=False, **kw):
    """Prédio com nome: placa ao lado da porta e landmark na calçada em frente (âncora dos NPCs)."""
    b = build(rects, floor=floor, doors_=[door] + list(doors_more), zone=zone, roof=roof, floors=floors, name=name, kind=kind, pz=pz, **kw)
    assert b, ('sem porta', name)
    dx, dy, typ = b['doors'][0]
    if typ == 'N':
        out = (dx, dy + 1) if (dx, dy + 1) not in b['inner'] else (dx, dy - 1)
        sx, sy = out[0] + 2, out[1]
    else:
        out = (dx + 1, dy) if (dx + 1, dy) not in b['inner'] else (dx - 1, dy)
        sx, sy = out[0], out[1] + 2
    landmark(lm or name.split(' - ')[0], out[0], out[1], 7, ref)
    sign(sx, sy, sign_text or name, item=PIDS.get('placa_rua'))
    b['front'] = out
    LUGAR[name.split(' - ')[0]] = b
    return b


LUGAR = {}           # nome curto -> prédio (o cenas.py mobilia por aqui)
AREAS = {}           # nome -> conjunto de tiles de praças, mercados e pátios que ganham cena própria


def area(nome, pts, piso_, no=None, lm=None, ref=''):
    """praça/pátio com cena própria: piso, reserva e registro para o cenas.py."""
    plaza(pts, piso_)
    AREAS[nome] = {p for p in pts if p in PLAZA}
    if no:
        node(nome, *no)
    if lm:
        landmark(lm, no[0], no[1], 7, ref)
    return AREAS[nome]


def fill_zone(area_, zone, second=True, **kw):
    """Enchimento do distrito: passada principal (tamanhos do distrito) + passada de miolo com construções
    pequenas (quiosques, barracos, oficinas) que ocupam as sobras sem fechar becos."""
    kw.setdefault('rnd', R)
    kw.setdefault('front', front)
    out = infill(area_, zone=zone, **kw)
    if second:
        k2 = dict(kw)
        k2.update(sizes=((5, 7), (5, 7)), gap=1, shapes=('rect',), floors_p=((1, 0.4), (2, 0.6)), open_p=0.0, kind='quiosque')
        out += infill(area_, zone=zone, **k2)
    return out


# ======================================================================= 1. terreno
fill(-OUT, -OUT, N - 1 + OUT, N - 1 + OUT, WASTE)
fill(0, 0, N - 1, N - 1, WALK)
water({(x, y) for y in range(-OUT, N + OUT) for x in range(-OUT, N + OUT) if sea(x, y)})
BASIN = disc(188, 214, 11)
water(BASIN)
water(band(CANAL, 5))
water(band(BRANCH, 3))
ISLAND = disc(222, 238, 7)
for (x, y) in ISLAND:
    ground(x, y, WALK)
    WATERS.discard((x, y))
reserve(WATERS, 1)
WATER0 = set(WATERS)      # água antes das ruas: rua sobre WATER0 = ponte

# ======================================================================= 2. vias
OR_PTS = road(OR, 5, closed=True)
IR_PTS = road(IR, 5, closed=True)
for nm, poly in AVENUES.items():
    road(poly, 5)
for nm, poly in STREETS.items():
    road(poly, 5)
reserve(ROADS, 2)
CORE_ALL = poly_fill(IR)
CORE = {p for p in CORE_ALL if p not in ROADS}

# ---- piso base de cada distrito (as calçadas de concreto junto às ruas entram no neon_streets)
WX0, WY0, WX1, WY1 = 194, 124, 246, 166          # muralha da Cidade Murada


def district_at(x, y):
    if (x, y) in CORE_ALL:
        return 'core'
    if WX0 - 2 <= x <= WX1 + 2 and WY0 - 2 <= y <= WY1 + 2:
        return 'murada'
    if y >= 168 and x >= 139:
        return 'porto'
    if x > canal_x(y) + 2:
        return 'chuva'
    if x >= 100 and y < 96:
        return 'chiba'
    if x < 100 and y < 96:
        return 'matrix'
    if x < 92 and y < 178:
        return 'kabuki'
    if x < 66 and y >= 178:
        return 'mega'
    if y >= 163:
        return 'sprawl'
    return 'core'


CHAO = {'core': piso('granito'), 'matrix': piso('mxgrid'), 'chiba': piso('pedra'), 'chuva': piso('concreto_escuro'), 'murada': piso('metal'),
        'kabuki': piso('pedra'), 'mega': piso('concreto'), 'sprawl': piso('terra'), 'porto': piso('concreto_escuro')}
for y in range(0, N):
    for x in range(0, N):
        if (x, y) not in ROADS and (x, y) not in WATERS:
            ground(x, y, CHAO[district_at(x, y)])

# muralha externa com portões nas avenidas (o sudeste é mar aberto)
GATE_N, GATE_W, GATE_E = range(126, 133), range(123, 130), range(115, 122)
for x in range(0, N - 1):
    if x not in GATE_N:
        edge(x, 0, 7, 'N', 'i_metal')
for x in range(0, 141):
    edge(x, N - 1, 7, 'N', 'l_porto')
for y in range(0, N - 1):
    if y not in GATE_W:
        edge(0, y, 7, 'W', 'i_metal')
for y in range(0, 175):
    if y not in GATE_E:
        edge(N - 1, y, 7, 'W', 'l_porto')
for (x, y, txt) in ((131, -5, 'Portao Norte - Badlands. Fechado pela Secao 6 ate a abertura das cacadas.'),
                    (-5, 128, 'Portao Oeste - estrada para o deserto de silicio (em breve).'),
                    (N + 4, 120, 'Portao Leste - estrada costeira (em breve).')):
    sign(x, y, txt, item=PIDS.get('placa_rua', WARNING))

# ======================================================================= 3. NÚCLEO (hub)
Z = 'core'
reserve(CORE)          # o núcleo é desenhado à mão; o gerador de lotes não entra aqui
PRACA = octagon(129, 131, 17, 15, 10)
for (x, y) in PRACA:                                        # anéis concêntricos: LED no centro, placa, granito
    d = max(abs(x - 129), abs(y - 131), (abs(x - 129) + abs(y - 131)) * 0.71)
    ground(x, y, GLASS if d < 7 else TEAL if d < 8.5 else MARBLE if d < 13 else TEAL if d < 14.3 else MARBLE)
    PLAZA.add((x, y))
AREAS['Praca dos Teloes'] = set(PRACA)
tower = named('Torre Tessier - Corporacao Tessier. Saguao aberto: passe por dentro para a Avenida Norte.',
              [(112, 96, 146, 112)], ('S', 129), Z, 'Neuromancer: Tessier-Ashpool', floor=MARBLE, floors=6, doors_more=[('N', 129)],
              kind='landmark', lm='Torre Tessier (saguao, 6 andares e heliponto)', tower=(2, 8, 0, 8, 4), inner='claro', upper_floor=piso('carpete_cinza'))
landmark('Heliponto da Torre - ponto do taxi voador', 129, 105, 1, 'Blade Runner: spinners')
# --- Templo: ágora ao ar livre (sem teto: quem nasce vê os prédios em volta), zona de proteção
TEMPLO = octagon(129, 131, 6, 6, 3)
for (x, y) in TEMPLO:
    T(x, y)['pz'] = True
TEMPLE_POS = (X0 + 129, Y0 + 131, 7)
TEMPLE_EXITS = 8
landmark('Praca dos Teloes (templo)', 129, 131, 7, 'Blade Runner / 2077: teloes gigantes')
node('Praca dos Teloes', 129, 131)
# --- lado oeste da praça: serviços, com fachada leste e porta viradas para o templo
dep = named('Banco de Dados Central - depot. Seus arquivos ficam seguros aqui.', [(97, 117, 111, 133)], ('E', 125), Z,
            'Neuromancer: o ciberespaco', floors=5, floor=TEAL, pz=True, kind='depot', lm='Banco de Dados Central (depot)',
            doors_more=[('S', 104)], inner='escuro', back='g')
bank = named('Banco Orbital - deposito, saque e transferencia de creditos.', [(97, 136, 111, 147)], ('E', 141), Z,
             'Neuromancer / 2077: bancos orbitais', floors=4, floor=MARBLE, pz=True, kind='bank', lm='Banco Orbital', inner='claro', back='g')
hot = named('Hotel Sense/Net - luxo para executivos.', [(97, 149, 109, 157)], ('E', 153), Z, 'Neuromancer: Sense/Net', floors=4,
            floor=piso('carpete_vinho'), inner='madeira', back='g')
st_c = named('Estacao Central do Metro - linhas para Kabuki, Sprawl e Chuva.', [(97, 104, 110, 114)], ('S', 104), Z, 'metro sob o anel',
             floors=2, floor=piso('azulejo'), kind='metro', doors_more=[('E', 109)], lm='Estacao Central do Metro', inner='azulejo')
NPC_ANCHOR['Bilheteria Central'] = (106, 109, 7)
# --- lado leste: corretora alta, mercado de barracas a céu aberto e o fliperama
kir = named('Corretora de Dados Kirin - compra e venda de informacao.', [(147, 103, 161, 117)], ('S', 154), Z,
            'Neuromancer / 2077: corporacoes', floors=6, floor=TEAL, tower=(2, 3, 0, 2, 2), inner='escuro')
MK = (144, 120, 161, 146)
area('Mercado Central', rect_pts(*MK), piso('pedra'), lm=None)
landmark('Mercado Central (Kiosk-7: corda, pa, comida e pocoes)', 150, 131, 7, 'mercado de rua')
flip = named('Fliperama do Flin - fichas, neon e um jogo que ninguem termina.', [(147, 149, 161, 157)], ('S', 154), Z,
             'Tron: o fliperama do Flynn', floors=3, floor=piso('carpete_azul'), doors_more=[('E', 153)], inner='rosa', fam='urbano', back='g')
# --- lado sul: Dojo Neon, um jardim murado a céu aberto (torii virado para a praça)
DOJO = (112, 150, 142, 167)
for (x, y) in rect_pts(*DOJO):
    ground(x, y, piso('grama') if (y < 160) else piso('tatame'))
AREAS['Dojo Neon'] = rect_pts(*DOJO)
landmark('Dojo Neon (treino)', 129, 152, 7, 'Ghost in the Shell / 2077: dojos de rua')
DOJO_TRAINERS = []
for x0 in range(114, 139, 4):          # cabine: boneco - jogador - boneco, separadas por biombos
    DOJO_TRAINERS.append((x0, 165)); DOJO_TRAINERS.append((x0 + 2, 165))
keep_clear.update({(x, y, 7) for (x, y) in DOJO_TRAINERS})     # nada pode ser posto onde ficam os bonecos

# --- largos de canto (fora do anel, nas quinas recortadas): entradas dos distritos
LARGO_CANAL = area('Largo do Canal', rect_pts(158, 74, 172, 94) - ROADS, piso('granito'), no=(165, 84), lm='Largo do Canal (pontes para a Chuva)', ref='praca de chegada')
LARGO_SPRAWL = area('Largo do Sprawl', rect_pts(70, 166, 98, 176) - ROADS, piso('concreto'), no=(84, 171), lm='Largo do Sprawl', ref='praca de chegada')
LARGO_DOCA = area('Largo da Doca', rect_pts(160, 166, 176, 174) - ROADS, piso('concreto_escuro'), no=(168, 170))

# ======================================================================= 4. MATRIX (noroeste): a simulação
# Grade perfeita de propósito: torres espelhadas da mesma altura, chão preto com juntas verdes, passarelas com o código
# correndo no eixo e uma coluna de código em cada cruzamento (o marco que orienta).
Z = 'matrix'
MX0, MY0, MX1, MY1 = 7, 7, 99, 95
MX_FLOOR, MX_FLOW, WHITE_FLOOR = piso('mxgrid'), [PIDS['mx_fluxo']], [PIDS['piso_branco']]
GX, GY = [30, 53, 76], [29, 51, 73]          # passarelas de pedestres (3 de largura), código correndo no eixo
for gx in GX:
    plaza({(x, y) for y in range(MY0, MY1 + 1) for x in range(gx - 1, gx + 2)}, MX_FLOOR)
for gy in GY:
    plaza({(x, y) for x in range(MX0, MX1 + 1) for y in range(gy - 1, gy + 2)}, MX_FLOOR)
for gx in GX:
    for y in range(MY0, MY1 + 1):
        if (gx, y) not in ROADS:
            ground(gx, y, MX_FLOW)
for gy in GY:
    for x in range(MX0, MX1 + 1):
        if (x, gy) not in ROADS:
            ground(x, gy, MX_FLOW)
for gx in GX:
    for gy in GY:
        put(gx, gy, PIDS['coluna_codigo'])                       # marco no cruzamento: contorna-se pelas laterais
mx = lambda nome, r, porta, ref, fl, **kw: named(nome, [r], porta, Z, ref, floors=fl, **kw)
mx('O Construto - Pilula vermelha ou pilula azul? A escolha e sua.', (10, 10, 26, 25), ('S', 18), 'Matrix: o programa de carregamento', 4,
   floor=WHITE_FLOOR, inner='branco', upper_floor=piso('tatame'))
mx('Saguao do Edificio - colunas de marmore e detectores de metal.', (34, 10, 49, 25), ('S', 41), 'Matrix: o tiroteio no saguao', 5,
   floor=MARBLE, inner='claro', upper_floor=piso('carpete_cinza'))
mx('Escritorio de Software - cubiculos e monitores verdes.', (57, 10, 72, 25), ('S', 64), 'Matrix: a vida dupla do programador', 5,
   floor=piso('carpete_cinza'))
mx('Toca do Coelho Branco - siga o coelho.', (80, 10, 97, 25), ('S', 88), 'Matrix: siga o coelho branco', 4, floor=MX_FLOOR)
PROG = area('Praca do Programa', rect_pts(9, 32, 27, 48), piso('granito'), no=(18, 43), lm='Praca do Programa de Treino', ref='Matrix: a mulher de vermelho')
BC = area('Bloco Corrompido', rect_pts(33, 32, 50, 48), MX_FLOOR, no=(41, 47), lm='Bloco Corrompido (falha na simulacao)', ref='Matrix: deja vu / falha na Matrix')
for i, xx in enumerate((57, 66)):                                  # déjà vu: o mesmo prédio duas vezes
    b = build([(xx, 35, xx + 7, 46)], floor=piso('xadrez'), doors_=[('S', xx + 3)], zone=Z, floors=3, name='Predio %d' % (i + 1), kind='dejavu')
    LUGAR['Deja Vu %d' % (i + 1)] = b
sign(65, 48, 'Deja vu: um gato preto passou duas vezes. Algo mudou na Matrix.', item=PIDS.get('placa_rua'))
mx('Restaurante do Merovingio - causa e efeito.', (80, 33, 96, 47), ('S', 88), 'Matrix: o Merovingio', 4, floor=MARBLE,
   doors_more=[('E', 40)], inner='madeira', upper_floor=piso('carpete_vinho'))
mx('Estacao Limbo - o trem entre os mundos.', (10, 55, 26, 69), ('E', 65), 'Matrix: a estacao entre os mundos', 3, floor=piso('azulejo'),
   inner='azulejo')
mx('Corredor do Chaveiro - mil portas, uma chave.', (57, 55, 72, 69), ('S', 64), 'Matrix: o Chaveiro', 4, floor=piso('azulejo_verde'), kind='chaveiro',
   inner='claro')
mx('Sala do Arquiteto - todas as escolhas, em todas as telas.', (80, 55, 96, 69), ('S', 88), 'Matrix: o Arquiteto', 4, floor=WHITE_FLOOR, inner='branco')
mx('Cozinha da Oraculo - aceita um biscoito?', (10, 77, 26, 92), ('S', 18), 'Matrix: a Oraculo', 4, floor=piso('xadrez'), inner='azulejo',
   sign_text='Temet Nosce - conhece-te a ti mesmo.', upper_floor=piso('madeira'))
mx('Usina de Capsulas - o deserto do real.', (34, 77, 49, 92), ('S', 41), 'Matrix: os campos de capsulas', 3, floor=piso('grade'), kind='vazado')
mx('Doca do Nabucodonosor - hangar subterraneo.', (79, 76, 92, 87), ('S', 85), 'Matrix: a nave Nabucodonosor', 2, floor=IRON, inner='metal')
LARGO_COD = area('Largo do Codigo', (rect_pts(79, 89, 97, 93) | rect_pts(94, 76, 97, 93)) - ROADS, MX_FLOOR, no=(88, 91), lm='Largo do Codigo', ref='entrada da Matrix pelo nucleo')
PHONE_SPOTS = [(gx + 2, gy - 2) for (gx, gy) in ((30, 29), (76, 29), (30, 73), (76, 73))]
for (nm, gx, gy) in (('Cruzamento Norte da Matrix', 76, 29), ('Cruzamento Oeste da Matrix', 30, 73), ('Cruzamento Sul da Matrix', 76, 73)):
    node(nm, gx, gy)
import cenas_matrix
cenas_matrix.backdoors(named, WHITE_FLOOR)                         # labirinto em 4 andares + passarela até o Chaveiro
cenas_matrix.chateau(named)                                        # galerias em volta do vão da escadaria
cenas_matrix.hangar(LUGAR['Doca do Nabucodonosor'])                # a nave, no subsolo

# ======================================================================= 5. CHIBA (norte): quadras densas, Rua dos Decks e o beco Nin-Sei
Z = 'chiba'
QUAY_W = set()
for (x, y) in list(WATERS):
    if 0 <= y < 150 and x < 200:
        for dx in (-1, -2):
            p = (x + dx, y)
            if p not in WATERS and p not in ROADS and gnd(*p) is not None and 105 < p[0] < 200:
                QUAY_W.add(p)
plaza(QUAY_W, piso('concreto'))
named('Ono-Sanda Decks - consoles para entrar na matriz.', [(107, 32, 123, 41)], ('S', 115), Z, 'Neuromancer: deck Ono-Sendai', floors=5,
      floor=TEAL, doors_more=[('N', 115)], inner='escuro')
rc, pt = entrada(107, 51, 123, 61, 'N', 7, 5)
named('Clinica Clandestina do Dr. Waje - implantes sem perguntas.', rc, pt, Z, 'Neuromancer: clinicas negras de Chiba', floors=4,
      floor=piso('azulejo_verde'), doors_more=[('S', 113)], inner='azulejo')
named('Hotel-Capsula Ceu de TV - capsulas por noite.', [(135, 9, 156, 24)], ('S', 145), Z, 'Neuromancer: hotel caixao de Chiba', floors=6,
      floor=piso('carpete_cinza'), inner='escuro', tower=(3, 2, 0, 3, 2))
named('Bar Chatsu - so para cowboys do console.', [(161, 13, 179, 24)], ('S', 170), Z, 'Neuromancer: Chatsubo', floors=4,
      floor=piso('madeira'), inner='madeira')
NINSEI = area('Rua Nin-Sei', band([(134, 31), (158, 31), (158, 27), (196, 27)], 3), piso('pedra'))
LARGO_NS = area('Largo Nin-Sei', rect_pts(186, 21, 199, 34) - WATERS, piso('granito'), no=(192, 27), lm='Largo Nin-Sei (ponte para a Chuva)', ref='praca a beira do canal')
footbridge(band([(199, 27), (209, 27)], 3))
landmark('Rua Nin-Sei (camelos noturnos)', 150, 31, 7, 'Neuromancer: Ninsei, Chiba City')
sign(152, 33, 'Rua Nin-Sei - o ceu tinha a cor de uma TV fora do ar.', item=PIDS.get('placa_rua'))
footbridge(band([(181, 62), (190, 62)], 3))
LARGO_DECKS = area('Largo dos Decks', rect_pts(133, 42, 142, 50), piso('granito'), no=(137, 46))
ALTO = ((3, 0.25), (4, 0.35), (5, 0.25), (6, 0.15))
for (ya, yb) in ((9, 40), (52, 84)):                                # Chiba oeste: fileiras de costas com um beco no meio (x=115)
    for (xs_, fr) in ((107, 'W'), (123, 'E')):
        frontage_col(ya, yb, xs_, fr, (8, 12), (7, 7), gap=(1, 1), setback=(0, 0), rnd=R, zone=Z, floor_pal=(IRON, TEAL, piso('madeira')),
                     shapes=('rect',), floors_p=((2, 0.4), (3, 0.6)))
WEST_OF_CANAL = {(x, y) for y in range(0, 100) for x in range(100, 215) if x < canal_x(y) - 2}
PISOS = (IRON, TEAL, piso('madeira'), piso('carpete_cinza'), piso('azulejo'))
fill_zone((133, 7, 208, 59), Z, sizes=((8, 13), (8, 12)), gap=1, floor_pal=PISOS, floors_p=ALTO, mask=WEST_OF_CANAL)
fill_zone((133, 64, 176, 86), Z, sizes=((8, 12), (8, 10)), gap=1, floor_pal=PISOS, floors_p=ALTO, mask=WEST_OF_CANAL)

# ======================================================================= 6. DISTRITO DA CHUVA (nordeste): canais, pontes, pirâmide
Z = 'chuva'
QUAY_E = set()
for (x, y) in list(WATERS):
    if y < 122 and x >= 175:
        for dx in (1, 2):
            p = (x + dx, y)
            if p not in WATERS and p not in ROADS and gnd(*p) is not None and p[0] < 224:
                QUAY_E.add(p)
for (x, y) in band(BRANCH, 3):
    for dy in (-2, -1, 2, 3):
        p = (x, y + dy)
        if p not in WATERS and p not in ROADS and gnd(*p) is not None and 179 < x < 224:
            QUAY_E.add(p)
plaza(QUAY_E, piso('concreto'))
for bx in (192, 207):
    footbridge(band([(bx, 80), (bx, 88)], 3))
for by in (77, 92):                                  # Largo do Canal -> Chuva (antes e depois da bifurcação)
    footbridge(band([(172, by), (182, by)], 3))
named('Piramide Tyrus - mais humano que o humano.', [(189, 89, 219, 107)], ('S', 204), Z, 'Blade Runner: Tyrell Corporation', floors=6,
      floor=MARBLE, kind='landmark', lm='Piramide Tyrus (6 andares)', inner='papel', upper_floor=piso('madeira'),
      tower=[(1, 2, 1, 2, 2), (2, 4, 2, 4, 4), (3, 6, 3, 6, 6), (4, 8, 4, 8, 7), (5, 10, 5, 10, 8)])
landmark('Topo da Piramide Tyrus', 204, 98, 1, 'Blade Runner: o escritorio de Tyrell')
PRACA_CHUVA = area('Praca da Piramide', rect_pts(192, 108, 216, 112) - ROADS, piso('granito'), no=(204, 110))
landmark('Praca da Piramide', 200, 110, 7, 'Blade Runner: a chuva sob a piramide')
rc, pt = entrada(231, 9, 250, 27, 'W', 8, 7)
named('Delegacia dos Cacadores - aposentamos replicantes.', rc, pt, Z, 'Blade Runner: os blade runners', floors=4, floor=piso('concreto'), inner='claro')
rc, pt = entrada(231, 31, 250, 45, 'W', 7, 5)
named('Bar do Taffy - shows toda noite.', rc, pt, Z, 'Blade Runner: Taffey Lewis bar', floors=3, floor=piso('carpete_vinho'), inner='madeira')
ANIMOIDES = area('Rua dos Animoides', rect_pts(231, 50, 250, 66), piso('pedra'))
landmark('Rua dos Animoides (mercado de animais)', 232, 58, 7, 'Blade Runner: Animoid Row')
LAMEN = area('Lamen do Dragao', rect_pts(180, 105, 193, 113) - ROADS - WATERS, piso('pedra'))
landmark('Lamen do Dragao Branco', 186, 111, 7, 'Blade Runner: o balcao de lamen na chuva')
CST = (238, 113)                                    # escada da Estação Chuva (antes do enchimento)
reserve(rect_pts(CST[0] - 2, CST[1] - 2, CST[0] + 2, CST[1] + 1))
LARGO_PONTES = area('Largo das Pontes', rect_pts(194, 72, 205, 78) - WATERS, piso('granito'), no=(200, 75))
PRACA_CHUVA_E = area('Praca da Chuva', rect_pts(231, 70, 250, 76), piso('granito'), no=(240, 73), lm='Praca da Chuva', ref='Blade Runner: chuva sem fim')
EAST_OF_CANAL = {(x, y) for y in range(0, 125) for x in range(170, N) if x > canal_x(y) + 2}
fill_zone((178, 7, 222, 81), Z, sizes=((9, 14), (9, 13)), gap=2, floor_pal=PISOS, floors_p=ALTO, mask=EAST_OF_CANAL)
fill_zone((180, 86, 222, 113), Z, sizes=((7, 9), (7, 10)), gap=1, floor_pal=PISOS, floors_p=((2, 0.4), (3, 0.6)), mask=EAST_OF_CANAL)
fill_zone((229, 7, 252, 113), Z, sizes=((9, 14), (9, 12)), gap=2, floor_pal=PISOS, floors_p=ALTO)
RAIN_BOX = (178, 2, 252, 114)

# ======================================================================= 7. CIDADE MURADA KAU-LUNG (leste): labirinto + rota pelos telhados
Z = 'murada'
GATES_M = {'N': range(219, 222), 'S': range(219, 222), 'W': range(144, 147)}
for x in range(WX0, WX1):
    if x not in GATES_M['N']:
        edge(x, WY0, 7, 'N', 'i_tijolo')
    if x not in GATES_M['S']:
        edge(x, WY1, 7, 'N', 'l_lata')
for y in range(WY0, WY1):
    if y not in GATES_M['W']:
        edge(WX0, y, 7, 'W', 'i_tijolo')
    edge(WX1, y, 7, 'W', 'l_lata')
reserve(ring_of(rect_pts(WX0, WY0, WX1, WY1)), 1)
for x in GATES_M['N']:
    reserve({(x, y) for y in range(WY0 - 2, WY0 + 4)})
for x in GATES_M['S']:
    reserve({(x, y) for y in range(WY1 - 3, WY1 + 2)})
for y in GATES_M['W']:
    reserve({(x, y) for x in range(WX0 - 2, WX0 + 4)})
footbridge(band([(174, 145), (193, 145)], 3), g=GRATE)       # portão oeste -> cais do núcleo (o canal passa aqui em diagonal)
# eixo de becos que liga os três portões à praça do poço (o labirinto tem um fio condutor)
SPINE = band([(220, WY0 + 1), (220, 139)], 3) | band([(WX0 + 1, 145), (214, 145)], 3) | band([(220, 150), (220, WY1 - 1)], 3)
AREAS['Beco da Murada'] = set(SPINE)
plaza(SPINE, piso('pedra'))
POCO = area('Praca do Poco', rect_pts(214, 139, 226, 150), piso('pedra'), no=(220, 147), lm='Praca do Poco (Cidade Murada)', ref='Kowloon: o patio do poco')
water(rect_pts(219, 143, 221, 145))
landmark('Cidade Murada Kau-Lung (portao norte)', 220, WY0 - 1, 7, 'Ghost in the Shell / Kowloon Walled City')
sign(224, WY0 - 2, 'Cidade Murada Kau-Lung - cuidado nos becos. Dizem que alguem vive nos telhados.', item=PIDS.get('placa_rua'))
named('Secao 6 - seguranca publica.', [(232, 126, 244, 136)], ('S', 238), Z, 'Ghost in the Shell: Secao 9', floors=5, floor=piso('metal'),
      fam='corp', inner='metal')
# rota pelos telhados (z6): três prédios baixos ligados por pranchas sobre os becos, escada num beco
ROOF_RT = [(197, 152, 206, 159), (209, 154, 216, 161), (219, 152, 230, 161)]
for i, (a, b_, c, d) in enumerate(ROOF_RT):
    bb = build([(a, b_, c, d)], floor=IRON, doors_=[('E' if i < 2 else 'S', (b_ + d) // 2 if i < 2 else (a + c) // 2)], zone=Z, floors=1,
               kind='telhado_andavel', name='Telhado %d' % (i + 1), parapet=False)
    assert bb, 'telhado'
for (xa, xb, y) in ((207, 209, 156), (217, 219, 157)):
    for x in range(xa, xb + 1):
        ground(x, y, [PIDS['deck_grade']], 6)
        inside.add((x, y, 6))
for (x, y) in rect_pts(200, 160, 202, 161):      # andaime de grade colado no telhado do 1o prédio
    ground(x, y, [PIDS['deck_grade']], 6)
    inside.add((x, y, 6))
stairs(201, 161, 7)              # do beco ao sul do 1o prédio, sobe para o andaime em (201,160,z6)
reserve(rect_pts(199, 160, 203, 163))
landmark('Telhados da Cidade Murada (andar de cima)', 201, 158, 6, 'Kowloon: os telhados')
landmark('Ninho do Corvo (segredo nos telhados)', 227, 158, 6, 'segredo')
fill_zone((WX0 + 2, WY0 + 2, WX1 - 2, WY1 - 2), Z, sizes=((6, 10), (6, 9)), gap=1, floor_pal=(IRON, piso('concreto_escuro'), piso('azulejo_verde'), piso('madeira')),
          floors_p=((2, 0.25), (3, 0.35), (4, 0.25), (5, 0.15)), shapes=('rect', 'rect', 'L', 'notch'))

# ======================================================================= 8. KABUKI (oeste): a rua principal comercial
Z = 'kabuki'
named('Bar Pos-Vida - onde as lendas bebem.', [(28, 103, 52, 120)], ('S', 40), Z, 'Cyberpunk 2077: Afterlife', floors=4, floor=piso('azulejo_verde'),
      inner='azulejo', tower=(2, 6, 0, 4, 3))
named('Clinica do Doc Vik - ripperdoc de confianca.', [(56, 103, 70, 120)], ('S', 63), Z, 'Cyberpunk 2077: ripperdoc', floors=4, floor=piso('madeira'),
      inner='tijolo')
named('Couraca Neon - blindagens e escudos.', [(74, 103, 86, 120)], ('S', 80), Z, 'Cyberpunk 2077: lojas de equipamento', floors=5, floor=IRON, inner='metal')
PRACA_KB = area('Praca do Kabuki', rect_pts(9, 108, 24, 120), piso('granito'), no=(16, 114), lm='Praca do Kabuki', ref='Cyberpunk 2077: Kabuki market')
KST = (12, 117)                                     # escada da Estação Kabuki do metrô, na praça
landmark('Estacao Kabuki do Metro', KST[0], KST[1] - 1, 7, 'metro')
MN = area('Mercado Negro', rect_pts(9, 134, 40, 156), piso('pedra'), no=(25, 145))
landmark('Mercado Negro Kabuki', 25, 134, 7, 'Cyberpunk 2077: Kabuki')
GAR = area('Garagem dos Nomades', rect_pts(9, 160, 55, 175), piso('terra'), no=(32, 168))
landmark('Garagem dos Nomades (acampamento)', 13, 160, 7, 'Cyberpunk 2077: nomades')
named('Oficina dos Nomades - armas e municao.', [(43, 134, 55, 146)], ('E', 140), Z, 'Cyberpunk 2077: nomades', floors=3, floor=piso('concreto_escuro'),
      doors_more=[('S', 49)], lm='Oficina dos Nomades', inner='tijolo', back='g')
rc, pt = entrada(65, 133, 86, 160, 'W', 7, 8)
named('Arena Pacifica - lutas clandestinas.', rc, pt, Z, 'Cyberpunk 2077: Pacifica / lutas de rua', floors=4, floor=piso('concreto_escuro'), inner='tijolo', kind='vazado')
fill_zone((42, 148, 57, 157), Z, sizes=((8, 12), (7, 9)), gap=1, floors_p=((2, 0.4), (3, 0.6)), floor_pal=PISOS)
fill_zone((63, 161, 88, 176), Z, sizes=((8, 12), (7, 10)), gap=1, floors_p=((2, 0.4), (3, 0.6)), floor_pal=PISOS)

# ======================================================================= 9. MEGABLOCOS (sudoeste): superquadras, passarela e parque
Z = 'mega'
H11 = [(9, 185, 61, 197), (9, 185, 21, 212), (49, 185, 61, 212)]           # bloco em U com pátio aberto para o sul
named('Megabloco H-11 - 6 andares de apartamentos.', H11, ('S', 35), Z, 'Cyberpunk 2077: Megabuilding H10', floors=6, floor=piso('concreto'),
      kind='mega', doors_more=[('S', 15), ('S', 55), ('N', 35)], inner='claro')
PATIO = area('Patio do H-11', rect_pts(23, 199, 47, 213), piso('concreto'), no=(35, 206))
named('Bloco das Ameixeiras - 6 andares em volta do atrio.', [(9, 219, 40, 250)], ('E', 234), Z, 'Dredd: Peach Trees', floors=6, floor=piso('concreto'),
      kind='mega', doors_more=[('S', 24)], inner='claro', back='g')
reserve(rect_pts(9, 212, 42, 218))
PARK = area('Parque Sintetico', rect_pts(44, 217, 63, 251), piso('grama'), no=(53, 238))
water(rect_pts(51, 230, 56, 236))
landmark('Parque Sintetico (as ultimas arvores)', 53, 226, 7, 'Blade Runner: tudo sintetico')

# ======================================================================= 10. SPRAWL / FERRO-VELHO (sul): orgânico, a diagonal
Z = 'sprawl'
TRILHA = band([(97, 175), (131, 209)], 3)
plaza(TRILHA, piso('concreto'))
PRACA_SUCATA = area('Praca da Sucata', disc(112, 191, 6) - ROADS, piso('concreto'), no=(112, 191), lm='Praca da Sucata', ref='Neuromancer: o Sprawl')
LARGO_EST_SPRAWL = area('Largo da Estacao Sprawl', rect_pts(108, 219, 126, 224), piso('concreto'), no=(117, 222))
fv = (74, 214, 100, 246)
for x in range(fv[0], fv[2]):
    if x not in range(86, 89):
        edge(x, fv[1], 7, 'N', 'i_metal')
    edge(x, fv[3], 7, 'N', 'l_lata')
for y in range(fv[1], fv[3]):
    edge(fv[0], y, 7, 'W', 'i_metal')
    edge(fv[2], y, 7, 'W', 'l_lata')
reserve(rect_pts(fv[0] - 1, fv[1] - 2, fv[2] + 1, fv[3] + 1))
AREAS['Ferro-Velho'] = rect_pts(fv[0] + 1, fv[1] + 1, fv[2] - 1, fv[3] - 1)
rc, pt = entrada(88, 235, 99, 245, 'N', 5, 4)
rato = build(rc, floor=piso('concreto_escuro'), doors_=[pt], zone=Z, floors=2, name='Ferro-Velho do Rato', inner='metal')
LUGAR['Escritorio do Rato'] = rato
landmark('Ferro-Velho do Rato', 87, fv[1] - 1, 7, 'Neuromancer / 2077: o Sprawl e as Badlands')
sign(84, fv[1] - 2, 'Ferro-Velho do Rato - compra e vende sucata.', item=PIDS.get('placa_rua'))
rc, pt = entrada(110, 226, 124, 238, 'N', 6, 5)
named('Estacao Sprawl do Metro - linhas para o Centro, Kabuki e Chuva.', rc, pt, Z, 'Neuromancer: o Sprawl', floors=2, floor=piso('azulejo'), kind='metro',
      lm='Estacao Sprawl do Metro', inner='azulejo')
fill_zone((69, 177, 133, 252), Z, sizes=((7, 11), (7, 10)), gap=2, floor_pal=(IRON, piso('madeira'), piso('concreto_escuro')),
          floors_p=((1, 0.3), (2, 0.4), (3, 0.3)), open_p=0.05, shapes=('rect', 'rect', 'L'))

# ======================================================================= 11. PORTO (sudeste): armazéns, cais, píeres e a ilha do farol
Z = 'porto'
for i, (rects, door) in enumerate((([(161, 177, 182, 185)], ('S', 171)), ([(193, 170, 207, 185)], ('S', 200)), ([(210, 170, 221, 185)], ('S', 216)),
                                   ([(142, 178, 151, 185)], ('S', 146)), ([(231, 177, 245, 186)], ('S', 238)))):
    bb = build(rects, floor=piso('concreto'), doors_=[door], zone=Z, floors=3, kind='armazem', name='Armazem %d' % (i + 1))
    LUGAR['Armazem %d' % (i + 1)] = bb
landmark('Armazens da Doca', 171, 187, 7, 'Blade Runner / 2077: docas industriais')
PRACA_ARM = area('Patio dos Armazens', rect_pts(152, 178, 159, 185), piso('concreto'), no=(156, 181))
DOCA_LESTE = area('Doca Leste', rect_pts(231, 188, 242, 195) - WATERS, GRATE, no=(236, 191))
QUAY = {(x, y) for y in range(193, 226) for x in range(140, 236) if gnd(x, y) is not None and (x, y) not in WATERS
        and (x, y) not in ROADS and (x, y, 7) not in inside}
for (x, y) in QUAY:
    ground(x, y, GRATE if any((x + dx, y + dy) in WATERS for dx in (-1, 0, 1) for dy in (-1, 0, 1)) else piso('concreto_escuro'))
AREAS['Cais'] = set(QUAY)
named('Doca 7 - fabricas e canal de carga.', [(142, 195, 159, 210)], ('E', 202), Z, 'Blade Runner / 2077: docas industriais', floors=3,
      floor=piso('concreto'), kind='fabrica', doors_more=[('S', 150)], back='g')
bb = build([(162, 195, 175, 210)], floor=piso('concreto'), doors_=[('S', 168)], zone=Z, floors=3, kind='fabrica', name='Fabrica de Androides')
LUGAR['Fabrica de Androides'] = bb
reserve(rect_pts(140, 193, 178, 222))
# esgoto (subsolo) no fim da doca
ex, ey = 158, 217
fill(ex - 3, ey - 2, ex + 3, ey + 3, piso('concreto'))
hole_down(ex, ey, 7, floor_below=IRON_GREEN)
sew = room(ex - 12, ey - 4, ex + 12, ey + 14, z=8, floor=IRON_GREEN, style='i_tijolo', lamps=False, all_ground=True)
for x in range(sew[0], sew[2] + 1):
    ground(x, sew[3] - 3, WATER, 8)
sign(ex + 2, ey - 2, 'Esgoto Profundo - areas de caca (em breve). Entre por sua conta e risco.', item=PIDS.get('placa_rua', WARNING))
landmark('Entrada do Esgoto (futuras hunts)', ex, ey + 1, 8, 'acesso as areas de caca')
# píeres no mar com barcos
PIERES = []
for px in (147, 159, 171):
    pts = rect_pts(px, 224, px + 2, 236)
    for (x, y) in pts:
        ground(x, y, BRIDGE)
        WATERS.discard((x, y))
    reserve(pts, 1); PIERES.append(px)
CAIS = area('Cais do Barqueiro', rect_pts(203, 208, 214, 221) - WATERS, GRATE, no=(208, 214), lm='Cais do Barqueiro (barco para Styller)', ref='Blade Runner: o porto na chuva')
footbridge(band([(214, 219), (219, 224), (219, 232)], 3))
for (x, y) in ISLAND:
    ground(x, y, piso('concreto') if (x - 222) ** 2 + (y - 238) ** 2 < 30 else piso('pedra'))
named('Farol da Baia - a luz que guia os barcos na neblina.', [(216, 238, 222, 244)], ('E', 241), Z, 'Blade Runner: o farol da baia', floors=6,
      floor=piso('madeira'), kind='landmark', lm='Farol da Baia', livre=True, inner='claro')
landmark('Doca Leste (guindastes)', 236, 190, 7, 'docas')
fill_zone((193, 193, 234, 222), Z, sizes=((8, 13), (7, 10)), gap=2, floor_pal=(piso('concreto'),), floors_p=((1, 0.3), (2, 0.7)), kind='armazem')

# ======================================================================= 12. METRÔ (z8): túnel sob o anel interno + ramais para as estações
METRO = band(IR, 5, closed=True) | band([(92, 126), (12, 126)], 5) | band([(136, 172), (136, 200), (117, 200), (117, 231)], 5) \
    | band([(166, 118), (238, 118)], 5)
# ligações estação -> túnel (cada uma inclui o ponto da escada, para a parede não cair em cima dela)
CONN = band([(101, 106), (101, 99)], 3) | band([(113, 230), (117, 230)], 3) | band([(KST[0], KST[1]), (KST[0], 124)], 3) \
    | band([(CST[0], CST[1]), (CST[0], 118)], 3)
for (x, y) in METRO | CONN:
    ground(x, y, piso('concreto_escuro') if (x, y) in METRO else piso('azulejo'), 8)
enclose(METRO | CONN, 8, style='i_azulejo')
hole_down(101, 106, 7)          # Central (dentro do prédio da estação)
hole_down(113, 230, 7)          # Sprawl (dentro do prédio da estação)
hole_down(KST[0], KST[1], 7)    # Kabuki (na praça)
hole_down(CST[0], CST[1], 7)    # Chuva (na calçada da avenida leste)
landmark('Estacao Chuva do Metro', CST[0], CST[1] - 1, 7, 'metro')
landmark('Metro (subsolo, tunel sob o anel interno)', 129, 90, 8, 'metro do Sprawl')

# ======================================================================= 12b. pontes (rua sobre a água original)
# Onde a rua cruza a água ela vira ponte: calçadas sobre a água dos dois lados, guarda-corpo neon na borda, a lateral
# de concreto com pilares sobre a água ao sul/leste (os lados que a câmera do Tibia enxerga), juntas de dilatação
# nas cabeceiras e pórticos nas quatro pontas. Aqui só o piso; os itens entram em post_streets (depois das ruas).
def _comps(cells):
    cells = set(cells); out = []
    while cells:
        st = [cells.pop()]; comp = set(st)
        while st:
            x, y = st.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in cells:
                    cells.discard(q); comp.add(q); st.append(q)
        out.append(comp)
    return out


def _water_here(x, y):
    return gnd(x, y) in WATER and (x, y) not in ROADS and key(x, y, 7) not in edges and not T(x, y)['items']


BRIDGES = []           # um dict por ponte (tabuleiro, calçadas, guarda-corpo, laterais, juntas, pórticos)
NO_FURNITURE = set()   # neon_streets não põe mobiliário de calçada aqui
NO_PARK = set()        # nem carro estacionado no tabuleiro
for comp in sorted(_comps(ROADS & WATER0), key=min):
    xs = [p[0] for p in comp]; ys = [p[1] for p in comp]
    bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)
    ew = sum(((bx0 - 1, y) in ROADS) + ((bx1 + 1, y) in ROADS) for y in range(by0, by1 + 1))
    ns = sum(((x, by0 - 1) in ROADS) + ((x, by1 + 1) in ROADS) for x in range(bx0, bx1 + 1))
    horiz = ew >= ns
    # as duas pontas de cada coluna (rua leste-oeste) ou linha (norte-sul) do tabuleiro
    if horiz:
        ends = [((x, min(c) - 1), (x, max(c) + 1)) for x in range(bx0, bx1 + 1)
                for c in [[y for y in range(by0, by1 + 1) if (x, y) in comp]] if c]
    else:
        ends = [((min(c) - 1, y), (max(c) + 1, y)) for y in range(by0, by1 + 1)
                for c in [[x for x in range(bx0, bx1 + 1) if (x, y) in comp]] if c]
    # travessia de verdade = água dos dois lados do tabuleiro. Senão é só a ponta de uma rua sobre a margem (o fim de
    # rua no cais de Chiba): vira cais, com guarda-corpo e lateral de concreto, sem calçada, junta nem pórtico.
    crossing = any(a in WATER0 and b in WATER0 and a not in ROADS and b not in ROADS for a, b in ends)
    walk = set()
    if crossing:   # calçadas nas duas linhas de cada lado do tabuleiro
        sx, sy = (0, 1) if horiz else (1, 0)
        for a, b in ends:
            walk |= {p for p in (a, (a[0] - sx, a[1] - sy), b, (b[0] + sx, b[1] + sy)) if _water_here(*p)}
    for (x, y) in walk:
        ground(x, y, WALK)
        WATERS.discard((x, y))
    body = comp | walk
    rails = {}
    for (x, y) in sorted(body):
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            q = (x + dx, y + dy)
            if q not in body and _water_here(*q):
                rails.setdefault(q, set()).add('h' if dy else 'v')
    # margem diagonal: o guarda-corpo que para a um tile da terra firme vai até ela (sem vão de água na ponta)
    for q, s in list(rails.items()):
        if len(s) == 1:
            kd = next(iter(s))
            for dx, dy in (((-1, 0), (1, 0)) if kd == 'h' else ((0, -1), (0, 1))):
                p, p2 = (q[0] + dx, q[1] + dy), (q[0] + 2 * dx, q[1] + 2 * dy)
                if (p not in rails and p not in body and _water_here(*p) and p2 not in WATER0
                        and gnd(*p2) not in WATER and p2 not in body):
                    rails.setdefault(p, set()).add(kd)
    corners = set()
    for (x, y) in sorted(body):
        for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            q = (x + dx, y + dy)
            if q not in body and q not in rails and _water_here(*q) and (x + dx, y) in rails and (x, y + dy) in rails:
                corners.add(q)
    rail_kind = {q: ('post' if len(s) > 1 else s.pop()) for q, s in rails.items()}
    rail_kind.update({q: 'post' for q in corners})
    for q in rail_kind:
        ground(q[0], q[1], WALK)
        WATERS.discard(q)
    solid = body | set(rail_kind)
    face_s = sorted((x, y + 1) for (x, y) in solid if (x, y + 1) not in solid and _water_here(x, y + 1))
    face_e = sorted((x + 1, y) for (x, y) in solid if (x + 1, y) not in solid and _water_here(x + 1, y))
    # juntas de dilatação onde o tabuleiro encosta na terra firme (só nas travessias)
    jd = (((-1, 0), 'w'), ((1, 0), 'e')) if horiz else (((0, -1), 'n'), ((0, 1), 's'))
    joints = sorted((x, y, sd) for (x, y) in body for (dx, dy), sd in jd
                    if crossing and (x + dx, y + dy) not in body and (x + dx, y + dy) not in WATER0)
    # pórticos nas pontas do guarda-corpo, já em terra firme (nunca no asfalto)
    heads = []
    for q, kd in (rail_kind.items() if crossing else ()):
        for dx, dy in (((-1, 0), (1, 0)) if kd == 'h' else ((0, -1), (0, 1))):
            h = (q[0] + dx, q[1] + dy)
            if h not in solid and h not in WATER0 and gnd(*h) not in WATER and h not in ROADS:
                heads.append(h)
    NO_FURNITURE |= walk | comp
    NO_PARK |= comp
    reserve(solid | set(heads), 0)
    BRIDGES.append(dict(deck=comp, walk=walk, rails=rail_kind, face_s=face_s, face_e=face_e, joints=joints,
                        heads=sorted(set(heads)), horiz=horiz, crossing=crossing, box=(bx0, by0, bx1, by1)))

# ======================================================================= 12c. escadas, cenas e recheio
# Ordem: vãos dos átrios -> escadas (cada lance, do térreo ao telhado) -> salas (em volta delas) -> telhados -> praças.
import cenas
cenas.estrutura(LUGAR)
TERRACOS = porta_terraco_todos()
STAIRS_MADE, STAIRS_FAIL = connect_floors(roofs=True)
FLOORS_FURNISHED = cenas.interiores(LUGAR)
TETOS_FEITOS = cenas.telhados()
PRACAS_FEITAS = cenas.pracas(AREAS, WATERS, ROADS, LUGAR)
NPC_ANCHOR.update(cenas.NPC)

# ======================================================================= 13. finalização das paredes
finalize()

# ======================================================================= zonas (pôster, distritos do neon5)
ZONES = [  # chave, nome, subtítulo, cor, caixa (x0,y0,x1,y1) para recortes
    ('core', 'NUCLEO CORPORATIVO', 'Praca dos Teloes · Torre Tessier · depot · banco · dojo', 'roxo', (88, 86, 170, 176)),
    ('matrix', 'MATRIX', 'O Construto · Coelho Branco · Oraculo · Bloco Corrompido', 'verde', (0, 0, 100, 96)),
    ('chiba', 'CHIBA / NIN-SEI', 'Neuromancer · capsulas, decks, clinica, Chatsu', 'ciano', (100, 0, 200, 88)),
    ('chuva', 'DISTRITO DA CHUVA', 'Blade Runner · canais, piramide, lamen, delegacia', 'rosa', (176, 0, 259, 116)),
    ('murada', 'CIDADE MURADA KAU-LUNG', 'Ghost in the Shell · labirinto e telhados', 'vermelho', (178, 118, 259, 170)),
    ('kabuki', 'KABUKI · PACIFICA', 'Cyberpunk 2077 · rua principal, bar, ripperdoc, arena', 'amarelo', (0, 96, 92, 178)),
    ('mega', 'MEGABLOCOS', '2077 / Dredd · H-11, Ameixeiras e o Parque', 'roxo', (0, 178, 68, 259)),
    ('sprawl', 'FERRO-VELHO / SPRAWL', 'Badlands · sucata, diagonal e metro Sprawl', 'vermelho', (66, 164, 140, 259)),
    ('porto', 'PORTO E BAIA', 'Armazens · Doca 7 · cais · ilha do farol', 'ciano', (136, 164, 259, 259)),
]


def district_at(x, y):
    if (x, y) in CORE_ALL:
        return 'core'
    if WX0 - 2 <= x <= WX1 + 2 and WY0 - 2 <= y <= WY1 + 2:
        return 'murada'
    if y >= 168 and x >= 139:
        return 'porto'
    if x > canal_x(y) + 2:
        return 'chuva'
    if x >= 100 and y < 96:
        return 'chiba'
    if x < 100 and y < 96:
        return 'matrix'
    if x < 92 and y < 178:
        return 'kabuki'
    if x < 66 and y >= 178:
        return 'mega'
    if y >= 163:
        return 'sprawl'
    return 'core'

# ======================================================================= rotas dos veículos (faixa da direita)
TRAV = [(129, 90), (129, 4), (4, 4), (4, 126), (92, 126), (92, 98), (102, 98), (102, 90)]
COST = [(136, 172), (136, 190), (226, 190), (226, 172), (255, 172), (255, 118), (166, 118), (166, 162), (156, 162), (156, 172)]
ROUTES = {
    'anel_externo': offset_poly(OR, 1),
    'anel_interno': offset_poly(OR[::-1], 1),
    'avenida_norte': offset_poly(IR, 1),
    'avenida_sul': offset_poly(IR[::-1], 1),
    'travessa': offset_poly(TRAV, 1),
    'costeira': offset_poly(COST, 1),
}
# tipos em tools/vehicles.py (TYPES); cada unidade de um tipo recebe a próxima combinação de cores
FLEET = {'anel_externo': ['taxi', 'sedan', 'moto_esportiva', 'van', 'esportivo', 'taxi', 'hatch', 'picape', 'moto_custom'],
         'anel_interno': ['sedan', 'taxi', 'super', 'moto_capsula', 'hatch', 'van', 'taxi', 'esportivo', 'sedan'],
         'avenida_norte': ['taxi', 'viatura', 'moto_esportiva', 'sedan'],
         'avenida_sul': ['spinner', 'hatch', 'taxi', 'moto_custom'],
         'travessa': ['picape', 'taxi', 'super', 'moto_capsula', 'sedan'],
         'costeira': ['van', 'taxi', 'esportivo', 'viatura', 'moto_esportiva']}

CELLS = [(8, 83), (93, 166), (176, 251)]   # compatibilidade com ferramentas antigas
IDS = PIDS


def post_streets(ids, streets):
    """Depois do neon_streets: itens das pontes; o resto da rua (letreiros, toldos, fios, telões) é do cenas.rua()."""
    n = {'pontes': sum(b['crossing'] for b in BRIDGES), 'cais': sum(not b['crossing'] for b in BRIDGES), 'guarda_corpo': 0, 'laterais': 0, 'portico': 0}
    # pontes: guarda-corpo (com poste de luz no meio do vão), lateral com pilares sobre a água, juntas e pórticos
    for b in BRIDGES:
        bx0, by0, bx1, by1 = b['box']
        for (x, y), kd in sorted(b['rails'].items()):
            t = T(x, y)
            t['ground'] = ids['side_0']
            t['items'] = [ids['bridge_rail_' + kd]]
            n['guarda_corpo'] += 1
            mid = (x == (bx0 + bx1) // 2) if b['horiz'] else (y == (by0 + by1) // 2)
            if kd != 'post' and mid:
                t['items'].append(ids['bridge_lamp'])
        for (x, y) in b['face_s']:
            pil = ((x - bx0) % 2 == 1) and (x - 1, y) in b['face_s'] and (x + 1, y) in b['face_s']
            put(x, y, ids['bridge_side_s_p' if pil else 'bridge_side_s']); n['laterais'] += 1
        for (x, y) in b['face_e']:
            put(x, y, ids['bridge_side_e']); n['laterais'] += 1
        for (x, y, sd) in b['joints']:
            put(x, y, ids['bridge_joint_' + sd])
        for (x, y) in b['heads']:
            if free(x, y) and (x, y + 1, 7) not in keep_clear and (x, y - 1, 7) not in keep_clear:
                put(x, y, ids['bridge_pylon']); n['portico'] += 1
    n.update(cenas.rua(LUGAR, AREAS, ROADS, WATERS, district_at))
    return n


TOWNS = [(TOWN_ID, TOWN_NAME, TEMPLE_POS)]
BOUNDS = (X0 - OUT, Y0 - OUT, X0 + N - 1 + OUT, Y0 + N - 1 + OUT)
