"""Neon City v7 - a cidade principal reestruturada (Tibia 8.60 / OTX, town 104, 260x260 em 15380,15380).

Estrutura (ver .claude/skills/level-design):
  - Hub: templo no centro de uma praça octogonal; depot, banco, mercado (comida/ferramentas/poções),
    dojo de treino e metrô a poucos passos. A Torre Tessier fecha a vista da Avenida Norte (marco) e tem
    um saguão de passagem norte-sul.
  - Anel interno em cruz (os cantos recortados viram largos de entrada dos distritos) e anel externo que
    contorna a baía. Quatro avenidas radiais chegam em T no anel interno, desencontradas entre si.
  - Bordas fortes: canal em diagonal (oeste x leste), baía com costa diagonal, muralha da Cidade Murada.
  - Cada distrito tem padrão de quadra próprio: Matrix (grade perfeita de propósito, com falhas), Chiba
    (quadras densas + beco Nin-Sei), Chuva (canais e pontes), Cidade Murada (labirinto + telhados),
    Kabuki (rua principal comercial), Megablocos (superquadras + parque), Sprawl (orgânico + diagonal),
    Porto (armazéns, cais, píeres, ilha do farol).
A API exportada é a mesma do neon2 (tiles, edges, doors, inside, keep_clear, landmarks, TEMPLE_POS,
TOWNS, BOUNDS, free, put, key, paletas...) mais ZONES, ROUTES, FLEET, RAIN_BOX, district_at e post_streets."""
import os, json, random
from citykit import *          # noqa: F401,F403  (estado e primitivas compartilhadas)
import citykit as K

R = random.Random(7007)
K.rng.seed(7077)
VERSION = 11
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


def named(name, rects, door, zone, ref, floor=IRON, style='tess', floors=1, roof=ROOF_IRON, sign_text=None, pz=False,
          kind='shop', lm=None, doors_more=(), lamps=True, roof_props=None):
    """Prédio com nome: placa ao lado da porta e landmark na calçada em frente (âncora dos NPCs)."""
    b = build(rects, floor=floor, style=style, doors_=[door] + list(doors_more), zone=zone, roof=roof, floors=floors,
              name=name, kind=kind, pz=pz, lamps=lamps, roof_props=roof_props)
    assert b, ('sem porta', name)
    dx, dy, typ = b['doors'][0]
    if typ == 'N':
        out = (dx, dy + 1) if (dx, dy + 1) not in b['inner'] else (dx, dy - 1)
        sx, sy = out[0] + 2, out[1]
    else:
        out = (dx + 1, dy) if (dx + 1, dy) not in b['inner'] else (dx - 1, dy)
        sx, sy = out[0], out[1] + 2
    landmark(lm or name.split(' - ')[0], out[0], out[1], 7, ref)
    sign(sx, sy, sign_text or name)
    b['front'] = out
    return b


def fill_zone(area, zone, second=True, **kw):
    """Enchimento do distrito: passada principal (tamanhos do distrito) + passada de miolo com construções
    pequenas (quiosques, barracos, oficinas) que ocupam as sobras sem fechar becos."""
    kw.setdefault('rnd', R)
    kw.setdefault('front', front)
    out = infill(area, zone=zone, **kw)
    if second:
        k2 = dict(kw)
        k2.update(sizes=((4, 6), (4, 6)), gap=1, shapes=('rect',), floors_p=((1, 0.7), (2, 0.3)), open_p=0.0,
                  kind='quiosque')
        out += infill(area, zone=zone, **k2)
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
IR_PTS = road(IR, 7, closed=True)
for nm, poly in AVENUES.items():
    road(poly, 7)
for nm, poly in STREETS.items():
    road(poly, 5)
reserve(ROADS, 2)
CORE_ALL = poly_fill(IR)
CORE = {p for p in CORE_ALL if p not in ROADS}

# muralha externa com portões nas avenidas (o sudeste é mar aberto)
GATE_N, GATE_W, GATE_E = range(126, 133), range(123, 130), range(115, 122)
for x in range(0, N - 1):
    if x not in GATE_N:
        edge(x, 0, 7, 'N', 'tess')
for x in range(0, 141):
    edge(x, N - 1, 7, 'N', 'tess')
for y in range(0, N - 1):
    if y not in GATE_W:
        edge(0, y, 7, 'W', 'tess')
for y in range(0, 175):
    if y not in GATE_E:
        edge(N - 1, y, 7, 'W', 'tess')
for (x, y) in ((125, -2), (133, -2), (-2, 122), (-2, 130), (N + 1, 114), (N + 1, 122)):
    put(x, y, COL_CYAN)
for (x, y, txt) in ((131, -5, 'Portao Norte - Badlands. Fechado pela Secao 6 ate a abertura das cacadas.'),
                    (-5, 128, 'Portao Oeste - estrada para o deserto de silicio (em breve).'),
                    (N + 4, 120, 'Portao Leste - estrada costeira (em breve).')):
    sign(x, y, txt, item=WARNING)

# ======================================================================= 3. NÚCLEO (hub)
Z = 'core'
for p in CORE:
    ground(p[0], p[1], MARBLE)
reserve(CORE)          # o núcleo é desenhado à mão; o gerador de lotes não entra aqui
# praça octogonal dos telões em volta do templo
PRACA = octagon(129, 131, 17, 15, 10)
for (x, y) in PRACA:
    ground(x, y, GLASS if (x + y) % 2 == 0 else MARBLE)
    PLAZA.add((x, y))
# quatro eixos de pedestre (piso teal) ligando as portas do templo aos serviços: torre, dojo, mercado, depot
AXES = rect_pts(128, 113, 130, 124) | rect_pts(128, 138, 130, 149) | rect_pts(112, 130, 122, 132) | rect_pts(136, 130, 143, 132)
for (x, y) in AXES:
    ground(x, y, TEAL)
    PLAZA.add((x, y))
# --- Torre Tessier: saguão de passagem norte-sul + 3 andares + heliponto (o marco que fecha a avenida)
TX0, TY0, TX1, TY1 = 112, 96, 146, 112
tower = named('Torre Tessier - Corporacao Tessier. Saguao aberto: passe por dentro para a Avenida Norte.',
              [(TX0, TY0, TX1, TY1)], ('S', 129), Z, 'Neuromancer: Tessier-Ashpool', floor=TEAL, roof=None,
              doors_more=[('N', 129)], kind='landmark', lm='Torre Tessier (saguao, 3 andares e heliponto)')
for z, s in ((6, 1), (5, 2), (4, 3)):
    room(TX0 + s, TY0 + s, TX1 - s, TY1 - s, z=z, floor=IRON, all_ground=True)
    for (x, y) in ((TX0 + s + 1, TY0 + s + 1), (TX1 - s - 2, TY0 + s + 1), (TX0 + s + 1, TY1 - s - 1), (TX1 - s - 2, TY1 - s - 1)):
        if free(x, y, z):
            put(x, y, COL_CYAN, z)
for x in list(range(118, 125)) + list(range(134, 141)):       # recepção dos dois lados do corredor
    put(x, 106, COUNTER_DARK)
for x in (119, 122, 136, 139):
    put(x, 107, CHAIR_RED)
for (x, y) in ((117, 98), (142, 98), (116, 109), (142, 109)):
    put(x, y, R.choice(BIG_BLUE))
for y in range(98, 110, 3):
    for x in (125, 133):
        if free(x, y) and y not in (106, 107):
            put(x, y, CR_CYAN)
for y in range(TY0 + 1, TY1):                                     # corredor brilhante do saguão
    ground(129, y, GLOW)
stairs(115, 100, 7)
stairs(143, 101, 6)
stairs(117, 102, 5)
for y in range(100, 108, 3):
    for x in range(120, 140, 5):
        if free(x, y, 6):
            put(x, y, COUNTER_DARK, 6)
            if free(x, y + 1, 6):
                put(x, y + 1, CHAIR_RED, 6)
scatter((117, 100, 141, 107), MACHINES_SMALL, 6, z=5)
for x in range(121, 138, 3):
    if free(x, 104, 4):
        put(x, 104, COUNTER_DARK, 4)
put(129, 105, CHAIR_RED, 4)
# heliponto no teto (z3)
fill(TX0 + 4, TY0 + 4, TX1 - 4, TY1 - 4, IRON, z=3)
fill(122, 100, 136, 108, HAZARD, z=3)
fill(125, 102, 133, 106, GLOW, z=3)
stairs(141, 104, 4)
for (x, y) in ((TX0 + 4, TY0 + 4), (TX1 - 5, TY0 + 4), (TX0 + 4, TY1 - 5), (TX1 - 5, TY1 - 5)):
    put(x, y, COL_RED, 3)
landmark('Heliponto da Torre - ponto do taxi voador', 129, 104, 3, 'Blade Runner: spinners')
# --- Templo (spawn) no centro da praça: compacto, quatro portas (sem congestionamento)
temple = build([(123, 125, 135, 137)], floor=MARBLE, style='tess',
               doors_=[('N', 129), ('S', 129), ('W', 131), ('E', 131)], pz=True, roof=ROOF_GLASS, name='Templo',
               zone=Z, kind='temple', roof_props=False)
for (x, y) in temple['inner']:
    if (x + y) % 2 == 0:
        ground(x, y, GLASS)
for x in range(124, 135):
    ground(x, 131, GLOW)
for y in range(126, 137):
    ground(129, y, GLOW)
for (x, y) in ((124, 126), (134, 126), (124, 136), (134, 136)):
    put(x, y, COL_CYAN)
for (x, y) in ((126, 128), (132, 128), (126, 134), (132, 134)):
    put(x, y, R.choice((CR_CYAN, CR_BLUE)))
TEMPLE_POS = (X0 + 129, Y0 + 131, 7)
landmark('Praca dos Teloes (templo)', 129, 131, 7, 'Blade Runner / 2077: teloes gigantes')
node('Praca dos Teloes', 129, 131)
for (x, y) in ((114, 122), (144, 122), (114, 140), (144, 140)):
    put(x, y, R.choice(BIG_BLUE))
for (x, y) in ((121, 118), (137, 118), (121, 144), (137, 144)):
    put(x, y, COL_CYAN)
# --- Banco de Dados Central (depot): 19 passos do templo, cabines de armário (ninguém empurra ninguém)
dep = named('Banco de Dados Central - depot. Seus arquivos ficam seguros aqui.', [(144, 121, 160, 141)], ('W', 131), Z,
            'Neuromancer: o ciberespaco', floor=IRON_GREEN, pz=True, kind='depot', lm='Banco de Dados Central (depot)')
for y in range(123, 140, 2):                      # cabines na parede leste (armário + balcões dos lados)
    put(159, y, (LOCKER, DEPOT_ID))
    if y + 1 < 140:
        put(159, y + 1, COUNTER_DARK); put(158, y + 1, COUNTER_DARK)
for ix in (148, 153):                             # duas ilhas de cabines, acessíveis pelos dois lados
    for y in range(125, 138, 2):
        put(ix, y, (LOCKER, DEPOT_ID)); put(ix + 1, y, (LOCKER, DEPOT_ID))
        if y + 1 < 138:
            for x in (ix - 1, ix, ix + 1, ix + 2):
                put(x, y + 1, COUNTER_DARK)
put(146, 122, MAILBOX)
put(146, 140, MAILBOX)
for x in (150, 155):
    put(x, 122, R.choice(MACHINES_SMALL))
# --- Banco Orbital (NPC banqueira): logo abaixo do depot
bank = named('Banco Orbital - deposito, saque e transferencia de creditos.', [(144, 143, 160, 155)], ('W', 148), Z,
             'Neuromancer / 2077: bancos orbitais', floor=TEAL, pz=True, kind='bank', lm='Banco Orbital')
for x in range(146, 160):
    put(x, 146, COUNTER_DARK)
for (x, y) in ((159, 144), (145, 154), (159, 154)):
    put(x, y, COL_BLUE)
scatter((149, 150, 158, 153), [CHAIR_RED], 4)
# --- Mercado Central coberto (Kiosk-7: corda, pá, comida e poções básicas)
MK = (98, 117, 111, 145)
for y in range(MK[1], MK[3] + 1):
    for x in range(MK[0], MK[2] + 1):
        ground(x, y, TEAL if (x + y) % 3 else MARBLE)
        inside.add((x, y, 7))
        ground(x, y, ROOF_GLASS, 6); inside.add((x, y, 6))
for (x, y) in ((MK[0], MK[1]), (MK[2], MK[1]), (MK[0], MK[3]), (MK[2], MK[3]), (MK[0], 131), (MK[2], 131)):
    put(x, y, COL_CYAN)
stalls((MK[0] + 2, MK[1] + 3, MK[2] - 2, 128), [CR_CYAN, CR_RED] + CRATES, lamp_every=5)
stalls((MK[0] + 2, 135, MK[2] - 2, MK[3] - 2), [CR_CYAN] + CRATES + MACHINES_SMALL, lamp_every=5)
landmark('Mercado Central (Kiosk-7: corda, pa, comida e pocoes)', 104, 131, 7, 'mercado de rua coberto')
sign(106, 116, 'Mercado Central - comida, ferramentas e pocoes basicas com o Kiosk-7.')
# --- Estação Central do metrô
st_c = named('Estacao Central do Metro - linhas para Kabuki, Sprawl e Chuva.', [(98, 104, 110, 113)], ('S', 104), Z,
             'metro sob o anel', floor=IRON, kind='metro', doors_more=[('E', 108)], lm='Estacao Central do Metro')
# saguão: máquinas de bilhete na parede norte, bancos de espera e o operador no meio do saguão (âncora explícita:
# a partir da porta, o mercado aberto ao sul fica tão perto quanto o saguão e o operador ia parar lá)
for x in (107, 108, 109):
    put(x, 105, MACHINES_SMALL[x % len(MACHINES_SMALL)])
for x in (98 + 1, 98 + 2):
    put(x, 111, CHAIR_RED)
NPC_ANCHOR['Bilheteria Central'] = (106, 109, 7)
# --- Corretora Kirin e Hotel Sense/Net (anexos corporativos)
kir = named('Corretora de Dados Kirin - compra e venda de informacao.', [(148, 104, 160, 117)], ('S', 155), Z,
            'Neuromancer / 2077: corporacoes', floor=TEAL, doors_more=[('W', 110)], floors=2)
furnish_shop(inner_box(kir), [CR_CYAN] + MACHINES_SMALL)
hot = named('Hotel Sense/Net - luxo para executivos.', [(98, 149, 109, 156)], ('N', 104), Z,
            'Neuromancer: Sense/Net', floor=TEAL, floors=3)
scatter(inner_box(hot), [COUNTER_DARK, CHAIR_RED, CR_CYAN], 5)
# --- Dojo Neon: treino com treinadores (fora da zona de proteção, cabines T-P-T)
dojo = named('Dojo Neon - treine suas habilidades com os bonecos de combate.', [(112, 150, 142, 166)], ('N', 129), Z,
             'Ghost in the Shell / 2077: dojos de rua', floor=HAZARD, kind='dojo', lm='Dojo Neon (treino)')
DOJO_TRAINERS = []
for x0 in range(114, 139, 4):          # cabine: boneco - jogador - boneco, separadas por balcões
    DOJO_TRAINERS.append((x0, 164)); DOJO_TRAINERS.append((x0 + 2, 164))
    for y in (162, 163, 164, 165):
        if x0 + 3 <= 141:
            put(x0 + 3, y, COUNTER_DARK)
    put(x0, 163, COUNTER_DARK); put(x0 + 2, 163, COUNTER_DARK)
keep_clear.update({(x, y, 7) for (x, y) in DOJO_TRAINERS})     # nada pode ser posto onde ficam os bonecos
for x in range(113, 142):
    if (x, 161, 7) not in keep_clear:
        ground(x, 161, GLOW)
for (x, y) in ((114, 152), (140, 152), (114, 159), (140, 159)):
    put(x, y, COL_RED)
for x in range(118, 140, 6):
    put(x, 155, R.choice(MACHINES_SMALL))

# --- largos de canto (fora do anel, nas quinas recortadas): entradas dos distritos
LARGO_CANAL = rect_pts(158, 74, 172, 94) - ROADS
plaza(LARGO_CANAL, MARBLE)
landmark('Largo do Canal (pontes para a Chuva)', 165, 84, 7, 'praca de chegada')
node('Largo do Canal', 165, 84)
LARGO_SPRAWL = rect_pts(70, 166, 98, 176) - ROADS
plaza(LARGO_SPRAWL, WALK)
landmark('Largo do Sprawl', 84, 171, 7, 'praca de chegada')
node('Largo do Sprawl', 84, 171)
LARGO_DOCA = rect_pts(160, 166, 176, 174) - ROADS
plaza(LARGO_DOCA, MARBLE)
node('Largo da Doca', 168, 170)

# ======================================================================= 4. MATRIX (noroeste): a simulação
# Grade perfeita de propósito (a simulação), mas cada quarteirão é um lugar do universo do filme, com objetos que
# contam a história dele. Chão preto com juntas verdes; as passarelas de pedestres têm o código correndo no eixo e
# uma coluna de código em cada cruzamento (o marco que orienta). Nada de lixo nem poça: a simulação é limpa.
Z = 'matrix'
MX0, MY0, MX1, MY1 = 7, 7, 99, 95


def _p(k, alt):
    return PIDS.get(k, alt)


MX_FLOOR = [_p('mx_piso_0', WHITE[0])] * 5 + [_p('mx_piso_1', WHITE[1])] * 2
MX_LINE = _p('mx_piso_1', GLASS[0])
MX_FLOW = _p('mx_fluxo', GLASS[1])
MX_MARK = _p('mx_piso_2', GLASS[2])
WHITE_FLOOR = _p('piso_branco', WHITE[0])
PILLAR = _p('coluna_codigo', CR_GREEN)
for y in range(MY0, MY1 + 1):
    for x in range(MX0, MX1 + 1):
        if (x, y) not in ROADS:
            ground(x, y, MX_FLOOR)
GX = [30, 53, 76]          # passarelas de pedestres (3 de largura), código correndo no eixo
GY = [29, 51, 73]
for gx in GX:
    plaza({(x, y) for y in range(MY0, MY1 + 1) for x in range(gx - 1, gx + 2)}, MX_LINE)
for gy in GY:
    plaza({(x, y) for x in range(MX0, MX1 + 1) for y in range(gy - 1, gy + 2)}, MX_LINE)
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
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            ground(gx + dx, gy + dy, MX_MARK)
        put(gx, gy, PILLAR)                       # marco no cruzamento: contorna-se pelas laterais
BX = [(9, 27), (33, 50), (56, 73), (79, 97)]
BY = [(9, 26), (32, 48), (54, 70), (76, 93)]


def office(ib, door_x=None):
    """cubículos: fileiras de mesas com monitor verde e a cadeira ao sul (a tela encara o sul)."""
    x0, y0, x1, y1 = ib
    for y in range(y0 + 1, y1 - 1, 3):
        for x in range(x0, x1 + 1, 2):
            if door_x is not None and abs(x - door_x) < 1:
                continue
            if free(x, y) and free(x, y + 1) and (x, y + 1, 7) not in keep_clear and (x, y, 7) not in keep_clear:
                put(x, y, _p('mesa_pc', COUNTER_GREEN))
                put(x, y + 1, _p('cadeira_pc', CHAIR_GREEN))


def twin_towers(x0, y0, x1, y1, floors, shift=(0, 0)):
    """o padrão repetido da simulação: duas torres iguais de escritórios por quarteirão."""
    mid = (x0 + x1) // 2
    out = []
    for (a, b_) in ((x0 + 1, mid - 1), (mid + 1, x1 - 1)):
        dx = (a + b_) // 2 + shift[0]
        bb = build([(a + shift[0], y0 + 1 + shift[1], b_ + shift[0], y1 - 1 + shift[1])], floor=GLASS, style='tess',
                   doors_=[('S', dx)], zone=Z, roof=ROOF_GLASS, floors=floors)
        if bb:
            office(inner_box(bb), dx)
            out.append(bb)
    return out


# (0,0) O Construto: a sala branca de carregamento — as duas poltronas, a mesinha, a TV antiga e as pílulas
b = named('O Construto - Pilula vermelha ou pilula azul? A escolha e sua.', [(10, 10, 26, 25)], ('S', 18), Z,
          'Matrix: o programa de carregamento', floor=WHITE_FLOOR, roof=ROOF_GLASS, floors=1, lamps=False)
put(18, 14, _p('poltrona_s', CHAIR_RED)); put(18, 16, _p('mesinha', COUNTER_GREEN)); put(18, 18, _p('poltrona_n', CHAIR_RED))
put(22, 14, _p('tv_antiga', CR_GREEN)); put(14, 16, _p('pilulas', CR_RED))
# (1,0) Saguão do Edifício: colunas de mármore em duas fileiras, detectores de metal na entrada, recepção
b = named('Saguao do Edificio - colunas de marmore e detectores de metal.', [(34, 10, 49, 25)], ('S', 41), Z,
          'Matrix: o tiroteio no saguao', floor=MARBLE, roof=ROOF_GLASS, floors=3)
for yy in (13, 16, 19):
    for xx in (37, 46):
        put(xx, yy, _p('coluna_lobby', COL_CYAN))
for xx in (40, 41, 42):
    put(xx, 22, _p('detector', LASER_H))
for xx in range(39, 44):
    put(xx, 12, COUNTER_DARK)
put(41, 11, _p('telefone_disco', MAILBOX))
# (2,0) Escritório de software: o cubículo do programador (fileiras de mesas com monitor verde)
b = named('Escritorio de Software - cubiculos e monitores verdes.', [(57, 10, 72, 25)], ('S', 64), Z,
          'Matrix: a vida dupla do programador', floor=GLASS, roof=ROOF_GLASS, floors=4)
office(inner_box(b), 64)
# (3,0) Toca do Coelho Branco (clube)
b = named('Toca do Coelho Branco - siga o coelho.', [(80, 10, 97, 25)], ('S', 88), Z, 'Matrix: siga o coelho branco',
          floor=GLASS, roof=ROOF_IRON, floors=2)
furnish_bar(inner_box(b), crystals=(CR_GREEN,))
# (0,1) Praça do Programa de Treino: a rua cheia de gente do treinamento — chafariz, a mulher de vermelho, bancos
PROG = rect_pts(9, 32, 27, 48)
plaza(PROG, MARBLE)
put(18, 40, _p('chafariz', COL_BLUE))
put(22, 37, _p('estatua_vermelho', COL_RED))
for (xx, yy) in ((13, 36), (13, 44), (23, 44)):
    put(xx, yy, _p('bench', STOOL))
for (xx, yy) in ((10, 33), (26, 33), (10, 47), (26, 47)):
    put(xx, yy, _p('planter', CR_GREEN))
landmark('Praca do Programa de Treino', 18, 43, 7, 'Matrix: a mulher de vermelho')
node('Praca do Programa de Treino', 18, 43)
sign(16, 46, 'Programa de treino: voce estava ouvindo ou olhando a mulher de vermelho?')
# (1,1) Bloco Corrompido: o quarteirão que não carregou — rasgos de piso corrompido e quatro colunas de código
BC = rect_pts(33, 32, 50, 48)
plaza(BC, MX_LINE)
for (x, y) in BC:
    t = (x - 33) - (y - 32)
    if abs(t - 1) <= 1 or (abs((x - 33) + (y - 32) - 24) <= 0 and 36 <= x <= 47):
        ground(x, y, _p('piso_glitch', GLASS[0]))
for (x, y) in ((36, 35), (47, 35), (36, 45), (47, 45)):
    put(x, y, PILLAR)
landmark('Bloco Corrompido (falha na simulacao)', 41, 47, 7, 'Matrix: deja vu / falha na Matrix')
node('Bloco Corrompido', 41, 40)
# (2,1) déjà vu: o mesmo prédio duas vezes, lado a lado, e o gato preto que passa duas vezes
for xx in (57, 66):
    bb = build([(xx, 35, xx + 7, 46)], floor=GLASS, style='tess', doors_=[('S', xx + 3)], zone=Z, roof=ROOF_GLASS, floors=3)
    if bb:
        put(xx + 2, 38, _p('mesa_pc', COUNTER_GREEN)); put(xx + 2, 39, _p('cadeira_pc', CHAIR_GREEN))
        put(xx + 5, 47, _p('gato_preto', CR_GREEN))
sign(62, 48, 'Deja vu: um gato preto passou duas vezes. Algo mudou na Matrix.')
# (3,1) Restaurante do Merovíngio: salão de mármore, mesas postas e o balcão
b = named('Restaurante do Merovingio - causa e efeito.', [(80, 33, 96, 47)], ('W', 40), Z, 'Matrix: o Merovingio',
          floor=MARBLE, roof=ROOF_GLASS, floors=2)
for yy in (37, 40, 43):
    for xx in (84, 88, 92):
        put(xx, yy, _p('mesa_restaurante', COUNTER_DARK))
for xx in range(83, 95):
    put(xx, 34, COUNTER_DARK)
# (0,2) Estação Limbo: a estação entre os mundos (o trem nunca para) — trilhos, borda tátil, bancos
b = named('Estacao Limbo - o trem entre os mundos.', [(10, 55, 26, 69)], ('E', 62), Z, 'Matrix: a estacao entre os mundos',
          floor=IRON, roof=ROOF_GLASS, floors=1)
for xx in range(11, 26):
    ground(xx, 56, _p('trilho_h', IRON[0])); ground(xx, 57, _p('trilho_h', IRON[0]))
    ground(xx, 58, _p('plataforma', HAZARD))
for xx in (13, 17, 21):
    put(xx, 63, _p('bench', STOOL))
put(24, 66, _p('telefone_disco', MAILBOX))
# (1,2) Backdoors: a camada escondida do código, corredores brancos de portas que o Chaveiro e os programas exilados
# usam como atalho. Térreo = saguão branco cheio de portas; z6, z5, z4 = labirintos com escadas que ligam REGIÕES
# diferentes de cada andar (o corte alterna: vertical, horizontal, vertical), então o caminho sobe e desce. Algumas
# escadas levam a regiões sem saída. No z4 uma passarela branca atravessa a rua até o Corredor do Chaveiro.
BD_RECT = (34, 55, 48, 69)
BD_CX = list(range(35, 48, 2))          # colunas das células (corredores) 35..47
BD_CY = list(range(56, 69, 2))          # linhas das células 56..68
BD_REGION = {6: lambda i, j: 'L' if i <= 3 else 'R', 5: lambda i, j: 'T' if j <= 3 else 'B',
             4: lambda i, j: 'L' if i <= 2 else 'R'}
BD_EXIT = (6, 3)                          # célula do z4 que sai para a passarela (x 47, y 62 -> parede leste x 48)
WALL_BD = 'branco' if 'branco' in STYLES else 'tess'


def _bd_medge(x, y, z, side):
    k = key(x, y, z)
    edges.setdefault(k, set()).add(side)
    styles.setdefault(k, WALL_BD)


def backdoors():
    rnd = random.Random(1999)
    b = named('Backdoors - as portas dos fundos da Matrix.', [BD_RECT], ('S', 41), Z, 'Matrix: os corredores escondidos',
              floor=WHITE_FLOOR, roof=ROOF_GLASS, floors=4, kind='backdoors', lamps=False,
              sign_text='Backdoors: as portas dos fundos da Matrix. Nem toda porta leva a algum lugar.')
    b['roof'] = None              # camada fechada do código: sem saída para o telhado (os 4 andares têm acesso)
    for z in (6, 5, 4):
        for (x, y) in b['inner'] | b['walls']:
            ground(x, y, WHITE_FLOOR, z)
    cells = [(i, j) for i in range(7) for j in range(7)]
    # escadas: (andar de baixo, região embaixo, região em cima). O térreo é o saguão (sem região).
    plan = [(7, None, 'L'), (6, 'L', 'T'), (5, 'T', 'R'),          # caminho: saguão -> z6 L -> z5 T -> z4 R -> passarela
            (6, 'L', 'B'), (6, 'R', 'B'), (5, 'B', 'L')]           # desvios: z5 B liga z6 L ao z6 R e sobe ao z4 L (sem saída)
    leaves = {6: {}, 5: {}, 4: {}}                                  # célula -> única passagem ('N' chegada, 'S' escada)
    stairs_at = []
    for (zl, rl, ru) in plan:
        zu = zl - 1
        cands = []
        for (i, j) in cells:
            if not (1 <= j <= 5):
                continue
            if zl != 7 and not (BD_REGION[zl](i, j) == rl == BD_REGION[zl](i, j + 1)):
                continue
            if not (BD_REGION[zu](i, j) == ru == BD_REGION[zu](i, j - 1)):
                continue
            if (i, j) in leaves[zu] or (i, j - 1) in leaves[zu] or (zu == 4 and (i, j) in (BD_EXIT, (BD_EXIT[0], BD_EXIT[1] - 1))):
                continue
            if zl != 7 and ((i, j) in leaves[zl] or (i, j + 1) in leaves[zl]):
                continue
            cands.append((i, j))
        assert cands, ('backdoors: sem lugar para a escada', zl, rl, ru)
        i, j = rnd.choice(cands)
        leaves[zu][(i, j)] = 'N'
        if zl != 7:
            leaves[zl][(i, j)] = 'S'
        stairs_at.append((BD_CX[i], BD_CY[j], zl))
    step = {'N': (0, -1), 'S': (0, 1), 'E': (1, 0), 'W': (-1, 0)}
    for z in (6, 5, 4):
        reg = BD_REGION[z]
        lv = leaves[z]
        open_ = set()                                          # passagens: frozenset({c1, c2})
        for r in set(reg(i, j) for (i, j) in cells):
            free_c = [c for c in cells if reg(*c) == r and c not in lv]
            start = rnd.choice(free_c)
            seen = {start}; st = [start]
            while st:                                            # labirinto perfeito (DFS) dentro da região
                c = st[-1]
                nb = [(c[0] + dx, c[1] + dy) for dx, dy in step.values()]
                nb = [n for n in nb if n in cells and reg(*n) == r and n not in lv and n not in seen]
                if not nb:
                    st.pop(); continue
                n = rnd.choice(nb)
                open_.add(frozenset((c, n))); seen.add(n); st.append(n)
            assert len(seen) == len(free_c), ('regiao partida', z, r)
        for c, d in lv.items():                                   # folhas: só a passagem exigida
            n = (c[0] + step[d][0], c[1] + step[d][1])
            assert n in cells and reg(*n) == reg(*c) and n not in lv, ('folha sem vizinho', z, c, d)
            open_.add(frozenset((c, n)))
        no_door = set()
        for (sx, sy, zl) in stairs_at:
            if zl == z + 1:
                no_door.add((sx, sy - 1))                           # chegada da escada de baixo
            if zl == z:
                no_door.add((sx, sy + 1))                           # saída do buraco
        for (i, j) in cells:
            x, y = BD_CX[i], BD_CY[j]
            if i < 6:                                                # parede vertical entre (i,j) e (i+1,j): tile (x+1, y)
                wx = x + 1
                if frozenset(((i, j), (i + 1, j))) in open_:
                    if (wx, y) not in no_door and rnd.random() < 0.3:
                        _bd_medge(wx, y - 1, z, 'W'); _bd_medge(wx, y, z, 'W')
                        doors[key(wx, y, z)] = 'W'
                        keep_clear.update({(wx - 1, y, z), (wx + 1, y, z)})
                else:
                    _bd_medge(wx, y - 1, z, 'W'); _bd_medge(wx, y, z, 'W')
                    if rnd.random() < 0.3:
                        put(wx, y, PIDS.get('porta_backdoor_v%d' % (rnd.random() < 0.3), SIGN[0]), z)
            if j < 6:                                                # parede horizontal entre (i,j) e (i,j+1): tile (x, y+1)
                wy = y + 1
                if frozenset(((i, j), (i, j + 1))) in open_:
                    if (x, wy) not in no_door and rnd.random() < 0.3:
                        _bd_medge(x - 1, wy, z, 'N'); _bd_medge(x, wy, z, 'N')
                        doors[key(x, wy, z)] = 'N'
                        keep_clear.update({(x, wy - 1, z), (x, wy + 1, z)})
                else:
                    _bd_medge(x - 1, wy, z, 'N'); _bd_medge(x, wy, z, 'N')
                    if rnd.random() < 0.5:
                        put(x, wy, PIDS.get('porta_backdoor_h%d' % (rnd.random() < 0.3), SIGN[0]), z)
    for (sx, sy, zl) in stairs_at:
        stairs(sx, sy, zl)
    # saguão do térreo: portas falsas nas paredes norte e oeste (o corredor das mil portas começa aqui)
    for x in range(35, 48):
        if x % 2 == 1:
            put(x, 55, PIDS.get('porta_backdoor_h%d' % (x % 3 == 0), SIGN[0]))
    for y in range(57, 68, 2):
        put(34, y, PIDS.get('porta_backdoor_v%d' % (y % 3 == 0), SIGN[0]))
    sign(43, 66, 'Cada porta leva a um lugar. Suba: o caminho sobe e desce. A saida e uma ponte branca.')
    landmark('Backdoors (labirinto de portas e escadas)', 41, 64, 7, 'Matrix Reloaded: as backdoors')
    return b


def backdoor_bridge(km):
    """passarela fechada branca no z4, da saída do labirinto (parede leste x 48) ao Corredor do Chaveiro (x 57)."""
    y = BD_CY[BD_EXIT[1]]
    x0, x1 = BD_RECT[2], km['bbox'][0]
    for x in range(x0, x1 + 1):
        for yy in (y - 1, y, y + 1):
            ground(x, yy, WHITE_FLOOR, 4)
            inside.add((x, yy, 4))
            ground(x, yy, LAJE_MX, 3)
            inside.add((x, yy, 3))
    for x in range(x0, x1):
        _bd_medge(x, y - 1, 4, 'N')
        _bd_medge(x, y + 1, 4, 'N')
    for wx in (x0, x1):                       # abre as paredes laterais dos dois prédios na altura da passarela
        for yy in (y - 1, y):
            k = key(wx, yy, 4)
            if k in edges:
                edges[k].discard('W')
                if not edges[k]:
                    del edges[k]
    for x in range(x0 + 1, x1, 2):
        put(x, y - 1, PIDS.get('porta_backdoor_h0', SIGN[0]), 4)
    landmark('Ponte das Backdoors (z4)', (x0 + x1) // 2, y, 4, 'atalho para o Chaveiro')


BD = backdoors()
# (2,2) Corredor do Chaveiro: a parede norte inteira de portas e painéis de chaves, a bancada do Chaveiro
b = named('Corredor do Chaveiro - mil portas, uma chave.', [(57, 55, 72, 69)], ('S', 64), Z, 'Matrix: o Chaveiro',
          floor=IRON, roof=ROOF_GLASS, floors=4, kind='chaveiro')
for xx in range(58, 72):
    put(xx, 55, _p('chaves', SIGN[0]) if xx % 3 == 1 else _p('porta_chaveiro', SIGN[0]))
for xx in range(61, 68):
    put(xx, 61, COUNTER_DARK)
put(64, 60, _p('cadeira_pc', CHAIR_GREEN))
backdoor_bridge(b)            # a saída das Backdoors chega aqui pelo z4
# (3,2) Sala do Arquiteto: paredes de monitores e uma poltrona virada para elas
b = named('Sala do Arquiteto - todas as escolhas, em todas as telas.', [(80, 55, 96, 69)], ('W', 62), Z, 'Matrix: o Arquiteto',
          floor=WHITE_FLOOR, roof=ROOF_GLASS, floors=3)
for yy in (56, 59):
    for xx in range(82, 95):
        if yy == 56 or xx not in (88,):
            put(xx, yy, _p('parede_monitores', CR_GREEN))
put(88, 64, _p('poltrona_n', CHAIR_RED))
# (0,3) Cozinha da Oráculo: num apartamento comum — fogão, balcão com biscoitos, mesa, a colher na sala de espera
b = named('Cozinha da Oraculo - aceita um biscoito?', [(10, 77, 26, 92)], ('N', 18), Z, 'Matrix: a Oraculo',
          floor=WHITE, floors=3, roof=ROOF_IRON, sign_text='Temet Nosce - conhece-te a ti mesmo.')
ib = inner_box(b)
put(ib[0] + 1, ib[3], _p('fogao', COUNTER_DARK))
for x in range(ib[0] + 2, ib[0] + 7):
    put(x, ib[3], COUNTER_GREEN)
put(ib[0] + 4, ib[3], _p('biscoitos', CR_GREEN))
put(ib[0] + 4, ib[3] - 4, COUNTER_DARK)
put(ib[0] + 3, ib[3] - 4, CHAIR_GREEN); put(ib[0] + 5, ib[3] - 4, CHAIR_GREEN)
put(ib[2] - 2, ib[1] + 3, _p('colher', CR_GREEN))
for x in (ib[2] - 4, ib[2] - 3, ib[2] - 2):
    put(x, ib[1] + 6, CHAIR_GREEN)
# (1,3) Usina de Cápsulas: o deserto do real — fileiras de casulos com o líquido rosa
b = named('Usina de Capsulas - o deserto do real.', [(34, 77, 49, 92)], ('N', 41), Z, 'Matrix: os campos de capsulas',
          floor=IRON, roof=ROOF_IRON, floors=2)
ib = inner_box(b)
for yy in range(ib[1] + 3, ib[3], 3):
    for xx in range(ib[0] + 1, ib[2], 2):
        if xx != 41 and free(xx, yy):
            put(xx, yy, _p('capsula', CR_RED))
# (2,3) Château do Merovíngio: o salão da luta da escadaria. Três andares com galerias abertas em volta de um vão
# (do z5 e do z6 se vê o salão lá embaixo), escadarias simétricas, estátuas, armaduras, painéis de armas antigas,
# lareiras e a passadeira vermelha da porta até as escadas.
def chateau():
    b = named('Chateau do Merovingio - a escadaria.', [(57, 77, 72, 92)], ('N', 64), Z, 'Matrix Reloaded: a luta da escadaria',
              floor=MARBLE, roof=ROOF_GLASS, floors=3, kind='chateau', lamps=False,
              sign_text='Chateau do Merovingio. Causa e efeito: nao ha como escapar dele.')
    rx0, ry0, rx1, ry1 = 60, 80, 68, 88                      # contorno da balaustrada; vão = (61..67, 81..87)
    for z in (6, 5):
        for (x, y) in b['inner'] | b['walls']:
            ground(x, y, MARBLE, z)
        for y in range(ry0 + 1, ry1):
            for x in range(rx0 + 1, rx1):
                tiles.pop(key(x, y, z), None)                 # o vão: sem piso, vê-se o andar de baixo
        if 'balaustre' in STYLES:
            for x in range(rx0, rx1):
                edge(x, ry0, z, 'N', 'balaustre'); edge(x, ry1, z, 'N', 'balaustre')
            for y in range(ry0, ry1):
                edge(rx0, y, z, 'W', 'balaustre'); edge(rx1, y, z, 'W', 'balaustre')
    # escadarias: duas do salão para a galeria (lado sul) e duas da galeria para o z5 (lado norte, nas laterais)
    for (x, y, z) in ((61, 90, 7), (67, 90, 7), (59, 79, 6), (70, 79, 6)):
        stairs(x, y, z)
    # salão (z7): passadeira, colunas sob a balaustrada, estátuas, armaduras, lareiras, armas na parede norte
    for y in range(78, 89):
        ground(64, y, _p('tapete_v', MARBLE[0]))
    for x in range(61, 68):
        ground(x, 89, _p('tapete_h', MARBLE[0]))
    for (x, y) in ((60, 80), (68, 80), (60, 84), (68, 84), (60, 88), (68, 88)):
        put(x, y, _p('coluna_lobby', COL_CYAN))
    for (x, y, it) in ((58, 79, 'estatua_marmore'), (71, 79, 'estatua_marmore'), (58, 86, 'estatua_lanca'),
                       (71, 86, 'estatua_lanca'), (58, 82, 'armadura'), (58, 84, 'armadura'), (71, 82, 'armadura'),
                       (71, 84, 'armadura'), (61, 78, 'lareira'), (67, 78, 'lareira')):
        if free(x, y):
            put(x, y, _p(it, COL_RED))
    for x in list(range(59, 63)) + list(range(66, 71)):
        put(x, 77, _p('armas_antigas', SIGN[0]))
    # galeria (z6): estátuas nos cantos e armaduras ao longo das paredes, armas na parede
    for (x, y, it) in ((58, 78, 'estatua_lanca'), (71, 78, 'estatua_lanca'), (58, 91, 'estatua_marmore'),
                       (71, 91, 'estatua_marmore'), (58, 83, 'armadura'), (58, 86, 'armadura'), (71, 83, 'armadura'),
                       (71, 86, 'armadura'), (64, 91, 'armadura')):
        if free(x, y, 6):
            put(x, y, _p(it, COL_RED), 6)
    for x in range(61, 68):
        put(x, 77, _p('armas_antigas', SIGN[0]), 6)
    # z5: o gabinete do Merovíngio sobre o vão — poltronas, mesa posta, lareira, armas
    for (x, y, it) in ((64, 78, 'lareira'), (62, 90, 'mesa_restaurante'), (66, 90, 'mesa_restaurante'),
                       (62, 89, 'poltrona_s'), (66, 89, 'poltrona_s'), (58, 85, 'estatua_marmore'), (71, 85, 'estatua_marmore'),
                       (58, 88, 'armadura'), (71, 88, 'armadura')):
        if free(x, y, 5):
            put(x, y, _p(it, COL_RED), 5)
    for x in list(range(59, 63)) + list(range(66, 71)):
        put(x, 77, _p('armas_antigas', SIGN[0]), 5)
    landmark('Escadaria do Chateau', 64, 89, 7, 'Matrix Reloaded: Chateau Showdown')
    return b


CHATEAU = chateau()
# (3,3) Doca do Nabucodonosor -> hangar subterrâneo
b = named('Doca do Nabucodonosor - hangar subterraneo.', [(79, 76, 92, 87)], ('W', 82), Z, 'Matrix: a nave Nabucodonosor',
          floor=IRON, roof=ROOF_IRON, floors=1)
ib = inner_box(b)
sx, sy = ib[0] + 3, ib[1] + 3
hole_down(sx, sy, 7)
dock = room(ib[0] - 1, ib[1] - 1, ib[2] + 1, ib[3] + 1, z=8, floor=IRON, all_ground=True, lamps=False)
factory(dock)
landmark('Hangar do Nabucodonosor (subsolo)', sx, sy + 1, 8, 'Matrix: hovercraft (reservado para sprite novo)')
# Largo do Código: a entrada da Matrix pelo núcleo, entre duas colunas de código
LARGO_COD = (rect_pts(79, 89, 97, 93) | rect_pts(94, 76, 97, 93)) - ROADS
plaza(LARGO_COD, MX_LINE)
for (x, y) in ((85, 91), (91, 91)):
    put(x, y, PILLAR)
landmark('Largo do Codigo', 88, 91, 7, 'entrada da Matrix pelo nucleo')
node('Largo do Codigo', 88, 91)
# telefones (as saídas) nas quinas dos cruzamentos nomeados e no Bloco Corrompido
PHONE_SPOTS = [(gx + 2, gy - 2) for (gx, gy) in ((30, 29), (76, 29), (30, 73), (76, 73))] + [(41, 41)]
for (nm, gx, gy) in (('Cruzamento Norte da Matrix', 76, 29), ('Cruzamento Oeste da Matrix', 30, 73), ('Cruzamento Sul da Matrix', 76, 73)):
    node(nm, gx, gy)

# ======================================================================= 5. CHIBA (norte): quadras densas, Rua dos Decks e o beco Nin-Sei
Z = 'chiba'
QUAY_W = set()
for (x, y) in list(WATERS):
    if 0 <= y < 150 and x < 200:
        for dx in (-1, -2):
            p = (x + dx, y)
            if p not in WATERS and p not in ROADS and gnd(*p) is not None and 105 < p[0] < 200:
                QUAY_W.add(p)
plaza(QUAY_W, WALK)
# lojas com nome primeiro (âncoras dos NPCs), depois o miolo
ono = named('Ono-Sanda Decks - consoles para entrar na matriz.', [(107, 32, 123, 41)], ('S', 115), Z,
            'Neuromancer: deck Ono-Sendai', floor=TEAL, floors=2, doors_more=[('N', 115)])
furnish_shop(inner_box(ono), MACHINES_SMALL)
waje = named('Clinica Clandestina do Dr. Waje - implantes sem perguntas.', [(107, 51, 123, 61)], ('N', 115), Z,
             'Neuromancer: clinicas negras de Chiba', floor=IRON, floors=2, doors_more=[('S', 115)])   # porta dos fundos no beco
furnish_clinic(inner_box(waje))
cap = named('Hotel-Capsula Ceu de TV - capsulas por noite.', [(135, 9, 156, 24)], ('S', 145), Z,
            'Neuromancer: hotel caixao de Chiba', floor=IRON, floors=3)
CAPS = [135, 140, 145, 150, 156]            # cápsulas encostadas na parede norte (paredes compartilhadas)
for a, b_ in zip(CAPS, CAPS[1:]):
    room(a, 9, b_, 15, floor=IRON, door=[('S', a + 2)], lamps=False)
    put(a + 2, 10, BED_HEAD); put(a + 2, 11, BED_FOOT)
chatsu = named('Bar Chatsu - so para cowboys do console.', [(161, 13, 179, 24)], ('S', 170), Z, 'Neuromancer: Chatsubo',
               floor=IRON, floors=2)
furnish_bar(inner_box(chatsu), crystals=(CR_CYAN, CR_BLUE))
# o beco Nin-Sei: rua de pedestre estreita, com um "cotovelo", que se abre num largo à beira do canal
NINSEI = band([(134, 31), (158, 31), (158, 27), (196, 27)], 3)
plaza(NINSEI, WALK)
LARGO_NS = rect_pts(186, 21, 199, 34) - WATERS
plaza(LARGO_NS, MARBLE)
footbridge(band([(199, 27), (209, 27)], 3))
landmark('Rua Nin-Sei (camelos noturnos)', 150, 31, 7, 'Neuromancer: Ninsei, Chiba City')
sign(152, 33, 'Rua Nin-Sei - o ceu tinha a cor de uma TV fora do ar.')
landmark('Largo Nin-Sei (ponte para a Chuva)', 192, 27, 7, 'praca a beira do canal')
node('Largo Nin-Sei', 192, 27)
for x in range(136, 156, 5):
    for y in (29, 33):
        if free(x, y) and free(x + 1, y):
            put(x, y, COUNTER_DARK)
            yy = y - 1 if y == 29 else y + 1
            if free(x, yy):
                put(x, yy, R.choice([CR_CYAN, CR_RED] + CRATES))
footbridge(band([(181, 62), (190, 62)], 3))
# Chiba oeste: fileiras de costas com um beco no meio (x=115)
for (ya, yb) in ((9, 40), (52, 84)):
    frontage_col(ya, yb, 107, 'W', (6, 10), (7, 7), gap=(1, 1), setback=(0, 0), rnd=R, zone=Z,
                 floor_pal=(IRON, TEAL), shapes=('rect', 'rect', 'L'), floors_p=((1, 0.3), (2, 0.45), (3, 0.25)))
    frontage_col(ya, yb, 123, 'E', (6, 10), (7, 7), gap=(1, 1), setback=(0, 0), rnd=R, zone=Z,
                 floor_pal=(IRON, TEAL), shapes=('rect', 'rect', 'L'), floors_p=((1, 0.3), (2, 0.45), (3, 0.25)))
# Chiba leste: miolo denso, prédios pequenos e vielas de 1-2 tiles
LARGO_DECKS = rect_pts(133, 42, 142, 50)            # largo na saída da Rua dos Decks, do outro lado do eixo norte
plaza(LARGO_DECKS, MARBLE)
node('Largo dos Decks', 137, 46)
WEST_OF_CANAL = {(x, y) for y in range(0, 100) for x in range(100, 215) if x < canal_x(y) - 2}
fill_zone((133, 7, 208, 59), Z, sizes=((6, 12), (6, 11)), gap=1, floor_pal=(IRON, TEAL),
          floors_p=((1, 0.3), (2, 0.45), (3, 0.25)), mask=WEST_OF_CANAL)
fill_zone((133, 64, 176, 86), Z, sizes=((6, 11), (6, 9)), gap=1, floor_pal=(IRON, TEAL),
          floors_p=((1, 0.35), (2, 0.4), (3, 0.25)), mask=WEST_OF_CANAL)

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
plaza(QUAY_E, WALK)
for bx in (192, 207):
    footbridge(band([(bx, 80), (bx, 88)], 3))
for by in (77, 92):                                  # Largo do Canal -> Chuva (antes e depois da bifurcação)
    footbridge(band([(172, by), (182, by)], 3))
# Pirâmide Tyrus (3 andares, recuos) com o largo da frente
PX0, PY0, PX1, PY1 = 189, 89, 219, 107
pyr = named('Piramide Tyrus - mais humano que o humano.', [(PX0, PY0, PX1, PY1)], ('S', 204), Z,
            'Blade Runner: Tyrell Corporation', floor=MARBLE, roof=None, kind='landmark', lm='Piramide Tyrus (3 andares)')
for z, s in ((6, 3), (5, 6)):
    room(PX0 + s, PY0 + s, PX1 - s, PY1 - s, z=z, floor=MARBLE, all_ground=True)
fill(PX0 + 8, PY0 + 8, PX1 - 8, PY1 - 8, MARBLE, z=4)
stairs(PX0 + 6, PY0 + 7, 7)
stairs(PX1 - 9, PY0 + 10, 6)
stairs(PX0 + 9, PY0 + 9, 5)                          # para o topo (z4): vista da cidade
put(204, PY0 + 10, R.choice(BIG_BLUE), 5)
put(206, PY0 + 9, CHAIR_RED, 5)
put(204, PY0 + 9, COL_BLUE, 4)
landmark('Topo da Piramide Tyrus', 203, PY0 + 9, 4, 'Blade Runner: o escritorio de Tyrell')
for (x, y) in ((PX0 + 2, PY0 + 2), (PX1 - 3, PY0 + 2)):
    put(x, y, COL_BLUE)
# saguão da pirâmide: colunata, recepção e telões (o térreo não pode parecer um galpão vazio)
for x in range(PX0 + 4, PX1 - 2, 5):
    for y in (PY0 + 4, PY1 - 4):
        if free(x, y) and (x, y + 1, 7) not in keep_clear:
            put(x, y, COL_BLUE)
for x in range(198, 211):
    if x != 204:
        put(x, PY0 + 12, COUNTER_DARK)
for (x, y) in ((200, PY0 + 11), (208, PY0 + 11)):
    put(x, y, CHAIR_RED)
for (x, y) in ((PX0 + 3, PY0 + 9), (PX1 - 3, PY0 + 9), (198, PY0 + 2), (210, PY0 + 2)):
    if free(x, y):
        put(x, y, R.choice(BIG_BLUE))
scatter((PX0 + 12, PY0 + 2, PX1 - 12, PY0 + 6), [CR_BLUE, MACHINES_SMALL[2]], 4)
PRACA_CHUVA = rect_pts(192, 108, 216, 112) - ROADS
plaza(PRACA_CHUVA, MARBLE)
node('Praca da Piramide', 204, 110)
landmark('Praca da Piramide', 200, 110, 7, 'Blade Runner: a chuva sob a piramide')
# leste da rua dos canais: delegacia, bar, mercado coberto dos animoides
gaff = named('Delegacia dos Cacadores - aposentamos replicantes.', [(231, 9, 250, 27)], ('W', 18), Z, 'Blade Runner: os blade runners',
             floor=IRON, floors=3)
ib = inner_box(gaff)
for cx_ in range(ib[0] + 1, ib[2] - 2, 4):
    for y in range(ib[1] + 1, ib[1] + 4):
        put(cx_ + 3, y, LASER_V)
    put(cx_ + 1, ib[1] + 1, BED_HEAD); put(cx_ + 1, ib[1] + 2, BED_FOOT)
scatter((ib[0], ib[3] - 2, ib[2], ib[3]), [COUNTER_DARK], 4)
taffy = named('Bar do Taffy - shows toda noite.', [(231, 31, 250, 45)], ('W', 38), Z, 'Blade Runner: Taffey Lewis bar',
              floor=MARBLE, floors=2)
furnish_bar(inner_box(taffy), crystals=(CR_BLUE,))
ANIMOIDES = rect_pts(231, 50, 250, 66)
for (x, y) in ANIMOIDES:
    ground(x, y, MARBLE if (x + y) % 2 else IRON)
    inside.add((x, y, 7)); reserved.add((x, y))
    ground(x, y, ROOF_IRON, 6); inside.add((x, y, 6))
stalls((233, 53, 248, 64), CRATES + [CR_BLUE], lamp_every=5)
for (x, y) in ((231, 50), (250, 50), (231, 66), (250, 66)):
    put(x, y, COL_BLUE)
landmark('Rua dos Animoides (mercado coberto)', 231, 58, 7, 'Blade Runner: Animoid Row')
sign(229, 60, 'Rua dos Animoides - criaturas sinteticas a venda.')
# Lámen do Dragão Branco: balcão aberto na esquina do canal com a avenida leste (chove sempre)
LX, LY = 182, 109
for x in range(LX, LX + 8):
    put(x, LY, COUNTER_DARK)
    put(x, LY + 1, STOOL)
for (x, y) in ((LX - 1, LY), (LX + 8, LY)):
    put(x, y, STREET_LAMP)
for x in range(LX - 2, LX + 11):
    for y in range(LY - 3, LY + 3):
        inside.add((x, y, 7))
        reserved.add((x, y))
for x in range(LX, LX + 10):                        # toldo: o andar de cima aparece deslocado (cima-esquerda)
    for y in (LY + 1, LY + 2):
        ground(x, y, ROOF_IRON, 6)
        inside.add((x, y, 6))
sign(LX - 1, LY - 1, 'Lamen do Dragao Branco - quatro? nao, dois, dois e lamen.')
landmark('Lamen do Dragao Branco', LX + 3, LY - 2, 7, 'Blade Runner: o balcao de lamen na chuva')
CST = (238, 113)                                    # escada da Estação Chuva (antes do enchimento)
reserve(rect_pts(CST[0] - 2, CST[1] - 2, CST[0] + 2, CST[1] + 1))
LARGO_PONTES = rect_pts(194, 72, 205, 78) - WATERS   # entre as duas pontes do canal-ramal
plaza(LARGO_PONTES, MARBLE)
node('Largo das Pontes', 200, 75)
PRACA_CHUVA_E = rect_pts(231, 70, 250, 76)          # praça encharcada no fim da rua dos canais
plaza(PRACA_CHUVA_E, MARBLE)
node('Praca da Chuva', 240, 73)
landmark('Praca da Chuva', 240, 73, 7, 'Blade Runner: chuva sem fim')
EAST_OF_CANAL = {(x, y) for y in range(0, 125) for x in range(170, N) if x > canal_x(y) + 2}
fill_zone((178, 7, 222, 81), Z, sizes=((7, 12), (7, 11)), gap=2, floor_pal=(IRON, MARBLE),
          floors_p=((1, 0.25), (2, 0.45), (3, 0.3)), mask=EAST_OF_CANAL)
fill_zone((180, 86, 222, 113), Z, sizes=((6, 9), (6, 10)), gap=1, floor_pal=(IRON, MARBLE),
          floors_p=((2, 0.6), (3, 0.4)), mask=EAST_OF_CANAL)
fill_zone((229, 7, 252, 113), Z, sizes=((7, 12), (7, 11)), gap=2, floor_pal=(IRON, MARBLE),
          floors_p=((2, 0.6), (3, 0.4)))
RAIN_BOX = (178, 2, 252, 114)

# ======================================================================= 7. CIDADE MURADA KAU-LUNG (leste): labirinto + rota pelos telhados
Z = 'murada'
WX0, WY0, WX1, WY1 = 194, 124, 246, 166
GATES_M = {'N': range(219, 222), 'S': range(219, 222), 'W': range(144, 147)}
for x in range(WX0, WX1):
    if x not in GATES_M['N']:
        edge(x, WY0, 7, 'N', 'iron')
    if x not in GATES_M['S']:
        edge(x, WY1, 7, 'N', 'iron')
for y in range(WY0, WY1):
    if y not in GATES_M['W']:
        edge(WX0, y, 7, 'W', 'iron')
    edge(WX1, y, 7, 'W', 'iron')
reserve(ring_of(rect_pts(WX0, WY0, WX1, WY1)), 1)
for x in GATES_M['N']:
    reserve({(x, y) for y in range(WY0 - 2, WY0 + 4)})
for x in GATES_M['S']:
    reserve({(x, y) for y in range(WY1 - 3, WY1 + 2)})
for y in GATES_M['W']:
    reserve({(x, y) for x in range(WX0 - 2, WX0 + 4)})
for (x, y) in ((218, WY0 - 1), (222, WY0 - 1), (218, WY1 + 1), (222, WY1 + 1), (WX0 - 1, 143), (WX0 - 1, 147)):
    put(x, y, COL_RED)
for y in range(WY0 + 1, WY1):
    for x in range(WX0 + 1, WX1):
        ground(x, y, IRON if (x * 3 + y) % 5 else WASTE)
footbridge(band([(181, 145), (193, 145)], 3), g=GRATE)       # portão oeste -> cais do núcleo
# eixo de becos que liga os três portões à praça do poço (o labirinto tem um fio condutor)
SPINE = band([(220, WY0 + 1), (220, 139)], 3) | band([(WX0 + 1, 145), (214, 145)], 3) | band([(220, 150), (220, WY1 - 1)], 3)
plaza(SPINE, WALK)
POCO = rect_pts(214, 139, 226, 150)
plaza(POCO, WALK)
water(rect_pts(219, 143, 221, 145))
for (x, y) in ((216, 141), (224, 141), (216, 148), (224, 148)):
    put(x, y, R.choice(RUBBISH + [CR_RED]))
node('Praca do Poco', 220, 145)
landmark('Cidade Murada Kau-Lung (portao norte)', 220, WY0 - 1, 7, 'Ghost in the Shell / Kowloon Walled City')
sign(224, WY0 - 2, 'Cidade Murada Kau-Lung - cuidado nos becos. Dizem que alguem vive nos telhados.')
landmark('Praca do Poco (Cidade Murada)', 220, 147, 7, 'Kowloon: o patio do poco')
# Seção 6: posto policial fortificado no canto nordeste
sec6 = named('Secao 6 - seguranca publica.', [(232, 126, 244, 136)], ('S', 238), Z, 'Ghost in the Shell: Secao 9',
             floor=IRON, style='iron', floors=2, roof=ROOF_IRON)
scatter(inner_box(sec6), [COUNTER_DARK, MACHINES_SMALL[0]], 4)
# rota pelos telhados (z6): três prédios baixos ligados por pranchas sobre os becos, escada num beco
ROOF_RT = [(197, 152, 206, 159), (209, 154, 216, 161), (219, 152, 230, 161)]
for (a, b_, c, d) in ROOF_RT:
    bb = build([(a, b_, c, d)], floor=IRON, style='iron', doors_=[('N', (a + c) // 2)], zone=Z, roof=ROOF_TAR, floors=1,
               roof_props=[VENT_GRILLE[0], BARRELS[0]])
    assert bb, 'telhado'
for (xa, xb, y) in ((207, 208, 156), (217, 218, 157)):
    for x in range(xa, xb + 1):
        ground(x, y, GRATE, 6)
        inside.add((x, y, 6))
for (x, y) in rect_pts(200, 160, 202, 161):      # andaime de grade colado no telhado do 1o prédio
    ground(x, y, GRATE, 6)
    inside.add((x, y, 6))
stairs(201, 161, 7)              # do beco ao sul do 1o prédio, sobe para o andaime em (201,160,z6)
reserve(rect_pts(199, 160, 203, 163))
landmark('Telhados da Cidade Murada (andar de cima)', 201, 158, 6, 'Kowloon: os telhados')
landmark('Ninho do Corvo (segredo nos telhados)', 228, 156, 6, 'segredo')
for (x, y) in ((223, 154), (226, 159)):
    put(x, y, R.choice([CR_RED] + BARRELS), 6)
fill_zone((WX0 + 2, WY0 + 2, WX1 - 2, WY1 - 2), Z, sizes=((4, 8), (4, 7)), gap=1, style='iron', roof=ROOF_TAR,
          floor_pal=(IRON, TEAL), floors_p=((1, 0.2), (2, 0.45), (3, 0.35)), deco=RUBBISH + CRATES + [CR_RED],
          shapes=('rect', 'rect', 'L', 'notch'))

# ======================================================================= 8. KABUKI (oeste): a rua principal comercial
Z = 'kabuki'
posvida = named('Bar Pos-Vida - onde as lendas bebem.', [(28, 103, 52, 120)], ('S', 40), Z, 'Cyberpunk 2077: Afterlife',
                floor=IRON, floors=2)
ib = inner_box(posvida)
furnish_bar(ib, crystals=(CR_RED, CR_CYAN))
fill(ib[0], ib[3] - 1, ib[2], ib[3], TEAL)
vik = named('Clinica do Doc Vik - ripperdoc de confianca.', [(56, 103, 70, 120)], ('S', 63), Z, 'Cyberpunk 2077: ripperdoc',
            floor=TEAL, floors=2)
furnish_clinic(inner_box(vik))
cour = named('Couraca Neon - blindagens e escudos.', [(74, 103, 86, 120)], ('S', 80), Z, 'Cyberpunk 2077: lojas de equipamento',
             floor=IRON, floors=2)
furnish_shop(inner_box(cour), [CRATES[0], MACHINES_SMALL[0]])
PRACA_KB = rect_pts(9, 108, 24, 120)
plaza(PRACA_KB, MARBLE)
landmark('Praca do Kabuki', 16, 114, 7, 'Cyberpunk 2077: Kabuki market')
node('Praca do Kabuki', 16, 114)
KST = (12, 117)                                     # escada da Estação Kabuki do metrô, na praça
landmark('Estacao Kabuki do Metro', KST[0], KST[1] - 1, 7, 'metro')
# lado sul da rua principal: mercado negro (feira), garagem e oficina dos nômades, arena
MN = rect_pts(9, 134, 40, 156)
plaza(MN, HAZARD)
for (x, y) in MN:
    inside.add((x, y, 7))
stalls((11, 137, 38, 154), [CR_RED, CR_CYAN] + MACHINES_SMALL)
landmark('Mercado Negro Kabuki', 25, 133, 7, 'Cyberpunk 2077: Kabuki')
sign(27, 132, 'Mercado Negro Kabuki - nao pergunte de onde veio.')
node('Mercado Negro', 25, 145)
GAR = rect_pts(9, 160, 55, 175)
plaza(GAR, WASTE)
for (x, y) in GAR:
    inside.add((x, y, 7))
for x in range(11, 54, 4):
    for y in range(162, 174, 5):
        ground(x, y, HAZARD); ground(x + 1, y, HAZARD)
landmark('Garagem dos Nomades (vagas para carros)', 13, 160, 7, 'Cyberpunk 2077: nomades')
node('Garagem dos Nomades', 32, 168)
sign(15, 159, 'Garagem dos Nomades - equipamento de estrada.')
pan = named('Oficina dos Nomades - armas e municao.', [(43, 134, 55, 146)], ('S', 49), Z, 'Cyberpunk 2077: nomades',
            floor=IRON, style='iron', floors=1, roof=ROOF_TAR, lm='Oficina dos Nomades')
furnish_shop(inner_box(pan), CRATES + HOT_PIPES)
ar = named('Arena Pacifica - lutas clandestinas.', [(65, 133, 86, 160)], ('W', 146), Z, 'Cyberpunk 2077: Pacifica / lutas de rua',
           floor=HAZARD, floors=2, roof=ROOF_IRON)
ib = inner_box(ar)
fill(ib[0] + 3, ib[1] + 3, ib[2] - 3, ib[3] - 3, WASTE)
for (x, y) in ((ib[0] + 1, ib[1] + 1), (ib[2] - 1, ib[1] + 1), (ib[0] + 1, ib[3] - 1), (ib[2] - 1, ib[3] - 1)):
    put(x, y, COL_RED)
fill_zone((42, 148, 57, 157), Z, sizes=((6, 10), (6, 8)), gap=1)
fill_zone((63, 161, 88, 176), Z, sizes=((6, 10), (6, 9)), gap=1, floors_p=((1, 0.4), (2, 0.6)))

# ======================================================================= 9. MEGABLOCOS (sudoeste): superquadras, passarela e parque
Z = 'mega'


def apartments(bx0, by0, bx1, by1, z, corridor_y, skip_n=(), skip_s=()):
    """Fileiras de apartamentos dos dois lados de um corredor (paredes externas compartilhadas com o prédio).
    skip_n/skip_s: x iniciais dos apartamentos que viram saguão / passagem para as alas."""
    xs = list(range(bx0, bx1 - 5, 6))
    if bx1 - xs[-1] < 5:
        xs.pop()
    for a, b_ in zip(xs, xs[1:] + [bx1]):
        if a not in skip_n:
            room(a, by0, b_, corridor_y - 2, z=z, floor=IRON, door=[('S', a + 3)], lamps=False)
            if free(a + 1, by0 + 1, z) and free(a + 1, by0 + 2, z):
                put(a + 1, by0 + 1, BED_HEAD, z); put(a + 1, by0 + 2, BED_FOOT, z)
            if b_ - a > 4 and free(b_ - 1, by0 + 1, z):
                put(b_ - 1, by0 + 1, R.choice([COUNTER_DARK] + MACHINES_SMALL), z)
        if a not in skip_s:
            room(a, corridor_y + 2, b_, by1, z=z, floor=IRON, door=[('N', a + 3)], lamps=False)
            if free(a + 1, by1 - 2, z) and free(a + 1, by1 - 1, z):
                put(a + 1, by1 - 2, BED_HEAD, z); put(a + 1, by1 - 1, BED_FOOT, z)
            if b_ - a > 4 and free(b_ - 1, by1 - 1, z):
                put(b_ - 1, by1 - 1, R.choice([COUNTER_DARK] + MACHINES_SMALL), z)


# H-11: bloco em U (3 andares) com pátio aberto para o sul
H11 = [(9, 185, 61, 197), (9, 185, 21, 212), (49, 185, 61, 212)]
h11 = named('Megabloco H-11 - 3 andares de apartamentos.', H11, ('N', 35), Z, 'Cyberpunk 2077: Megabuilding H10',
            floor=IRON, floors=3, roof=ROOF_IRON, kind='landmark', doors_more=[('S', 35), ('S', 15), ('S', 55)])
for z in (7, 6, 5):     # o corredor se abre nas duas alas; no térreo um saguão liga as portas norte e sul
    apartments(9, 185, 61, 197, z, 191, skip_n=(33,) if z == 7 else (), skip_s=(9, 15, 51) + ((33,) if z == 7 else ()))
stairs(15, 205, 7)
stairs(18, 205, 6)
stairs(55, 205, 7)
for (x, y) in ((11, 200), (19, 209), (51, 200), (59, 209)):
    put(x, y, R.choice(CRATES + MACHINES_SMALL))
PATIO = rect_pts(23, 199, 47, 212)
plaza(PATIO, WALK)
for x in range(26, 45):
    ground(x, 205, HAZARD)
node('Patio do H-11', 35, 205)
# Ameixeiras: lâmina de 3 andares
AME = (9, 219, 40, 250)
ame = named('Bloco das Ameixeiras - 3 andares.', [AME], ('E', 234), Z, 'Dredd: Peach Trees', floor=IRON, floors=3,
            roof=ROOF_IRON, kind='landmark', doors_more=[('N', 24)])
for z in (7, 6, 5):     # saguão na porta norte (térreo) e na chegada da passarela (z6: x=15 é parede compartilhada
    #                      dos apartamentos 9 e 15, então os dois viram saguão)
    apartments(9, 219, 40, 250, z, 234, skip_n=(21,) if z == 7 else ((9, 15) if z == 6 else ()))
stairs(11, 234, 7)
stairs(13, 234, 6)
# passarela suspensa (z6) ligando o H-11 às Ameixeiras por cima da passagem de pedestres
for y in range(213, 219):
    for x in (14, 15, 16):
        ground(x, y, GRATE, 6); inside.add((x, y, 6))
for (x, y) in ((15, 212), (15, 219)):
    doors[key(x, y, 6)] = 'N'
    keep_clear.update({(x, y - 1, 6), (x, y + 1, 6)})
landmark('Passarela suspensa H-11 / Ameixeiras', 15, 216, 6, 'Dredd / 2077: passarelas')
reserve(rect_pts(9, 212, 42, 218))
# Parque Sintético: o único verde da cidade
PARK = rect_pts(44, 217, 63, 251)
plaza(PARK, [4526, 4527, 4528, 4529, 4530])
water(rect_pts(51, 230, 56, 236))
for (x, y) in ((46, 219), (60, 220), (47, 241), (60, 244), (58, 228), (45, 230), (52, 248)):
    put(x, y, R.choice([2700, 2701, 2703, 2707, 2708]))
for (x, y) in ((49, 224), (57, 239), (49, 246), (62, 233)):
    put(x, y, 2767)
landmark('Parque Sintetico (as ultimas arvores)', 53, 226, 7, 'Blade Runner: tudo sintetico')
sign(55, 223, 'Parque Sintetico - as ultimas arvores da cidade. Algumas talvez sejam de verdade.')
node('Parque Sintetico', 53, 238)

# ======================================================================= 10. SPRAWL / FERRO-VELHO (sul): orgânico, a diagonal
Z = 'sprawl'
for y in range(176, 253):
    for x in range(69, 134):
        if (x, y) not in ROADS and (x, y) not in PLAZA:
            ground(x, y, WASTE)
TRILHA = band([(97, 175), (131, 209)], 3)
plaza(TRILHA, WALK)
PRACA_SUCATA = disc(112, 191, 6) - ROADS             # praça redonda no meio da diagonal (esculturas de sucata)
plaza(PRACA_SUCATA, WALK)
for (x, y) in ((108, 188), (116, 194), (115, 187)):
    put(x, y, R.choice(JUNK))
node('Praca da Sucata', 112, 191)
landmark('Praca da Sucata', 112, 191, 7, 'Neuromancer: o Sprawl')
LARGO_EST_SPRAWL = rect_pts(108, 219, 126, 224)
plaza(LARGO_EST_SPRAWL, WALK)
node('Largo da Estacao Sprawl', 117, 222)
landmark('Trilha do Sprawl (diagonal)', 112, 190, 7, 'Neuromancer: o Sprawl')
fv = (74, 214, 100, 246)
for x in range(fv[0], fv[2]):
    if x not in range(86, 89):
        edge(x, fv[1], 7, 'N', 'iron')
    edge(x, fv[3], 7, 'N', 'iron')
for y in range(fv[1], fv[3]):
    edge(fv[0], y, 7, 'W', 'iron')
    edge(fv[2], y, 7, 'W', 'iron')
reserve(rect_pts(fv[0] - 1, fv[1] - 2, fv[2] + 1, fv[3] + 1))
for (x, y) in ((85, fv[1] - 1), (89, fv[1] - 1)):
    put(x, y, STREET_LAMP)
rato = build([(90, 236, 99, 245)], floor=IRON, style='iron', doors_=[('N', 94)], zone=Z, roof=ROOF_TAR, floors=1,
             name='Ferro-Velho do Rato')
# a sucata do pátio vem depois do escritório do Rato, para respeitar a frente da porta dele (keep_clear)
scatter((fv[0] + 1, fv[1] + 2, fv[2] - 1, fv[3] - 1), JUNK, 30)
scatter((fv[0] + 1, fv[1] + 2, fv[2] - 1, fv[3] - 1), RUBBISH, 20)
scatter((fv[0] + 1, fv[1] + 2, fv[2] - 1, fv[3] - 1), HOT_PIPES, 5)
landmark('Ferro-Velho do Rato', 87, fv[1] - 1, 7, 'Neuromancer / 2077: o Sprawl e as Badlands')
sign(84, fv[1] - 2, 'Ferro-Velho do Rato - compra e vende sucata.')
spr = named('Estacao Sprawl do Metro - linhas para o Centro, Kabuki e Chuva.', [(110, 226, 124, 238)], ('N', 117), Z,
            'Neuromancer: o Sprawl', floor=IRON, style='iron', roof=ROOF_TAR, kind='metro', lm='Estacao Sprawl do Metro')
fill_zone((69, 177, 133, 252), Z, sizes=((5, 9), (5, 8)), gap=2, floor_pal=(IRON, WASTE), style='iron', roof=ROOF_TAR,
          floors_p=((1, 0.8), (2, 0.2)), open_p=0.05, shapes=('rect', 'rect', 'L'))
scatter((70, 178, 132, 252), JUNK, 40, rnd=R)
scatter((70, 178, 132, 252), RUBBISH, 50, rnd=R)
scatter((70, 178, 132, 252), HOT_PIPES, 12, rnd=R)
scatter((70, 178, 132, 252), MACHINES_SMALL, 10, rnd=R)

# ======================================================================= 11. PORTO (sudeste): armazéns, cais, píeres e a ilha do farol
Z = 'porto'
for (rects, door) in (([(161, 177, 182, 185)], ('S', 171)), ([(193, 170, 207, 185)], ('S', 200)), ([(210, 170, 221, 185)], ('S', 216)),
                      ([(142, 178, 151, 185)], ('S', 146)), ([(231, 177, 245, 186)], ('S', 238))):
    bb = build(rects, floor=IRON, style='iron', doors_=[door], zone=Z, roof=ROOF_IRON, floors=2, kind='armazem')
    if bb:
        factory(inner_box(bb))
landmark('Armazens da Doca', 171, 187, 7, 'Blade Runner / 2077: docas industriais')
PRACA_ARM = rect_pts(152, 178, 159, 185)
plaza(PRACA_ARM, IRON)
node('Patio dos Armazens', 156, 181)
DOCA_LESTE = rect_pts(231, 188, 242, 195) - WATERS
plaza(DOCA_LESTE, GRATE)
node('Doca Leste', 236, 191)
QUAY = {(x, y) for y in range(193, 226) for x in range(140, 236) if gnd(x, y) is not None and (x, y) not in WATERS
        and (x, y) not in ROADS and (x, y, 7) not in inside}
for (x, y) in QUAY:
    ground(x, y, IRON)
for (x, y) in QUAY:
    if any((x + dx, y + dy) in WATERS for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
        ground(x, y, GRATE)
d7a = named('Doca 7 - fabricas e canal de carga.', [(142, 195, 159, 210)], ('E', 202), Z, 'Blade Runner / 2077: docas industriais',
            floor=IRON, style='iron', roof=ROOF_IRON, floors=2, kind='fabrica')
factory(inner_box(d7a))
d7b = build([(162, 195, 175, 210)], floor=IRON, style='iron', doors_=[('W', 205)], zone=Z, roof=ROOF_IRON, floors=2)
if d7b:
    factory(inner_box(d7b))
reserve(rect_pts(140, 193, 178, 222))
# esgoto (subsolo) no fim da doca
ex, ey = 158, 217
fill(ex - 3, ey - 2, ex + 3, ey + 3, HAZARD)
hole_down(ex, ey, 7, floor_below=IRON_GREEN)
sew = room(ex - 12, ey - 4, ex + 12, ey + 14, z=8, floor=IRON_GREEN, lamps=False, all_ground=True)
for x in range(sew[0], sew[2] + 1):
    ground(x, sew[3] - 3, WATER, 8)
for x in range(sew[0] + 2, sew[2] - 1, 2):
    put(x, sew[3] - 5, LASER_H, 8)
sign(ex + 2, ey - 2, 'Esgoto Profundo - areas de caca (em breve). Entre por sua conta e risco.', item=WARNING)
landmark('Entrada do Esgoto (futuras hunts)', ex, ey + 1, 8, 'acesso as areas de caca')
# píeres no mar com barcos
for px in (147, 159, 171):
    pts = rect_pts(px, 224, px + 2, 236)
    for (x, y) in pts:
        ground(x, y, BRIDGE)
        WATERS.discard((x, y))
    reserve(pts, 1)
    for (bx, by) in ((px - 2, 230), (px + 4, 233)):
        if (bx, by) in WATERS:
            put(bx, by, R.choice([3587, 3588, 3589, 3590]))
# cais do barqueiro e ponte para a ilha do farol
CAIS = rect_pts(203, 208, 214, 221) - WATERS
plaza(CAIS, GRATE)
landmark('Cais do Barqueiro (barco para Styller)', 208, 214, 7, 'Blade Runner: o porto na chuva')
node('Cais do Barqueiro', 208, 214)
footbridge(band([(214, 219), (219, 224), (219, 232)], 3))
for (x, y) in ISLAND:
    ground(x, y, WALK if (x + y) % 4 else IRON)
far = named('Farol da Baia - a luz que guia os barcos na neblina.', [(219, 235, 225, 241)], ('N', 222), Z,
            'Blade Runner: o farol da baia', floor=IRON, floors=3, roof=ROOF_IRON, kind='landmark', lm='Farol da Baia')
put(222, 238, CR_CYAN, 4)
put(222, 237, R.choice(BIG_BLUE), 4)
for (x, y) in ((214, 205), (224, 198), (233, 191)):
    if free(x, y) and free(x + 1, y + 1):
        put(x, y, R.choice([28418, 28419]))
landmark('Doca Leste (guindastes)', 236, 190, 7, 'docas')
fill_zone((193, 193, 234, 222), Z, sizes=((7, 12), (6, 9)), gap=2, style='iron', floor_pal=(IRON,), roof=ROOF_IRON,
          floors_p=((1, 0.5), (2, 0.5)), deco=CRATES + CRATES + MACHINES_SMALL, kind='armazem')

# ======================================================================= 12. METRÔ (z8): túnel sob o anel interno + ramais para as estações
METRO = band(IR, 5, closed=True) | band([(92, 126), (12, 126)], 5) | band([(136, 172), (136, 200), (117, 200), (117, 231)], 5) \
    | band([(166, 118), (238, 118)], 5)
# ligações estação -> túnel (cada uma inclui o ponto da escada, para a parede não cair em cima dela)
CONN = band([(101, 106), (101, 99)], 3) | band([(113, 230), (117, 230)], 3) | band([(KST[0], KST[1]), (KST[0], 124)], 3) \
    | band([(CST[0], CST[1]), (CST[0], 118)], 3)
for (x, y) in METRO | CONN:
    ground(x, y, ROAD if (x, y) in METRO else IRON, 8)
enclose(METRO | CONN, 8, style='clean')
for (x, y) in sorted(METRO)[::29]:
    if free(x, y, 8):
        put(x, y, STREET_LAMP, 8)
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

# ======================================================================= 12c. andares de cima mobiliados + escadas
# Os andares de cima eram salas vazias. Cada andar ganha um tema: no Matrix, lugares do filme (escritórios do
# programador, sala dos operadores com cadeiras de conexão, servidores, cápsulas, o apartamento da Oráculo...);
# nos outros distritos, apartamento, escritório, depósito, oficina ou quartos de hotel. Cada peça só entra se o
# andar continuar todo conectado (as escadas vêm depois, em tiles livres).
class _Floor:
    def __init__(self, b, z):
        self.b, self.z, self.I = b, z, b['inner']
        self.fr = {p for p in self.I if self._ok(p)}
        xs = [p[0] for p in self.I]; ys = [p[1] for p in self.I]
        self.x0, self.y0, self.x1, self.y1 = min(xs), min(ys), max(xs), max(ys)
        self.cx, self.cy = (self.x0 + self.x1) // 2, (self.y0 + self.y1) // 2

    def _ok(self, p):
        t = tiles.get(key(p[0], p[1], self.z))
        return (t is not None and t['ground'] is not None and not t['items'] and key(p[0], p[1], self.z) not in edges
                and t['ground'] != DOWN_HOLE)

    def _connected(self, s):
        if not s:
            return True
        st = [next(iter(s))]; seen = {st[0]}
        while st:
            x, y = st.pop()
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n in s and n not in seen:
                    seen.add(n); st.append(n)
        return len(seen) == len(s)

    def put(self, x, y, item):
        if (x, y) not in self.fr or (x, y, self.z) in keep_clear or item is None:
            return False
        rest = self.fr - {(x, y)}
        if not self._connected(rest):
            return False
        self.fr = rest
        put(x, y, item, self.z)
        return True

    def north_wall(self):
        """tiles de parede logo ao norte do interior (para peças coladas na parede: portas, painéis)."""
        return sorted((x, y - 1) for (x, y) in self.I if (x, y - 1) not in self.I and (x, y - 1) in self.b['walls'])

    def floor(self, g):
        for (x, y) in self.I:
            t = tiles.get(key(x, y, self.z))
            if t and t['ground'] not in (None, DOWN_HOLE):
                ground(x, y, g, self.z)


def _t_escritorio(F):
    for y in range(F.y0 + 1, F.y1, 3):
        for x in range(F.x0 + 1, F.x1, 2):
            if F.put(x, y, _p('mesa_pc', COUNTER_GREEN)):
                F.put(x, y + 1, _p('cadeira_pc', CHAIR_GREEN))
    F.put(F.x1, F.y0, _p('rack_servidor', MACHINES_SMALL[0]))


def _t_operador(F):
    for (x, y) in [(x, F.y0) for x in range(F.x0 + 1, F.x1)]:
        F.put(x, y, _p('parede_monitores', CR_GREEN))
    for x in range(F.x0 + 1, F.x1, 3):
        F.put(x, F.y0 + 2, _p('cadeira_conexao', CHAIR_RED))
    for y in range(F.y0 + 3, F.y1, 2):
        F.put(F.x0, y, _p('rack_servidor', MACHINES_SMALL[0]))
    F.put(F.x1, F.y1, _p('telefone_disco', MAILBOX))


def _t_servidores(F):
    for y in range(F.y0 + 1, F.y1, 3):
        for x in range(F.x0 + 1, F.x1):
            F.put(x, y, _p('rack_servidor', MACHINES_SMALL[0]))
    F.put(F.x0, F.y0, _p('cadeira_pc', CHAIR_GREEN))


def _t_capsulas(F):
    for y in range(F.y0 + 1, F.y1, 3):
        for x in range(F.x0 + 1, F.x1, 2):
            F.put(x, y, _p('capsula', CR_RED))


def _t_lounge(F):
    F.put(F.cx, F.y0, _p('tv_antiga', CR_GREEN))
    F.put(F.cx - 1, F.cy, _p('poltrona_n', CHAIR_RED)); F.put(F.cx + 1, F.cy, _p('poltrona_n', CHAIR_RED))
    F.put(F.cx, F.cy + 1, _p('mesinha', COUNTER_GREEN))
    F.put(F.x1, F.y0, _p('telefone_disco', MAILBOX))
    for p in ((F.x0, F.y0), (F.x0, F.y1), (F.x1, F.y1)):
        F.put(*p, _p('planter', CR_GREEN))


def _t_monitores(F):
    for x in range(F.x0, F.x1 + 1):
        F.put(x, F.y0, _p('parede_monitores', CR_GREEN))
    for x in range(F.x0 + 1, F.x1):
        if x != F.cx:
            F.put(x, F.y0 + 3, _p('parede_monitores', CR_GREEN))
    F.put(F.cx, F.y1 - 1, _p('poltrona_n', CHAIR_RED))


def _t_apartamento(F):
    for x in range(F.x0, F.x1, 3):
        if F.put(x, F.y0, BED_HEAD):
            if not F.put(x, F.y0 + 1, BED_FOOT):
                F.fr.add((x, F.y0)); T(x, F.y0, F.z)['items'].remove(BED_HEAD)
    F.put(F.x1, F.y0, _p('fogao', COUNTER_DARK))
    if F.put(F.cx, F.cy, COUNTER_GREEN):
        F.put(F.cx - 1, F.cy, CHAIR_GREEN); F.put(F.cx + 1, F.cy, CHAIR_GREEN)
    F.put(F.x1, F.y1, _p('tv_antiga', CR_GREEN))
    F.put(F.x0, F.y1, _p('planter', CR_GREEN))


def _t_salao(F):
    F.put(F.cx, F.y0, _p('lareira', COUNTER_DARK))
    for y in range(F.y0 + 2, F.y1, 3):
        for x in range(F.x0 + 1, F.x1, 3):
            F.put(x, y, _p('mesa_restaurante', COUNTER_DARK))
    F.put(F.x0, F.y0, _p('estatua_marmore', COL_RED)); F.put(F.x1, F.y0, _p('estatua_marmore', COL_RED))


def _t_portas(F):
    for i, (x, y) in enumerate(F.north_wall()):
        put(x, y, _p('chaves', SIGN[0]) if i % 4 == 1 else _p('porta_backdoor_h%d' % (i % 3 == 0), SIGN[0]), F.z)
    for y in range(F.y0 + 2, F.y1, 3):                     # fileiras de portas soltas: o corredor sem fim
        for x in range(F.x0 + 2, F.x1 - 1, 4):
            F.put(x, y, _p('porta_chaveiro', SIGN[0]))
    F.put(F.x1, F.y1, _p('cadeira_pc', CHAIR_GREEN))


def _t_seguranca(F):
    for x in range(F.x0 + 1, F.x1):
        F.put(x, F.y0, _p('parede_monitores', CR_GREEN))
    for x in range(F.x0 + 1, F.x1, 2):
        F.put(x, F.y0 + 1, _p('cadeira_pc', CHAIR_GREEN))
    F.put(F.x1, F.y1, _p('rack_servidor', MACHINES_SMALL[0]))
    F.put(F.x0, F.y1, _p('coluna_lobby', COL_CYAN))


def _t_apto(F):
    for x in range(F.x0, F.x1, 3):
        if F.put(x, F.y0, BED_HEAD) and not F.put(x, F.y0 + 1, BED_FOOT):
            F.fr.add((x, F.y0)); T(x, F.y0, F.z)['items'].remove(BED_HEAD)
    if F.put(F.cx, F.cy + 1, COUNTER_DARK):
        F.put(F.cx - 1, F.cy + 1, CHAIR_RED); F.put(F.cx + 1, F.cy + 1, CHAIR_RED)
    F.put(F.x1, F.y1, LOCKER)
    F.put(F.x0, F.y1, _p('planter', CR_GREEN))


def _t_escritorio_g(F):
    for y in range(F.y0 + 1, F.y1, 3):
        for x in range(F.x0 + 1, F.x1, 3):
            if F.put(x, y, COUNTER_DARK):
                F.put(x, y + 1, CHAIR_RED)
    F.put(F.x1, F.y0, LOCKER); F.put(F.x0, F.y0, MAILBOX)


def _t_deposito(F):
    rr = random.Random(F.x0 * 131 + F.y0 * 7 + F.z)
    for y in range(F.y0, F.y1 + 1, 2):
        for x in range(F.x0, F.x1 + 1):
            if (x - F.x0) % 4 != 3 and rr.random() < 0.6:
                F.put(x, y, rr.choice(CRATES + BARRELS))


def _t_oficina(F):
    rr = random.Random(F.x0 * 17 + F.y0 * 3 + F.z)
    for x in range(F.x0, F.x1 + 1, 2):
        F.put(x, F.y0, rr.choice(MACHINES_SMALL))
    for x in range(F.x0 + 1, F.x1, 2):
        F.put(x, F.cy, COUNTER_DARK)
    F.put(F.x1, F.y1, rr.choice(BARRELS))


def _t_quartos(F):
    for y in range(F.y0, F.y1, 3):
        for x in range(F.x0, F.x1 + 1, 2):
            if F.put(x, y, BED_HEAD) and not F.put(x, y + 1, BED_FOOT):
                F.fr.add((x, y)); T(x, y, F.z)['items'].remove(BED_HEAD)


THEMES = {'escritorio': (_t_escritorio, 'mx'), 'operador': (_t_operador, 'mx'), 'servidores': (_t_servidores, 'mx'),
          'capsulas': (_t_capsulas, 'mx'), 'seguranca': (_t_seguranca, 'mx'), 'lounge': (_t_lounge, 'white'),
          'monitores': (_t_monitores, 'white'), 'apartamento': (_t_apartamento, 'white'), 'portas': (_t_portas, 'white'),
          'salao': (_t_salao, 'marble'), 'apto': (_t_apto, 'white'), 'escritorio_g': (_t_escritorio_g, None),
          'deposito': (_t_deposito, None), 'oficina': (_t_oficina, None), 'quartos': (_t_quartos, 'white')}
MX_THEMES = [('Saguao', ['seguranca', 'escritorio']), ('Escritorio de Software', ['escritorio', 'servidores', 'operador']),
             ('Toca do Coelho', ['lounge']), ('Restaurante do Merovingio', ['salao']),
             ('Corredor do Chaveiro', ['portas', 'portas', 'portas']), ('Sala do Arquiteto', ['monitores', 'monitores']),
             ('Cozinha da Oraculo', ['apartamento', 'lounge']), ('Usina de Capsulas', ['capsulas'])]
MX_CYCLE = ['escritorio', 'operador', 'servidores', 'lounge', 'capsulas']
GEN_CYCLE = ['apto', 'escritorio_g', 'deposito', 'oficina']


def furnish_upper():
    n = 0
    for bi, b in enumerate(buildings):
        if b['floors'] < 2 or b.get('kind') in ('temple', 'chateau', 'backdoors'):
            continue
        nm = b.get('name') or ''
        if b.get('zone') == 'matrix':
            th = next((t for pre, t in MX_THEMES if nm.startswith(pre)), None)
            th = th or [MX_CYCLE[(bi + k) % len(MX_CYCLE)] for k in range(b['floors'] - 1)]
        elif b.get('kind') in ('armazem', 'quiosque') or 'Doca' in nm:
            th = ['deposito']
        elif 'Hotel' in nm:
            th = ['quartos']
        elif any(w in nm for w in ('Clinica', 'Delegacia', 'Secao', 'Corretora', 'Decks')):
            th = ['escritorio_g']
        else:
            th = [GEN_CYCLE[(bi + k) % len(GEN_CYCLE)] for k in range(b['floors'] - 1)]
        for k in range(1, b['floors']):
            z = b['z'] - k
            F = _Floor(b, z)
            if len(F.fr) < len(F.I) * 0.9 or len(F.I) < 20:      # andar já mobiliado à mão (ou pequeno demais): respeita
                continue
            fn, fl = THEMES[th[(k - 1) % len(th)]]
            if fl == 'mx':
                F.floor(MX_FLOOR)
            elif fl == 'white':
                F.floor(WHITE_FLOOR if b.get('zone') == 'matrix' else WHITE)
            elif fl == 'marble':
                F.floor(MARBLE)
            fn(F)
            n += 1
    return n


FLOORS_FURNISHED = furnish_upper()
# todo prédio de 2+ andares ganha escada em cada lance, do térreo ao telhado (o ld_audit confere andar por andar)
STAIRS_MADE, STAIRS_FAIL = connect_floors(roofs=True)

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


CELLS = [(8, 83), (93, 166), (176, 251)]   # compatibilidade com ferramentas antigas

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

# ======================================================================= pacote de objetos cyberpunk (itens novos)
PACK = os.environ.get('NEON_PACK_IDS')
IDS = json.load(open(PACK)) if PACK else None
COLORS = {'core': ['ciano', 'roxo'], 'matrix': ['verde'], 'chiba': ['ciano', 'roxo'], 'chuva': ['rosa', 'ciano'],
          'murada': ['vermelho', 'rosa'], 'kabuki': ['amarelo', 'vermelho', 'ciano'], 'mega': ['roxo', 'amarelo'],
          'sprawl': ['vermelho', 'amarelo'], 'porto': ['amarelo', 'ciano']}
if IDS:
    prng = random.Random(4242)
    # letreiros neon nas fachadas voltadas para a rua (cor do distrito)
    for k, side in hangs:
        t = tiles.get(k)
        if not t or not t['items'] or k in doors:
            continue
        col = prng.choice(COLORS.get(district_at(k[0] - X0, k[1] - Y0), ['ciano']))
        if side == 'N' and t['items'][0] in ALL_H and prng.random() < 0.6:
            t['items'] = [t['items'][0], IDS['sign_h_' + col]]
        elif side == 'W' and t['items'][0] in ALL_V and prng.random() < 0.6:
            t['items'] = [t['items'][0], IDS['sign_v_' + col]]
    # viaturas voadoras: heliponto e frente da delegacia / seção 6
    put(131, 107, IDS['spinner_east'], 3)
    for (x, y) in ((228, 14), (228, 22), (236, 138)):
        if free(x, y):
            put(x, y, IDS['spinner_south'])
    # telões e hologramas nos nós
    for (x, y) in ((116, 120), (142, 120), (116, 142), (142, 142)):
        if free(x, y):
            put(x, y, IDS['billboard'])
    for (x, y, col) in ((128, 147, 'rosa'), (113, 131, 'ciano'), (145, 132, 'rosa'), (192, 31, 'rosa'),
                        (165, 80, 'ciano'), (16, 117, 'rosa'), (204, 111, 'ciano'), (84, 168, 'rosa'), (53, 221, 'ciano'),
                        (220, 141, 'rosa'), (208, 211, 'ciano')):
        if free(x, y):
            put(x, y, IDS['hologram_' + col])
    for (x, y) in ((21, 110), (188, 23), (168, 76), (35, 201)):
        if free(x, y) and free(x - 1, y):
            put(x, y, IDS['billboard'])
    # máquinas de venda ao lado de portas
    for (x, y, z), dd in doors.items():
        lx, ly = x - X0, y - Y0
        if z == 7 and dd == 'N' and prng.random() < 0.3:
            for dx in (2, -2, 3):
                if free(lx + dx, ly + 1) and gnd(lx + dx, ly + 1) in WALK + MARBLE + GLASS + TEAL:
                    put(lx + dx, ly + 1, IDS['vending_' + prng.choice(['ciano', 'rosa', 'amarelo'])])
                    break
    # cabines telefônicas nos cruzamentos da Matrix (as "saídas")
    for (x, y) in PHONE_SPOTS:
        for dx, dy in ((0, 0), (1, 1), (-1, 1), (2, 2)):
            if free(x + dx, y + dy) and free(x + dx, y + dy + 1):
                put(x + dx, y + dy, IDS['phone'])
                break
    # barreiras na entrada do esgoto e nos portões
    for (x, y) in ((154, 213), (155, 213), (161, 213), (162, 213), (127, -4), (131, -4), (-4, 124), (-4, 128),
                   (N + 3, 116), (N + 3, 120)):
        if free(x, y):
            put(x, y, IDS['barrier_amarelo'])


def post_streets(ids, streets):
    """Depois do neon_streets (que limpa postes e carros soltos): postes neon nos nós, carros na garagem."""
    if not ids:
        return {}
    prng = random.Random(4343)
    n = {'poles': 0, 'cars': 0, 'pontes': sum(b['crossing'] for b in BRIDGES),
         'cais': sum(not b['crossing'] for b in BRIDGES), 'guarda_corpo': 0, 'laterais': 0, 'portico': 0}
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

    def pole(x, y, col):
        if free(x, y) and (x, y, 7) not in inside and (x, y + 1, 7) not in keep_clear and (x, y - 1, 7) not in keep_clear:
            put(x, y, ids['pole_' + col]); n['poles'] += 1
    for (x, y) in ((113, 116), (145, 116), (113, 146), (145, 146), (121, 123), (137, 123), (121, 139), (137, 139)):
        pole(x, y, 'ciano' if (x + y) % 2 else 'rosa')
    for (x, y) in ((158, 75), (172, 75), (158, 93), (172, 93), (186, 22), (199, 33), (9, 109), (24, 109),
                   (71, 167), (97, 167), (193, 109), (215, 109), (214, 139), (226, 150), (44, 217), (63, 250),
                   (203, 209), (214, 220), (23, 199), (47, 199)):
        pole(x, y, prng.choice(['rosa', 'ciano', 'roxo']))
    import vehicles
    cars_e = [ids['car_%s_east' % c] for c in vehicles.PARKED_CARS]
    for x in range(11, 54, 4):
        for y in range(162, 174, 5):
            if free(x, y) and free(x + 1, y) and prng.random() < 0.8:
                put(x + 1, y, prng.choice(cars_e)); n['cars'] += 1
    for (x, y) in ((79, 222), (84, 230), (93, 220), (80, 240)):
        if free(x, y):
            put(x, y, prng.choice(cars_e)); n['cars'] += 1
    return n


TOWNS = [(TOWN_ID, TOWN_NAME, TEMPLE_POS)]
BOUNDS = (X0 - OUT, Y0 - OUT, X0 + N - 1 + OUT, Y0 + N - 1 + OUT)
