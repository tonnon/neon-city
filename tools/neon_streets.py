"""Street design pass: asphalt, lane markings, crosswalks, curbs, aligned street furniture, parking bays.
Runs on the neon2 tile dict before the street-life layer (neon5)."""
import random, os, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vehicles

R = random.Random(6060)


def apply(G, IDS, blocks):
    X0, Y0 = G.X0, G.Y0
    tiles = G.tiles
    ROADSET = set(G.ROAD) | {G.GLOW}
    WALKSET = set(G.WALK)

    def gt(x, y):
        t = tiles.get((X0 + x, Y0 + y, 7))
        return t['ground'] if t else None

    road = {(k[0] - X0, k[1] - Y0) for k, t in tiles.items() if k[2] == 7 and t['ground'] in ROADSET and (k[0] - X0, k[1] - Y0, 7) not in G.inside}
    isroad = road.__contains__
    # a continuous 2-tile concrete sidewalk along every street
    KEEP = set(G.WATER) | ROADSET | {G.DOWN_HOLE, G.UP_STAIRS} | set(G.BRIDGE) | set(G.GRATE)   # passarelas ficam
    band = set()
    for (x, y) in road:
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if abs(dx) + abs(dy) > 2 and not (abs(dx) <= 2 and abs(dy) <= 2 and (dx == 0 or dy == 0)):
                    continue
                p = (x + dx, y + dy)
                if p in road or p in band:
                    continue
                k = (X0 + p[0], Y0 + p[1], 7)
                t = tiles.get(k)
                if t and t['ground'] is not None and t['ground'] not in KEEP and (p[0], p[1], 7) not in G.inside and k not in G.edges:
                    band.add(p)
    for p in band:
        tiles[(X0 + p[0], Y0 + p[1], 7)]['ground'] = G.WALK[0]

    def span(x, y, dx, dy):
        a = 0
        while isroad((x - dx * (a + 1), y - dy * (a + 1))):
            a += 1
        b = 0
        while isroad((x + dx * (b + 1), y + dy * (b + 1))):
            b += 1
        return a, b

    kind = {}; band = {}
    for (x, y) in road:
        up, dn = span(x, y, 0, 1)
        lf, rt = span(x, y, 1, 0)
        vlen, hlen = up + dn + 1, lf + rt + 1
        h = vlen <= 9; v = hlen <= 9
        if h and not v:
            kind[(x, y)] = 'h'; band[(x, y)] = (y - up, y + dn)
        elif v and not h:
            kind[(x, y)] = 'v'; band[(x, y)] = (x - lf, x + rt)
        else:
            kind[(x, y)] = 'x'
    inter = {p for p, k in kind.items() if k == 'x'}

    def dist_inter(x, y, dx, dy, maxd=3):
        for d in range(1, maxd + 1):
            if (x + dx * d, y + dy * d) in inter or (x - dx * d, y - dy * d) in inter:
                return d
        return 99

    stats = defaultdict(int)
    zebra = set()
    for (x, y), k in kind.items():
        t = tiles[(X0 + x, Y0 + y, 7)]
        g = IDS['asph_%d' % R.choice((0, 0, 1, 1, 2, 3))]
        if k == 'h':
            a, b = band[(x, y)]
            d = dist_inter(x, y, 1, 0)
            if d <= 2:
                g = IDS['zebra_h']; zebra.add((x, y))
            elif (b - a) % 2 == 0 and y == (a + b) // 2 and d > 3 and x % 2 == 0:
                g = IDS['dash_h']
        elif k == 'v':
            a, b = band[(x, y)]
            d = dist_inter(x, y, 0, 1)
            if d <= 2:
                g = IDS['zebra_v']; zebra.add((x, y))
            elif (b - a) % 2 == 0 and x == (a + b) // 2 and d > 3 and y % 2 == 0:
                g = IDS['dash_v']
        t['ground'] = g
        stats[k] += 1
    # drains along the curb, manholes in the lanes
    for (x, y), k in kind.items():
        if (x, y) in zebra or k == 'x':
            continue
        t = tiles[(X0 + x, Y0 + y, 7)]
        if t['ground'] in (IDS['dash_h'], IDS['dash_v']):
            continue
        for sd, (dx, dy) in (('N', (0, -1)), ('S', (0, 1)), ('W', (-1, 0)), ('E', (1, 0))):
            if gt(x + dx, y + dy) in WALKSET and ((x if sd in 'NS' else y) % 11 == 5):
                t['ground'] = IDS['drain_' + sd]; break
        else:
            if R.random() < 0.006:
                t['ground'] = IDS['manhole']

    # sidewalks and curbs
    side = set()
    for k, t in tiles.items():
        if k[2] != 7 or t['ground'] not in WALKSET:
            continue
        x, y = k[0] - X0, k[1] - Y0
        c = ''.join(s for s, (dx, dy) in (('N', (0, -1)), ('S', (0, 1)), ('E', (1, 0)), ('W', (-1, 0))) if isroad((x + dx, y + dy)))
        order = {'N': 0, 'S': 1, 'E': 2, 'W': 3}
        c = ''.join(sorted(c, key=order.get))
        canon = {'NS': 'NS', 'EW': 'EW', 'NE': 'NE', 'NW': 'NW', 'SE': 'SE', 'SW': 'SW', 'NSE': 'NSE', 'NSW': 'NSW', 'NEW': 'NEW', 'SEW': 'SEW'}
        if c == '':
            nub = [s for s, (dx, dy) in (('NW', (-1, -1)), ('NE', (1, -1)), ('SW', (-1, 1)), ('SE', (1, 1))) if isroad((x + dx, y + dy))]
            t['ground'] = IDS['side_n' + nub[0]] if len(nub) == 1 else IDS['side_%d' % R.choice((0, 0, 1, 2))]
        elif len(c) == 1:
            t['ground'] = IDS['side_c' + c]
        else:
            key = canon.get(c) or canon.get(''.join(sorted(c)))
            t['ground'] = IDS['side_c' + key] if key and ('side_c' + key) in IDS else IDS['side_c' + c[0]]
        side.add((x, y))
    G.WALK_NEW = {IDS[k] for k in IDS if isinstance(IDS[k], int) and k.startswith('side_')}

    # ---------------- clean the clutter from streets and sidewalks
    junk = {G.STREET_LAMP, IDS['drone']} | {IDS['pole_' + c] for c in ('rosa', 'ciano', 'roxo')} \
        | {IDS['car_%s_%s' % (c, f)] for c in vehicles.PARKED_KEYS for f in ('east', 'south')}
    removed = 0
    for k, t in tiles.items():
        if k[2] != 7:
            continue
        p = (k[0] - X0, k[1] - Y0, 7)
        if p in G.inside:
            continue
        keep = [i for i in t['items'] if not (isinstance(i, int) and i in junk)]
        if (p[0], p[1]) in road:
            keep = [i for i in keep if not (isinstance(i, int) and blocks(i) and k not in G.edges)]
        removed += len(t['items']) - len(keep)
        t['items'] = keep

    def door_near(x, y):
        return any((X0 + x + dx, Y0 + y + dy, 7) in G.doors for dx in (-1, 0, 1) for dy in (-1, 0, 1))

    def can_put(x, y):
        return G.free(x, y) and not door_near(x, y) and (x, y, 7) not in G.inside

    # ---------------- furniture along straight curbs, on a fixed rhythm
    furn = defaultdict(int)
    CYCLE = ['planter', 'bench', 'trash_bin', 'planter', 'hydrant', 'bollard_ciano', 'planter', 'bench', 'trash_bin', 'bollard_rosa']
    no_furn = getattr(G, 'NO_FURNITURE', set())
    for (x, y) in sorted(side):
        if (x, y) in no_furn:          # calçadas sobre as pontes ficam livres (guarda-corpo e postes próprios)
            continue
        t = tiles[(X0 + x, Y0 + y, 7)]
        c = [s for s in 'NSEW' if t['ground'] == IDS.get('side_c' + s)]
        if len(c) != 1:
            continue
        s = c[0]
        along = x if s in 'NS' else y
        # sidewalk depth behind the curb must leave a free walking line
        bx, by = {'N': (0, 1), 'S': (0, -1), 'E': (-1, 0), 'W': (1, 0)}[s]
        if not (G.free(x + bx, y + by) or gt(x + bx, y + by) in G.WALK_NEW):
            continue
        if gt(x + bx, y + by) not in G.WALK_NEW:
            continue
        if along % 8 == 4:
            item = 'streetlight'
        elif along % 8 == 0:
            item = CYCLE[(along // 8 + (0 if s in 'NS' else 3)) % len(CYCLE)]
        else:
            continue
        # never right next to a crosswalk landing
        if any((x + dx, y + dy) in zebra for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            continue
        if can_put(x, y):
            G.put(x, y, IDS[item]); furn[item] += 1

    # traffic lights on the four corners of every intersection
    seen = set(); comps = []
    for p in inter:
        if p in seen:
            continue
        stack = [p]; seen.add(p); comp = []
        while stack:
            q = stack.pop(); comp.append(q)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (q[0] + dx, q[1] + dy)
                if n in inter and n not in seen:
                    seen.add(n); stack.append(n)
        comps.append(comp)
    for comp in comps:
        xs = [p[0] for p in comp]; ys = [p[1] for p in comp]
        ix0, ix1, iy0, iy1 = min(xs), max(xs), min(ys), max(ys)
        if len(comp) < 9:
            continue
        for (cx, cy, ph) in ((ix0 - 3, iy0 - 1, 'a'), (ix1 + 3, iy1 + 1, 'a'), (ix1 + 1, iy0 - 3, 'b'), (ix0 - 1, iy1 + 3, 'b')):
            if (cx, cy) in side and can_put(cx, cy):
                G.put(cx, cy, IDS['tlight_' + ph]); furn['traffic_light'] += 1

    # plazas: lights on an even grid instead of random posts
    PLAZA = set(G.MARBLE) | set(G.GLASS) | set(G.TEAL) | {IDS['side_0'], IDS['side_1'], IDS['side_2']}
    for k, t in list(tiles.items()):
        if k[2] != 7:
            continue
        x, y = k[0] - X0, k[1] - Y0
        if x % 9 == 4 and y % 9 == 4 and t['ground'] in PLAZA and (x, y, 7) not in G.inside \
                and all(gt(x + dx, y + dy) in PLAZA and G.free(x + dx, y + dy) for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2)):
            if can_put(x, y):
                G.put(x, y, IDS['streetlight']); furn['plaza_light'] += 1

    return dict(road=road, kind=kind, zebra=zebra, side=side, inter=inter, stats=dict(stats), furn=dict(furn), removed=removed)


def parking(G, IDS, info, lanes, blocks):
    """parked cars in bays on the curb lane, away from crossings and intersections."""
    X0, Y0 = G.X0, G.Y0
    kind, zebra, inter = info['kind'], info['zebra'], info['inter']
    cars_e = [IDS['car_%s_east' % c] for c in vehicles.PARKED_KEYS]
    cars_s = [IDS['car_%s_south' % c] for c in vehicles.PARKED_KEYS]
    WALK_NEW = G.WALK_NEW
    n = 0
    rr = random.Random(77)

    def gt(x, y):
        t = G.tiles.get((X0 + x, Y0 + y, 7))
        return t['ground'] if t else None

    def clear_zone(x, y, r):
        return not any((x + dx, y + dy) in zebra or (x + dx, y + dy) in inter for dx in range(-r, r + 1) for dy in range(-r, r + 1))

    no_park = getattr(G, 'NO_PARK', set())
    for (x, y), k in sorted(kind.items()):
        if (x, y) in lanes or not G.free(x, y) or (x, y) in no_park:
            continue
        if k == 'h' and gt(x, y + 1) in WALK_NEW and x % 16 in (3, 7) and clear_zone(x, y, 4) \
                and all((x - d, y) not in lanes and kind.get((x - d, y)) == 'h' for d in (1, 2)):
            if rr.random() < 0.7:
                G.put(x, y, rr.choice(cars_e)); n += 1
        elif k == 'v' and gt(x + 1, y) in WALK_NEW and y % 16 in (3, 7) and clear_zone(x, y, 4) \
                and all((x, y - d) not in lanes and kind.get((x, y - d)) == 'v' for d in (1, 2)):
            if rr.random() < 0.7:
                G.put(x, y, rr.choice(cars_s)); n += 1
    return n
