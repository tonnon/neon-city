"""citykit - primitivas de level design da Neon City (Tibia 8.60 / OTX).

Estado global compartilhado (o neon7 reexporta tudo para neon5/neon_streets/server5/build5):
  tiles      {(x,y,z) absolutos: {'ground': id, 'items': [...], 'pz': bool}}
  edges      {(x,y,z): {'N','W'}}  paredes no modelo de bordas (N = peça horizontal, W = vertical)
  doors      {(x,y,z): 'N'|'W'}    portas (horizontal / vertical)
  inside     {(x,y,z) locais}       pontos cobertos por construção (o neon_streets não mexe neles)
  keep_clear {(x,y,z) locais}       frentes de porta / escada que não podem receber objeto
As funções recebem coordenadas LOCAIS (0..N-1); key() converte para absolutas.

Prédios: build() aceita a planta como união de retângulos no padrão de room(x0,y0,x1,y1)
(paredes no contorno, interior estritamente dentro). Assim saem L, U, T, pátios internos e
fachadas recortadas com as peças certas de parede em todos os cantos (regras do CLAUDE.md).
"""
import random, os, json

rng = random.Random(7077)
X0, Y0 = 15380, 15380
N = 260
OUT = 6
TOWN_ID, TOWN_NAME, DEPOT_ID = 104, 'Neon City', 104

# ---------------- paleta (ids do servidor) ----------------
ROAD = [10766, 10767, 10768, 10769, 10770, 10771, 10772, 10773, 10774]      # só marca "é rua": o neon_streets troca por asfalto
HAZARD = 9198
GLOW = 20292                      # conta como rua no neon_streets: usar só em asfalto
UP_STAIRS, DOWN_HOLE = 9573, 9574
BRIDGE = [11856, 11857, 11858, 11859]      # piso de ponte de pedestre

STYLES = {
    'iron': dict(h=[9210] * 6 + [9211, 9212, 9223, 26050, 26051, 26052, 26060],
                 v=[9207] * 6 + [9208, 9209, 9222, 26047, 26048, 26049, 26059], corner=9215, pole=9213),
    'clean': dict(h=[9210], v=[9207], corner=9215, pole=9213),
    'tess': dict(h=[30308], v=[30309], corner=30310, pole=30311),
}

# ---------------- itens do pacote ----------------
# O pack.py grava os ids em pack_out/ids.json (v12: pisos em textura 4x4, fachadas por família, paredes internas).
_PIDS_PATH = os.environ.get('NEON_PACK_IDS')
PIDS = json.load(open(_PIDS_PATH)) if _PIDS_PATH and os.path.exists(_PIDS_PATH) else {}
DEPTH = 'f_corp_h' in PIDS
assert DEPTH, 'rode com NEON_PACK_IDS apontando para o pack_out/ids.json da v12 (python tools/pack.py pack_out)'
FAMS = sorted({k[2:-2] for k in PIDS if k.startswith('f_') and k.endswith('_h')})
INTS = sorted({k[2:-2] for k in PIDS if k.startswith('i_') and k.endswith('_h')})
for _f in FAMS:
    STYLES['f_' + _f] = dict(h=[PIDS[f'f_{_f}_h']], v=[PIDS[f'f_{_f}_v']], corner=PIDS[f'f_{_f}_corner'], fac=_f, novo=True, quina=f'q_{_f}_')
    for _k in 'gl':          # térreo: g_ = vitrine, l_ = parede de serviço
        STYLES[f'{_k}_{_f}'] = dict(h=[PIDS[f'{_k}_{_f}_h']], v=[PIDS[f'{_k}_{_f}_v']], corner=PIDS[f'g_{_f}_corner'], fac=_f, novo=True, quina=f'q{_k}_{_f}_')
    for _k in ('f_', 'g_', 'l_'):
        STYLES[_k + _f].update(door_h=PIDS[f'd_{_f}_h'], door_v=PIDS[f'd_{_f}_v'])
    STYLES['pb_' + _f] = dict(h=[PIDS[f'pb_{_f}_h']], v=[PIDS[f'pb_{_f}_v']], novo=True, baixo=True, par=_f)          # bordas norte e oeste
    STYLES['pa_' + _f] = dict(h=[PIDS[f'pa_{_f}_h']], v=[PIDS[f'pa_{_f}_v']], novo=True, baixo=True, par=_f,
                              **{q: PIDS[f'pa_{_f}_{q}'] for q in ('corner', 'pole', 'ne', 'sw')})
for _f in INTS:
    STYLES['i_' + _f] = dict(h=[PIDS[f'i_{_f}_h']], v=[PIDS[f'i_{_f}_v']], novo=True, door_h=PIDS[f'di_{_f}_h'], door_v=PIDS[f'di_{_f}_v'],
                             **{q: PIDS[f'i_{_f}_{q}'] for q in ('corner', 'pole', 'ne', 'sw')})
for _st, _k in (('branco', 'parede_branca'), ('balaustre', 'balaustre')):
    STYLES[_st] = dict(h=[PIDS[f'{_k}_h']], v=[PIDS[f'{_k}_v']], corner=PIDS[f'{_k}_corner'], pole=PIDS[f'{_k}_pole'], baixo=_st == 'balaustre')
ALIAS = {'tess': 'i_claro', 'iron': 'i_metal', 'clean': 'i_azulejo'}     # estilos antigos em divisórias
ALL_H = set(i for st in STYLES.values() for i in st['h'])
ALL_V = set(i for st in STYLES.values() for i in st['v'])


def piso(t):
    return [PIDS['p_' + t]]


# as paletas antigas agora apontam para as texturas novas (nada de mosaico nem xadrez de piso)
WALK = [PIDS['side_0']]
MARBLE, GLASS, TEAL, WHITE = piso('granito'), piso('led'), piso('placa'), piso('azulejo')
IRON, IRON_GREEN, WASTE, GRATE = piso('metal'), piso('concreto_escuro'), piso('terra'), piso('grade')
WATER = [PIDS['p_agua']]
ROOF_IRON, ROOF_TAR, ROOF_GLASS, ROOF_TEAL = ['brita'], ['zinco'], ['manta'], ['concreto_escuro']   # nomes de textura

# aparência de cada distrito: família de fachada, paredes internas, telhado e térreo
VISUAL = {
    'core': dict(fam='corp', inner=('claro', 'escuro', 'metal'), roof='brita'),
    'matrix': dict(fam='mx', inner=('mx',), roof='mxlaje'),
    'chiba': dict(fam='urbano', inner=('escuro', 'rosa', 'azulejo'), roof='manta'),
    'chuva': dict(fam='chuva', inner=('papel', 'madeira', 'escuro'), roof='manta'),
    'murada': dict(fam='lata', inner=('metal', 'tijolo', 'azulejo'), roof='zinco'),
    'kabuki': dict(fam='tijolo', inner=('tijolo', 'rosa', 'madeira'), roof='brita'),
    'mega': dict(fam='mega', inner=('claro', 'azulejo', 'papel'), roof='brita'),
    'sprawl': dict(fam='lata', inner=('metal', 'tijolo'), roof='zinco'),
    'porto': dict(fam='porto', inner=('metal', 'claro'), roof='zinco'),
}
DOOR_H, DOOR_V = 9271, 9268

# escadas e elevadores: tipo -> (peça de subir, abertura do andar de cima). O servidor troca de andar pelo atributo
# floorchange do items.xml (north = sai em (x, y-1) no andar de cima; down = desce).
ESCADA = {'caracol': (UP_STAIRS, DOWN_HOLE)}
for _t in ('elevador', 'lance', 'rolante', 'madeira', 'alcapao', 'caracol'):
    if f'esc_{_t}_sobe' in PIDS:
        ESCADA[_t] = (PIDS[f'esc_{_t}_sobe'], PIDS[f'esc_{_t}_desce'])
SOBE, DESCE = {a for a, _ in ESCADA.values()}, {b for _, b in ESCADA.values()}
ESCADA_FAM = {'corp': 'elevador', 'mx': 'elevador', 'urbano': 'lance', 'mega': 'elevador', 'tijolo': 'lance', 'chuva': 'lance', 'lata': 'lance', 'porto': 'lance', 'vila': 'madeira'}
STREET_LAMP = 1480
LAMP_H = [23614, 2040]
LAMP_V = [23612, 2038]
CR_BLUE, CR_CYAN, CR_RED, CR_GREEN = 8633, 8634, 8635, 8636
BIG_BLUE = [27725, 27726, 27905, 28133]
COL_BLUE, COL_CYAN, COL_RED = 9785, 9786, 9788
MACHINES_BIG = [22483, 22484, 22485, 22486, 22487, 22488, 22489, 22490, 7911, 7912, 7913, 7914, 7915, 7916]
MACHINES_SMALL = [9895, 9896, 9898, 9899, 9901, 9902, 9904, 9905]
HOT_PIPES = [8649, 8650]
JUNK = [28501, 3958, 3959]
RUBBISH = [2223, 2224, 2241, 2242, 2243, 23670]
CRATES = [1739, 7481, 7482, 7483, 1770, 7706]
LOCKER = PIDS.get('cofre_dados', 21129)        # armário do depot (v12: cofre de dados)
MAILBOX = 2593
COUNTER_DARK, COUNTER_GREEN = 16455, 16444
STOOL, CHAIR_RED, CHAIR_GREEN = 27088, 1666, 1670
BED_HEAD, BED_FOOT = 1754, 1755          # o pé fica ao sul da cabeceira
SIGN = [1429, 1430, 1431, 1432]
LASER_H, LASER_V = 5071, 5072
SEWER = 430
WARNING = 27325
VENT_GRILLE = [4972, 5764, 24617, 25002]  # grelhas de ventilação (telhados)
PIPES_H = [9252, 9253, 9254, 9255, 9256]
PIPES_V = [9257, 9258]
NEON_FENCE_H = [8861, 24657]              # cerca de energia (risco neon) horizontal
NEON_FENCE_V = [8862, 24658]
BARRELS = [9462, 9464]
RAIL_H, RAIL_V = 1595, 1594               # guarda-corpo metálico (beira de canal / passarela)

tiles = {}
edges = {}
styles = {}
estilo = {}         # ((x,y,z), 'N'|'W') -> estilo daquele trecho de parede
altura = {}         # ((x,y,z), 'W') -> andares acima da fachada leste (tamanho da sombra que ela joga na rua)
doors = {}
hangs = []
keep_clear = set()
pontas = set()      # chaves de quadros com a ponta de uma divisória (têm peça de parede, mas não estão em edges)
inside = set()
landmarks = []
stations = []
buildings = []      # dicts com nome, zona, área, andares, bbox (para auditoria)
nodes = []          # praças/largos (nome, x, y)
zone_of = {}        # (x,y) -> chave da zona (preenchido pelo layout)
reserved = set()    # (x,y) locais onde o gerador de lotes não constrói (ruas + calçadas, praças, cais)


# ---------------- primitivas básicas ----------------
def key(x, y, z):
    return (X0 + x, Y0 + y, z)


def T(x, y, z=7):
    return tiles.setdefault(key(x, y, z), {'ground': None, 'items': []})


def gnd(x, y, z=7):
    t = tiles.get(key(x, y, z))
    return t['ground'] if t else None


def ground(x, y, g, z=7):
    T(x, y, z)['ground'] = rng.choice(g) if isinstance(g, list) else g


def fill(x0, y0, x1, y1, g, z=7):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            ground(x, y, g, z)


def paint(pts, g, z=7):
    for (x, y) in pts:
        ground(x, y, g, z)


def put(x, y, item, z=7):
    T(x, y, z)['items'].append(item)


def free(x, y, z=7):
    k = key(x, y, z)
    t = tiles.get(k)
    return (t is not None and t['ground'] is not None and not t['items'] and k not in edges and k not in pontas
            and (x, y, z) not in keep_clear and t['ground'] not in WATER and t['ground'] not in DESCE)


def put_free(x, y, item, z=7):
    if free(x, y, z) and (x, y + 1, z) not in keep_clear and (x, y - 1, z) not in keep_clear:
        put(x, y, item, z)
        return True
    return False


def scatter(area, items, n, z=7, rnd=None):
    rnd = rnd or rng
    x0, y0, x1, y1 = area
    if x1 < x0 or y1 < y0:
        return 0
    c = 0
    for _ in range(n):
        for _t in range(25):
            x, y = rnd.randint(x0, x1), rnd.randint(y0, y1)
            if free(x, y, z) and (x, y + 1, z) not in keep_clear and (x, y - 1, z) not in keep_clear:
                put(x, y, rnd.choice(items), z)
                c += 1
                break
    return c


def scatter_pts(pts, items, n, z=7, rnd=None, cond=None):
    rnd = rnd or rng
    pts = list(pts)
    if not pts:
        return 0
    c = 0
    for _ in range(n * 25):
        if c >= n:
            break
        x, y = rnd.choice(pts)
        if free(x, y, z) and (x, y + 1, z) not in keep_clear and (x, y - 1, z) not in keep_clear and (cond is None or cond(x, y)):
            put(x, y, rnd.choice(items), z)
            c += 1
    return c


def edge(x, y, z, side, style):
    k = key(x, y, z)
    style = ALIAS.get(style, style)
    edges.setdefault(k, set()).add(side)
    styles[k] = style
    estilo[(k, side)] = style


def unedge(x, y, z, side):
    k = key(x, y, z)
    if k in edges:
        edges[k].discard(side)
        if not edges[k]:
            del edges[k]
    estilo.pop((k, side), None)


def landmark(name, x, y, z=7, ref=''):
    landmarks.append((name, X0 + x, Y0 + y, z, ref))


def node(name, x, y):
    nodes.append((name, x, y))


def sign(x, y, text, z=7, item=None):
    """placa com texto (procura um tile livre em volta)."""
    if not free(x, y, z):
        for dx, dy in ((1, 0), (-1, 0), (2, 0), (-2, 0), (0, 1), (1, 1), (-1, 1), (0, -1)):
            if free(x + dx, y + dy, z):
                x, y = x + dx, y + dy
                break
        else:
            return False
    put(x, y, ('desc', item or SIGN[0], text), z)
    return True


def stairs(x, y, z, tipo='caracol'):
    """Escada/elevador do andar z para z-1 em (x,y). Chega-se em cima em (x, y-1)."""
    a, b = ESCADA.get(tipo, ESCADA['caracol'])
    put(x, y, a, z)
    ground(x, y, b, z - 1)
    keep_clear.update({(x, y + 1, z), (x, y - 1, z - 1), (x, y, z - 1), (x - 1, y, z), (x, y - 1, z)})


def hole_down(x, y, z=7, floor_below=IRON, tipo='lance'):
    """Buraco/escada para o subsolo: desce em (x,y,z) -> sobe em (x,y,z+1); sai embaixo em (x, y+1)."""
    a, b = ESCADA.get(tipo, ESCADA['caracol'])
    t = T(x, y, z)
    t['items'] = []
    edges.pop(key(x, y, z), None)
    ground(x, y, b, z)
    if gnd(x, y + 1, z + 1) is None:
        ground(x, y + 1, floor_below, z + 1)
    if gnd(x, y, z + 1) is None:
        ground(x, y, floor_below, z + 1)
    put(x, y, a, z + 1)
    keep_clear.update({(x, y - 1, z), (x, y + 1, z + 1), (x, y, z)})


# ---------------- geometria ----------------
def rect_pts(x0, y0, x1, y1):
    return {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}


def seg_pts(a, b):
    """pontos inteiros de a até b (inclusive), eixo ou diagonal 45 graus em degraus."""
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    n = max(abs(dx), abs(dy))
    out = []
    for i in range(n + 1):
        out.append((ax + round(dx * i / n) if n else ax, ay + round(dy * i / n) if n else ay))
    return out


def band(poly, w, closed=False):
    """Faixa de largura w ao longo de uma polilinha (segmentos em eixo ou diagonais escalonadas)."""
    h0, h1 = (w - 1) // 2, w // 2
    pts = set()
    segs = list(zip(poly, poly[1:] + ([poly[0]] if closed else [])))
    for a, b in segs:
        for (x, y) in seg_pts(a, b):
            for dy in range(-h0, h1 + 1):
                for dx in range(-h0, h1 + 1):
                    pts.add((x + dx, y + dy))
    return pts


def poly_fill(poly):
    """Pontos inteiros dentro (ou sobre) de um polígono retilíneo dado pelos vértices."""
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    out = set()
    edges_ = list(zip(poly, poly[1:] + poly[:1]))
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            on = False
            for (ax, ay), (bx, by) in edges_:
                if ax == bx == x and min(ay, by) <= y <= max(ay, by):
                    on = True; break
                if ay == by == y and min(ax, bx) <= x <= max(ax, bx):
                    on = True; break
            if on:
                out.add((x, y)); continue
            c = False
            for (ax, ay), (bx, by) in edges_:
                if (ay > y + 0.5) != (by > y + 0.5):
                    xi = ax + (y + 0.5 - ay) * (bx - ax) / (by - ay)
                    if xi > x:
                        c = not c
            if c:
                out.add((x, y))
    return out


def disc(cx, cy, r):
    return {(x, y) for y in range(cy - r, cy + r + 1) for x in range(cx - r, cx + r + 1) if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + r}


def octagon(cx, cy, rx, ry, cut):
    return {(x, y) for y in range(cy - ry, cy + ry + 1) for x in range(cx - rx, cx + rx + 1)
            if abs(x - cx) + abs(y - cy) <= rx + ry - cut}


def ring_of(pts):
    """contorno (4-vizinhança) de um conjunto de pontos."""
    return {(x, y) for (x, y) in pts if any((x + dx, y + dy) not in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def offset_poly(poly, d=1):
    """Desloca um polígono retilíneo fechado d tiles para a DIREITA do sentido de percurso
    (faixa dos carros: mão inglesa nunca, aqui é mão à direita)."""
    out = []
    n = len(poly)
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        d1 = ((p1[0] > p0[0]) - (p1[0] < p0[0]), (p1[1] > p0[1]) - (p1[1] < p0[1]))
        d2 = ((p2[0] > p1[0]) - (p2[0] < p1[0]), (p2[1] > p1[1]) - (p2[1] < p1[1]))
        n1 = (-d1[1], d1[0]); n2 = (-d2[1], d2[0])
        if n1 == n2:
            out.append((p1[0] + d * n1[0], p1[1] + d * n1[1]))
        else:
            out.append((p1[0] + d * (n1[0] + n2[0]), p1[1] + d * (n1[1] + n2[1])))
    return out


# ---------------- prédios ----------------
def cells_of(rects):
    """União de retângulos no padrão de room(): (x0,y0,x1,y1) cobre as células x0..x1-1, y0..y1-1."""
    U = set()
    for (x0, y0, x1, y1) in rects:
        for y in range(y0, y1):
            for x in range(x0, x1):
                U.add((x, y))
    return U


def footprint(U):
    """(interior, paredes, bordas N, bordas W) de um conjunto de células."""
    pts = set()
    for (x, y) in U:
        pts.update({(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)})
    inner, walls = set(), set()
    for (x, y) in pts:
        c = ((x - 1, y - 1) in U, (x, y - 1) in U, (x - 1, y) in U, (x, y) in U)
        if all(c):
            inner.add((x, y))
        else:
            walls.add((x, y))
    eN = {(x, y) for (x, y) in pts if ((x, y - 1) in U) != ((x, y) in U)}
    eW = {(x, y) for (x, y) in pts if ((x - 1, y) in U) != ((x, y) in U)}
    return inner, walls, eN, eW


def links_local(eN, eW):
    L = {}
    for (x, y) in eN:
        L.setdefault((x, y), set()).add('E'); L.setdefault((x + 1, y), set()).add('W')
    for (x, y) in eW:
        L.setdefault((x, y), set()).add('S'); L.setdefault((x, y + 1), set()).add('N')
    return L


def door_spot(inner, walls, eN, eW, side, pos=None):
    """Acha um ponto de parede reta no lado pedido ('N','S','E','W'), opcionalmente na coluna/linha pos."""
    L = links_local(eN, eW)
    cands = []
    for (x, y) in walls:
        l = L.get((x, y), set())
        if side in 'NS' and (x, y) in eN and l <= {'E', 'W'}:
            out = (x, y + 1) if side == 'S' else (x, y - 1)
            inn = (x, y - 1) if side == 'S' else (x, y + 1)
            if inn in inner and out not in inner and out not in walls:
                cands.append(((abs(x - pos) if pos is not None else 0), -y if side == 'S' else y, x, y))
        elif side in 'EW' and (x, y) in eW and l <= {'N', 'S'}:
            out = (x + 1, y) if side == 'E' else (x - 1, y)
            inn = (x - 1, y) if side == 'E' else (x + 1, y)
            if inn in inner and out not in inner and out not in walls:
                cands.append(((abs(y - pos) if pos is not None else 0), -x if side == 'E' else x, x, y))
    if not cands:
        return None
    cands.sort()
    return cands[0][2], cands[0][3]


def can_build(rects, m=1, z=7, ok_grounds=None):
    """Área livre: nada construído (com margem m), sem água, sem itens, sem frente de porta."""
    U = cells_of(rects)
    inner, walls, _, _ = footprint(U)
    pts = inner | walls
    for (x, y) in pts:
        if not (0 <= x < N and 0 <= y < N) or (x, y) in reserved:
            return False
        t = tiles.get(key(x, y, z))
        if t is None or t['ground'] is None or t['ground'] in WATER or t['items'] or key(x, y, z) in edges \
                or (x, y, z) in keep_clear or (ok_grounds is not None and t['ground'] not in ok_grounds):
            return False
    if m:
        for (x, y) in pts:
            for dx in range(-m, m + 1):
                for dy in range(-m, m + 1):
                    if (x + dx, y + dy, z) in inside:
                        return False
    return True


def erode(base, U0, k):
    """células do nível k: (x,y) de base cuja projeção (x-j, y-j), j = 1..k, continua dentro da planta U0. No cliente cada
    andar sobe 32 px para cima-esquerda; assim o prédio inteiro cabe na própria planta e nunca cobre a rua."""
    return {(x, y) for (x, y) in base if all((x - j, y - j) in U0 for j in range(1, k + 1))}


def parede(U, x, y, side, fora, dentro):
    """estilo do trecho: fachada nas faces sul e leste (as que a câmera vê), parede interna no resto."""
    if side == 'N':
        return fora if (x, y - 1) in U and (x, y) not in U else dentro
    return fora if (x - 1, y) in U and (x, y) not in U else dentro


def _conexo(s):
    if not s:
        return False
    q = [next(iter(s))]; seen = set(q)
    while q:
        x, y = q.pop()
        for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if p in s and p not in seen:
                seen.add(p); q.append(p)
    return len(seen) == len(s)


def _tem_lance(baixo, cima):
    """cabe uma escada entre os dois andares: degrau e chegada no de cima, saída no de baixo, sem partir o de cima."""
    return any((x, y - 1) in cima and (x, y + 1) in baixo and _conexo(cima - {(x, y)}) for (x, y) in cima if (x, y) in baixo)


def build(rects, z=7, floor=IRON, style=None, doors_=(), pz=False, lamps=True, roof=ROOF_IRON, floors=1, name=None, zone=None,
          upper_floor=None, roof_props=None, kind='generic', facade=None, parapet=None, fam=None, inner=None, tower=None,
          base='g', back='l', livre=False):
    """Prédio com planta = união de retângulos. doors_: [(lado, pos)] ou [(x, y)] em ponto de parede.
    floors: andares (z, z-1, ...). fam = família de fachada; inner = parede interna (nome de fachadas.INT).
    tower = (andar, dx0, dy0, dx1, dy1) ou uma lista deles: a partir desse andar a planta encolhe (torre sobre
    embasamento, pirâmide em degraus); o que sobra vira terraço com platibanda. base/back = 'g' (vitrine) ou 'l' (serviço) no térreo, faces sul / leste.
    Devolve dict com interior por nível (levels), paredes, portas e bbox."""
    vis = VISUAL.get(zone, VISUAL['core'])
    fam = fam or vis['fam']
    inner = inner or vis['inner'][(len(buildings) * 7) % len(vis['inner'])]
    inner_st = inner if inner in STYLES else 'i_' + inner
    recua = (lambda base_, k: base_) if livre else (lambda base_, k: erode(base_, U0, k))     # livre: torre sem recuo (farol, sobre a água)
    U0 = cells_of(rects)
    inner0, walls0, eN, eW = footprint(U0)
    dpos = []
    for d in doors_:
        p = door_spot(inner0, walls0, eN, eW, d[0], d[1] if len(d) > 1 else None) if isinstance(d[0], str) else tuple(d)
        if p is not None and p in walls0:
            dpos.append(p)
    if doors_ and not dpos:                       # prédio sem porta válida não é construído
        return None
    bases = [(0, U0)]
    xs = [p[0] for p in U0]; ys = [p[1] for p in U0]
    for (at, a, b_, c, d_) in ([tower] if tower and not isinstance(tower[0], tuple) else tower or ()):
        bases.append((at, {(x, y) for (x, y) in U0 if min(xs) + a <= x <= max(xs) - c and min(ys) + b_ <= y <= max(ys) - d_}))
    base_of = lambda k: [u for at, u in bases if at <= k][-1]
    plan = []
    for k in range(floors):
        Uk = recua(base_of(k), k)
        ik = footprint(Uk)[0] if Uk else set()
        if k and (len(ik) < 9 or max(p[0] for p in ik) - min(p[0] for p in ik) < 2 or max(p[1] for p in ik) - min(p[1] for p in ik) < 2):
            break                                  # não cabe mais um andar útil
        if k and not (_conexo(ik) and _tem_lance(footprint(plan[-1])[0], ik)):
            break                                  # a planta recuada partiu em pedaços ou não comporta a escada
        plan.append(Uk)
    floors = len(plan)
    levels = {}
    for k, Uk in enumerate(plan):
        zz = z - k
        ik, wk, eN, eW = footprint(Uk)
        fg = floor if k == 0 else (upper_floor or floor)
        for (x, y) in ik | wk:
            ground(x, y, fg, zz)
            inside.add((x, y, zz))
        fs, fe = (f'{base}_{fam}', f'{back}_{fam}') if k == 0 else ('f_' + fam, 'f_' + fam)
        for (x, y) in eN:
            edge(x, y, zz, 'N', parede(Uk, x, y, 'N', fs, inner_st))
        for (x, y) in eW:
            st = parede(Uk, x, y, 'W', fe, inner_st)
            edge(x, y, zz, 'W', st)
            if st == fe:
                altura[(key(x, y, zz), 'W')] = floors - k
        levels[zz] = dict(inner=ik, walls=wk, cells=Uk, kind='piso')
    if pz:
        for (x, y) in inner0:
            T(x, y, z)['pz'] = True
    dl = []
    for (x, y) in dpos:
        typ = 'N' if key(x - 1, y, z) in edges and 'N' in edges[key(x - 1, y, z)] else 'W'
        doors[key(x, y, z)] = typ
        keep_clear.update({(x, y - 1, z), (x, y + 1, z)} if typ == 'N' else {(x - 1, y, z), (x + 1, y, z)})
        if pz:
            T(x, y, z)['pz'] = True
        dl.append((x, y, typ))
    # terraços e telhado: tudo que o andar de baixo cobre e o de cima não ocupa vira laje com platibanda
    top = z - floors
    tex = roof if isinstance(roof, str) else (vis['roof'] if roof in (ROOF_IRON, ROOF_GLASS, ROOF_TEAL, ROOF_TAR) else None)
    if roof:
        rg = piso(tex) if tex else roof
        pst, pno = 'pa_' + (parapet or fam), 'pb_' + (parapet or fam)
        for k in range(1, floors + 1):
            Up = recua(base_of(k - 1), k)
            Uk = plan[k] if k < floors else set()
            R_ = Up - Uk
            if not R_:
                continue
            zz = z - k
            ir, wr, eN, eW = footprint(R_)
            borda = footprint(Uk)[0] | footprint(Uk)[1] if Uk else set()
            for (x, y) in (ir | wr) - borda:
                ground(x, y, rg, zz)
                inside.add((x, y, zz))
            for (x, y) in eN:
                if (key(x, y, zz), 'N') not in estilo and parapet is not False:
                    edge(x, y, zz, 'N', pst if (x, y - 1) in R_ else pno)
            for (x, y) in eW:
                if (key(x, y, zz), 'W') not in estilo and parapet is not False:
                    edge(x, y, zz, 'W', pst if (x - 1, y) in R_ else pno)
            if k == floors:
                levels[zz] = dict(inner=ir, walls=wr, cells=R_, kind='telhado')
                sobe_teto = _conexo(ir) and _tem_lance(footprint(plan[-1])[0], ir)      # telhado mínimo fica só com equipamento
            else:
                levels[zz]['terraco'] = ir
    pts = inner0 | walls0
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    b = dict(name=name, zone=zone, kind=kind, inner=inner0, walls=walls0, doors=dl, floors=floors, z=z, levels=levels, fam=fam,
             inner_st=inner_st, bbox=(min(xs), min(ys), max(xs), max(ys)), area=len(inner0),
             roof=top if roof and top in levels and sobe_teto else None, tower=tower, roof_props=roof_props)
    buildings.append(b)
    return b


def nivel(b, z):
    """tiles do interior do prédio no andar z (vazio se o prédio não tem esse andar)."""
    return b['levels'][z]['inner'] if z in b['levels'] else set()


def _has_up(inner, z):
    return any(any(i in SOBE for i in T(x, y, z)['items']) for (x, y) in inner if key(x, y, z) in tiles)


def _walk_in(p, z, block=()):
    k = key(p[0], p[1], z)
    t = tiles.get(k)
    return not (t is None or t['ground'] is None or t['ground'] in DESCE or t['items'] or k in pontas
                or (k in edges and k not in doors) or p in block)


def _reach_inside(inner, starts, z, block=()):
    """tiles do interior alcançáveis no andar z a partir de starts (item, parede e buraco = bloqueio; conservador)."""
    seen, q = set(), [s for s in starts if s in inner and s not in block]
    seen.update(q)
    while q:
        x, y = q.pop()
        for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if p in seen or p not in inner:
                continue
            if not _walk_in(p, z, block):
                continue
            seen.add(p)
            q.append(p)
    return seen


def porta_terraco_todos():
    return sum(porta_terraco(b) for b in buildings)


def porta_terraco(b):
    """porta do andar da torre para o terraço do embasamento (o terraço também precisa ser alcançável)."""
    n = 0
    for z, lv in b['levels'].items():
        ter = lv.get('terraco')
        if not ter:
            continue
        cand = []
        for (x, y) in lv['walls']:
            k = key(x, y, z)
            if any(i in SOBE for i in T(x, y, z)['items']):
                continue
            if (x, y - 1) in lv['inner'] and (x, y + 1) in ter and ((X0 + x - 1, Y0 + y, z), 'N') in estilo and ((X0 + x, Y0 + y, z), 'N') in estilo:
                cand.append((0, abs(x - sum(p[0] for p in lv['inner']) / len(lv['inner'])), x, y, 'N'))
            if (x - 1, y) in lv['inner'] and (x + 1, y) in ter and ((X0 + x, Y0 + y - 1, z), 'W') in estilo and ((X0 + x, Y0 + y, z), 'W') in estilo:
                cand.append((1, abs(y - sum(p[1] for p in lv['inner']) / len(lv['inner'])), x, y, 'W'))
        if cand:
            _, _, x, y, typ = min(cand)
            doors[key(x, y, z)] = typ
            keep_clear.update({(x, y - 1, z), (x, y + 1, z)} if typ == 'N' else {(x - 1, y, z), (x + 1, y, z)})
            lv['porta_terraco'] = (x, y, typ)
            n += 1
    return n


def connect_floors(roofs=True):
    """Escadas em todo prédio de 2+ andares: térreo -> 1º -> ... -> último andar e, com roofs, até o telhado
    (alçapão na laje, dentro da platibanda). Uma escada por lance, em (x,y) diferentes a cada andar (nunca
    empilhadas), encostada numa parede e longe da porta; degrau, chegada em cima (x,y-1) e saída do buraco
    embaixo (x,y+1) livres e alcançáveis. Lances que o prédio já tem (escadas feitas à mão) são respeitados.
    Devolve (lances criados, [prédios onde algum lance não coube])."""
    made, fails = 0, []
    for b in buildings:
        if b['floors'] + (1 if b.get('roof') is not None else 0) < 2 or b.get('kind') == 'temple' or (b['floors'] < 2 and not b.get('subir')):
            continue
        z0 = b['z']
        levels = [z0 - i for i in range(b['floors'])]
        if not (roofs and b.get('roof') is not None):
            levels = levels[:-1]
        starts = []                                     # térreo: o lado de dentro de cada porta
        for (x, y, typ) in b['doors']:
            starts += [(x, y - 1), (x, y + 1)] if typ == 'N' else [(x - 1, y), (x + 1, y)]
        dx0 = sum(p[0] for p in starts) / max(1, len(starts)); dy0 = sum(p[1] for p in starts) / max(1, len(starts))
        for z in levels:
            inner, acima = nivel(b, z), nivel(b, z - 1)
            if _has_up(inner, z):
                ups = [(x, y) for (x, y) in inner if any(i in SOBE for i in T(x, y, z)['items'])]
                starts = [(x, y - 1) for (x, y) in ups]
                continue
            best = None
            for attempt in (0, 1):
                if attempt == 1:
                    if best is not None or b.get('name'):
                        break
                    for (x, y) in inner | acima:        # andar lotado: tira a mobília para caber a escada
                        for zz in (z, z - 1):
                            t = tiles.get(key(x, y, zz))
                            if t and key(x, y, zz) not in edges:
                                t['items'] = [i for i in t['items'] if i in SOBE]
                region = _reach_inside(inner, starts, z)
                best = _pick_stair(inner, acima, region, z, dx0, dy0)
            if best is None:
                fails.append((b.get('name') or b.get('kind'), b['bbox'], z))
                break
            _, x, y = best
            stairs(x, y, z, b.get('escada') or ESCADA_FAM.get(b['fam'], 'caracol'))
            made += 1
            starts = [(x, y - 1)]
            dx0, dy0 = x, y
    return made, fails


def _pick_stair(inner, acima, region, z, dx0, dy0):
    """melhor tile para a escada do andar z: degrau, saída do buraco (x,y+1) e chegada em cima (x,y-1) livres.
    A caixa de escada fica no canto sudeste (única quina que não muda de lugar quando os andares recuam), alternando dois
    pontos da parede leste para nunca empilhar; sem espaço ali, vale a parede mais longe da entrada. A parede norte, que é
    a vista principal da sala, fica livre para a cena."""
    n_up = sum(1 for p in acima if _walk_in(p, z - 1))
    x1 = max(p[0] for p in inner); y1 = max(p[1] for p in inner if p[0] == x1); y0 = min(p[1] for p in inner)
    alvo = (x1, y1 - (1 if z % 2 else 4))
    cand = []
    for (x, y) in sorted(region):
        if (x, y - 1) not in acima or (x, y) not in acima or (x, y + 1) not in region:
            continue
        if not free(x, y, z) or (x, y + 1, z) in keep_clear or T(x, y + 1, z)['items']:
            continue
        if not free(x, y, z - 1) or not free(x, y - 1, z - 1):
            continue
        leste, oeste = (x + 1, y) not in inner, (x - 1, y) not in inner
        cand.append((100 * ((x, y) == alvo) + 9 * leste + 6 * oeste + min(4, y - y0) + 0.5 * min(12, abs(x - dx0) + abs(y - dy0)), x, y))
    for sc, x, y in sorted(cand, key=lambda c: (-c[0], c[1], c[2])):
        # a chegada lá em cima precisa dar acesso à maior parte do andar (o buraco desta escada não pode isolá-la)
        if len(_reach_inside(acima, [(x, y - 1)], z - 1, block={(x, y)})) >= max(2, 0.6 * (n_up - 1)):
            return sc, x, y
    return None


def room(x0, y0, x1, y1, z=7, floor=IRON, style='tess', door=(), pz=False, lamps=True, all_ground=False, roof=None):
    """Compatível com o neon2: retângulo com paredes no contorno; interior x0+1..x1-1, y0+1..y1-1."""
    for y in range(y0, y1 + (1 if all_ground else 0)):
        for x in range(x0, x1 + (1 if all_ground else 0)):
            ground(x, y, floor, z)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            inside.add((x, y, z))
            if pz and x0 < x < x1 and y0 < y < y1:
                T(x, y, z)['pz'] = True
    for x in range(x0, x1):
        edge(x, y0, z, 'N', style)
        edge(x, y1, z, 'N', style)
    for y in range(y0, y1):
        edge(x0, y, z, 'W', style)
        edge(x1, y, z, 'W', style)
    for side, pos in door:
        if side in ('N', 'S'):
            dx, dy = pos, (y0 if side == 'N' else y1)
            doors[key(dx, dy, z)] = 'N'
            keep_clear.add((dx, dy - 1, z)); keep_clear.add((dx, dy + 1, z))
        else:
            dx, dy = (x0 if side == 'W' else x1), pos
            doors[key(dx, dy, z)] = 'W'
            keep_clear.add((dx - 1, dy, z)); keep_clear.add((dx + 1, dy, z))
        if pz:
            T(dx, dy, z)['pz'] = True
    if lamps and z == 7:
        for x in range(x0 + 2, x1 - 1, 4):
            if rng.random() < 0.7:
                hangs.append((key(x, y1, z), 'N'))
        for y in range(y0 + 2, y1 - 1, 4):
            if rng.random() < 0.5:
                hangs.append((key(x1, y, z), 'W'))
    if roof:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                ground(x, y, piso(roof) if isinstance(roof, str) else roof, z - 1)
                inside.add((x, y, z - 1))
    return (x0 + 1, y0 + 1, x1 - 1, y1 - 1)


def inner_box(b):
    xs = [p[0] for p in b['inner']]; ys = [p[1] for p in b['inner']]
    return (min(xs), min(ys), max(xs), max(ys))


# ---------------- paredes (finalização) ----------------
def wall_links(edges_):
    """Uma parede liga para Leste quando tem borda N, para Sul quando tem borda W."""
    links = {}
    for (x, y, z), sides in edges_.items():
        if 'N' in sides:
            links.setdefault((x, y, z), set()).add('E'); links.setdefault((x + 1, y, z), set()).add('W')
        if 'W' in sides:
            links.setdefault((x, y, z), set()).add('S'); links.setdefault((x, y + 1, z), set()).add('N')
    return links


def wall_piece(l, st):
    """Peça de parede pelos vizinhos (validado contra o mapa feito à mão do Styller):
    canto NW = pole, junção SE = L (corner), canto NE = horizontal, canto SW = vertical."""
    e, w, n, s = 'E' in l, 'W' in l, 'N' in l, 'S' in l
    if not (e or w or n or s):
        return st['pole']
    if e and s and not w and not n:
        return st['pole']
    if w and n:
        return st['corner']
    if e or w:
        return rng.choice(st['h']) if not (n or s) or (w and s) or (e and w) else rng.choice(st['v'])
    return rng.choice(st['v'])


def _platibanda(l, sh, sv, se, ss):
    """platibanda: as bordas sul e leste correm na borda sul/leste do quadro ('pa_'); norte e oeste, na borda norte/oeste ('pb_'), no
    prumo da fachada de baixo. Os cantos ligam as duas linhas."""
    f = STYLES[sh or sv or se or ss]['par']; fora = lambda q: q.startswith('pb_'); p = lambda q: [PIDS[f'pb_{f}_{q}']]
    if l == {'E', 'S'}: return p('nw') if fora(se) else [STYLES['pa_' + f]['pole']]
    if l == {'W', 'S'}: return p('ne') if fora(sh) else p('c_sw')
    if l == {'N', 'E'}: return p('sw') if fora(sv) else p('c_ne')
    if l == {'W', 'N'}: return p('c_nw') if fora(sh) else [STYLES['pa_' + f]['corner']]
    return [STYLES[q][k][0] for q, k in ((sv, 'v'), (sh, 'h')) if q] or [STYLES['pa_' + f]['pole']]


def _pecas(l, sh, sv, se, ss, recua=True):
    """itens de parede de um ponto. sh = estilo do trecho que chega de oeste (ocupa este quadro na horizontal), sv = do
    trecho que chega do norte (vertical), se/ss = trechos que saem para leste/sul. recua = o andar de cima começa um quadro para
    dentro (a quina fecha reta); senão a torre sobe a prumo e a quina é só a pilastra."""
    a = sh or sv or se or ss
    if len({STYLES[q].get('par') for q in (sh, sv, se, ss) if q}) == 1 and STYLES[a].get('par'):
        return _platibanda(l, sh, sv, se, ss)
    if not STYLES[a].get('novo'):
        if all(q is None or not STYLES[q].get('novo') for q in (sh, sv, se, ss)):
            return [wall_piece(l, STYLES[a])]
    h = lambda st: rng.choice(STYLES[st]['h'])
    v = lambda st: rng.choice(STYLES[st]['v'])
    costas = lambda st: st if STYLES[st].get('novo') else 'i_claro'      # topo da parede de dentro visto da rua: sempre o mesmo cinza
    if sh and sv:
        if STYLES[sh].get('par') and se and STYLES[se].get('fac') and not STYLES[sv].get('fac'):      # a mureta do terraço encosta na quina da torre:
            return [h(sh), PIDS['qr_' + STYLES[se]['fac']]]                                          # pilastra no lugar do topo da parede de dentro
        if STYLES[sv].get('par') and ss and STYLES[ss].get('fac') and not STYLES[sh].get('fac'):
            return [v(sv), PIDS['qr_' + STYLES[ss]['fac']]]
        fh, fv = STYLES[sh].get('fac'), STYLES[sv].get('fac')
        if sh == sv or (fh and fh == fv):
            return [STYLES[sh]['corner']]
        return [v(sv), h(sh)] if fh and not fv else [h(sh), v(sv)]        # a fachada por último
    if sh:
        if l == {'W', 'S'} and ss and STYLES[ss].get('fac'):                 # a fachada leste nasce aqui: quina com a cara do prédio
            return [h(costas(sh)), PIDS[STYLES[ss]['quina'] + 'ne'] if recua else PIDS['qr_' + STYLES[ss]['fac']]]
        return [STYLES[sh]['ne'] if l == {'W', 'S'} and 'ne' in STYLES[sh] else h(sh)]
    if sv:
        if l == {'N', 'E'} and se and STYLES[se].get('fac'):
            return [v(costas(sv)), PIDS[STYLES[se]['quina'] + 'sw'] if recua else PIDS['qr_' + STYLES[se]['fac']]]
        return [STYLES[sv]['sw'] if l == {'N', 'E'} and 'sw' in STYLES[sv] else v(sv)]
    q = next((q for q in (ss, se) if q and 'pole' in STYLES[q]), None)
    return [STYLES[q]['pole'] if q else STYLES['i_escuro']['pole']]


def finalize():
    links = wall_links(edges); retas = {v for q, v in PIDS.items() if q.startswith('qr_')}
    for k, l in links.items():
        x, y, z = k
        sh, sv = estilo.get(((x - 1, y, z), 'N')), estilo.get(((x, y - 1, z), 'W'))
        t = tiles.setdefault(k, {'ground': None, 'items': []})
        d = doors.get(k)
        st = STYLES.get(sh if d == 'N' else sv) if d else None
        if d and st:
            pc = [st.get('door_h' if d == 'N' else 'door_v', DOOR_H if d == 'N' else DOOR_V)]
        else:
            pc = _pecas(l, sh, sv, estilo.get((k, 'N')), estilo.get((k, 'W')), (x, y, z - 1) not in links)
        t['items'] = pc + [i for i in t['items'] if i != STREET_LAMP]
        if pc[-1] in retas:                         # quina a prumo: o canto do quadro é do lado de fora; mostra o que está embaixo
            if len(l) == 3:                         # terraço ao lado: o quadro é piso do terraço
                t['ground'] = tiles[(x - 1, y, z) if STYLES[sh].get('par') else (x, y - 1, z)]['ground']
            elif z < 7:
                t['ground'] = None
            continue
        if t['ground'] is None:
            t['ground'] = rng.choice(IRON)


_TEX_DE = {v: k[2:] for k, v in PIDS.items() if isinstance(v, int) and k.startswith('p_')
           and not k.endswith(('_n', '_w', '_nw', '_sa', '_sb', '_san', '_sbn')) and k + '_n' in PIDS}
_GUIA = {PIDS['side_c' + c]: 'side_c' + c for c in ('E', 'NE', 'SE')}


def shade_floors():
    """troca o piso junto às paredes pela variante com sombra (última coisa a rodar: o resto do gerador compara ids de
    piso). Parede ao norte/oeste = sombra de contato; fachada leste alta = sombra do prédio sobre a rua."""
    n = 0
    sol = {}
    for (k, side), h in altura.items():                       # a fachada leste do trecho (x,y)-(x,y+1) fica no quadro (x,y+1)
        x, y, z = k[0], k[1] + 1, k[2]
        if (x, y, z) in doors:
            continue
        a, b = ('sa', 'sa' if h >= 5 else 'sb') if h >= 3 else ('sb', None) if h == 2 else (None, None)
        if a:
            sol[(x + 1, y, z)] = a
            if b and ((x + 1, y - 1, z), 'W') not in estilo:
                sol.setdefault((x + 2, y, z), b)
    for k, t in tiles.items():
        g = t['ground']
        x, y, z = k
        if g in _GUIA:
            s_ = sol.get(k)
            if s_ and _GUIA[g] + '_' + s_ in PIDS:
                t['ground'] = PIDS[_GUIA[g] + '_' + s_]; n += 1
            continue
        tx = _TEX_DE.get(g)
        if tx is None:
            if g != WALK[0] and g not in _LADO:
                continue
            tx = 'calcada'
        norte = ((x - 1, y - 1, z), 'N') in estilo and (x, y - 1, z) not in doors
        oeste = ((x - 1, y - 1, z), 'W') in estilo and (x - 1, y, z) not in doors
        s_ = sol.get(k)
        suf = ('_' + s_ + ('n' if norte else '')) if s_ else ('_n' if norte and not oeste else '_w' if oeste and not norte else '_nw' if norte else '')
        if suf:
            t['ground'] = PIDS['p_' + tx + suf]; n += 1
    return n


_LADO = {PIDS['side_%d' % i] for i in range(3)}


# ---------------- gerador de lotes (fachadas variadas) ----------------
SHAPES = ('rect', 'rect', 'rect', 'L', 'L', 'notch', 'T', 'court')


def shape_rects(x0, y0, x1, y1, shape, front, rnd):
    """Retângulos de um prédio no lote (x0,y0)-(x1,y1) com a fachada 'front' (N/S/E/W)."""
    w, h = x1 - x0, y1 - y0
    if shape == 'L' and w >= 9 and h >= 9:
        cx = x0 + rnd.randint(w // 3, 2 * w // 3); cy = y0 + rnd.randint(h // 3, 2 * h // 3)
        corner = rnd.choice(('NE', 'NW', 'SE', 'SW'))
        # recorta um canto que NÃO fique na fachada inteira
        if front == 'S' and corner[0] == 'S':
            corner = 'N' + corner[1]
        if front == 'N' and corner[0] == 'N':
            corner = 'S' + corner[1]
        if front == 'E' and corner[1] == 'E':
            corner = corner[0] + 'W'
        if front == 'W' and corner[1] == 'W':
            corner = corner[0] + 'E'
        if corner == 'NE':
            return [(x0, cy, x1, y1), (x0, y0, cx, cy + 1)]
        if corner == 'NW':
            return [(x0, cy, x1, y1), (cx, y0, x1, cy + 1)]
        if corner == 'SE':
            return [(x0, y0, x1, cy), (x0, cy - 1, cx, y1)]
        return [(x0, y0, x1, cy), (cx, cy - 1, x1, y1)]
    if shape == 'notch' and w >= 10 and h >= 8:
        # fachada recortada: recuo no meio da frente (entrada coberta)
        a = x0 + w // 3; b = x1 - w // 3
        if front == 'S':
            return [(x0, y0, x1, y1 - 2), (x0, y1 - 3, a, y1), (b, y1 - 3, x1, y1)]
        if front == 'N':
            return [(x0, y0 + 2, x1, y1), (x0, y0, a, y0 + 3), (b, y0, x1, y0 + 3)]
    if shape == 'T' and w >= 12 and h >= 9:
        a = x0 + w // 4; b = x1 - w // 4
        if front in 'SN':
            my = (y0 + y1) // 2
            if front == 'S':
                return [(x0, y0, x1, my), (a, my - 1, b, y1)]
            return [(x0, my, x1, y1), (a, y0, b, my + 1)]
    if shape == 'court' and w >= 14 and h >= 12:
        return [(x0, y0, x1, y0 + 4), (x0, y1 - 4, x1, y1), (x0, y0, x0 + 4, y1), (x1 - 4, y0, x1, y1)]
    return [(x0, y0, x1, y1)]


def frontage_row(x0, x1, ys, front, widths, depths, gap=(1, 2), setback=(0, 1), rnd=None, floors_p=((1, 0.7), (2, 0.3)),
                 shapes=SHAPES, floor_pal=(IRON,), style='tess', zone=None, roof=ROOF_IRON, deco=(),
                 avoid=None):
    """Fila de prédios ao longo de uma rua horizontal. ys = y da linha de fachada (calçada fica além dela).
    front='S': a rua fica ao sul (prédio cresce para o norte a partir de ys); front='N': rua ao norte."""
    rnd = rnd or rng
    out = []
    x = x0
    while x + widths[0] <= x1:
        w = rnd.randint(*widths)
        if x1 - (x + w) < widths[0]:
            w = x1 - x
        d = rnd.randint(*depths)
        sb = rnd.randint(*setback)
        if front == 'S':
            by1 = ys - sb; by0 = by1 - d
        else:
            by0 = ys + sb; by1 = by0 + d
        shape = rnd.choice(shapes)
        rects = shape_rects(x, by0, x + w, by1, shape, front, rnd)
        if (avoid is None or not avoid(x, by0, x + w, by1)) and can_build(rects, m=1):
            fl = 1
            r = rnd.random()
            acc = 0
            for f, p in floors_p:
                acc += p
                if r <= acc:
                    fl = f; break
            b = build(rects, floor=rnd.choice(floor_pal), style=style, doors_=[(front, x + w // 2)], zone=zone,
                      roof=roof, floors=fl)
            if b:
                if deco:
                    scatter(inner_box(b), deco, rnd.randint(1, 3))
                out.append(b)
            x += w + rnd.randint(*gap) + 1
        else:
            x += 2
    return out


def frontage_col(y0, y1, xs, front, widths, depths, gap=(1, 2), setback=(0, 1), rnd=None, floors_p=((1, 0.7), (2, 0.3)),
                 shapes=('rect', 'rect', 'L'), floor_pal=(IRON,), style='tess', zone=None, roof=ROOF_IRON, deco=(),
                 avoid=None):
    """Fila de prédios ao longo de uma rua vertical; front='E' rua a leste (prédio cresce para oeste a partir de xs)."""
    rnd = rnd or rng
    out = []
    y = y0
    while y + widths[0] <= y1:
        w = rnd.randint(*widths)
        if y1 - (y + w) < widths[0]:
            w = y1 - y
        d = rnd.randint(*depths)
        sb = rnd.randint(*setback)
        if front == 'E':
            bx1 = xs - sb; bx0 = bx1 - d
        else:
            bx0 = xs + sb; bx1 = bx0 + d
        shape = rnd.choice(shapes)
        rects = shape_rects(bx0, y, bx1, y + w, shape, front, rnd)
        if (avoid is None or not avoid(bx0, y, bx1, y + w)) and can_build(rects, m=1):
            fl = 1
            r = rnd.random(); acc = 0
            for f, p in floors_p:
                acc += p
                if r <= acc:
                    fl = f; break
            b = build(rects, floor=rnd.choice(floor_pal), style=style, doors_=[(front, y + w // 2)], zone=zone,
                      roof=roof, floors=fl)
            if b:
                if deco:
                    scatter(inner_box(b), deco, rnd.randint(1, 3))
                out.append(b)
            y += w + rnd.randint(*gap) + 1
        else:
            y += 2
    return out


def pack_block(area, rnd=None, sizes=((7, 13), (7, 11)), shapes=SHAPES, floor_pal=(IRON,), style='tess', zone=None,
               roof=ROOF_IRON, floors_p=((1, 0.65), (2, 0.35)), deco=(), tries=400, min_gap=1, door_to=None):
    """Enche uma área irregular com prédios de tamanhos sorteados (do maior para o menor), cada um com a
    porta voltada para o lado mais próximo de um ponto andável de fora (door_to(x,y) -> bool)."""
    rnd = rnd or rng
    x0, y0, x1, y1 = area
    placed = []
    for _ in range(tries):
        w = rnd.randint(*sizes[0]); h = rnd.randint(*sizes[1])
        if x1 - x0 < w or y1 - y0 < h:
            continue
        bx = rnd.randint(x0, x1 - w); by = rnd.randint(y0, y1 - h)
        shape = rnd.choice(shapes)
        # porta para o lado com saída
        sides = []
        for side, (px, py, dx, dy) in (('S', ((bx + bx + w) // 2, by + h, 0, 1)), ('N', ((bx + bx + w) // 2, by, 0, -1)),
                                        ('E', (bx + w, (by + by + h) // 2, 1, 0)), ('W', (bx, (by + by + h) // 2, -1, 0))):
            dist = 99
            for dd in range(1, 6):
                if door_to and door_to(px + dx * dd, py + dy * dd):
                    dist = dd; break
            sides.append((dist, rnd.random(), side))
        sides.sort()
        side = sides[0][2]
        if sides[0][0] == 99:
            continue
        rects = shape_rects(bx, by, bx + w, by + h, shape, side, rnd)
        if not can_build(rects, m=min_gap):
            continue
        r = rnd.random(); acc = 0; fl = 1
        for f, p in floors_p:
            acc += p
            if r <= acc:
                fl = f; break
        b = build(rects, floor=rnd.choice(floor_pal), style=style,
                  doors_=[(side, (bx + bx + w) // 2 if side in 'NS' else (by + by + h) // 2)], zone=zone, roof=roof, floors=fl)
        if b:
            if deco:
                scatter(inner_box(b), deco, rnd.randint(1, 3))
            placed.append(b)
    return placed


def _floors(rnd, floors_p):
    r = rnd.random(); acc = 0
    for f, p in floors_p:
        acc += p
        if r <= acc:
            return f
    return floors_p[-1][0]


def infill(area, rnd=None, sizes=((6, 12), (6, 10)), gap=1, shapes=SHAPES, floor_pal=(IRON,), style='tess', zone=None,
           roof=ROOF_IRON, floors_p=((1, 0.5), (2, 0.35), (3, 0.15)), deco=(), front=None, open_p=0.0,
           mask=None, tries=5, kind='generic'):
    """Preenchimento denso por varredura (linha a linha): em cada ponto livre tenta um prédio de tamanho e
    forma sorteados; a porta vai para o lado mais 'público' (front(x,y) -> nota: 2 rua/praça, 1 beco, 0 não).
    gap = largura mínima dos becos entre prédios. open_p = chance de deixar um respiro (pátio) no lugar."""
    rnd = rnd or rng
    x0, y0, x1, y1 = area
    placed = []

    def ok0(x, y):
        if mask is not None and (x, y) not in mask:
            return False
        t = tiles.get(key(x, y, 7))
        return (t is not None and t['ground'] is not None and t['ground'] not in WATER and not t['items']
                and (x, y) not in reserved and (x, y, 7) not in inside and key(x, y, 7) not in edges)

    for y in range(y0, y1 + 1):
        x = x0
        while x <= x1:
            if not ok0(x, y):
                x += 1
                continue
            if open_p and rnd.random() < open_p:
                x += rnd.randint(4, 8)
                continue
            done = None
            for attempt in range(tries):
                w = rnd.randint(*sizes[0]); h = rnd.randint(*sizes[1])
                if attempt >= tries - 2:
                    w = max(sizes[0][0], w - 4); h = max(sizes[1][0], h - 4)
                if x + w > x1 or y + h > y1:
                    w = min(w, x1 - x); h = min(h, y1 - y)
                    if w < sizes[0][0] or h < sizes[1][0]:
                        continue
                mx, my = x + w // 2, y + h // 2
                outs = {'S': (mx, y + h + 1), 'N': (mx, y - 1), 'E': (x + w + 1, my), 'W': (x - 1, my)}
                cand = []
                for side, (ox, oy) in outs.items():
                    sc = front(ox, oy) if front else (1 if ok0(ox, oy) or (ox, oy) in reserved else 0)
                    if sc > 0:
                        cand.append((sc + rnd.random() * 0.5 + (0.3 if side == 'S' else 0), side))
                if not cand:
                    continue
                side = max(cand)[1]
                rects = shape_rects(x, y, x + w, y + h, rnd.choice(shapes), side, rnd)
                if not can_build(rects, m=gap):
                    continue
                b = build(rects, floor=rnd.choice(floor_pal), style=style, doors_=[(side, mx if side in 'NS' else my)],
                          zone=zone, roof=roof, floors=_floors(rnd, floors_p), kind=kind)
                if b:
                    done = b
                    break
            if done:
                placed.append(done)
                if deco:
                    scatter(inner_box(done), deco, rnd.randint(1, 3), rnd=rnd)
                x = done['bbox'][2] + gap + 1
            else:
                x += 1
    return placed


def enclose(pts, z, style='clean', floor=IRON):
    """Paredes em volta de um conjunto de pisos (túneis, plataformas): o próprio conjunto fica como interior."""
    U = set()
    for (x, y) in pts:
        U.update({(x - 1, y - 1), (x, y - 1), (x - 1, y), (x, y)})
    inner, walls, eN, eW = footprint(U)
    for (x, y) in walls | inner:
        if gnd(x, y, z) is None:
            ground(x, y, floor, z)
    for (x, y) in eN:
        edge(x, y, z, 'N', style)
    for (x, y) in eW:
        edge(x, y, z, 'W', style)
    return inner
