"""Neon City v7 - vida de rua sobre o neon7 (rode com NEON_ASSETS / NEON_PACK_IDS do pacote).
Adiciona decoracao, limpa as faixas dos veiculos, escolhe os pontos dos NPCs e exporta posicoes para o server5."""
import os, sys, json, random
from collections import deque
import neon7 as G
from catalog import dat, s2c

IDS = json.load(open(os.environ['NEON_PACK_IDS']))
LOOK = IDS['_looktypes']
R = random.Random(5055)
X0, Y0, N = G.X0, G.Y0, G.N
LOCAL = lambda k: (k[0] - X0, k[1] - Y0, k[2])


def iid(it):
    if isinstance(it, int):
        return it
    return it[1] if it[0] == 'desc' else it[0]


def blocks(sid):
    t = dat.get(s2c.get(sid))
    return t is not None and 12 in t.flags


def tile(x, y, z=7):
    return G.tiles.get(G.key(x, y, z))


def walkable(x, y, z=7):
    t = tile(x, y, z)
    if not t or t['ground'] is None or t['ground'] in G.WATER or t['ground'] == G.DOWN_HOLE:
        return False
    if blocks(t['ground']):
        return False
    return not any(blocks(iid(i)) or iid(i) in (G.UP_STAIRS,) for i in t['items'])


def g(x, y, z=7):
    t = tile(x, y, z)
    return t['ground'] if t else None


def district(x, y):
    return G.district_at(x, y)


import neon_streets
STREETS = neon_streets.apply(G, IDS, blocks)
POST = G.post_streets(IDS, STREETS)          # postes neon nos nós e carros na garagem (depois da limpeza das ruas)
WALKX = list(G.WALK) + sorted(G.WALK_NEW)
ROADX = set(G.ROAD) | {G.GLOW} | {IDS[k] for k in IDS if isinstance(IDS[k], int) and k.startswith(('asph_', 'dash_', 'zebra_', 'drain_', 'manhole'))}

# ------------------------------------------------------------------ vehicle routes (local coords, z=7), right-hand traffic
ROUTES = G.ROUTES          # polígonos retilíneos fechados, já deslocados para a faixa da direita


def route_tiles(pts):
    out = []
    for i in range(len(pts)):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % len(pts)]
        dx = (bx > ax) - (bx < ax); dy = (by > ay) - (by < ay)
        x, y = ax, ay
        while (x, y) != (bx, by):
            out.append((x, y)); x += dx; y += dy
    return out


LANES = set()
for pts in ROUTES.values():
    LANES.update(route_tiles(pts))
cleared = 0
for (x, y) in LANES:
    t = tile(x, y)
    assert t and t['ground'] in ROADX, ('lane off road', x, y, t and t['ground'])
    keep = [i for i in t['items'] if not blocks(iid(i))]
    cleared += len(t['items']) - len(keep)
    t['items'] = keep
# static drone items: the drones now fly as creatures; keep a few parked on rooftop-like sidewalks only
dr = IDS['drone']
for k, t in G.tiles.items():
    if dr in t['items'] and (LOCAL(k)[:2] in LANES or t['ground'] in G.ROAD or R.random() < 0.7):
        t['items'] = [i for i in t['items'] if i != dr]


def ok(x, y, z=7, need_south=True):
    return G.free(x, y, z) and (x, y) not in LANES and (not need_south or (x, y + 1, z) not in G.keep_clear) \
        and (x, y - 1, z) not in G.keep_clear


def next_to_wall(x, y):
    return any(G.key(x + dx, y + dy, 7) in G.edges for dx, dy in ((0, 0), (1, 0), (0, 1), (0, -1), (-1, 0)))


EXPORT = {'vents': [], 'puddles': [], 'terminals': [], 'phones': [], 'billboards': [], 'vending': [], 'koi': []}


def place(n, pick, item, tag=None, tries=6000, cond=lambda x, y: True):
    c = 0
    for _ in range(tries):
        if c >= n:
            break
        x, y = pick()
        if ok(x, y) and cond(x, y):
            G.put(x, y, item); c += 1
            if tag:
                EXPORT[tag].append((X0 + x, Y0 + y, 7))
    return c


PARKED = neon_streets.parking(G, IDS, STREETS, LANES, blocks)
rnd = lambda: (R.randint(2, N - 3), R.randint(2, N - 3))
br = lambda: (R.randint(G.RAIN_BOX[0], G.RAIN_BOX[2]), R.randint(G.RAIN_BOX[1], G.RAIN_BOX[3]))
stats = {}
# a Matrix é a simulação limpa: sem vapor, poça nem lixo (ela tem a decoração própria no neon7)
clean = lambda x, y: district(x, y) != 'matrix'
stats['vents'] = place(50, rnd, IDS['vent'], 'vents', cond=lambda x, y: g(x, y) in WALKX + G.IRON and next_to_wall(x, y) and clean(x, y))
stats['puddles_br'] = place(36, br, IDS['puddle_rosa'], 'puddles', cond=lambda x, y: g(x, y) in WALKX and (x, y) not in STREETS['zebra'])
stats['puddles'] = place(10, rnd, IDS['puddle_ciano'], 'puddles', cond=lambda x, y: g(x, y) in WALKX and clean(x, y))
stats['trash'] = place(30, rnd, IDS['trash'], cond=lambda x, y: clean(x, y) and g(x, y) in WALKX + G.IRON + G.WASTE and next_to_wall(x, y) and G.free(x, y + 1) and g(x, y) not in (IDS['side_cN'], IDS['side_cS'], IDS['side_cE'], IDS['side_cW']))


def near_door(x, y):
    return any(G.key(x + dx, y + dy, 7) in G.doors for dx in range(-3, 4) for dy in range(-2, 0))


matrix_core = lambda: (R.randint(7, 176), R.randint(7, 176))
stats['terminals'] = place(28, matrix_core, IDS['terminal'], 'terminals',
                           cond=lambda x, y: g(x, y) in WALKX + G.GLASS + G.MARBLE + G.TEAL and near_door(x, y) and G.free(x, y + 1))
KOI_PTS = sorted(G.LARGO_NS | G.LARGO_CANAL | G.POCO | G.PARK)
koi_area = lambda: R.choice(KOI_PTS)


def open3(x, y):
    return all(G.free(x + dx, y + dy) and (x + dx, y + dy) not in LANES for dx in (-1, 0, 1) for dy in (-1, 0, 1))


stats['koi'] = place(8, koi_area, IDS['koi'], 'koi', cond=lambda x, y: g(x, y) in WALKX + G.MARBLE + G.GLASS and open3(x, y))
# ramen carts next to the noodle places / night markets
carts = 0
for name, lx, ly, lz, ref in G.landmarks:
    if name.startswith(('Lamen do Dragao', 'Rua Nin-Sei', 'Rua dos Animoides', 'Mercado Central')):
        bx, by = lx - X0, ly - Y0
        for dx, dy in ((4, 2), (-4, 2), (5, -2), (-5, -2), (6, 3), (-6, 3), (3, 4), (-3, 4)):
            x, y = bx + dx, by + dy
            if ok(x, y) and ok(x - 1, y) and G.free(x, y + 1):
                G.put(x, y, IDS['ramen_cart']); carts += 1
                break
stats['ramen'] = carts

# acesso a pé garantido: remove só a decoração solta que fecha caminho (ver ld_audit.repair)
import ld_audit
REPAIRED = ld_audit.repair(sys.modules[__name__])
# pontas de beco ganham recompensa (terminal hackeável): beco sem saída só existe se tiver motivo
DEADENDS = 0
for (x, y, n) in ld_audit.spurs(sys.modules[__name__]):
    if G.free(x, y) and (x, y) not in LANES and (x, y, 7) not in G.keep_clear:
        G.put(x, y, IDS['terminal']); EXPORT['terminals'].append((X0 + x, Y0 + y, 7)); DEADENDS += 1
stats['repair_removed'] = len(REPAIRED)
stats['deadend_terminals'] = DEADENDS

# export positions of interactive objects already on the map (phones, billboards, holograms, vending)
for k, t in G.tiles.items():
    for it in t['items']:
        i = iid(it)
        if i == IDS['phone']:
            EXPORT['phones'].append(k)
        elif i in (IDS['billboard'], IDS['hologram_rosa'], IDS['hologram_ciano']):
            EXPORT['billboards'].append(k)
        elif i in (IDS['vending_ciano'], IDS['vending_rosa'], IDS['vending_amarelo']):
            EXPORT['vending'].append(k)

# ------------------------------------------------------------------ NPC spots
used = set()


def lm(prefix):
    if prefix in G.NPC_ANCHOR:
        return G.NPC_ANCHOR[prefix]
    for name, lx, ly, lz, ref in G.landmarks:
        if name.startswith(prefix):
            return lx - X0, ly - Y0, lz
    raise KeyError(prefix)


def spot(prefix, prefer='inside', z=None, avoid_lanes=True, maxd=40):
    sx, sy, sz = lm(prefix)
    if z is not None:
        sz = z
    seen = {(sx, sy)}; q = deque([(sx, sy, 0)]); best = None
    while q:
        x, y, d = q.popleft()
        if d > maxd:
            break
        good = walkable(x, y, sz) and (x, y, sz) not in used and (x, y, sz) not in G.keep_clear \
            and not (avoid_lanes and (x, y) in LANES) and G.key(x, y, sz) not in G.doors \
            and all(walkable(x + a, y + b, sz) or G.key(x + a, y + b, sz) in G.doors for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))[:2])
        if good:
            ins = (x, y, sz) in G.inside
            if (prefer == 'inside' and ins) or (prefer == 'outside' and not ins) or prefer == 'any':
                best = (x, y, sz); break
            if best is None:
                best = (x, y, sz)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + a, y + b
            if (nx, ny) not in seen and tile(nx, ny, sz) is not None:
                t = tile(nx, ny, sz)
                if walkable(nx, ny, sz) or G.key(nx, ny, sz) in G.doors:
                    seen.add((nx, ny)); q.append((nx, ny, d + 1))
    assert best, prefix
    used.add(best)
    return (X0 + best[0], Y0 + best[1], best[2])


# nome, landmark-âncora (prefixo), onde (inside/outside/any), raio de caminhada
NPCS = [
    ('Doc Vik', 'Clinica do Doc Vik', 'inside', 1),
    ('Dr. Waje', 'Clinica Clandestina', 'inside', 1),
    ('Ono-Sanda', 'Ono-Sanda Decks', 'inside', 1),
    ('Mestre do Lamen', 'Lamen do Dragao', 'any', 0),
    ('Ratzo', 'Bar Chatsu', 'inside', 1),
    ('Madame Rouge', 'Bar Pos-Vida', 'inside', 1),
    ('Wakaku', 'Mercado Negro Kabuki', 'any', 2),
    ('Pan Nomade', 'Oficina dos Nomades', 'inside', 1),
    ('Kiosk-7', 'Mercado Central', 'any', 1),
    ('Hassan', 'Rua dos Animoides', 'any', 2),
    ('A Oraculo', 'Cozinha da Oraculo', 'inside', 1),
    ('Morfeu', 'O Construto', 'inside', 1),
    ('Detetive Gaff', 'Delegacia dos Cacadores', 'inside', 1),
    ('Major K', 'Secao 6', 'any', 1),
    ('Piloto do Spinner', 'Heliponto da Torre', 'any', 0),
    ('Operador Central', 'Bilheteria Central', 'inside', 1),
    ('Operadora Sprawl', 'Estacao Sprawl do Metro', 'inside', 1),
    ('Operador Kabuki', 'Estacao Kabuki do Metro', 'outside', 1),
    ('Operadora Chuva', 'Estacao Chuva do Metro', 'outside', 1),
    ('Recepcao Capsula', 'Hotel-Capsula', 'inside', 0),
    ('Coelho Branco', 'Toca do Coelho Branco', 'outside', 6),
    ('Pregador do Fim', 'Praca dos Teloes', 'outside', 5),
    ('Punk de Cromo', 'Rua Nin-Sei', 'outside', 5),
    ('Netrunner Perdido', 'Corretora de Dados Kirin', 'outside', 4),
    ('Vendedora de Origami', 'Praca da Piramide', 'outside', 4),
    ('Gangue Ferrugem', 'Arena Pacifica', 'any', 4),
    ('Velho do Ferro-Velho', 'Ferro-Velho do Rato', 'any', 3),
    ('Estivador', 'Doca 7', 'outside', 4),
    ('Guarda do Esgoto', 'Entrada do Esgoto', 'any', 1),
    # v7: serviços que faltavam na cidade principal e novos pontos de interesse
    ('Banqueira Orbital', 'Banco Orbital', 'inside', 1),
    ('Sarja', 'Couraca Neon', 'inside', 1),
    ('Sensei Kuro', 'Dojo Neon', 'inside', 1),
    ('Barqueiro', 'Cais do Barqueiro', 'any', 1),
    ('Faroleira', 'Farol da Baia', 'inside', 1),
    ('Corvo', 'Ninho do Corvo', 'any', 1),
]
SPOTS = {}
for name, anchor, where, radius in NPCS:
    z = 7 if anchor.startswith('Entrada do Esgoto') else None
    SPOTS[name] = (spot(anchor, where, z=z), radius)

# drones: wander over sidewalks and plazas of every district
DRONES = []
for kind, n in (('Drone Vigia', 18), ('Drone de Entrega', 10), ('Drone Policial', 6)):
    c = 0
    while c < n:
        x, y = rnd()
        if walkable(x, y) and (x, y) not in LANES and (x, y, 7) not in G.inside and g(x, y) in WALKX + G.MARBLE + G.GLASS + G.TEAL \
                and (x, y, 7) not in used:
            used.add((x, y, 7)); DRONES.append((kind, (X0 + x, Y0 + y, 7))); c += 1

# bonecos de treino do Dojo Neon (monstros "Trainer" do servidor)
TRAINERS = [(X0 + x, Y0 + y, 7) for (x, y) in G.DOJO_TRAINERS]
for (x, y, z) in TRAINERS:
    t = tile(x - X0, y - Y0)
    assert t and walkable(x - X0, y - Y0) and not t['items'], ('treinador bloqueado', x, y)

# vehicles evenly along each route
VEHICLES = []
FLEET = G.FLEET
for r, fleet in FLEET.items():
    tl = route_tiles(ROUTES[r])
    for i, kind in enumerate(fleet):
        x, y = tl[(i * len(tl)) // len(fleet) + 3]
        VEHICLES.append((kind, r, (X0 + x, Y0 + y, 7)))

if __name__ == '__main__':
    print('lanes', len(LANES), 'cleared', cleared, stats, 'parked', PARKED, 'post', POST)
    print('streets', STREETS['stats'], STREETS['furn'], 'removed', STREETS['removed'])
    for k, v in SPOTS.items():
        print(k, v)
