"""Simulação de trânsito da Neon City: reproduz o neon_veiculo.lua (gerado em server5.py) sobre o mapa gerado,
com todos os veículos ao mesmo tempo, em milissegundos (cada carro tem o seu próprio laço de addEvent).

Uso: python tools/traffic_sim.py [segundos]   (com NEON_ASSETS / NEON_PACK_IDS do pacote, como o build5)
     O build5.py também chama simulate() e falha se algum carro sair da rota, travar ou encostar em outro.
     O server5.py lê daqui os tempos e velocidades: há um lugar só para mudar.

Regras copiadas do Lua:
- o servidor só envia os movimentos ao cliente a cada 62,5 ms (LOTE): o passo reto dura 3 lotes (187,5 ms) e a curva 6
  (375 ms), e as velocidades são escolhidas para a animação do cliente durar o mesmo. Com qualquer outro tempo os passos
  chegam ora adiantados, ora atrasados, e o carro treme;
- curva: um passo só, na diagonal, do quadro antes da esquina para o quadro depois dela;
- a carroceria cobre o quadro da criatura e mais um: o da esquerda (eixo leste-oeste) ou o de cima (eixo norte-sul),
  porque a imagem de uma criatura só cresce para cima e para a esquerda do seu quadro;
- nenhum carro entra em quadro coberto por outro e sempre sobra pelo menos um quadro livre entre as carrocerias;
- cruzamento travado (A espera B, que espera A) por 3 s: o primeiro que olhar passa;
- preso 10 s atrás de algo que não é jogador nem carro: segue na rota logo depois do obstáculo.
NPCs e drones contam como obstáculos fixos no ponto onde nascem. `bloqueios` põe jogadores parados na pista por um tempo.

Mede: voltas, velocidade média (quadros/s), maior tempo parado, engasgos (paradas curtas no meio do caminho), pulos,
carros fora da rota, travados de vez (sem andar há mais de 60 s no fim), carrocerias sobrepostas e trechos de faixa
usados em sentidos opostos."""
import sys, os, random, heapq, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

E, W, S, N = (1, 0), (-1, 0), (0, 1), (0, -1)
GROUND_SPEED = 110       # piso ROADG das faixas (o build5 confere)
# Tempos medidos no servidor de verdade: o relógio do Windows anda de 15,625 em 15,625 ms e o addEvent acorda na batida
# seguinte (pedir 180 dá 187,5; 117 dá 125; 50 dá 62,5). O envio ao cliente é um evento de 50 -> 62,5 ms.
TICK = 15.625
LOTE = 4 * TICK
STEP_MS, STEP_DELAY = 3 * LOTE, 180       # passo reto: duração real e atraso pedido ao addEvent (no meio da batida)
ARC_MS, ARC_DELAY = 2 * LOTE, 117         # cada um dos 3 rumos da curva
TURN_MS = 3 * ARC_MS
# velocidade que faz a animação do cliente (1000 * piso / velocidade) acabar uns 5 ms antes do passo seguinte
SPEED = math.ceil(1000 * GROUND_SPEED / (STEP_MS - 5))       # a mesma para todos: em comboio ninguém alcança o da frente
TURN_SPEED = math.ceil(1000 * GROUND_SPEED / (TURN_MS - 5))  # só durante o passo da curva
RETRY_DELAY, RETRY = 50, LOTE
JAM_AFTER = 3000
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


def body(p, d):
    """os dois quadros cobertos pela carroceria (cover() do Lua)."""
    return (p, (p[0] - 1, p[1]) if d[0] else (p[0], p[1] - 1))


def lane_conflicts(V):
    """Quadros de faixa percorridos por rotas em sentidos opostos (risco de carros de frente)."""
    use = {}
    for r, pts in V.ROUTES.items():
        tl = V.route_tiles(pts)
        for i, p in enumerate(tl):
            q = tl[(i + 1) % len(tl)]
            use.setdefault(p, set()).add((q[0] - p[0], q[1] - p[1]))
    return sorted(p for p, ds in use.items() if any((-dx, -dy) in ds for dx, dy in ds))


def short_segments(V, least=4):
    """trechos retos curtos demais para sair de uma curva e entrar na outra."""
    out = []
    for r, pts in V.ROUTES.items():
        for i, a in enumerate(pts):
            b = pts[(i + 1) % len(pts)]
            if abs(a[0] - b[0]) + abs(a[1] - b[1]) < least:
                out.append((r, a, b))
    return out


def simulate(V, seconds=900, seed=1, bloqueios=()):
    """bloqueios = [(quadro, início_ms, fim_ms)]: jogadores parados na pista."""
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

    cars, occ, road = [], {}, {}
    for kind, r, (x, y, z), rumo in V.VEHICLES:
        R = V.ROUTES[r]
        p = (x - X0, y - Y0)
        nxt = _init_nxt(R, p)
        d = _path(R, nxt, p, 1)[0][1]
        assert {'e': E, 's': S, 'w': W, 'n': N}[rumo] == d, ('rumo inicial errado', kind, r, p)
        i = len(cars)
        cars.append({'kind': kind, 'route': r, 'R': R, 'p': p, 'nxt': nxt, 'wait': 0, 'block': None, 'body': body(p, d),
                     'max_wait': 0, 'moved': 0, 'jumps': 0, 'jams': 0, 'last_move': 0, 'off': 0, 'hiccups': 0,
                     'overlap': 0, 'curves': 0, 'tiles': set(V.route_tiles(R))})
        assert p not in occ and not any(b in road for b in body(p, d)), ('veículos nascendo encostados', kind, r, p)
        occ[p] = i
        for b in body(p, d):
            road[b] = i
    end = seconds * 1000
    q = [(rnd.randint(100, 600), rnd.random(), i) for i in range(len(cars))]
    heapq.heapify(q)

    def player(t, f):
        return any(f == b[0] and b[1] <= t < b[2] for b in bloqueios)

    def place(i, f, d, nx, t):
        c = cars[i]
        del occ[c['p']]
        for b in c['body']:
            if road.get(b) == i:
                del road[b]
        occ[f] = i
        c['p'], c['nxt'], c['body'], c['last_move'] = f, nx, body(f, d), t
        for b in c['body']:
            if b in road:
                c['overlap'] += 1
            road[b] = i

    def gridlock(i):
        c = cars[i]['block']
        for _ in range(40):
            if c == i:
                return True
            if c is None:
                return False
            c = cars[c]['block']
        return False

    while q:
        t, _, i = heapq.heappop(q)
        if t > end:
            break
        c = cars[i]
        P = _path(c['R'], c['nxt'], c['p'], 6)
        d, d2 = P[0][1], P[1][1]
        n = 2 if d2 != d else 1
        reach = n + (1 if d2 in (W, N) else 0)
        delay = None
        car = next((road[P[k][0]] for k in range(reach + 1) if road.get(P[k][0], i) != i), None)
        who = next((P[k][0] for k in range(reach) if P[k][0] in static or occ.get(P[k][0], i) != i or player(t, P[k][0])), None)
        c['block'] = car
        if car is not None and c['wait'] >= JAM_AFTER and gridlock(i):
            car = None
            c['jams'] += 1
        if car is None and who is None and walkable(P[n - 1][0]):
            place(i, P[n - 1][0], d2, P[n - 1][2], t)
            if 0 < c['wait'] < 1000:
                c['hiccups'] += 1
            c['wait'] = 0
            c['block'] = None
            c['moved'] += n
            c['curves'] += n - 1
            delay = STEP_MS if n == 1 else TURN_MS
        else:
            c['wait'] += RETRY
            c['max_wait'] = max(c['max_wait'], c['wait'])
            delay = RETRY
            if car is None and c['wait'] >= JUMP_AFTER and not (who and player(t, who)):
                for k in range(1, 5):
                    f = P[k][0]
                    if walkable(f) and f not in occ and f not in static and road.get(f, i) == i and road.get(P[k + 1][0], i) == i and P[k][1] == P[k + 1][1]:
                        place(i, f, P[k][1], P[k][2], t)
                        c['wait'] = 0
                        c['block'] = None
                        c['jumps'] += 1
                        delay = STEP_MS
                        break
        if c['p'] not in c['tiles']:
            c['off'] += 1
        heapq.heappush(q, (t + delay, rnd.random(), i))
    per_route = {}
    for c in cars:
        d = per_route.setdefault(c['route'], {'carros': 0, 'voltas': 0.0, 'quadros_por_s': 0.0, 'parado_max_s': 0,
                                              'engasgos': 0, 'pulos': 0, 'curvas': 0, 'comprimento': len(c['tiles'])})
        d['carros'] += 1
        d['voltas'] += c['moved'] / len(c['tiles'])
        d['quadros_por_s'] += c['moved'] / seconds
        d['parado_max_s'] = max(d['parado_max_s'], round(c['max_wait'] / 1000.0, 1))
        d['engasgos'] += c['hiccups']
        d['pulos'] += c['jumps']
        d['curvas'] += c['curves']
    for d in per_route.values():
        d['quadros_por_s'] = round(d['quadros_por_s'] / d['carros'], 2)
        d['voltas'] = round(d['voltas'], 1)
    return {
        'segundos': seconds, 'passo_ms': STEP_MS, 'curva_ms': TURN_MS,
        'veiculos': len(cars),
        'fora_da_rota': sorted({(c['kind'], c['route']) for c in cars if c['off']}),
        'travados': sorted((c['kind'], c['route'], c['p']) for c in cars if end - c['last_move'] > JAM_MS),
        'pulos': sum(c['jumps'] for c in cars),
        'cruzamentos_travados': sum(c['jams'] for c in cars),
        'sobrepostos': sum(c['overlap'] for c in cars),
        'sem_volta_completa': sorted({c['route'] for c in cars if c['moved'] < len(c['tiles'])}),
        'npc_ou_drone_na_faixa': blocked_spawns,
        'faixas_em_sentido_oposto': lane_conflicts(V)[:20],
        'trechos_curtos': short_segments(V),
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
    if rep['trechos_curtos']:
        out.append('trecho reto curto demais entre duas curvas: %s' % rep['trechos_curtos'][:6])
    if rep['sem_volta_completa']:
        out.append('rotas sem nenhuma volta completa: %s' % rep['sem_volta_completa'])
    if rep['sobrepostos'] > rep['cruzamentos_travados']:
        out.append('carrocerias sobrepostas: %d' % rep['sobrepostos'])
    return out


def print_report(rep):
    print('=== Simulação de trânsito (%d veículos, %d s de jogo, passo de %.1f ms, curva de %.0f ms) ==='
          % (rep['veiculos'], rep['segundos'], rep['passo_ms'], rep['curva_ms']))
    for r, d in sorted(rep['rotas'].items()):
        print('   %-14s %s' % (r, d))
    print('   pulos: %d   cruzamentos travados: %d   sobreposições: %d' % (rep['pulos'], rep['cruzamentos_travados'], rep['sobrepostos']))
    pr = problems(rep)
    print('OK  trânsito fluindo, nenhum carro fora da rota, encostado ou travado' if not pr else 'FALHOU:\n  ' + '\n  '.join(pr))


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    import neon5 as V
    rep = simulate(V, int(sys.argv[1]) if len(sys.argv) > 1 else 900)
    print_report(rep)
    sys.exit(1 if problems(rep) else 0)
