"""Neon City v2 - 260x260 cyberpunk megacity for OT Gabbana (Tibia 8.60).
Districts homage: Matrix, Neuromancer, Blade Runner, Cyberpunk 2077, Ghost in the Shell, Judge Dredd.
Walls use an edge model: each tile may carry a North edge (horizontal piece) and/or a West edge
(vertical piece); both = corner, none but touched = pole."""
import random

rng = random.Random(2077)
X0, Y0 = 15380, 15380
N = 260
OUT = 6
TOWN_ID, TOWN_NAME, DEPOT_ID = 104, 'Neon City', 104

# ---------------- palette ----------------
ROAD = [10766, 10767, 10768, 10769, 10770, 10771, 10772, 10773, 10774]
WALK = [30294, 30295, 30296, 30297, 30298, 30299, 30300]
MARBLE = [407, 407, 407, 7351]
GLASS = [27986, 27987, 27988, 27989, 27990]
TEAL = [27632, 27633, 27634, 27635, 27636, 27637, 27638, 27639]
WHITE = [9672, 22303, 26020]
IRON = [9192, 9195, 9201, 9192, 9195]
IRON_GREEN = [9199, 9200]
HAZARD = 9198
GLOW = 20292
WASTE = [10846, 10847, 10848, 10849, 10850, 10851, 10852, 10853, 10854, 10855, 10856]
WATER = [4608, 4609, 4610, 4611, 4612, 4613]
UP_STAIRS, DOWN_HOLE = 9573, 9574

STYLES = {
    'iron': dict(h=[9210] * 6 + [9211, 9212, 9223, 26050, 26051, 26052, 26060],
                 v=[9207] * 6 + [9208, 9209, 9222, 26047, 26048, 26049, 26059], corner=9215, pole=9213),
    'clean': dict(h=[9210], v=[9207], corner=9215, pole=9213),
    'tess': dict(h=[30308], v=[30309], corner=30310, pole=30311),
}
ALL_H = set(i for st in STYLES.values() for i in st['h'])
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
COUNTER_DARK, COUNTER_GREEN = 16455, 16444
STOOL, CHAIR_RED, CHAIR_GREEN = 27088, 1666, 1670
BED_HEAD, BED_FOOT = 1754, 1755          # foot is south of head
SIGN = [1429, 1430, 1431, 1432]
LASER_H, LASER_V = 5071, 5072
SEWER = 430
WARNING = 27325

tiles = {}
edges = {}
styles = {}
doors = {}
hangs = []
keep_clear = set()
inside = set()
landmarks = []
stations = []


# ---------------- primitives ----------------
def key(x, y, z):
    return (X0 + x, Y0 + y, z)


def T(x, y, z=7):
    return tiles.setdefault(key(x, y, z), {'ground': None, 'items': []})


def ground(x, y, g, z=7):
    T(x, y, z)['ground'] = rng.choice(g) if isinstance(g, list) else g


def fill(x0, y0, x1, y1, g, z=7):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            ground(x, y, g, z)


def put(x, y, item, z=7):
    T(x, y, z)['items'].append(item)


def free(x, y, z=7):
    k = key(x, y, z)
    t = tiles.get(k)
    return (t is not None and t['ground'] is not None and not t['items'] and k not in edges
            and (x, y, z) not in keep_clear and t['ground'] not in WATER and t['ground'] != DOWN_HOLE)


def put_free(x, y, item, z=7):
    if free(x, y, z) and free(x, y + 1, z) or (free(x, y, z) and (x, y + 1, z) not in keep_clear):
        put(x, y, item, z)
        return True
    return False


def scatter(area, items, n, z=7):
    x0, y0, x1, y1 = area
    if x1 < x0 or y1 < y0:
        return
    for _ in range(n):
        for _t in range(25):
            x, y = rng.randint(x0, x1), rng.randint(y0, y1)
            if free(x, y, z) and (x, y + 1, z) not in keep_clear and (x, y - 1, z) not in keep_clear:
                put(x, y, rng.choice(items), z)
                break


def edge(x, y, z, side, style):
    k = key(x, y, z)
    edges.setdefault(k, set()).add(side)
    styles[k] = style


def room(x0, y0, x1, y1, z=7, floor=IRON, style='tess', door=(), pz=False, lamps=True, all_ground=False):
    """Walls on the rectangle boundary; walkable interior x0+1..x1-1, y0+1..y1-1."""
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
    return (x0 + 1, y0 + 1, x1 - 1, y1 - 1)


def stairs(x, y, z):
    """Corkscrew stairs from floor z up to z-1 at (x,y). Arrive upstairs at (x,y-1)."""
    put(x, y, UP_STAIRS, z)
    ground(x, y, DOWN_HOLE, z - 1)
    keep_clear.update({(x, y + 1, z), (x, y - 1, z - 1), (x, y, z - 1), (x - 1, y, z), (x, y - 1, z)})


def sign(x, y, text, z=7, item=None):
    if not free(x, y, z):
        for dx, dy in ((1, 0), (-1, 0), (2, 0), (-2, 0), (0, 1), (1, 1), (-1, 1)):
            if free(x + dx, y + dy, z):
                x, y = x + dx, y + dy
                break
        else:
            return
    put(x, y, ('desc', item or SIGN[0], text), z)


def landmark(name, x, y, z=7, ref=''):
    landmarks.append((name, X0 + x, Y0 + y, z, ref))


def shop_front(area, name, ref, door_side='S'):
    """Generic named building inside area (x0,y0,x1,y1) with door to the south street."""
    x0, y0, x1, y1 = area
    dx = (x0 + x1) // 2
    inner = room(x0, y0, x1, y1, door=[(door_side, dx)])
    fy = y1 + 1 if door_side == 'S' else y0 - 1
    sign(dx + 2, fy, name)
    landmark(name, dx, fy, 7, ref)
    return inner


def area_free(x0, y0, x1, y1, m=1, z=7):
    for y in range(y0 - m, y1 + m + 1):
        for x in range(x0 - m, x1 + m + 1):
            if (x, y, z) in inside:
                return False
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            t = tiles.get(key(x, y, z))
            if (x, y, z) in keep_clear or t is None or t['items'] or key(x, y, z) in edges or t['ground'] in WATER:
                return False
    return True


def pack_fill(block, floors=(IRON, IRON, TEAL), deco=CRATES + RUBBISH, hmin=7, hmax=10, wmin=6, wmax=11, chance=1.0):
    """Line the block perimeter with buildings facing the streets (street wall), 1-tile alleys between them,
    2-tile sidewalks in front; the middle of the block stays as a courtyard."""
    x0, y0, x1, y1 = block
    S = 1

    def try_room(ax, ay, bx, by, door):
        if bx - ax < 5 or by - ay < 5 or not area_free(ax, ay, bx, by, m=1) or rng.random() > chance:
            return False
        inner = room(ax, ay, bx, by, floor=rng.choice(floors), door=[door])
        scatter(inner, deco, rng.randint(1, 3))
        return True

    H = y1 - y0 - 2 * S
    D = rng.randint(hmin, hmax)
    rows = ('N', 'S') if H >= 2 * D + 4 else ('S',)
    if rows == ('S',):
        D = max(5, min(D, H))
    for side in rows:
        x = x0 + S
        while x + wmin <= x1 - S:
            w = min(rng.randint(wmin, wmax), x1 - S - x)
            if x1 - S - (x + w) < wmin:
                w = x1 - S - x                      # stretch the last one to the corner
            ay, by = (y0 + S, y0 + S + D) if side == 'N' else (y1 - S - D, y1 - S)
            if try_room(x, ay, x + w, by, (side, x + w // 2)):
                x += w + 2
            else:
                x += 1
    if rows == ('N', 'S'):
        for side in ('W', 'E'):
            y = y0 + S + D + 2
            lim = y1 - S - D - 2
            while y + wmin <= lim:
                hh = min(rng.randint(wmin, wmax), lim - y)
                ax, bx = (x0 + S, x0 + S + D) if side == 'W' else (x1 - S - D, x1 - S)
                if try_room(ax, y, bx, y + hh, (side, y + hh // 2)):
                    y += hh + 2
                else:
                    y += 1


# ---------------- interiors ----------------
def furnish_bar(inner, crystals=(CR_RED, CR_CYAN)):
    x0, y0, x1, y1 = inner
    for x in range(x0 + 1, x1 - 1):
        put(x, y0 + 1, COUNTER_DARK)
        if x % 2 == 0 and y0 + 2 <= y1:
            put(x, y0 + 2, STOOL)
    for y in range(y0 + 4, y1 - 1, 3):
        for x in range(x0 + 2, x1 - 1, 4):
            if free(x, y):
                put(x, y, COUNTER_DARK)
                if free(x + 1, y):
                    put(x + 1, y, rng.choice([CHAIR_RED, STOOL]))
    for (x, y) in ((x0, y1), (x1 - 1, y1)):
        if free(x, y):
            put(x, y, rng.choice(crystals))


def furnish_clinic(inner):
    x0, y0, x1, y1 = inner
    for x in range(x0 + 1, x1 - 1, 3):
        if free(x, y0) and free(x, y0 + 1):
            put(x, y0, BED_HEAD); put(x, y0 + 1, BED_FOOT)
    for x in range(x0 + 1, x1, 2):
        if free(x, y1):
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


def stalls(area, goods, lamp_every=6):
    """Open-air market: rows of counters with goods on the sidewalk / plaza."""
    x0, y0, x1, y1 = area
    for y in range(y0, y1 + 1, 4):
        for x in range(x0, x1 + 1):
            if (x - x0) % 6 in (0, 1, 2) and free(x, y):
                put(x, y, COUNTER_DARK)
                if free(x, y - 1) and rng.random() < 0.6:
                    put(x, y - 1, rng.choice(goods))
        for x in range(x0 + 4, x1, lamp_every):
            if free(x, y + 2):
                put(x, y + 2, STREET_LAMP)


def factory(inner):
    x0, y0, x1, y1 = inner
    mid = (y0 + y1) // 2
    for x in range(x0, x1 + 1):
        ground(x, mid, HAZARD)
    for yy in (y0 + 2, y1 - 2):
        for xx in range(x0 + 2, x1 - 1, 5):
            if free(xx, yy):
                put(xx, yy, rng.choice(MACHINES_BIG))
    scatter(inner, CRATES, (x1 - x0) // 3)


# ---------------- city skeleton ----------------
def road_band(a, b):
    for i in range(a + 1, b):
        for j in range(1, N - 1):
            ground(j, i, ROAD)
            ground(i, j, ROAD)


fill(-OUT, -OUT, N - 1 + OUT, N - 1 + OUT, WASTE)
fill(0, 0, N - 1, N - 1, WALK)
RING = [(1, 7), (N - 8, N - 2)]
AVES = [(84, 92), (167, 175)]
CELLS = [(8, 83), (93, 166), (176, 251)]
for a, b in RING + AVES:
    road_band(a, b)
for a, b in AVES:                       # neon lane markings on the avenues
    for c in (a + 1, b - 1):
        for j in range(2, N - 2):
            if (j // 2) % 4 == 0:
                ground(c, j, GLOW)
                ground(j, c, GLOW)


def cell(cx, cy):
    (x0, x1), (y0, y1) = CELLS[cx], CELLS[cy]
    return x0, y0, x1, y1


def mid_streets(c, width=5, glow=False, ground_ids=ROAD):
    """split a cell in 4 blocks with a cross of streets; returns the 4 blocks."""
    x0, y0, x1, y1 = c
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    h = width // 2
    for y in range(y0, y1 + 1):
        for x in range(mx - h + 1, mx + h):
            ground(x, y, ground_ids)
    for x in range(x0, x1 + 1):
        for y in range(my - h + 1, my + h):
            ground(x, y, ground_ids)
    if glow:
        for y in range(y0, y1 + 1, 3):
            ground(mx, y, GLOW)
        for x in range(x0, x1 + 1, 3):
            ground(x, my, GLOW)
    return [(x0 + 1, y0 + 1, mx - h - 1, my - h - 1), (mx + h + 1, y0 + 1, x1 - 1, my - h - 1),
            (x0 + 1, my + h + 1, mx - h - 1, y1 - 1), (mx + h + 1, my + h + 1, x1 - 1, y1 - 1)]


def generic_fill(block, kinds=('shop',), floor=IRON):
    """Fill a block with 2x2 small buildings with doors to the south."""
    x0, y0, x1, y1 = block
    w, h = (x1 - x0 - 1) // 2, (y1 - y0 - 2) // 2
    for i in range(2):
        for j in range(2):
            bx0, by0 = x0 + i * (w + 1), y0 + j * (h + 2)
            bx1, by1 = bx0 + w - 1, by0 + h - 1
            if bx1 - bx0 < 5 or by1 - by0 < 5:
                continue
            inner = room(bx0, by0, bx1, by1, floor=floor, door=[('S', (bx0 + bx1) // 2)])
            scatter(inner, CRATES, 2)


# ======================= CENTER: corporate core =======================
C = cell(1, 1)
fill(C[0], C[1], C[2], C[3], MARBLE)
cx0, cy0, cx1, cy1 = C
for k in range(cx0, cx1 + 1):            # glowing border of the core
    for (x, y) in ((k, cy0), (k, cy1), (cx0, k), (cx1, k)):
        ground(x, y, GLOW)
# Torre Tessier (4 floors + roof pad)
TX0, TY0, TX1, TY1 = 108, 96, 151, 116
for z, shrink in ((7, 0), (6, 1), (5, 2), (4, 3)):
    inner = room(TX0 + shrink, TY0 + shrink, TX1 - shrink, TY1 - shrink, z=z,
                 floor=TEAL if z == 7 else IRON, door=[('S', 129)] if z == 7 else (), all_ground=z != 7)
    for (x, y) in ((inner[0], inner[1]), (inner[2] - 1, inner[1]), (inner[0], inner[3]), (inner[2] - 1, inner[3])):
        if free(x, y, z):
            put(x, y, COL_CYAN, z)
    if z == 4:
        scatter(inner, MACHINES_SMALL, 6, z)
        for x in range(inner[0] + 4, inner[2] - 3, 3):
            put(x, inner[1] + 6, COUNTER_DARK, z)
        put(129, inner[1] + 7, CHAIR_RED, z)
    elif z in (6, 5):
        for y in range(inner[1] + 3, inner[3] - 1, 4):
            for x in range(inner[0] + 6, inner[2] - 5, 5):
                if free(x, y, z):
                    put(x, y, COUNTER_DARK, z)
                    if free(x, y + 1, z):
                        put(x, y + 1, CHAIR_RED, z)
# lobby of the tower (z7): reception desk, waiting area and crystal sculptures
for x in range(122, 137):
    put(x, 108, COUNTER_DARK)
for x in range(123, 137, 3):
    put(x, 109, CHAIR_RED)
for (x, y) in ((119, 101), (139, 101), (119, 113), (139, 113)):
    put(x, y, rng.choice(BIG_BLUE))
for y in range(100, 115, 3):
    for x in (126, 132):
        if free(x, y) and y not in (108, 109):
            put(x, y, CR_CYAN)
for z, sx in ((7, 113), (6, 145), (5, 113)):
    stairs(sx, 103, z)
# roof pad on z4 -> z3: open roof with landing pad (reserved for flying taxi)
fill(TX0 + 4, TY0 + 4, TX1 - 4, TY1 - 4, IRON, z=3)
fill(122, 100, 136, 112, HAZARD, z=3)
fill(125, 103, 133, 109, GLOW, z=3)
stairs(145, 103, 4)
for (x, y) in ((TX0 + 4, TY0 + 4), (TX1 - 5, TY0 + 4), (TX0 + 4, TY1 - 5), (TX1 - 5, TY1 - 5)):
    put(x, y, COL_RED, 3)
landmark('Torre Tessier (4 andares + heliponto)', 129, 117, 7, 'Neuromancer: Tessier-Ashpool')
landmark('Heliponto da Torre - ponto do taxi voador', 129, 106, 3, 'Blade Runner: spinners')
sign(132, 118, 'Torre Tessier - Corporacao Tessier. Acesso a todos os andares e ao heliponto.')

# Praca dos Teloes with temple
PX0, PY0, PX1, PY1 = 112, 122, 147, 140
temple = room(PX0, PY0, PX1, PY1, floor=MARBLE, door=[('S', 129), ('N', 129)], pz=True)
for y in range(temple[1], temple[3] + 1):
    for x in range(temple[0], temple[2] + 1):
        if (x + y) % 2 == 0:
            ground(x, y, GLASS)
for x in range(118, 142):
    ground(x, 131, GLOW)
for (x, y) in ((PX0 + 2, PY0 + 2), (PX1 - 3, PY0 + 2), (PX0 + 2, PY1 - 3), (PX1 - 3, PY1 - 3)):
    put(x, y, COL_CYAN)
for (x, y) in ((120, 126), (139, 126), (120, 136), (139, 136)):
    put(x, y, rng.choice(BIG_BLUE))
TEMPLE_POS = (X0 + 129, Y0 + 131, 7)
landmark('Praca dos Teloes (templo)', 129, 131, 7, 'Blade Runner / 2077: teloes gigantes')

# Banco de Dados Central (depot)
DX0, DY0, DX1, DY1 = 112, 146, 147, 158
dep = room(DX0, DY0, DX1, DY1, floor=IRON_GREEN, door=[('N', 129)], pz=True)
for x in range(dep[0] + 1, dep[2], 2):
    if abs(x - 129) > 1:
        put(x, dep[1], (LOCKER, DEPOT_ID))
for x in range(dep[0] + 1, dep[2], 3):
    put(x, dep[3], rng.choice(MACHINES_SMALL))
landmark('Banco de Dados Central (depot)', 129, 145, 7, 'Neuromancer: o ciberespaco')
sign(132, 144, 'Banco de Dados Central - seus arquivos ficam seguros aqui.')
# core plazas: crystals and lamps
for (x, y) in ((100, 100), (158, 100), (100, 160), (158, 160), (100, 130), (158, 130)):
    put(x, y, rng.choice([COL_CYAN, COL_RED, COL_BLUE]))
for k in range(97, 164, 6):
    for (x, y) in ((k, 94), (k, 165), (94, k), (165, k)):
        if free(x, y):
            put(x, y, STREET_LAMP)
# west strip: Mercado Central (stalls) / east strip: corporate annexes
stalls((96, 120, 106, 140), [CR_CYAN, CR_RED] + CRATES, lamp_every=4)
landmark('Mercado Central', 101, 118, 7, 'mercado de rua')
for (ax0, ay0, nm) in ((153, 98, 'Anexo Tessier - recepcao de mercenarios.'), (153, 122, 'Corretora de Dados Kirin - compra e venda de informacao.'),
                       (153, 146, 'Hotel Sense/Net - luxo para executivos.')):
    inner = room(ax0, ay0, ax0 + 10, ay0 + 14, floor=TEAL, door=[('W', ay0 + 7)])
    furnish_shop((inner[0], inner[1], inner[2], inner[3]), [CR_CYAN] + MACHINES_SMALL)
    sign(ax0 - 1, ay0 + 9, nm)
    landmark(nm.split(' - ')[0], ax0 - 1, ay0 + 7, 7, 'Neuromancer / 2077: corporacoes')
for y in range(100, 160, 5):
    for x in (109, 150):
        if free(x, y) and abs(y - 117) > 2:
            put(x, y, rng.choice([COL_CYAN, COL_BLUE]))
# Estacao Central do metro (subway entrance in the core)
stations.append((100, 112))
landmark('Estacao Central do Metro', 100, 112, 7, 'metro sob as avenidas')

# ======================= NW: Matrix =======================
c = cell(0, 0)
fill(*c, GLASS)
b = mid_streets(c, glow=True, ground_ids=WALK)
# O Construto: white room
x0, y0, x1, y1 = b[0]
inner = room(x0 + 1, y0 + 1, x0 + 21, y0 + 15, floor=WHITE, style='tess', door=[('S', x0 + 11)], lamps=False)
mx, my = (inner[0] + inner[2]) // 2, (inner[1] + inner[3]) // 2
put(mx - 2, my, CHAIR_RED); put(mx, my, COUNTER_GREEN); put(mx + 2, my, CHAIR_GREEN)
put(mx - 1, my - 4, CR_RED); put(mx + 3, my - 4, CR_BLUE)
sign(x0 + 13, y0 + 16, 'O Construto - Pilula vermelha ou pilula azul? A escolha e sua.')
landmark('O Construto', x0 + 11, y0 + 16, 7, 'Matrix: o programa de carregamento')
pack_fill(b[0], floors=(WHITE, IRON), deco=[CR_GREEN, COUNTER_GREEN, CHAIR_GREEN])
# Toca do Coelho Branco (club)
x0, y0, x1, y1 = b[1]
inner = shop_front((x1 - 24, y0 + 1, x1 - 1, y0 + 16), 'Toca do Coelho Branco - siga o coelho.', 'Matrix: siga o coelho branco')
fill(inner[0] + 2, inner[1] + 4, inner[2] - 2, inner[3] - 1, GLASS)
furnish_bar(inner, crystals=(CR_GREEN,))
pack_fill(b[1], floors=(GLASS, IRON), deco=[CR_GREEN] + CRATES)
# Cozinha da Oraculo
x0, y0, x1, y1 = b[2]
inner = shop_front((x0 + 1, y1 - 12, x0 + 15, y1 - 2), 'Cozinha da Oraculo - aceita um biscoito?', 'Matrix: a Oraculo')
for x in range(inner[0] + 1, inner[2]):
    put(x, inner[1], COUNTER_GREEN)
put(inner[0] + 2, inner[3], CHAIR_GREEN); put(inner[0] + 5, inner[3], CHAIR_GREEN)
pack_fill(b[2], floors=(IRON, WHITE), deco=[CR_GREEN, CHAIR_GREEN] + CRATES)
# Doca do Nabucodonosor -> stairs to the underground hangar
x0, y0, x1, y1 = b[3]
inner = shop_front((x1 - 18, y1 - 14, x1 - 1, y1 - 2), 'Doca do Nabucodonosor - hangar subterraneo.', 'Matrix: a nave Nabucodonosor')
sx, sy = inner[0] + 3, inner[1] + 3
ground(sx, sy, DOWN_HOLE)
put(sx, sy, UP_STAIRS, 8)
keep_clear.update({(sx, sy - 1, 7), (sx, sy + 1, 8)})
dock = room(inner[0] - 1, inner[1] - 1, inner[2] + 1, inner[3] + 1, z=8, floor=IRON, all_ground=True, lamps=False)
factory(dock)
landmark('Hangar do Nabucodonosor (subsolo)', sx, sy + 1, 8, 'Matrix: hovercraft (reservado para sprite novo)')
pack_fill(b[3], floors=(IRON, GLASS), deco=MACHINES_SMALL + CRATES)
for k in range(c[0] + 3, c[2] - 2, 7):
    for kk in (c[1] + 1, c[3] - 1):
        if free(k, kk):
            put(k, kk, CR_GREEN)

# ======================= N: Chiba (Neuromancer) =======================
c = cell(1, 0)
b = mid_streets(c)
x0, y0, x1, y1 = c
my = (y0 + y1) // 2
stalls((x0 + 2, my - 6, x1 - 2, my - 6), [CR_CYAN] + CRATES)   # Rua Nin-Sei stalls (north side of the street)
landmark('Rua Nin-Sei (camelos noturnos)', (x0 + x1) // 2, my, 7, 'Neuromancer: Ninsei, Chiba City')
sign((x0 + x1) // 2 + 3, my + 2, 'Rua Nin-Sei - o ceu tinha a cor de uma TV fora do ar.')
# Hotel-capsula
x0, y0, x1, y1 = b[0]
hx0, hy0, hx1, hy1 = x0 + 1, y0 + 1, x0 + 29, y0 + 15
room(hx0, hy0, hx1, hy1, floor=IRON, door=[('S', (hx0 + hx1) // 2)])
cap_y1 = hy0 + 6
for cx_ in range(hx0, hx1 - 3, 4):
    room(cx_, hy0, cx_ + 4, cap_y1, floor=IRON, door=[('S', cx_ + 2)], lamps=False)
    put(cx_ + 2, hy0 + 1, BED_HEAD); put(cx_ + 2, hy0 + 2, BED_FOOT)
scatter((hx0 + 1, cap_y1 + 2, hx1 - 1, hy1 - 1), [COUNTER_DARK, STOOL], 6)
sign((hx0 + hx1) // 2 + 2, hy1 + 1, 'Hotel-Capsula Ceu de TV - capsulas por noite.')
landmark('Hotel-Capsula Ceu de TV', (hx0 + hx1) // 2, hy1 + 1, 7, 'Neuromancer: hotel caixao de Chiba')
pack_fill(b[0])
# Bar Chatsu
x0, y0, x1, y1 = b[1]
inner = shop_front((x1 - 21, y0 + 1, x1 - 1, y0 + 14), 'Bar Chatsu - so para cowboys do console.', 'Neuromancer: Chatsubo')
furnish_bar(inner, crystals=(CR_CYAN, CR_BLUE))
pack_fill(b[1])
# Clinica do Dr. Waje
x0, y0, x1, y1 = b[2]
inner = shop_front((x0 + 1, y0 + 3, x0 + 17, y0 + 14), 'Clinica Clandestina do Dr. Waje - implantes sem perguntas.', 'Neuromancer: clinicas negras de Chiba')
furnish_clinic(inner)
pack_fill(b[2])
# Ono-Sanda Decks
x0, y0, x1, y1 = b[3]
inner = shop_front((x1 - 15, y0 + 3, x1 - 1, y0 + 13), 'Ono-Sanda Decks - consoles para entrar na matriz.', 'Neuromancer: deck Ono-Sendai')
furnish_shop(inner, MACHINES_SMALL)
pack_fill(b[3])

# ======================= NE: Blade Runner (rain district) =======================
c = cell(2, 0)
b = mid_streets(c, width=7)
x0, y0, x1, y1 = c
# rain canals along the edges of the cell
for x in range(x0, x1 + 1):
    for y in (y0, y1):
        ground(x, y, WATER)
for y in range(y0, y1 + 1):
    for x in (x0, x1):
        ground(x, y, WATER)
for k in range(x0 + 2, x1 - 1, 5):
    ground(k, (y0 + y1) // 2, GLOW)
# Piramide Tyrus (3 floors, getting smaller)
x0b, y0b, x1b, y1b = b[1]
px0, py0, px1, py1 = x0b + 2, y0b + 2, x0b + 30, y0b + 24
for z, s in ((7, 0), (6, 3), (5, 6)):
    inner = room(px0 + s, py0 + s, px1 - s, py1 - s, z=z, floor=MARBLE, door=[('S', (px0 + px1) // 2)] if z == 7 else (), all_ground=z != 7)
    for (x, y) in ((inner[0], inner[1]), (inner[2] - 1, inner[1])):
        if free(x, y, z):
            put(x, y, COL_BLUE, z)
stairs(px0 + 6, py0 + 7, 7)
stairs(px1 - 9, py0 + 10, 6)
put((px0 + px1) // 2, py0 + 9, rng.choice(BIG_BLUE), 5)
put((px0 + px1) // 2 - 3, py0 + 12, CHAIR_RED, 5)
sign((px0 + px1) // 2 + 2, py1 + 1, 'Piramide Tyrus - mais humano que o humano.')
landmark('Piramide Tyrus (3 andares)', (px0 + px1) // 2, py1 + 1, 7, 'Blade Runner: Tyrell Corporation')
pack_fill(b[1], floors=(MARBLE, IRON))
# Lamen do Dragao Branco: open noodle stall on the street corner
sx0, sy = b[0][0] + 2, b[0][3] - 2
for x in range(sx0, sx0 + 8):
    put(x, sy, COUNTER_DARK)
    put(x, sy + 1, STOOL)
put(sx0 - 1, sy, STREET_LAMP); put(sx0 + 8, sy, STREET_LAMP)
for x in range(sx0 - 1, sx0 + 10):
    for y in range(sy - 4, sy + 3):
        inside.add((x, y, 7))
sign(sx0 + 3, sy - 1, 'Lamen do Dragao Branco - quatro? nao, dois, dois e lamen.')
landmark('Lamen do Dragao Branco', sx0 + 3, sy + 2, 7, 'Blade Runner: o balcao de lamen na chuva')
x0, y0, x1, y1 = b[0]
inner = shop_front((x0 + 1, y0 + 1, x0 + 19, y0 + 13), 'Bar do Taffy - shows toda noite.', 'Blade Runner: Taffey Lewis bar')
furnish_bar(inner, crystals=(CR_BLUE,))
pack_fill(b[0], floors=(IRON, MARBLE))
# Delegacia dos Cacadores
x0, y0, x1, y1 = b[2]
inner = shop_front((x0 + 1, y0 + 1, x0 + 23, y0 + 15), 'Delegacia dos Cacadores - aposentamos replicantes.', 'Blade Runner: os blade runners')
for cx_ in range(inner[0] + 1, inner[2] - 2, 4):
    for y in range(inner[1] + 1, inner[1] + 4):
        put(cx_ + 3, y, LASER_V)
    put(cx_ + 1, inner[1] + 1, BED_HEAD); put(cx_ + 1, inner[1] + 2, BED_FOOT)
scatter((inner[0], inner[3] - 2, inner[2], inner[3]), [COUNTER_DARK], 4)
pack_fill(b[2], floors=(IRON, MARBLE))
# Rua dos Animoides (market) + small shops
x0, y0, x1, y1 = b[3]
stalls((x0 + 1, y0 + 2, x1 - 1, y0 + 14), CRATES + [CR_BLUE])
for x in range(x0, x1 + 1):
    for y in range(y0, y0 + 17):
        inside.add((x, y, 7))
landmark('Rua dos Animoides (mercado)', (x0 + x1) // 2, y0 + 2, 7, 'Blade Runner: Animoid Row')
sign((x0 + x1) // 2, y0 + 1, 'Rua dos Animoides - criaturas sinteticas a venda.')
pack_fill(b[3], floors=(IRON, MARBLE))

# ======================= W: Cyberpunk 2077 =======================
c = cell(0, 1)
b = mid_streets(c, glow=True)
inner = shop_front((b[0][0] + 1, b[0][1] + 1, b[0][0] + 24, b[0][1] + 17), 'Bar Pos-Vida - onde as lendas bebem.', 'Cyberpunk 2077: Afterlife')
furnish_bar(inner, crystals=(CR_RED, CR_CYAN))
fill(inner[0], inner[3] - 1, inner[2], inner[3], TEAL)
pack_fill(b[0], floors=(IRON, TEAL), deco=[CR_RED, CR_CYAN] + CRATES)
inner = shop_front((b[1][2] - 17, b[1][1] + 1, b[1][2] - 1, b[1][1] + 12), 'Clinica do Doc Vik - ripperdoc de confianca.', 'Cyberpunk 2077: ripperdoc')
furnish_clinic(inner)
pack_fill(b[1], floors=(IRON, TEAL), deco=[CR_RED, CR_CYAN] + CRATES)
# Mercado Negro Kabuki
fill(*b[2], HAZARD)
stalls((b[2][0] + 1, b[2][1] + 2, b[2][2] - 1, b[2][3] - 1), [CR_RED, CR_CYAN] + MACHINES_SMALL)
landmark('Mercado Negro Kabuki', (b[2][0] + b[2][2]) // 2, b[2][1] + 1, 7, 'Cyberpunk 2077: Kabuki')
sign((b[2][0] + b[2][2]) // 2, b[2][1], 'Mercado Negro Kabuki - nao pergunte de onde veio.')
# Arena Pacifica + Garagem dos Nomades
x0, y0, x1, y1 = b[3]
ar = room(x0 + 1, y0 + 1, x1 - 1, (y0 + y1) // 2 + 2, floor=HAZARD, door=[('S', (x0 + x1) // 2)])
fill(ar[0] + 3, ar[1] + 3, ar[2] - 3, ar[3] - 2, WASTE)
for (x, y) in ((ar[0] + 1, ar[1] + 1), (ar[2] - 2, ar[1] + 1)):
    put(x, y, COL_RED)
sign((x0 + x1) // 2 + 2, (y0 + y1) // 2 + 3, 'Arena Pacifica - lutas clandestinas.')
landmark('Arena Pacifica', (x0 + x1) // 2, (y0 + y1) // 2 + 3, 7, 'Cyberpunk 2077: Pacifica / lutas de rua')
gy0 = (y0 + y1) // 2 + 5
fill(x0 + 1, gy0, x1 - 1, y1 - 1, WASTE)
for x in range(x0 + 2, x1 - 1, 4):
    for y in range(gy0 + 1, y1 - 1, 5):
        ground(x, y, HAZARD); ground(x + 1, y, HAZARD)
sign(x0 + 2, gy0, 'Garagem dos Nomades - vagas reservadas (veiculos em breve).')
landmark('Garagem dos Nomades (vagas para carros)', x0 + 4, gy0 + 2, 7, 'Cyberpunk 2077: nomades')

# ======================= E: walled city (Kowloon / Ghost in the Shell) =======================
c = cell(2, 1)
x0, y0, x1, y1 = c
fill(x0, y0, x1, y1, WALK)
# dense grid of narrow buildings with 2-tile alleys
yy = y0 + 1
while yy < y1 - 8:
    h = rng.randint(7, 10)
    xx = x0 + 1
    while xx < x1 - 7:
        w = rng.randint(6, 10)
        if xx + w > x1 - 1:
            break
        inner = room(xx, yy, xx + w, yy + h, floor=rng.choice([IRON, TEAL]), door=[('S', xx + w // 2)])
        scatter(inner, RUBBISH + CRATES + [CR_RED], 2)
        xx += w + 2
    yy += h + 3
# upper walkway level (z6) over part of the walled city with one stair up
wx0, wy0, wx1, wy1 = x0 + 4, y0 + 30, x0 + 40, y0 + 46
fill(wx0, wy0, wx1, wy1, IRON, z=6)
for x in range(wx0, wx1 + 1, 4):
    put(x, wy0, rng.choice(MACHINES_SMALL), 6)
put(wx1 - 3, wy1 - 3, CR_RED, 6)
landmark('Passarela suspensa da Cidade Murada (andar de cima)', wx0 + 10, wy0 + 8, 6, 'Ghost in the Shell: Kowloon')
# find a free street tile under the walkway for the stairs
for sy_ in range(wy0 + 4, wy1 - 1):
    for sx_ in range(wx0 + 2, wx1 - 2):
        if free(sx_, sy_) and free(sx_, sy_ + 1) and free(sx_, sy_ - 1):
            stairs(sx_, sy_, 7)
            break
    else:
        continue
    break
sign(x0 + 2, y0, 'Cidade Murada Kau-Lung - cuidado nos becos.')
landmark('Cidade Murada Kau-Lung', x0 + 4, y0, 7, 'Ghost in the Shell / Kowloon Walled City')
sign(x1 - 4, y1, 'Secao 6 - seguranca publica.')
landmark('Secao 6 (posto policial)', x1 - 4, y1, 7, 'Ghost in the Shell: Secao 9')

# ======================= SW: megablocks (2077 / Dredd) =======================
c = cell(0, 2)
x0, y0, x1, y1 = c


def megablock(bx0, by0, bx1, by1, name, ref, floors=(7, 6)):
    cy = (by0 + by1) // 2
    for z in floors:
        room(bx0, by0, bx1, by1, z=z, floor=IRON, door=[('W', cy), ('E', cy)] if z == 7 else (), all_ground=z != 7)
        for x in range(bx0 + 2, bx1 - 1):
            ground(x, cy, HAZARD, z)
        rx = bx0
        while rx + 6 <= bx1:
            room(rx, by0, rx + 6, cy - 2, z=z, floor=IRON, door=[('S', rx + 3)], lamps=False)
            room(rx, cy + 2, rx + 6, by1, z=z, floor=IRON, door=[('N', rx + 3)], lamps=False)
            put(rx + 2, by0 + 1, BED_HEAD, z); put(rx + 2, by0 + 2, BED_FOOT, z)
            put(rx + 2, by1 - 2, BED_HEAD, z); put(rx + 2, by1 - 1, BED_FOOT, z)
            rx += 6
    if len(floors) > 1:
        for z in floors[:-1]:
            stairs(bx1 - 3, cy, z)
    sign(bx0 - 1, cy + 2, name)
    landmark(name, bx0 - 1, cy, 7, ref)


megablock(x0 + 3, y0 + 3, x1 - 3, y0 + 32, 'Megabloco H-11 - 2 andares de apartamentos.', 'Cyberpunk 2077: Megabuilding H10')
megablock(x0 + 3, y0 + 42, x1 - 3, y1 - 4, 'Bloco das Ameixeiras - 2 andares.', 'Dredd: Peach Trees')

# ======================= S: industrial port =======================
c = cell(1, 2)
x0, y0, x1, y1 = c
my = (y0 + y1) // 2
for x in range(x0, x1 + 1):                    # canal across the district
    for y in range(my - 2, my + 3):
        ground(x, y, WATER)
for bx in range(x0 + 10, x1 - 5, 24):          # bridges
    for x in range(bx, bx + 4):
        for y in range(my - 2, my + 3):
            ground(x, y, IRON_GREEN)
for (fx0, fx1) in ((x0 + 2, x0 + 34), (x0 + 40, x1 - 2)):
    inner = room(fx0, y0 + 2, fx1, my - 6, floor=IRON, door=[('S', (fx0 + fx1) // 2)], style='iron')
    factory(inner)
landmark('Doca 7 (fabricas e canal)', (x0 + x1) // 2, my - 4, 7, 'Blade Runner / 2077: docas industriais')
sign((x0 + x1) // 2 + 3, my - 4, 'Doca 7 - fabricas e canal de carga.')
# sewer entrance -> hunt areas later
ex, ey = (x0 + x1) // 2, my + 10
fill(ex - 4, ey - 3, ex + 4, ey + 3, HAZARD)
ground(ex, ey, DOWN_HOLE)
put(ex, ey, UP_STAIRS, 8)
keep_clear.update({(ex, ey - 1, 7), (ex, ey + 1, 8)})
sew = room(ex - 12, ey - 4, ex + 12, ey + 14, z=8, floor=IRON_GREEN, lamps=False, all_ground=True)
for x in range(sew[0], sew[2] + 1):
    ground(x, sew[3] - 3, WATER, 8)
for x in range(sew[0] + 2, sew[2] - 1):
    put(x, sew[3] - 5, LASER_H, 8) if x % 2 == 0 else None
sign(ex + 2, ey - 2, 'Esgoto Profundo - areas de caca (em breve). Entre por sua conta e risco.', item=WARNING)
landmark('Entrada do Esgoto (futuras hunts)', ex, ey + 1, 8, 'acesso as areas de caca')
fill(x0 + 2, my + 6, ex - 8, y1 - 2, WASTE)
scatter((x0 + 2, my + 6, ex - 8, y1 - 2), CRATES + MACHINES_SMALL, 14)
inner = room(ex + 10, my + 6, x1 - 2, y1 - 3, floor=IRON, door=[('N', (ex + 10 + x1 - 2) // 2)], style='iron')
factory(inner)

# ======================= SE: junkyard / badlands =======================
c = cell(2, 2)
x0, y0, x1, y1 = c
fill(x0 + 1, y0 + 1, x1 - 1, y1 - 1, WASTE)
for yy in range(y0 + 24, y0 + 33):
    for xx in range(x0 + 28, x0 + 37):
        inside.add((xx, yy, 7))
for (sx0, sy0) in ((x0 + 3, y0 + 3), (x0 + 20, y0 + 6), (x0 + 42, y0 + 4), (x0 + 6, y0 + 30), (x0 + 50, y0 + 34), (x0 + 24, y0 + 52), (x0 + 52, y0 + 56)):
    inner = room(sx0, sy0, sx0 + 9, sy0 + 7, floor=IRON, door=[('S', sx0 + 4)], lamps=rng.random() < 0.5)
    scatter(inner, RUBBISH + CRATES, 3)
for _ in range(60):
    sx0, sy0 = rng.randint(x0 + 2, x1 - 12), rng.randint(y0 + 2, y1 - 10)
    w, h = rng.randint(5, 9), rng.randint(5, 7)
    if area_free(sx0, sy0, sx0 + w, sy0 + h, m=2):
        inner = room(sx0, sy0, sx0 + w, sy0 + h, floor=rng.choice([IRON, WASTE]), door=[('S', sx0 + w // 2)], lamps=rng.random() < 0.4)
        scatter(inner, RUBBISH + CRATES, 2)
scatter((x0 + 1, y0 + 1, x1 - 1, y1 - 1), JUNK, 30)
scatter((x0 + 1, y0 + 1, x1 - 1, y1 - 1), RUBBISH, 40)
scatter((x0 + 1, y0 + 1, x1 - 1, y1 - 1), HOT_PIPES, 8)
scatter((x0 + 1, y0 + 1, x1 - 1, y1 - 1), MACHINES_SMALL, 10)
sign(x0 + 30, y0 + 1, 'Ferro-Velho do Rato - compra e vende sucata.')
landmark('Ferro-Velho do Rato', x0 + 30, y0 + 2, 7, 'Neuromancer / 2077: o Sprawl e as Badlands')
stations.append((x0 + 32, y0 + 28))
landmark('Estacao Sprawl do Metro', x0 + 32, y0 + 28, 7, 'Neuromancer: o Sprawl')

# ======================= subway (z8) under the avenues =======================
TUN = []
for a, b_ in AVES:
    TUN.append((a + 2, 10, b_ - 2, N - 11))     # vertical tunnel
    TUN.append((10, a + 2, N - 11, b_ - 2))     # horizontal tunnel
for (tx0, ty0, tx1, ty1) in TUN:
    room(tx0, ty0, tx1, ty1, z=8, floor=ROAD, lamps=False, all_ground=True)
walk8 = set()
for (tx0, ty0, tx1, ty1) in TUN:
    for y in range(ty0 + 1, ty1):
        for x in range(tx0 + 1, tx1):
            walk8.add(key(x, y, 8))
for k in list(edges):
    if k[2] == 8 and k in walk8:
        del edges[k]
for (tx0, ty0, tx1, ty1) in TUN:                # glowing rails in the middle
    if tx1 - tx0 < ty1 - ty0:
        for y in range(ty0 + 1, ty1):
            ground((tx0 + tx1) // 2, y, GLOW, 8)
    else:
        for x in range(tx0 + 1, tx1):
            ground(x, (ty0 + ty1) // 2, GLOW, 8)
for a, _ in AVES:                               # stations: stairs from the avenue sidewalks
    for b2, _2 in AVES:
        stations.append((a, b2 - 6))
for (sx, sy) in stations:
    # make a short connector corridor on z8 from (sx,sy) to the nearest tunnel
    best = min(TUN, key=lambda t: min(abs(sx - (t[0] + t[2]) // 2), abs(sy - (t[1] + t[3]) // 2)))
    tx0, ty0, tx1, ty1 = best
    if tx1 - tx0 < ty1 - ty0:   # vertical tunnel: corridor along x
        cx_a, cx_b = sorted((sx, (tx0 + tx1) // 2))
        for x in range(cx_a - 1, cx_b + 2):
            for y in range(sy - 1, sy + 3):
                ground(x, y, IRON, 8)
                edges.pop(key(x, y, 8), None)
    else:
        cy_a, cy_b = sorted((sy, (ty0 + ty1) // 2))
        for y in range(cy_a - 1, cy_b + 2):
            for x in range(sx - 1, sx + 2):
                ground(x, y, IRON, 8)
                edges.pop(key(x, y, 8), None)
    if not tiles.get(key(sx, sy - 1, 7)) or not free(sx, sy - 1):
        sy += 1
    t7 = T(sx, sy)
    t7['items'] = []
    edges.pop(key(sx, sy, 7), None)
    ground(sx, sy, DOWN_HOLE)
    ground(sx, sy + 1, IRON, 8)
    put(sx, sy, UP_STAIRS, 8)
    keep_clear.update({(sx, sy - 1, 7), (sx, sy + 1, 8)})
for (tx0, ty0, tx1, ty1) in TUN:
    for k in range(max(tx0, ty0) + 6, max(tx1, ty1) - 4, 12):
        x, y = ((tx0 + 1, k) if tx1 - tx0 < ty1 - ty0 else (k, ty0 + 1))
        if free(x, y, 8):
            put(x, y, STREET_LAMP, 8)
landmark('Metro (subsolo, linhas sob as avenidas)', AVES[0][0] + 4, AVES[0][0] + 4, 8, 'metro do Sprawl')

# ======================= infill: no leftover voids, every block reads as built-up city =======================
def global_infill():
    ROADS = set(ROAD) | {GLOW}
    near_road = set()
    for k, t in tiles.items():
        if k[2] == 7 and t['ground'] in ROADS:
            x, y = k[0] - X0, k[1] - Y0
            for dx in range(-3, 4):
                for dy in range(-3, 4):
                    near_road.add((x + dx, y + dy))
    PAL = {(0, 0): (WHITE, IRON), (1, 0): (IRON, TEAL), (2, 0): (IRON, MARBLE), (0, 1): (IRON, TEAL), (1, 1): (MARBLE, GLASS),
           (2, 1): (IRON, TEAL), (0, 2): (IRON, WHITE), (1, 2): (IRON,), (2, 2): (IRON,)}

    def ok(x, y):
        k = key(x, y, 7); t = tiles.get(k)
        return (t is not None and t['ground'] is not None and t['ground'] not in ROADS and t['ground'] not in WATER
                and not t['items'] and k not in edges and (x, y, 7) not in keep_clear and (x, y) not in near_road)
    free_ = [[False] * N for _ in range(N)]
    for y in range(1, N - 1):
        for x in range(1, N - 1):
            free_[y][x] = ok(x, y)
    # keep a 1-tile alley around existing buildings
    for (x, y, z) in list(inside):
        if z != 7:
            continue
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if 0 <= x + dx < N and 0 <= y + dy < N:
                    free_[y + dy][x + dx] = False
    built = 0
    while True:
        best = None
        hgt = [0] * N
        for y in range(N):
            row = free_[y]
            for x in range(N):
                hgt[x] = hgt[x] + 1 if row[x] else 0
            for x in range(N):
                if hgt[x] < 8:
                    continue
                hmin = hgt[x]
                for w in range(1, 15):
                    xx = x + w - 1
                    if xx >= N or hgt[xx] < 8:
                        break
                    hmin = min(hmin, hgt[xx])
                    h = min(hmin, 12)
                    if w >= 8 and (best is None or w * h > best[0]):
                        best = (w * h, x, y - h + 1, w, h)
        if not best:
            break
        _, x, y, w, h = best
        x0, y0, x1, y1 = x, y, x + w - 1, y + h - 1
        # door toward the closest street side of the rectangle
        cands = []
        for side, (px, py), (dx, dy) in (('S', ((x0 + x1) // 2, y1), (0, 1)), ('N', ((x0 + x1) // 2, y0), (0, -1)),
                                         ('E', (x1, (y0 + y1) // 2), (1, 0)), ('W', (x0, (y0 + y1) // 2), (-1, 0))):
            dist = next((d for d in range(1, 40) if (px + dx * d, py + dy * d) in near_road), 99)
            cands.append((dist, side))
        side = min(cands)[1]
        pos = (x0 + x1) // 2 if side in 'NS' else (y0 + y1) // 2
        cx, cy = min(2, x // 84), min(2, y // 84)
        inner = room(x0, y0, x1, y1, floor=rng.choice(PAL.get((cx, cy), (IRON,))), door=[(side, pos)])
        scatter(inner, CRATES + RUBBISH, rng.randint(1, 3))
        built += 1
        for yy in range(y0 - 1, y1 + 2):
            for xx in range(x0 - 1, x1 + 2):
                if 0 <= xx < N and 0 <= yy < N:
                    free_[yy][xx] = False
        # door front stays open
        fx, fy = {'S': (pos, y1 + 1), 'N': (pos, y0 - 1), 'E': (x1 + 1, pos), 'W': (x0 - 1, pos)}[side]
        for dd in range(0, 3):
            for e in (-1, 0, 1):
                xx, yy = (fx + e, fy + dd if side == 'S' else fy - dd) if side in 'NS' else (fx + dd if side == 'E' else fx - dd, fy + e)
                if 0 <= xx < N and 0 <= yy < N:
                    free_[yy][xx] = False
    return built


INFILL = global_infill()


# ======================= street lamps, outer wall, gates =======================
for (a, b_) in RING + AVES:
    for j in range(4, N - 4, 7):
        for (x, y) in ((j, a), (j, b_), (a, j), (b_, j)):
            if 0 < x < N - 1 and 0 < y < N - 1 and free(x, y) and tiles[key(x, y, 7)]['ground'] in WALK:
                put(x, y, STREET_LAMP)
GATES = [range(86, 91), range(169, 174)]
gate_tiles = set(i for g in GATES for i in g)
for x in range(0, N - 1):
    if x not in gate_tiles:
        edge(x, 0, 7, 'N', 'tess'); edge(x, N - 1, 7, 'N', 'tess')
for y in range(0, N - 1):
    if y not in gate_tiles:
        edge(0, y, 7, 'W', 'tess'); edge(N - 1, y, 7, 'W', 'tess')
for g in GATES:
    for k in g:
        for d in range(-OUT, 0):
            ground(k, d, ROAD); ground(k, N - 1 - d, ROAD); ground(d, k, ROAD); ground(N - 1 - d, k, ROAD)
        for (x, y) in ((k, 0), (k, N - 1), (0, k), (N - 1, k)):
            ground(x, y, GLOW)
    lo, hi = g[0] - 1, g[-1] + 1
    for (x, y) in ((lo, -2), (hi, -2), (lo, N + 1), (hi, N + 1), (-2, lo), (-2, hi), (N + 1, lo), (N + 1, hi)):
        put(x, y, COL_CYAN)


# ======================= finalize walls =======================
def wall_links(edges):
    """Tibia wall tiles and their links. A wall tile links East when it has an N edge, South when it has a W edge."""
    links = {}
    for (x, y, z), sides in edges.items():
        if 'N' in sides:
            links.setdefault((x, y, z), set()).add('E'); links.setdefault((x + 1, y, z), set()).add('W')
        if 'W' in sides:
            links.setdefault((x, y, z), set()).add('S'); links.setdefault((x, y + 1, z), set()).add('N')
    return links


def wall_piece(l, st):
    """Tibia wall piece for a tile given its links (validated against the hand-made Styller map look):
    NW corner = small cap, SE joint (wall from west meets wall from north) = L piece,
    NE corner = horizontal, SW corner = vertical."""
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
    # hanging neon lamps on street-facing walls
    for k, side in hangs:
        t = tiles.get(k)
        if not t or not t['items'] or k in doors:
            continue
        if side == 'N' and t['items'][0] in ALL_H:
            t['items'].append(rng.choice(LAMP_H))
        elif side == 'W' and t['items'][0] in ALL_V:
            t['items'].append(rng.choice(LAMP_V))


finalize()

# ======================= cyberpunk object pack (new items) =======================
import json as _json, os as _os
PACK = _os.environ.get('NEON_PACK_IDS')
if PACK:
    IDS = _json.load(open(PACK))
    prng = random.Random(4242)

    def district_of(x, y):
        cx = 0 if x < 84 else (1 if x < 167 else 2)
        cy = 0 if y < 84 else (1 if y < 167 else 2)
        return {(0, 0): ['verde'], (1, 0): ['ciano', 'roxo'], (2, 0): ['rosa', 'ciano'], (0, 1): ['amarelo', 'vermelho', 'ciano'],
                (1, 1): ['ciano', 'roxo'], (2, 1): ['vermelho', 'rosa'], (0, 2): ['roxo', 'amarelo'], (1, 2): ['amarelo'],
                (2, 2): ['vermelho', 'amarelo']}[(cx, cy)]

    # neon signs on street-facing walls (replace part of the old lamps)
    for k, side in hangs:
        t = tiles.get(k)
        if not t or not t['items'] or k in doors:
            continue
        lx, ly = k[0] - X0, k[1] - Y0
        col = prng.choice(district_of(lx, ly))
        if side == 'N' and t['items'][0] in ALL_H and prng.random() < 0.6:
            t['items'] = [t['items'][0], IDS['sign_h_' + col]]
        elif side == 'W' and t['items'][0] in ALL_V and prng.random() < 0.6:
            t['items'] = [t['items'][0], IDS['sign_v_' + col]]
    # neon poles replace part of the street lamps
    for (x, y, z), t in tiles.items():
        if z == 7 and STREET_LAMP in t['items'] and prng.random() < 0.4:
            col = prng.choice(['rosa', 'ciano', 'roxo'])
            t['items'] = [IDS['pole_' + col] if i == STREET_LAMP else i for i in t['items']]
    cars_e = [IDS['car_%s_east' % c] for c in ('amarelo', 'vermelho', 'ciano', 'preto')]
    cars_s = [IDS['car_%s_south' % c] for c in ('amarelo', 'vermelho', 'ciano', 'preto')]
    placed = []

    def near_car(x, y):
        return any(abs(x - a) < 6 and abs(y - b) < 6 for a, b in placed)

    def g(x, y, z=7):
        t = tiles.get(key(x, y, z))
        return t['ground'] if t else None
    # parked cars along the curbs
    for y in range(2, N - 2):
        for x in range(10, N - 10):
            if g(x, y) in ROAD and g(x - 1, y) in ROAD and g(x, y - 1) in WALK and free(x, y) and free(x - 1, y) \
                    and not near_car(x, y) and prng.random() < 0.05:
                put(x, y, prng.choice(cars_e)); placed.append((x, y))
            elif g(x, y) in ROAD and g(x, y - 1) in ROAD and g(x - 1, y) in WALK and free(x, y) and free(x, y - 1) \
                    and not near_car(x, y) and prng.random() < 0.05:
                put(x, y, prng.choice(cars_s)); placed.append((x, y))
    # parking lot of the nomads
    for (x, y, z), t in list(tiles.items()):
        lx, ly = x - X0, y - Y0
        if z == 7 and t['ground'] == HAZARD and lx < 84 and 130 < ly < 167 and g(lx - 1, ly) == HAZARD \
                and g(lx + 1, ly) in WASTE and g(lx - 2, ly) in WASTE and free(lx, ly) and prng.random() < 0.85:
            put(lx, ly, prng.choice(cars_e))
    # flying police cars: heliport and in front of the police station
    put(131, 107, IDS['spinner_east'], 3)
    for name, lx, ly, lz, ref in landmarks:
        if name.startswith('Delegacia'):
            bx, by = lx - X0, ly - Y0
            for dx in (-6, 6):
                if free(bx + dx, by + 2) and (bx + dx, by + 2, 7) not in inside:
                    put(bx + dx, by + 2, IDS['spinner_south'])
        if name.startswith('Cidade Murada') or name.startswith('Secao 6'):
            bx, by = lx - X0, ly - Y0
            for dx, dy in ((3, -2), (-3, -2), (3, 2), (6, 0)):
                if free(bx + dx, by + dy) and (bx + dx, by + dy, 7) not in inside and g(bx + dx, by + dy) in WALK + ROAD:
                    put(bx + dx, by + dy, IDS['spinner_east'])
                    break
    # billboards and holograms in the corporate core and markets
    for (x, y) in ((100, 100), (158, 100), (100, 160), (158, 160)):
        tiles[key(x, y, 7)]['items'] = [IDS['billboard']]
    for (x, y, col) in ((104, 130, 'rosa'), (152, 130, 'ciano'), (129, 162, 'rosa')):
        if free(x, y):
            put(x, y, IDS['hologram_' + col])
    for name, lx, ly, lz, ref in landmarks:
        bx, by = lx - X0, ly - Y0
        if name.startswith(('Rua Nin-Sei', 'Rua dos Animoides', 'Mercado Negro', 'Mercado Central')):
            for dx in (-12, 12):
                for dy in (0, 2, -2, 4):
                    if free(bx + dx, by + dy) and free(bx + dx - 1, by + dy) and g(bx + dx, by + dy) not in ROAD and g(bx + dx - 1, by + dy) not in ROAD:
                        put(bx + dx, by + dy, IDS['billboard'] if dx < 0 else IDS['hologram_' + prng.choice(['rosa', 'ciano'])])
                        break
    # vending machines beside shop doors
    for (x, y, z), d in doors.items():
        lx, ly = x - X0, y - Y0
        if z == 7 and d == 'N' and prng.random() < 0.3:
            for dx in (2, -2, 3):
                if free(lx + dx, ly + 1) and g(lx + dx, ly + 1) in WALK + MARBLE + GLASS + TEAL:
                    put(lx + dx, ly + 1, IDS['vending_' + prng.choice(['ciano', 'rosa', 'amarelo'])])
                    break
    # phone booths in the Matrix district
    cnt = 0
    for _ in range(400):
        x, y = prng.randint(9, 82), prng.randint(9, 82)
        if free(x, y) and free(x, y + 1) and g(x, y) in GLASS + WALK and cnt < 8:
            put(x, y, IDS['phone']); cnt += 1
    # drones hovering over the streets
    for _ in range(60):
        x, y = prng.randint(2, N - 3), prng.randint(2, N - 3)
        if free(x, y) and g(x, y) in ROAD + WALK + MARBLE:
            put(x, y, IDS['drone'])
    # barriers at the sewer entrance and the garage
    for name, lx, ly, lz, ref in landmarks:
        if name.startswith('Entrada do Esgoto'):
            bx, by = lx - X0, ly - Y0
            for dx in (-4, -3, 3, 4):
                if free(bx + dx, by - 5):
                    put(bx + dx, by - 5, IDS['barrier_amarelo'])

TOWNS = [(TOWN_ID, TOWN_NAME, TEMPLE_POS)]
BOUNDS = (X0 - OUT, Y0 - OUT, X0 + N - 1 + OUT, Y0 + N - 1 + OUT)
