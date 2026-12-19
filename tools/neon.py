"""Generate 'Neon City', a cyberpunk-themed town for the OT Gabbana (8.60) map."""
import random, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))

rng = random.Random(2077)
X0, Y0, Z = 15400, 15400, 7          # top-left of the city (free 256-block area of Styller.otbm)
N = 140                               # city is N x N tiles inside the outer wall
TOWN_ID, TOWN_NAME, DEPOT_ID = 104, 'Neon City', 104

# ---------------- palette (server ids, checked visually) ----------------
ROAD = [10766, 10767, 10768, 10769, 10770, 10771, 10772, 10773, 10774]   # dark slabs = asphalt
WALK = [30294, 30295, 30296, 30297, 30298, 30299, 30300]                 # slate = sidewalk
PLAZA = [407, 407, 407, 7351]                                            # black marble
GLASS = [27986, 27987, 27988, 27989, 27990]                              # dark green glass
TEAL = [27632, 27633, 27634, 27635, 27636, 27637, 27638, 27639]          # crystal floor (neon market)
IRON = [9192, 9195, 9201, 9192, 9195]                                    # building floors
IRON_GREEN = [9199, 9200]
HAZARD = 9198                                                            # yellow grate
GLOW = 20292                                                             # glowing metal grate (light)
WASTE = [10846, 10847, 10848, 10849, 10850, 10851, 10852, 10853, 10854, 10855, 10856]  # cracked volcanic

V_WALL = [9207] * 6 + [9208, 9209, 9222, 26047, 26048, 26049, 26059]
H_WALL = [9210] * 6 + [9211, 9212, 9223, 26050, 26051, 26052, 26060]
CORNER, POLE = 9215, 9213
DOOR_H, DOOR_V = 9271, 9268

STREET_LAMP = 1480
LAMP_H = [23614, 2040]          # hang on horizontal walls (2x1)
LAMP_V = [23612, 2038]          # hang on vertical walls (1x2)
CRYSTALS = [8633, 8634, 8635, 8636]
BLUE_CRYSTAL = [27725, 27726, 27905, 28133]
COLUMN = [9786, 9785, 9788, 9790]
MACHINES_BIG = [22483, 22484, 22485, 22486, 22487, 22488, 22489, 22490, 7911, 7912, 7913, 7914, 7915, 7916]
MACHINES_SMALL = [9895, 9896, 9898, 9899, 9901, 9902, 9904, 9905]
TUBES = [29271, 29272, 29273, 29274, 29275, 29276]
HOT_PIPES = [8649, 8650]
JUNK = [28501, 3958, 3959]
RUBBISH = [2223, 2224, 2241, 2242, 2243, 23670]
CRATES = [1739, 7481, 7482, 7483, 1770, 7706]
LOCKER = 21129

tiles = {}
keep_clear = set()
inside = set()


def T(x, y):
    return tiles.setdefault((X0 + x, Y0 + y, Z), {'ground': None, 'items': []})


def ground(x, y, g):
    T(x, y)['ground'] = rng.choice(g) if isinstance(g, list) else g


def put(x, y, item):
    T(x, y)['items'].append(item)


def blocked(x, y):
    t = tiles.get((X0 + x, Y0 + y, Z))
    return t is not None and len(t['items']) > 0


def fill(x0, y0, x1, y1, g):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            ground(x, y, g)


# ---------------- base layout ----------------
OUT = 5                                         # wasteland ring outside the wall
fill(-OUT, -OUT, N - 1 + OUT, N - 1 + OUT, WASTE)
fill(0, 0, N - 1, N - 1, WALK)

AV = (64, 74)                                   # main avenues: sidewalk 64,65 | road 66..72 | sidewalk 73,74
STREETS = [(1, 7), (33, 39), (101, 107), (N - 8, N - 2)]  # secondary streets incl. ring road (sidewalk edges)


def road_band(a, b, horizontal):
    """band a..b: first and last tile are sidewalk, middle is road."""
    for i in range(a + 1, b):
        for j in range(1, N - 1):
            x, y = (j, i) if horizontal else (i, j)
            ground(x, y, ROAD)


for a, b in STREETS + [AV]:
    road_band(a, b, True)
    road_band(a, b, False)

# glowing crosswalk lines at the main avenue / ring crossings
for c in (AV[0] + 1, AV[1] - 1):
    for j in range(2, N - 2):
        if (j // 2) % 4 == 0:
            ground(c, j, GLOW)
            ground(j, c, GLOW)

# ---------------- central plaza ----------------
P0, P1 = 40, 100
fill(P0, P0, P1, P1, PLAZA)
for y in range(P0 + 2, P1 - 1):
    for x in range(P0 + 2, P1 - 1):
        if (x + y) % 2 == 0 and (x in (P0 + 2, P1 - 2) or y in (P0 + 2, P1 - 2)):
            ground(x, y, GLASS)
for y in range(P0, P1 + 1):                      # avenue road continues through plaza edges as glass strips
    for x in (AV[0] + 2, AV[1] - 2):
        ground(x, y, GLASS)
        ground(y, x, GLASS)


# ---------------- buildings ----------------
def building(x0, y0, x1, y1, floor, door=None, pz=False, lamps=True):
    """Iron-walled building. Walls sit on the tiles; see Tibia wall rules:
    (x0,y0) corner, (x1,y0) vertical, (x0,y1) horizontal, (x1,y1) pole."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            inside.add((x, y))
    for y in range(y0, y1):
        for x in range(x0, x1):
            ground(x, y, floor)
            if pz:
                T(x, y)['pz'] = True
    for x in range(x0 + 1, x1):
        put(x, y0, rng.choice(H_WALL))
        put(x, y1, rng.choice(H_WALL))
    for y in range(y0 + 1, y1):
        put(x0, y, rng.choice(V_WALL))
        put(x1, y, rng.choice(V_WALL))
    put(x0, y0, CORNER)
    put(x1, y0, rng.choice(V_WALL))
    put(x0, y1, rng.choice(H_WALL))
    put(x1, y1, POLE)
    if door:
        side, pos = door
        if side == 'S':
            T(pos, y1)['items'] = [DOOR_H]
            front = (pos, y1 + 1)
        elif side == 'N':
            T(pos, y0)['items'] = [DOOR_H]
            front = (pos, y0 - 1)
        elif side == 'E':
            T(x1, pos)['items'] = [DOOR_V]
            front = (x1 + 1, pos)
        else:
            T(x0, pos)['items'] = [DOOR_V]
            front = (x0 - 1, pos)
        if pz:
            dx, dy = (pos, y1) if side == 'S' else (pos, y0) if side == 'N' else (x1, pos) if side == 'E' else (x0, pos)
            T(dx, dy)['pz'] = True
        keep_clear.add(front)
    if lamps:  # neon lamps hung on the street-facing south wall
        for x in range(x0 + 2, x1 - 1, 4):
            t = T(x, y1)
            if t['items'] and t['items'][0] in H_WALL and rng.random() < 0.7:
                t['items'].append(rng.choice(LAMP_H))
        for y in range(y0 + 2, y1 - 1, 4):
            t = T(x1, y)
            if t['items'] and t['items'][0] in V_WALL and rng.random() < 0.5:
                t['items'].append(rng.choice(LAMP_V))
    return (x0 + 1, y0 + 1, x1 - 1, y1 - 1)       # walkable interior


keep_clear = set()
inside = set()


def scatter(inner, items, n, avoid_door=True):
    x0, y0, x1, y1 = inner
    for _ in range(n):
        for _try in range(20):
            x, y = rng.randint(x0, x1), rng.randint(y0, y1)
            if not blocked(x, y) and (x, y) not in keep_clear and (x, y + 1) not in keep_clear:
                put(x, y, rng.choice(items))
                break


# temple (north half of plaza) and depot (south half)
temple = building(58, 54, 80, 66, PLAZA, door=('S', 69), pz=True)
for (x, y) in [(60, 56), (78, 56), (60, 64), (78, 64)]:
    put(x, y, COLUMN[0])
for y in range(temple[1], temple[3] + 1):           # checkered glass/marble floor
    for x in range(temple[0], temple[2] + 1):
        if (x + y) % 2 == 0:
            ground(x, y, GLASS)
for x in range(62, 77):
    ground(x, 60, GLOW)                               # glowing aisle to the temple point
for (x, y) in [(63, 57), (75, 57), (63, 63), (75, 63)]:
    put(x, y, rng.choice(BLUE_CRYSTAL))
for x in range(61, 78, 4):
    T(x, 54)['items'].append(rng.choice(LAMP_H)) if T(x, 54)['items'] and T(x, 54)['items'][0] in H_WALL else None
TEMPLE_POS = (X0 + 69, Y0 + 60, Z)

depot = building(58, 74, 80, 84, IRON_GREEN, door=('N', 69), pz=True)
for x in range(60, 80, 2):
    if x not in (68, 69, 70):
        put(x, 75, (LOCKER, DEPOT_ID))
for x in range(60, 80, 3):
    put(x, 83, rng.choice(MACHINES_SMALL))

# four plaza corner buildings (shops / guild halls, empty inside for NPCs)
for (cx0, cy0, cx1, cy1, side, pos) in [(43, 43, 55, 52, 'S', 49), (85, 43, 97, 52, 'S', 91),
                                        (43, 88, 55, 97, 'N', 49), (85, 88, 97, 97, 'N', 91)]:
    inner = building(cx0, cy0, cx1, cy1, TEAL, door=(side, pos))
    scatter(inner, CRATES, 2)

# neon border: glowing grate ring just inside the plaza edge
for k in range(P0 + 1, P1):
    for (x, y) in [(k, P0 + 1), (k, P1 - 1), (P0 + 1, k), (P1 - 1, k)]:
        if not blocked(x, y):
            ground(x, y, GLOW)
# lamps along the glass avenues crossing the plaza
for k in range(P0 + 4, P1 - 3, 8):
    for (x, y) in [(AV[0] + 1, k), (AV[1] - 1, k), (k, AV[0] + 1), (k, AV[1] - 1)]:
        if not blocked(x, y) and (x, y) not in inside and tiles[(X0 + x, Y0 + y, Z)]['ground'] in PLAZA:
            put(x, y, STREET_LAMP)

# plaza decoration: crystal columns + lamps around the edge
for (x, y) in [(P0 + 3, P0 + 3), (P1 - 3, P0 + 3), (P0 + 3, P1 - 3), (P1 - 3, P1 - 3)]:
    put(x, y, rng.choice(COLUMN))
for k in range(P0 + 6, P1 - 4, 6):
    for (x, y) in [(k, P0 + 1), (k, P1 - 1), (P0 + 1, k), (P1 - 1, k)]:
        if not blocked(x, y) and (x, y) not in inside and abs(x - 69) > 2 and abs(y - 69) > 2:
            put(x, y, STREET_LAMP)
for (x, y) in [(55, 60), (83, 60), (55, 80), (83, 80), (60, 46), (78, 46), (60, 94), (78, 94)]:
    put(x, y, rng.choice(CRYSTALS))


# ---------------- city blocks ----------------
# block ranges between streets (sidewalk tiles included at the edges of each block)
cuts = sorted([0] + [a for a, b in STREETS + [AV]] + [b for a, b in STREETS + [AV]] + [N - 1])
spans = []
edges = [8, 32, 40, 63, 75, 100, 108, 131]
spans = [(8, 32), (40, 63), (75, 100), (108, 131)]


def district(bx, by):
    west, north = bx < 64, by < 64
    if west and north:
        return 'industrial'
    if not west and north:
        return 'market'
    if west and not north:
        return 'residential'
    return 'slums'


def overlaps_plaza(x0, y0, x1, y1):
    return not (x1 < P0 - 1 or x0 > P1 + 1 or y1 < P0 - 1 or y0 > P1 + 1)


for (bx0, bx1) in spans:
    for (by0, by1) in spans:
        if overlaps_plaza(bx0, by0, bx1, by1):
            continue
        kind = district(bx0, by0)
        # 1-tile sidewalk margin inside the block
        ix0, iy0, ix1, iy1 = bx0 + 1, by0 + 1, bx1 - 1, by1 - 2
        if kind == 'industrial':
            inner = building(ix0, iy0, ix1, iy1, IRON, door=('S', (ix0 + ix1) // 2))
            # interior: hazard floor lanes and big machines
            for x in range(inner[0], inner[2] + 1):
                ground(x, (inner[1] + inner[3]) // 2, HAZARD)
            for yy in (inner[1] + 2, inner[3] - 3):
                for xx in range(inner[0] + 2, inner[2] - 2, 5):
                    put(xx + 1, yy + 1, rng.choice(MACHINES_BIG))
            scatter(inner, CRATES, 6)
        elif kind == 'market':
            w = (ix1 - ix0) // 2
            for (sx0, sx1) in [(ix0, ix0 + w - 1), (ix0 + w + 1, ix1)]:
                h = (iy1 - iy0) // 2
                for (sy0, sy1) in [(iy0, iy0 + h - 1), (iy0 + h + 1, iy1)]:
                    inner = building(sx0, sy0, sx1, sy1, TEAL, door=('S', (sx0 + sx1) // 2))
                    scatter(inner, CRYSTALS + CRATES, 3)
            # crystal "planter" in the middle alley crossing
            put(ix0 + w, iy0 + (iy1 - iy0) // 2, rng.choice(CRYSTALS))
        elif kind == 'residential':
            w = (ix1 - ix0) // 3
            for k in range(3):
                sx0 = ix0 + k * (w + 1)
                sx1 = min(ix1, sx0 + w - 1)
                for (sy0, sy1) in [(iy0, iy0 + 9), (iy0 + 12, iy1)]:
                    if sy1 - sy0 < 5 or sx1 - sx0 < 5:
                        continue
                    inner = building(sx0, sy0, sx1, sy1, IRON, door=('S', (sx0 + sx1) // 2))
                    scatter(inner, CRATES, 2)
        else:  # slums: shacks, junk piles and hot pipes in the open
            fill(ix0, iy0, ix1, iy1, WASTE)
            for (sx0, sy0) in [(ix0 + 1, iy0 + 1), (ix0 + 13, iy0 + 2), (ix0 + 3, iy0 + 13)]:
                sx1, sy1 = min(ix1 - 1, sx0 + 8), min(iy1 - 1, sy0 + 7)
                inner = building(sx0, sy0, sx1, sy1, IRON, door=('S', (sx0 + sx1) // 2), lamps=rng.random() < 0.5)
                scatter(inner, RUBBISH + CRATES, 3)
            scatter((ix0, iy0, ix1, iy1), JUNK, 10)
            scatter((ix0, iy0, ix1, iy1), RUBBISH, 14)
            scatter((ix0, iy0, ix1, iy1), HOT_PIPES, 3)
            scatter((ix0, iy0, ix1, iy1), MACHINES_SMALL, 4)

# ---------------- street lamps along roads ----------------
for (a, b) in STREETS + [AV]:
    for j in range(4, N - 4, 7):
        for (x, y) in [(j, a), (j, b), (a, j), (b, j)]:
            if 0 < x < N - 1 and 0 < y < N - 1 and not blocked(x, y) and (x, y) not in keep_clear \
                    and not (P0 - 1 <= x <= P1 + 1 and P0 - 1 <= y <= P1 + 1):
                if tiles[(X0 + x, Y0 + y, Z)]['ground'] in WALK:
                    put(x, y, STREET_LAMP)

# ---------------- outer wall with 4 gates ----------------
GATE = range(66, 73)
for x in range(1, N - 1):
    if x not in GATE:
        put(x, 0, rng.choice(H_WALL))
        put(x, N - 1, rng.choice(H_WALL))
for y in range(1, N - 1):
    if y not in GATE:
        put(0, y, rng.choice(V_WALL))
        put(N - 1, y, rng.choice(V_WALL))
put(0, 0, CORNER); put(N - 1, 0, rng.choice(V_WALL)); put(0, N - 1, rng.choice(H_WALL)); put(N - 1, N - 1, POLE)
# gate pillars: crystal columns, glowing threshold and roads out into the wasteland
for g in (65, 73):
    for (x, y) in [(g, -1), (g, N), (-1, g), (N, g)]:
        put(x, y, rng.choice(COLUMN))
for k in GATE:
    for d in range(-OUT, 0):
        ground(k, d, ROAD); ground(k, N - 1 - d, ROAD); ground(d, k, ROAD); ground(N - 1 - d, k, ROAD)
    for (x, y) in [(k, 0), (k, N - 1), (0, k), (N - 1, k)]:
        ground(x, y, GLOW)

TOWNS = [(TOWN_ID, TOWN_NAME, TEMPLE_POS)]
BOUNDS = (X0 - OUT, Y0 - OUT, X0 + N - 1 + OUT, Y0 + N - 1 + OUT)
