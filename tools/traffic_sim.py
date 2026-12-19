"""Simulação de trânsito da Neon City: reproduz o neon_veiculo.lua (gerado em server5.py) sobre o mapa gerado,
com todos os veículos ao mesmo tempo, em milissegundos (cada carro tem o seu próprio laço de addEvent).

Uso: python tools/traffic_sim.py [segundos]   (com NEON_ASSETS / NEON_PACK_IDS do pacote, como o build5)
     O build5.py também chama simulate() e falha se algum carro sair da rota ou ficar travado de vez.

Regras copiadas do Lua:
- o passo dura ceil(1000 * 110 / velocidade) + 4 ms (o tempo de animação do cliente no asfalto + folga);
- segue a rota (x antes de y até o próximo vértice); olha os 3 próximos quadros ao longo da rota;
- distância: não anda se o 2º quadro à frente tem outro veículo (um quadro livre entre carros);
- doMoveCreature só entra em piso andável e sem criatura; preso, tenta de novo a cada 50 ms;
- colado em algo que não é jogador (quadro da frente ocupado) por 10 s: pula para o 2º ou 3º quadro livre.
NPCs e drones contam como obstáculos fixos no ponto onde nascem; não há jogadores na simulação.

Mede: voltas, velocidade média (quadros/s), maior tempo parado, engasgos (paradas curtas no meio do caminho),
pulos, carros fora da rota, carros travados de vez (sem andar há mais de 60 s no fim), carros colados em
outro da mesma faixa e trechos de faixa usados em sentidos opostos."""
import sys, os, random, heapq, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

E, W, S, N = (1, 0), (-1, 0), (0, 1), (0, -1)
GROUND_SPEED = 110
SPEED = 700
STEP_MS = math.ceil(1000 * GROUND_SPEED / SPEED) + 4
RETRY = 50
JUMP_AFTER = 10000
JAM_MS = 60000           # 60 s sem andar = travado de vez


def _dir_to(p, t):
    if t[0] > p[0]:
        return E
    if t[0] < p[0]:
        return W
    if t[1] > p[1]:
        return S
    return N


def _init_nxt(R, p):
    """initCar do Lua: primeiro segmento que contém a posição; próximo vértice = fim desse segmento."""
    for i in range(len(R)):
        a, b = R[i], R[(i + 1) % len(R)]
        if (a[0] == b[0] == p[0] and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])) or \
           (a[1] == b[1] == p[1] and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])):
            return (i + 1) % len(R)
    return 0


def _path(R, nxt, p, n):
    """path() do Lua: os próximos n quadros ao longo da rota, com (quadro, direção, vértice-alvo)."""
    out = []
    q = p
    for _ in range(n):
        t = R[nxt]
        if q == t:
            nxt = (nxt + 1) % len(R)
            t = R[nxt]
        d = _dir_to(q, t)
        q = (q[0] + d[0], q[1] + d[1])
        out.append((q, d, nxt))
    return out


def lane_conflicts(V):
    """Quadros de faixa percorridos por rotas em sentidos opostos (risco de carros de frente)."""
    use = {}
    for r, pts in V.ROUTES.items():
        tl = V.route_tiles(pts)
        for i, p in enumerate(tl):
            q = tl[(i + 1) % len(tl)]
            use.setdefault(p, set()).add((q[0] - p[0], q[1] - p[1]))
    return sorted(p for p, ds in use.items() if any((-dx, -dy) in ds for dx, dy in ds))


def simulate(V, seconds=900, seed=1):
    G = V.G
    X0, Y0 = G.X0, G.Y0
    rnd = random.Random(seed)
    static = set()
    for p, _ in V.SPOTS.values():
        if p[2] == 7:
            static.add((p[0] - X0, p[1] - Y0))
    for _, p in V.DRONES:
        if p[2] == 7:
            static.add((p[0] - X0, p[1] - Y0))
    blocked_spawns = sorted(static & V.LANES)
    walk_cache = {}

    def walkable(q):
        w = walk_cache.get(q)
        if w is None:
            w = walk_cache[q] = V.walkable(q[0], q[1])
        return w

    cars = []
    for kind, r, (x, y, z) in V.VEHICLES:
        R = V.ROUTES[r]
        p = (x - X0, y - Y0)
        cars.append({'kind': kind, 'route': r, 'R': R, 'p': p, 'nxt': _init_nxt(R, p), 'wait': 0, 'dir': None,
                     'max_wait': 0, 'moved': 0, 'jumps': 0, 'last_move': 0, 'off': 0, 'hiccups': 0, 'tailgate': 0,
                     'tiles': set(V.route_tiles(R))})
    occ = {c['p']: i for i, c in enumerate(cars)}
    assert len(occ) == len(cars), 'dois veículos nascendo no mesmo quadro'
    end = seconds * 1000
    q = [(rnd.randint(100, 600), rnd.random(), i) for i in range(len(cars))]
    heapq.heapify(q)
    while q:
        t, _, i = heapq.heappop(q)
        if t > end:
            break
        c = cars[i]
        R, p = c['R'], c['p']
        P = _path(R, c['nxt'], p, 3)
        delay = None
        a2 = occ.get(P[1][0])
        if a2 is None or a2 == i:                       # um quadro livre até o veículo da frente
            f1, d, nx = P[0]
            if walkable(f1) and f1 not in occ and f1 not in static:
                del occ[p]
                occ[f1] = i
                c['p'] = f1
                c['nxt'] = nx
                if 0 < c['wait'] < 1000:
                    c['hiccups'] += 1
                c['wait'] = 0
                c['dir'] = d
                c['moved'] += 1
                c['last_move'] = t
                delay = STEP_MS
                j = occ.get((f1[0] + d[0], f1[1] + d[1]))   # colado na traseira de outro da mesma faixa?
                if j is not None and cars[j]['dir'] == d:
                    c['tailgate'] += 1
        if delay is None:
            c['wait'] += RETRY
            c['max_wait'] = max(c['max_wait'], c['wait'])
            f1 = P[0][0]
            who = f1 in occ or f1 in static
            if who and c['wait'] >= JUMP_AFTER:
                for k in (1, 2):
                    tgt = P[k][0]
                    if walkable(tgt) and tgt not in occ and tgt not in static:
                        del occ[p]
                        occ[tgt] = i
                        c['p'] = tgt
                        c['nxt'] = P[k][2]
                        c['wait'] = 0
                        c['jumps'] += 1
                        c['last_move'] = t
                        delay = STEP_MS
                        break
            if delay is None:
                delay = RETRY
        if c['p'] not in c['tiles']:
            c['off'] += 1
        heapq.heappush(q, (t + delay, rnd.random(), i))
    per_route = {}
    for c in cars:
        d = per_route.setdefault(c['route'], {'carros': 0, 'voltas': 0.0, 'quadros_por_s': 0.0, 'parado_max_s': 0,
                                              'engasgos': 0, 'pulos': 0, 'comprimento': len(c['tiles'])})
        d['carros'] += 1
        d['voltas'] += c['moved'] / len(c['tiles'])
        d['quadros_por_s'] += c['moved'] / seconds
        d['parado_max_s'] = max(d['parado_max_s'], round(c['max_wait'] / 1000.0, 1))
        d['engasgos'] += c['hiccups']
        d['pulos'] += c['jumps']
    for d in per_route.values():
        d['quadros_por_s'] = round(d['quadros_por_s'] / d['carros'], 2)
        d['voltas'] = round(d['voltas'], 1)
    return {
        'segundos': seconds, 'passo_ms': STEP_MS,
        'veiculos': len(cars),
        'fora_da_rota': sorted({(c['kind'], c['route']) for c in cars if c['off']}),
        'travados': sorted((c['kind'], c['route'], c['p']) for c in cars if end - c['last_move'] > JAM_MS),
        'pulos': sum(c['jumps'] for c in cars),
        'colados': sum(c['tailgate'] for c in cars),
        'sem_volta_completa': sorted({c['route'] for c in cars if c['moved'] < len(c['tiles'])}),
        'npc_ou_drone_na_faixa': blocked_spawns,
        'faixas_em_sentido_oposto': lane_conflicts(V)[:20],
        'rotas': per_route,
    }


def problems(rep):
    out = []
    if rep['fora_da_rota']:
        out.append('veículos fora da rota: %s' % rep['fora_da_rota'])
    if rep['travados']:
        out.append('veículos travados de vez: %s' % rep['travados'][:6])
    if rep['npc_ou_drone_na_faixa']:
        out.append('NPC/drone nascendo na faixa: %s' % rep['npc_ou_drone_na_faixa'][:6])
    if rep['faixas_em_sentido_oposto']:
        out.append('faixa usada nos dois sentidos: %s' % rep['faixas_em_sentido_oposto'][:6])
    if rep['sem_volta_completa']:
        out.append('rotas sem nenhuma volta completa: %s' % rep['sem_volta_completa'])
    if rep['colados']:
        out.append('veículos colados no da frente (mesma faixa): %d' % rep['colados'])
    return out


def print_report(rep):
    print('=== Simulação de trânsito (%d veículos, %d s de jogo, passo de %d ms) ==='
          % (rep['veiculos'], rep['segundos'], rep['passo_ms']))
    for r, d in sorted(rep['rotas'].items()):
        print('   %-14s %s' % (r, d))
    print('   pulos de destravamento: %d' % rep['pulos'])
    pr = problems(rep)
    print('OK  trânsito fluindo, nenhum carro fora da rota, colado ou travado' if not pr else 'FALHOU:\n  ' + '\n  '.join(pr))


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    import neon5 as V
    rep = simulate(V, int(sys.argv[1]) if len(sys.argv) > 1 else 900)
    print_report(rep)
    sys.exit(1 if problems(rep) else 0)
