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
from collections import deque

rng = random.Random(7077)
X0, Y0 = 15380, 15380
N = 260
OUT = 6
TOWN_ID, TOWN_NAME, DEPOT_ID = 104, 'Neon City', 104

# ---------------- paleta (ids do servidor) ----------------
ROAD = [10766, 10767, 10768, 10769, 10770, 10771, 10772, 10773, 10774]
WALK = [30294, 30295, 30296, 30297, 30298, 30299, 30300]
MARBLE = [407, 407, 407, 7351]
GLASS = [27986, 27987, 27988, 27989, 27990]
TEAL = [27632, 27633, 27634, 27635, 27636, 27637, 27638, 27639]
WHITE = [9672, 22303, 26020]
IRON = [9192, 9195, 9201, 9192, 9195]
IRON_GREEN = [9199, 9200]
HAZARD = 9198
GLOW = 20292                      # grade metálica com brilho: SÓ em asfalto (conta como rua) ou dentro de prédio
WASTE = [10846, 10847, 10848, 10849, 10850, 10851, 10852, 10853, 10854, 10855, 10856]
WATER = [4608, 4609, 4610, 4611, 4612, 4613]
UP_STAIRS, DOWN_HOLE = 9573, 9574
BRIDGE = [11856, 11857, 11858, 11859]      # piso de ponte
GRATE = [29645, 29651]                      # grade metálica (passarelas, docas)
ROOF_IRON = [9192, 9195, 9201]
ROOF_TAR = [920]
ROOF_GLASS = GLASS
ROOF_TEAL = TEAL

STYLES = {
    'iron': dict(h=[9210] * 6 + [9211, 9212, 9223, 26050, 26051, 26052, 26060],
                 v=[9207] * 6 + [9208, 9209, 9222, 26047, 26048, 26049, 26059], corner=9215, pole=9213),
    'clean': dict(h=[9210], v=[9207], corner=9215, pole=9213),
    'tess': dict(h=[30308], v=[30309], corner=30310, pole=30311),
}
ALL_H = set(i for st in STYLES.values() for i in st['h'])
ALL_V = set(i for st in STYLES.values() for i in st['v'])

# ---------------- v8: itens do pacote (fachadas com janelas, parapeito, laje, cobertura) ----------------
# O pack.py grava os ids em pack_out/ids.json; sem pacote o gerador cai nas peças originais.
_PIDS_PATH = os.environ.get('NEON_PACK_IDS')
PIDS = json.load(open(_PIDS_PATH)) if _PIDS_PATH and os.path.exists(_PIDS_PATH) else {}
DEPTH = 'fach_urb_h0' in PIDS
PARAPET_COLOR = {'matrix': 'verde', 'core': 'ciano', 'chiba': 'roxo', 'chuva': 'rosa', 'murada': 'rosa', 'kabuki': 'amarelo',
                 'mega': 'roxo', 'sprawl': 'amarelo', 'porto': 'ciano'}
LAJE, LAJE_MX = list(ROOF_IRON), list(ROOF_GLASS)
if DEPTH:
    for _st in ('urb', 'mx'):
        STYLES['fach_' + _st] = dict(h=[PIDS[f'fach_{_st}_h{i}'] for i in range(3)], v=[PIDS[f'fach_{_st}_v{i}'] for i in range(3)],
                                     corner=PIDS[f'fach_{_st}_corner'], pole=PIDS[f'fach_{_st}_pole'])
    for _c in set(PARAPET_COLOR.values()) | {'ciano'}:
        STYLES['parap_' + _c] = dict(h=[PIDS[f'parap_{_c}_h']], v=[PIDS[f'parap_{_c}_v']], corner=PIDS[f'parap_{_c}_corner'],
                                     pole=PIDS[f'parap_{_c}_pole'])
    for _st, _k in (('branco', 'parede_branca'), ('balaustre', 'balaustre')):
        if f'{_k}_h' in PIDS:
            STYLES[_st] = dict(h=[PIDS[f'{_k}_h']], v=[PIDS[f'{_k}_v']], corner=PIDS[f'{_k}_corner'], pole=PIDS[f'{_k}_pole'])
    LAJE = [PIDS['laje_0']] * 4 + [PIDS['laje_1'], PIDS['laje_2']]
    LAJE_MX = [PIDS['laje_mx']]
    ALL_H = set(i for st in STYLES.values() for i in st['h'])      # paredes novas também são estrutura
    ALL_V = set(i for st in STYLES.values() for i in st['v'])
DOOR_H, DOOR_V = 9271, 9268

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
LOCKER = 21129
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
doors = {}
hangs = []
keep_clear = set()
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
    return (t is not None and t['ground'] is not None and not t['items'] and k not in edges
            and (x, y, z) not in keep_clear and t['ground'] not in WATER and t['ground'] != DOWN_HOLE)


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
    edges.setdefault(k, set()).add(side)
    styles[k] = style


def landmark(name, x, y, z=7, ref=''):
    landmarks.append((name, X0 + x, Y0 + y, z, ref))


def node(name, x, y):
    nodes.append((name, x, y))


def sign(x, y, text, z=7, item=None):
    if not free(x, y, z):
        for dx, dy in ((1, 0), (-1, 0), (2, 0), (-2, 0), (0, 1), (1, 1), (-1, 1), (0, -1)):
            if free(x + dx, y + dy, z):
                x, y = x + dx, y + dy
                break
        else:
            return False
    put(x, y, ('desc', item or SIGN[0], text), z)
    return True


def stairs(x, y, z):
    """Escada em caracol do andar z para z-1 em (x,y). Chega-se em cima em (x, y-1)."""
    put(x, y, UP_STAIRS, z)
    ground(x, y, DOWN_HOLE, z - 1)
    keep_clear.update({(x, y + 1, z), (x, y - 1, z - 1), (x, y, z - 1), (x - 1, y, z), (x, y - 1, z)})


def hole_down(x, y, z=7, floor_below=IRON):
    """Buraco/escada para o subsolo: desce em (x,y,z) -> sobe em (x,y,z+1); sai embaixo em (x, y+1)."""
    t = T(x, y, z)
    t['items'] = []
    edges.pop(key(x, y, z), None)
    ground(x, y, DOWN_HOLE, z)
    if gnd(x, y + 1, z + 1) is None:
        ground(x, y + 1, floor_below, z + 1)
    if gnd(x, y, z + 1) is None:
        ground(x, y, floor_below, z + 1)
    put(x, y, UP_STAIRS, z + 1)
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


def build(rects, z=7, floor=IRON, style='tess', doors_=(), pz=False, lamps=True, roof=ROOF_IRON,
          floors=1, name=None, zone=None, upper_floor=None, roof_props=None, kind='generic', facade=None, parapet=None):
    """Prédio com planta = união de retângulos. doors_: [(lado, pos)] ou [(x, y)] em ponto de parede.
    floors: andares visíveis (z, z-1, ...); o último recebe telhado (roof) por cima.
    Profundidade (v8): os andares de cima usam a fachada com janelas (facade, padrão pela zona), o telhado de laje
    ganha parapeito com neon na borda (parapet = cor, False = sem) e equipamentos de cobertura organizados.
    Devolve dict com interior, paredes, portas e bbox."""
    U = cells_of(rects)
    inner, walls, eN, eW = footprint(U)
    pts = inner | walls
    # portas primeiro: prédio sem porta válida não é construído
    dpos = []
    for d in doors_:
        p = door_spot(inner, walls, eN, eW, d[0], d[1] if len(d) > 1 else None) if isinstance(d[0], str) else tuple(d)
        if p is None or p not in walls:
            if doors_ and not dpos and d is doors_[-1]:
                return None
            continue
        dpos.append(p)
    if doors_ and not dpos:
        return None
    flist = [z - i for i in range(floors)]
    if DEPTH and facade is None:
        facade = 'fach_mx' if zone == 'matrix' else 'fach_urb'
    for zz in flist:
        st_z = style if (zz == z or not DEPTH or not facade) else facade
        for (x, y) in pts:
            ground(x, y, floor if zz == z else (upper_floor or IRON), zz)
            inside.add((x, y, zz))
        for (x, y) in eN:
            edge(x, y, zz, 'N', st_z)
        for (x, y) in eW:
            edge(x, y, zz, 'W', st_z)
    if pz:
        for (x, y) in inner:
            T(x, y, z)['pz'] = True
    dl = []
    for (x, y) in dpos:
        typ = 'N' if (x, y) in eN else 'W'
        doors[key(x, y, z)] = typ
        if typ == 'N':
            keep_clear.add((x, y - 1, z)); keep_clear.add((x, y + 1, z))
        else:
            keep_clear.add((x - 1, y, z)); keep_clear.add((x + 1, y, z))
        if pz:
            T(x, y, z)['pz'] = True
        dl.append((x, y, typ))
    if lamps and z == 7:
        for (x, y) in eN:
            if (x, y - 1) in inner and (x, y + 1) not in pts and x % 4 == 2 and rng.random() < 0.7:
                hangs.append((key(x, y, z), 'N'))
        for (x, y) in eW:
            if (x - 1, y) in inner and (x + 1, y) not in pts and y % 4 == 2 and rng.random() < 0.5:
                hangs.append((key(x, y, z), 'W'))
    top = z - floors
    if roof:
        slab = DEPTH and kind != 'temple' and (roof is ROOF_IRON or roof is ROOF_GLASS or roof is ROOF_TEAL)
        if slab:
            roof = LAJE_MX if zone == 'matrix' else LAJE
        for (x, y) in pts:
            ground(x, y, roof, top)
            inside.add((x, y, top))
        if slab and parapet is not False:
            pst = 'parap_' + (parapet or PARAPET_COLOR.get(zone, 'ciano'))
            for (x, y) in eN:
                edge(x, y, top, 'N', pst)
            for (x, y) in eW:
                edge(x, y, top, 'W', pst)
        if roof_props is not False:
            rooftop(inner, top, roof_props, floors=floors)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    b = dict(name=name, zone=zone, kind=kind, inner=inner, walls=walls, doors=dl, floors=floors, z=z,
             bbox=(min(xs), min(ys), max(xs), max(ys)), area=len(inner), roof=top if roof else None)
    buildings.append(b)
    return b


def _has_up(inner, z):
    return any(any(i == UP_STAIRS for i in T(x, y, z)['items']) for (x, y) in inner if key(x, y, z) in tiles)


def _walk_in(p, z, block=()):
    t = tiles.get(key(p[0], p[1], z))
    return not (t is None or t['ground'] is None or t['ground'] == DOWN_HOLE or t['items'] or key(p[0], p[1], z) in edges
                or p in block)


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


def connect_floors(roofs=True):
    """Escadas em todo prédio de 2+ andares: térreo -> 1º -> ... -> último andar e, com roofs, até o telhado
    (alçapão na laje, dentro da platibanda). Uma escada por lance, em (x,y) diferentes a cada andar (nunca
    empilhadas), encostada numa parede e longe da porta; degrau, chegada em cima (x,y-1) e saída do buraco
    embaixo (x,y+1) livres e alcançáveis. Lances que o prédio já tem (escadas feitas à mão) são respeitados.
    Devolve (lances criados, [prédios onde algum lance não coube])."""
    made, fails = 0, []
    for b in buildings:
        if b['floors'] < 2 or b.get('kind') == 'temple':
            continue
        inner, z0 = b['inner'], b['z']
        top_floor = z0 - b['floors'] + 1
        levels = list(range(z0, top_floor - 1, -1))            # andares de onde se sobe
        if not (roofs and b.get('roof') is not None):
            levels = levels[:-1]
        # pontos de partida no térreo: o lado de dentro de cada porta
        starts = []
        for (x, y, typ) in b['doors']:
            starts += [(x, y - 1), (x, y + 1)] if typ == 'N' else [(x - 1, y), (x + 1, y)]
        dx0 = sum(p[0] for p in starts) / max(1, len(starts)); dy0 = sum(p[1] for p in starts) / max(1, len(starts))
        for z in levels:
            if _has_up(inner, z):
                ups = [(x, y) for (x, y) in inner if any(i == UP_STAIRS for i in T(x, y, z)['items'])]
                starts = [(x, y - 1) for (x, y) in ups]
                continue
            best = None
            for attempt in (0, 1):
                if attempt == 1:
                    if best is not None or len(inner) > 30:
                        break
                    # barraco/quiosque minúsculo lotado de mercadoria: tira a mercadoria para caber a escada
                    for (x, y) in inner:
                        for zz in (z, z - 1):
                            t = tiles.get(key(x, y, zz))
                            if t and key(x, y, zz) not in edges:
                                t['items'] = [i for i in t['items'] if i == UP_STAIRS]
                region = _reach_inside(inner, starts, z)
                best = _pick_stair(inner, region, z, dx0, dy0)
            if best is None:
                fails.append((b.get('name') or b.get('kind'), b['bbox'], z))
                break
            _, x, y = best
            stairs(x, y, z)
            made += 1
            starts = [(x, y - 1)]
            dx0, dy0 = x, y
    return made, fails


def _pick_stair(inner, region, z, dx0, dy0):
    """melhor tile para a escada do andar z: degrau, saída do buraco (x,y+1) e chegada em cima (x,y-1) livres;
    prefere encostar na parede e ficar longe da porta/da escada anterior."""
    best = None
    n_up = sum(1 for p in inner if _walk_in(p, z - 1))
    for (x, y) in sorted(region):
        if (x, y - 1) not in inner or (x, y + 1) not in region:
            continue
        if not free(x, y, z) or (x, y + 1, z) in keep_clear or T(x, y + 1, z)['items']:
            continue
        if not free(x, y, z - 1) or not free(x, y - 1, z - 1):
            continue
        # a chegada lá em cima precisa dar acesso à maior parte do andar (o buraco desta escada não pode isolá-la)
        up = _reach_inside(inner, [(x, y - 1)], z - 1, block={(x, y)})
        if len(up) < max(2, 0.6 * (n_up - 1)):
            continue
        wall = ((x - 1, y) not in inner) + ((x + 1, y) not in inner)
        score = wall * 6 + abs(x - dx0) + abs(y - dy0)
        if best is None or score > best[0]:
            best = (score, x, y)
    return best


def rooftop(inner, z, props=None, rnd=None, floors=1):
    """Telhado vivo. Com o pacote v8 e sem lista própria: equipamentos em posições que fazem sentido — fila de
    condensadoras junto à borda norte, caixa d'água no canto nordeste, antena no canto noroeste dos prédios altos e
    claraboias no eixo dos telhados grandes. Com lista (props): o sorteio antigo (telhados andáveis da Murada)."""
    rnd = rnd or rng
    if props is None and DEPTH:
        xs = [p[0] for p in inner]; ys = [p[1] for p in inner]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        cells = set(inner)

        def put_roof(x, y, it):
            t = tiles.get(key(x, y, z))
            if (x, y) in cells and t is not None and not t['items'] and key(x, y, z) not in edges:
                t['items'].append(it)
                return True
            return False
        w, h = x1 - x0 + 1, y1 - y0 + 1
        if w >= 4 and h >= 3:
            n_ac = min(4, max(1, (w - 2) // 4))
            for i in range(n_ac):
                put_roof(x0 + 1 + i * 3, y0 + 1, PIDS['ar_cond'])
        if w * h >= 36:
            put_roof(x1 - 1, y0 + 1, PIDS['caixa_agua'])
        if floors >= 3 and w >= 5:
            put_roof(x0 + 1, y1 - 1, PIDS['antena'])
        if w >= 9 and h >= 8:
            my = (y0 + y1) // 2 + 1
            for x in range(x0 + 3, x1 - 2, 3):
                put_roof(x, my, PIDS['claraboia'])
        return
    inner = sorted(inner)
    n = max(1, len(inner) // 28)
    pool = props or (VENT_GRILLE * 2 + MACHINES_SMALL + PIPES_H + BARRELS)
    for _ in range(n):
        x, y = rnd.choice(inner)
        t = tiles.get(key(x, y, z))
        if t is not None and not t['items']:
            t['items'].append(rnd.choice(pool))
    if len(inner) > 60 and rnd.random() < 0.55:
        ys = sorted({p[1] for p in inner}); xs = sorted({p[0] for p in inner})
        y = ys[len(ys) // 2]
        row = [p for p in inner if p[1] == y]
        for (x, yy) in row[1:-1]:
            if (x + y) % 3 == 0:
                t = tiles.get(key(x, yy, z))
                if t is not None and not t['items']:
                    t['items'].append(rnd.choice(NEON_FENCE_H))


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
                ground(x, y, roof, z - 1)
                inside.add((x, y, z - 1))
    return (x0 + 1, y0 + 1, x1 - 1, y1 - 1)


def inner_box(b):
    xs = [p[0] for p in b['inner']]; ys = [p[1] for p in b['inner']]
    return (min(xs), min(ys), max(xs), max(ys))


# ---------------- interiores ----------------
def furnish_bar(inner, crystals=(CR_RED, CR_CYAN)):
    x0, y0, x1, y1 = inner
    for x in range(x0 + 1, x1 - 1):
        if free(x, y0 + 1):
            put(x, y0 + 1, COUNTER_DARK)
        if x % 2 == 0 and y0 + 2 <= y1 and free(x, y0 + 2):
            put(x, y0 + 2, STOOL)
    for y in range(y0 + 4, y1 - 1, 3):
        for x in range(x0 + 2, x1 - 1, 4):
            if free(x, y) and (x, y + 1, 7) not in keep_clear:
                put(x, y, COUNTER_DARK)
                if free(x + 1, y):
                    put(x + 1, y, rng.choice([CHAIR_RED, STOOL]))
    for (x, y) in ((x0, y1), (x1, y1)):
        if free(x, y):
            put(x, y, rng.choice(crystals))


def furnish_clinic(inner):
    x0, y0, x1, y1 = inner
    for x in range(x0 + 1, x1 - 1, 3):
        if free(x, y0) and free(x, y0 + 1):
            put(x, y0, BED_HEAD); put(x, y0 + 1, BED_FOOT)
    for x in range(x0 + 1, x1, 2):
        if free(x, y1) and (x, y1 + 1, 7) not in keep_clear:
            put(x, y1, rng.choice(MACHINES_SMALL))
    if free(x1, y0):
        put(x1, y0, CR_CYAN)


def furnish_shop(inner, goods):
    x0, y0, x1, y1 = inner
    cy = y0 + 2
    for x in range(x0, x1 + 1):
        if x != (x0 + x1) // 2 and free(x, cy):
            put(x, cy, COUNTER_DARK)
    scatter((x0, y0, x1, y0 + 1), goods, max(2, (x1 - x0) // 2))


def stalls(area, goods, lamp_every=6, rows_every=4):
    """Feira ao ar livre: fileiras de balcões com mercadoria."""
    x0, y0, x1, y1 = area
    for y in range(y0, y1 + 1, rows_every):
        for x in range(x0, x1 + 1):
            if (x - x0) % 6 in (0, 1, 2) and free(x, y) and (x, y + 1, 7) not in keep_clear:
                put(x, y, COUNTER_DARK)
                if free(x, y - 1) and rng.random() < 0.6:
                    put(x, y - 1, rng.choice(goods))
        for x in range(x0 + 4, x1, lamp_every):
            if y + 2 <= y1 and free(x, y + 2):
                put(x, y + 2, STREET_LAMP)


def factory(inner):
    x0, y0, x1, y1 = inner
    mid = (y0 + y1) // 2
    for x in range(x0, x1 + 1):
        if (x, mid, 7) not in keep_clear:
            ground(x, mid, HAZARD)
    for yy in (y0 + 2, y1 - 2):
        for xx in range(x0 + 2, x1 - 1, 5):
            if free(xx, yy):
                put(xx, yy, rng.choice(MACHINES_BIG))
    scatter(inner, CRATES, (x1 - x0) // 3)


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


def finalize():
    links = wall_links(edges)
    for k, l in links.items():
        st = STYLES[styles.get(k, styles.get((k[0] - 1, k[1], k[2]), styles.get((k[0], k[1] - 1, k[2]), 'tess')))]
        t = tiles.setdefault(k, {'ground': None, 'items': []})
        d = doors.get(k)
        if d == 'N' and l <= {'E', 'W'}:
            piece = DOOR_H
        elif d == 'W' and l <= {'N', 'S'}:
            piece = DOOR_V
        else:
            piece = wall_piece(l, st)
        t['items'] = [piece] + [i for i in t['items'] if i != STREET_LAMP]
        if t['ground'] is None:
            t['ground'] = rng.choice(IRON)
    for k, side in hangs:
        t = tiles.get(k)
        if not t or not t['items'] or k in doors:
            continue
        if side == 'N' and t['items'][0] in ALL_H:
            t['items'].append(rng.choice(LAMP_H))
        elif side == 'W' and t['items'][0] in ALL_V:
            t['items'].append(rng.choice(LAMP_V))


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
                 shapes=SHAPES, floor_pal=(IRON,), style='tess', zone=None, roof=ROOF_IRON, deco=CRATES + RUBBISH,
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
                bx = inner_box(b)
                scatter(bx, deco, rnd.randint(1, 3))
                out.append(b)
            x += w + rnd.randint(*gap) + 1
        else:
            x += 2
    return out


def frontage_col(y0, y1, xs, front, widths, depths, gap=(1, 2), setback=(0, 1), rnd=None, floors_p=((1, 0.7), (2, 0.3)),
                 shapes=('rect', 'rect', 'L'), floor_pal=(IRON,), style='tess', zone=None, roof=ROOF_IRON, deco=CRATES + RUBBISH,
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
                scatter(inner_box(b), deco, rnd.randint(1, 3))
                out.append(b)
            y += w + rnd.randint(*gap) + 1
        else:
            y += 2
    return out


def pack_block(area, rnd=None, sizes=((7, 13), (7, 11)), shapes=SHAPES, floor_pal=(IRON,), style='tess', zone=None,
               roof=ROOF_IRON, floors_p=((1, 0.65), (2, 0.35)), deco=CRATES + RUBBISH, tries=400, min_gap=1, door_to=None):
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
           roof=ROOF_IRON, floors_p=((1, 0.5), (2, 0.35), (3, 0.15)), deco=CRATES + RUBBISH, front=None, open_p=0.0,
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
