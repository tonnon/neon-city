"""Auditoria de level design da Neon City (usada pela skill level-design e pelo build5).

Mede, sobre o mapa final (neon7 + vida de rua do neon5):
  - alcance a pé a partir do templo (escadas e buracos incluídos): NPCs, portas, prédios, cabines de treino
  - distância de caminhada templo -> serviços (depot, banco, comida/ferramentas/poções, lojas, treino, viagem)
  - saídas do templo, becos sem saída (ramais de 3+ tiles), bolsões ao ar livre inalcançáveis
  - variedade dos prédios por distrito (coeficiente de variação da área, repetição de tamanhos)
  - uso do solo por distrito (construído / aberto / rua) e distância entre nós (praças e largos)

Uso: python tools/ld_audit.py            (precisa de NEON_ASSETS e NEON_PACK_IDS, como o make_kit)
     python tools/ld_audit.py --json     (relatório em JSON)
"""
import os, sys, json, math, statistics
from collections import deque, Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

TARGETS = {'depot': 20, 'banco': 35, 'comida/ferramentas/pocoes': 35, 'treino': 45, 'loja de equipamento': 70}


def _bfs(V, starts, z_ok=None, outdoor_only=False):
    """BFS em 4 direções com troca de andar por escada/buraco. Devolve {(x,y,z): passos} em coords locais."""
    G = V.G
    tile = V.tile

    def passable(x, y, z):
        return V.walkable(x, y, z) or G.key(x, y, z) in G.doors

    dist = {}
    q = deque()
    for s in starts:
        dist[s] = 0
        q.append(s)
    while q:
        x, y, z = q.popleft()
        d = dist[(x, y, z)] + 1
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + a, y + b
            t = tile(nx, ny, z)
            if t is None or t['ground'] is None:
                continue
            if outdoor_only and ((nx, ny, z) in G.inside):
                continue
            nxt = None
            if t['ground'] in G.DESCE:
                if not outdoor_only:
                    nxt = (nx, ny + 1, z + 1)
            elif any(V.iid(i) in G.SOBE for i in t['items']):
                if not outdoor_only:
                    nxt = (nx, ny - 1, z - 1)
            elif passable(nx, ny, z):
                nxt = (nx, ny, z)
            if nxt is None or nxt in dist:
                continue
            if nxt != (nx, ny, z) and not passable(*nxt):
                continue
            if z_ok is not None and nxt[2] not in z_ok:
                continue
            dist[nxt] = d
            q.append(nxt)
    return dist


def _struct_ids(G):
    st = set(G.ALL_H) | set(G.ALL_V) | {G.DOOR_H, G.DOOR_V} | set(G.SOBE)
    for v in G.STYLES.values():
        st.update(v[q] for q in ('corner', 'pole', 'ne', 'sw', 'door_h', 'door_v') if q in v)
    return st


def repair(V):
    """Garante acesso a pé: acha, por BFS 0-1 a partir do templo, os objetos de decoração soltos na rua
    (lixo, vasos, carros, sucata...) que fecham um caminho até uma porta, um prédio ou um trecho de calçada
    e remove só esses. Paredes, portas e escadas nunca são tocadas. Devolve [(x, y, itens removidos)]."""
    G = V.G
    X0, Y0, N = G.X0, G.Y0, G.N
    STRUCT = _struct_ids(G)

    def passable(x, y, z):
        return V.walkable(x, y, z) or G.key(x, y, z) in G.doors

    def removable(x, y, z):
        t = V.tile(x, y, z)
        if z != 7 or t is None or t['ground'] is None or (x, y, 7) in G.inside or G.key(x, y, z) in G.edges:
            return False
        if t['ground'] in G.WATER or t['ground'] in G.DESCE or V.blocks(t['ground']):
            return False
        ids = [V.iid(i) for i in t['items']]
        return not any(i in STRUCT for i in ids) and any(V.blocks(i) for i in ids)

    tx, ty, tz = G.TEMPLE_POS[0] - X0, G.TEMPLE_POS[1] - Y0, G.TEMPLE_POS[2]
    INF = 1 << 30
    cost = {(tx, ty, tz): 0}
    parent = {(tx, ty, tz): None}
    dq = deque([(tx, ty, tz)])
    while dq:
        cur = dq.popleft()
        c = cost[cur]
        x, y, z = cur
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + a, y + b
            t = V.tile(nx, ny, z)
            if t is None or t['ground'] is None:
                continue
            w = 0
            if t['ground'] in G.DESCE:
                nxt = (nx, ny + 1, z + 1)
                if not passable(*nxt):
                    continue
            elif any(V.iid(i) in G.SOBE for i in t['items']):
                nxt = (nx, ny - 1, z - 1)
                if not passable(*nxt):
                    continue
            elif passable(nx, ny, z):
                nxt = (nx, ny, z)
            elif removable(nx, ny, z):
                nxt, w = (nx, ny, z), 1
            else:
                continue
            if c + w < cost.get(nxt, INF):
                cost[nxt] = c + w
                parent[nxt] = cur
                (dq.appendleft if w == 0 else dq.append)(nxt)
    targets = [(k[0] - X0, k[1] - Y0, k[2]) for k in G.doors]
    for b in G.buildings:
        targets.extend((x, y, b['z']) for (x, y) in list(b['inner'])[:1])
    for y in range(N):
        for x in range(N):
            if (x, y, 7) not in G.inside and V.walkable(x, y, 7):
                targets.append((x, y, 7))
    removed = []
    for tg in targets:
        if cost.get(tg, 0) <= 0:
            continue
        p = tg
        while p is not None:
            if removable(*p):
                t = V.tile(*p)
                gone = [i for i in t['items'] if V.blocks(V.iid(i))]
                t['items'] = [i for i in t['items'] if not V.blocks(V.iid(i))]
                removed.append((p[0] + X0, p[1] + Y0, [V.iid(i) for i in gone]))
            p = parent[p]
    return removed


def spurs(V, reach=None, min_len=3):
    """Ramais sem saída ao ar livre no térreo: [(x_local, y_local, comprimento)] a partir da ponta."""
    G = V.G
    N = G.N
    if reach is None:
        reach = _bfs(V, [(G.TEMPLE_POS[0] - G.X0, G.TEMPLE_POS[1] - G.Y0, G.TEMPLE_POS[2])])
    out7 = {(x, y) for (x, y, z) in reach if z == 7 and (x, y, 7) not in G.inside}

    def open_nb(x, y):
        c = 0
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + a, y + b)
            if p in out7 or G.key(p[0], p[1], 7) in G.doors or ((p[0], p[1], 7) in G.inside and (p[0], p[1], 7) in reach):
                c += 1
        return c

    res, seen = [], set()
    for p in sorted(out7):
        if p in seen or open_nb(*p) != 1:
            continue
        chain, prev, cur = [p], None, p
        seen.add(p)
        while True:
            nb = [(cur[0] + a, cur[1] + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (cur[0] + a, cur[1] + b) in out7]
            nb = [q for q in nb if q != prev]
            if len(nb) != 1 or open_nb(*nb[0]) > 2 or nb[0] in seen:
                break
            prev, cur = cur, nb[0]
            seen.add(cur)
            chain.append(cur)
        if len(chain) >= min_len:
            res.append((p[0], p[1], len(chain)))
    return res


def audit(V, verbose=True):
    G = V.G
    X0, Y0, N = G.X0, G.Y0, G.N
    loc = lambda p: (p[0] - X0, p[1] - Y0, p[2])
    tx, ty, tz = loc(G.TEMPLE_POS)
    reach = _bfs(V, [(tx, ty, tz)])
    rep = {}

    # ---------------- alcance
    spots = {name: loc(p) for name, (p, r) in V.SPOTS.items()}
    rep['npcs_inalcancaveis'] = sorted(n for n, p in spots.items() if p not in reach)
    doors = [loc(k) for k in G.doors]
    bad_doors = [(x + X0, y + Y0, z) for (x, y, z) in doors if (x, y, z) not in reach]
    rep['portas'] = len(doors)
    rep['portas_inalcancaveis'] = bad_doors
    bad_b = []
    for b in G.buildings:
        if not any((x, y, b['z']) in reach for (x, y) in b['inner']):
            bad_b.append((b.get('name') or b.get('kind'), b['bbox']))
    rep['predios'] = len(G.buildings)
    # andares: cada andar (e o telhado de laje) de prédio com 2+ andares precisa ser alcançável a pé
    bad_f = []
    for b in G.buildings:
        if (b['floors'] < 2 and not b.get('subir')) or b.get('kind') == 'temple':
            continue
        miss = []
        for z, lv in b['levels'].items():
            if lv['kind'] == 'telhado' and b.get('roof') is None:
                continue
            if not any((x, y, z) in reach for (x, y) in lv['inner']):
                miss.append(z)
            ter = lv.get('terraco')
            if ter and len(ter) >= 6 and not any((x, y, z) in reach for (x, y) in ter):
                miss.append('terraco %d' % z)
        if miss:
            bad_f.append((b.get('name') or b.get('kind'), b['bbox'], miss))
    rep['predios_varios_andares'] = sum(1 for b in G.buildings if b['floors'] >= 2 and b.get('kind') != 'temple')
    rep['andares_inalcancaveis'] = bad_f
    rep['predios_inalcancaveis'] = bad_b
    booths = sorted({(x + 1, y, 7) for (x, y) in getattr(G, 'DOJO_TRAINERS', [])[::2]})
    rep['cabines_treino'] = len(booths)
    rep['cabines_inalcancaveis'] = [b for b in booths if b not in reach]

    # ---------------- distâncias do templo
    def dist_to(p, fala=3):
        """passos até o primeiro ponto de onde dá para conversar com o NPC (talkRadius do servidor), inclusive por cima do balcão."""
        x, y, z = p
        ao_redor = [reach[(x + a, y + b, z)] for a in range(-fala, fala + 1) for b in range(-fala, fala + 1)
                    if (x + a, y + b, z) in reach and ((x + a, y + b, z) in G.inside) == (p in G.inside)]
        return min(ao_redor) if ao_redor else None

    lockers = [loc(k) for k, t in G.tiles.items() if k[2] == 7 and any(V.iid(i) == G.LOCKER for i in t['items'])]
    dl = [reach[(x + a, y + b, z)] for (x, y, z) in lockers for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + a, y + b, z) in reach]
    d = {'depot': min(dl) if dl else None}
    for label, npc in (('banco', 'Banqueira Orbital'), ('comida/ferramentas/pocoes', 'Kiosk-7'), ('treino', 'Sensei Kuro'),
                       ('metro', 'Operador Central'), ('barco (Styller)', 'Barqueiro'), ('taxi voador', 'Piloto do Spinner')):
        if npc in spots:
            d[label] = dist_to(spots[npc])
    shops = {n: dist_to(spots[n]) for n in ('Kaji', 'Sarja', 'Pan Nomade', 'Ono-Sanda', 'Dr. Waje', 'Doc Vik') if n in spots}
    d['loja de equipamento'] = min(v for v in shops.values() if v is not None) if shops else None
    d['lojas'] = shops
    rep['distancias'] = d
    # templo ao ar livre: em quantas das 8 direções dá para sair andando
    T_ = getattr(G, 'TEMPLO', set())
    borda = {(x + a, y + b) for (x, y) in T_ for a in (-1, 0, 1) for b in (-1, 0, 1)} - set(T_)
    rep['saidas_do_templo'] = len({((x > tx + 2) - (x < tx - 2), (y > ty + 2) - (y < ty - 2)) for (x, y) in borda if (x, y, 7) in reach}) \
        or sum(1 for b in G.buildings if b.get('kind') == 'temple' for _ in b['doors'])

    # ---------------- becos sem saída e bolsões (térreo, ao ar livre)
    out7 = {(x, y) for (x, y, z) in reach if z == 7 and (x, y, 7) not in G.inside}
    IDS = getattr(V, 'IDS', {})
    REWARD = {IDS.get(k) for k in ('terminal', 'phone', 'vending_ciano', 'vending_rosa', 'vending_amarelo', 'billboard',
                                   'hologram_rosa', 'hologram_ciano', 'ramen_cart') if IDS.get(k)}

    def rewarded(x, y):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                t = V.tile(x + a, y + b)
                if t and any(V.iid(i) in REWARD for i in t['items']):
                    return True
        return False

    sp = spurs(V, reach)
    bad = [(x + X0, y + Y0, n) for (x, y, n) in sp if not rewarded(x, y)]
    rep['becos_com_recompensa'] = len(sp) - len(bad)
    rep['becos_sem_saida'] = len(bad)
    rep['becos_exemplos'] = sorted(bad, key=lambda s_: -s_[2])[:8]
    walk7 = set()
    for y in range(N):
        for x in range(N):
            if (x, y, 7) not in G.inside and V.walkable(x, y, 7):
                walk7.add((x, y))
    pockets = walk7 - out7
    rep['bolsoes_inalcancaveis'] = len(pockets)
    rep['bolsoes_exemplos'] = [(x + X0, y + Y0, 7) for (x, y) in sorted(pockets)[:8]]

    # ---------------- variedade e uso do solo por distrito
    zones = defaultdict(list)
    for b in G.buildings:
        zones[b.get('zone') or '?'].append(b)
    var = {}
    for zname, bl in sorted(zones.items()):
        areas = [b['area'] for b in bl]
        m = statistics.mean(areas)
        cv = statistics.pstdev(areas) / m if m else 0
        sizes = Counter((b['bbox'][2] - b['bbox'][0], b['bbox'][3] - b['bbox'][1]) for b in bl)
        floors = Counter(b['floors'] for b in bl)
        var[zname] = dict(predios=len(bl), area_media=round(m, 1), cv_area=round(cv, 2), maior_repeticao=max(sizes.values()),
                          andares=dict(sorted(floors.items())))
    rep['variedade'] = var
    roadset = set(V.ROADX)
    land = defaultdict(Counter)
    for y in range(N):
        for x in range(N):
            t = V.tile(x, y, 7)
            if t is None or t['ground'] is None or t['ground'] in G.WATER:
                continue
            zn = G.district_at(x, y)
            if (x, y, 7) in G.inside:
                land[zn]['construido'] += 1
            elif t['ground'] in roadset:
                land[zn]['rua'] += 1
            else:
                land[zn]['aberto'] += 1
    rep['uso_do_solo'] = {zn: {k: round(100.0 * v / sum(c.values()), 1) for k, v in c.items()} for zn, c in sorted(land.items())}

    # ---------------- nós
    nodes = [(n, x, y) for (n, x, y) in G.nodes]
    nn = []
    for i, (n, x, y) in enumerate(nodes):
        ds = [math.hypot(x - x2, y - y2) for j, (_, x2, y2) in enumerate(nodes) if j != i]
        nn.append(min(ds) if ds else 0)
    cover = _bfs(V, [(x, y, 7) for (_, x, y) in nodes if (x, y, 7) in reach or V.walkable(x, y, 7)], z_ok={7})
    cd = sorted(v for (x, y, z), v in cover.items() if (x, y) in out7 and 0 <= x < N and 0 <= y < N)   # só dentro da muralha
    rep['nos'] = dict(quantidade=len(nodes), vizinho_mais_proximo_min=round(min(nn), 1) if nn else None,
                      vizinho_mais_proximo_mediana=round(statistics.median(nn), 1) if nn else None,
                      vizinho_mais_proximo_max=round(max(nn), 1) if nn else None,
                      caminhada_ate_um_no_p95=cd[int(len(cd) * 0.95)] if cd else None, caminhada_ate_um_no_max=cd[-1] if cd else None)

    if verbose:
        print_report(rep)
    return rep


def print_report(rep):
    ok = lambda c: 'OK ' if c else '!! '
    print('=== Auditoria de level design - Neon City ===')
    print(ok(not rep['npcs_inalcancaveis']), 'NPCs inalcançáveis a pé:', rep['npcs_inalcancaveis'] or 'nenhum')
    print(ok(not rep['portas_inalcancaveis']), 'portas: %d, inalcançáveis: %d %s' % (rep['portas'], len(rep['portas_inalcancaveis']),
                                                                                 rep['portas_inalcancaveis'][:6]))
    print(ok(not rep['predios_inalcancaveis']), 'prédios: %d, sem acesso: %d %s' % (rep['predios'], len(rep['predios_inalcancaveis']),
                                                                                   rep['predios_inalcancaveis'][:4]))
    print(ok(not rep['andares_inalcancaveis']), 'prédios de 2+ andares: %d, com andar/telhado sem escada: %d %s' % (
        rep['predios_varios_andares'], len(rep['andares_inalcancaveis']), rep['andares_inalcancaveis'][:4]))
    print(ok(not rep['cabines_inalcancaveis']), 'cabines de treino: %d, inalcançáveis: %s' % (rep['cabines_treino'], rep['cabines_inalcancaveis'] or 0))
    print(ok(rep['saidas_do_templo'] >= 2), 'saídas do templo:', rep['saidas_do_templo'])
    print('--- distância de caminhada a partir do templo (tiles) ---')
    for k, v in rep['distancias'].items():
        if k == 'lojas':
            continue
        t = TARGETS.get(k)
        flag = '   ' if t is None else ok(v is not None and v <= t)
        print(flag, '%-26s %s%s' % (k, v, '' if t is None else '  (meta <= %d)' % t))
    print('    lojas:', rep['distancias']['lojas'])
    print(ok(rep['becos_sem_saida'] == 0), 'becos sem saída (3+ tiles) sem recompensa:', rep['becos_sem_saida'], rep['becos_exemplos'][:5],
          '| com recompensa (terminal/telão/máquina):', rep['becos_com_recompensa'])
    print(ok(rep['bolsoes_inalcancaveis'] == 0), 'tiles andáveis ao ar livre sem acesso:', rep['bolsoes_inalcancaveis'], rep['bolsoes_exemplos'][:4])
    print('--- variedade dos prédios por distrito (meta: cv >= 0,45 nos densos; repetição baixa) ---')
    for z, v in rep['variedade'].items():
        print('   %-8s %s' % (z, v))
    print('--- uso do solo no térreo (%) (meta: 15-40% aberto) ---')
    for z, v in rep['uso_do_solo'].items():
        print('   %-8s %s' % (z, v))
    print('--- nós (praças/largos) (meta: 25-45 tiles entre nós) ---')
    print('   ', rep['nos'])


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    import neon5 as V
    r = audit(V, verbose='--json' not in sys.argv)
    if '--json' in sys.argv:
        print(json.dumps(r, indent=1, ensure_ascii=False, default=str))
