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
    if not t or t['ground'] is None or t['ground'] in G.WATER or t['ground'] in G.DESCE:
        return False
    if blocks(t['ground']):
        return False
    return not any(blocks(iid(i)) or iid(i) in G.SOBE for i in t['items'])


def g(x, y, z=7):
    t = tile(x, y, z)
    return t['ground'] if t else None


def district(x, y):
    return G.district_at(x, y)


import neon_streets
STREETS = neon_streets.apply(G, IDS, blocks)
POST = G.post_streets(IDS, STREETS)          # postes neon nos nós e carros na garagem (depois da limpeza das ruas)
WALKX = list(G.WALK) + sorted(G.WALK_NEW)
ROADX = set(G.ROAD) | {G.GLOW} | {IDS[k] for k in IDS if isinstance(IDS[k], int) and k.startswith(('asph_', 'dash_', 'zebra_', 'drain_', 'manhole', 'vaga_'))}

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
EXPORT = {'vents': [], 'puddles': [], 'terminals': [], 'phones': [], 'billboards': [], 'vending': [], 'koi': []}
PARKED = neon_streets.parking(G, IDS, STREETS, LANES, blocks)
ONIBUS = neon_streets.pontos_de_onibus(G, IDS, STREETS)
rnd = lambda: (R.randint(2, N - 3), R.randint(2, N - 3))
stats = {}

# acesso a pé garantido: remove só a decoração solta que fecha caminho (ver ld_audit.repair)
import ld_audit
REPAIRED = ld_audit.repair(sys.modules[__name__])
# pontas de beco ganham recompensa (terminal hackeável): beco sem saída só existe se tiver motivo
DEADENDS = 0
for (x, y, n) in ld_audit.spurs(sys.modules[__name__]):
    if G.free(x, y) and (x, y) not in LANES and (x, y, 7) not in G.keep_clear:
        G.put(x, y, IDS['terminal']); DEADENDS += 1
stats['repair_removed'] = len(REPAIRED)
stats['deadend_terminals'] = DEADENDS

# posições dos objetos com efeito/uso no servidor (todos postos pelas cenas)
TAGS = {IDS['vent']: 'vents', IDS['puddle_rosa']: 'puddles', IDS['puddle_ciano']: 'puddles', IDS['terminal']: 'terminals', IDS['phone']: 'phones',
        IDS['billboard']: 'billboards', IDS['hologram_rosa']: 'billboards', IDS['hologram_ciano']: 'billboards', IDS['koi']: 'koi',
        IDS['vending_ciano']: 'vending', IDS['vending_rosa']: 'vending', IDS['vending_amarelo']: 'vending'}
for k, t in sorted(G.tiles.items()):
    for it in t['items']:
        if iid(it) in TAGS:
            EXPORT[TAGS[iid(it)]].append(k)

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
    if z is None and prefix in G.NPC_ANCHOR and walkable(sx, sy, sz) and (sx, sy, sz) not in used and (sx, sy) not in LANES:
        used.add((sx, sy, sz))          # posto escolhido pela cena (atrás do balcão, na barraca...)
        return X0 + sx, Y0 + sy, sz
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
    ('Kaji', 'Barraca do Kaji', 'any', 0),
    ('Sensei Kuro', 'Dojo Neon', 'inside', 1),
    ('Barqueiro', 'Cais do Barqueiro', 'any', 1),
    ('Faroleira', 'Farol da Baia', 'inside', 1),
    ('Corvo', 'Ninho do Corvo', 'any', 1),
]
SPOTS = {}
for name, anchor, where, radius in NPCS:
    z = 7 if anchor.startswith('Entrada do Esgoto') else None
    p = spot(anchor, where, z=z)
    # atrás de um balcão o vendedor fica no posto, de frente para o sul
    SPOTS[name] = (p, 0 if anchor in G.NPC_ANCHOR and not walkable(p[0] - X0, p[1] - Y0 + 1, p[2]) else radius)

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

# veículos espalhados por igual em cada rota: (tipo, rota, posição, rumo e/s/w/n), sempre num trecho reto, longe de esquina e
# de outro carro (a carroceria ocupa o quadro da criatura e mais um, ver traffic_sim.body)
import traffic_sim
VEHICLES = []
FLEET = G.FLEET
_cheio = set()
for r, fleet in FLEET.items():
    tl = route_tiles(ROUTES[r]); L = len(tl)
    step = lambda j: (tl[(j + 1) % L][0] - tl[j % L][0], tl[(j + 1) % L][1] - tl[j % L][1])
    for i, kind in enumerate(fleet):
        for o in sorted(range(-L // 2, L // 2), key=abs):
            j = (i * L) // len(fleet) + 3 + o
            d = step(j)
            perto = {tl[(j + k) % L] for k in range(-3, 5)} | set(traffic_sim.body(tl[j % L], d))
            if all(step(j + k) == d for k in range(-4, 5)) and not perto & _cheio:
                break
        else:
            raise AssertionError(('sem lugar para o veículo', r, kind))
        x, y = tl[j % L]
        _cheio |= set(traffic_sim.body((x, y), d))
        VEHICLES.append((kind, r, (X0 + x, Y0 + y, 7), {(1, 0): 'e', (0, 1): 's', (-1, 0): 'w', (0, -1): 'n'}[d]))

# por último (tudo acima compara ids de piso): sombra de contato das paredes e sombra dos prédios nas ruas
SOMBRAS = G.shade_floors()

if __name__ == '__main__':
    print('lanes', len(LANES), 'cleared', cleared, stats, 'parked', PARKED, 'onibus', ONIBUS, 'post', POST)
    print('streets', STREETS['stats'], STREETS['furn'], 'removed', STREETS['removed'])
    for k, v in SPOTS.items():
        print(k, v)
