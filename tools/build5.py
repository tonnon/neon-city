"""Gera o mapa (neon7 + vida de rua do neon5), os recortes para o instalador e valida o resultado.
Falha (código de saída 1) se uma porta, um NPC, um prédio ou uma cabine de treino ficar sem acesso a pé,
ou se a simulação de trânsito tiver carro fora da rota, colado, travado de vez, faixa usada nos dois sentidos
ou faixa com piso que não seja o asfalto de velocidade 110 (o passo dos carros depende dele)."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import neon5 as V, otbm, ld_audit, traffic_sim
from slice_otbm import slice_otbm
G = V.G
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass
print('lanes', len(V.LANES), 'cleared', V.cleared, V.stats, 'parked', V.PARKED)
print('streets', V.STREETS['stats'], V.STREETS['furn'], 'removed', V.STREETS['removed'])
os.makedirs('neon5_out', exist_ok=True)
n = otbm.write_map('neon5_out/neon-city.otbm', G.tiles, G.TOWNS, desc='Neon City v%d' % G.VERSION, spawn='x', house='x')
a, t = slice_otbm(open('neon5_out/neon-city.otbm', 'rb').read())
open('neon5_out/neon_area.bin', 'wb').write(a); open('neon5_out/neon_town.bin', 'wb').write(t)

# ---- validação técnica (como na v6)
bad = 0
for (x, y, z), d in G.doors.items():
    lx, ly = x - G.X0, y - G.Y0
    sides = [(0, -1), (0, 1)] if d == 'N' else [(-1, 0), (1, 0)]
    if not all(V.walkable(lx + a_, ly + b_, z) for a_, b_ in sides):
        bad += 1
sp = [p for p, _ in V.SPOTS.values()] + [p for _, p in V.DRONES] + [p for _, _, p, _ in V.VEHICLES]
spots_ok = all(V.walkable(x - G.X0, y - G.Y0, z) for x, y, z in sp)
lanes_ok = all(V.walkable(x, y) for x, y in V.LANES)
print('bytes', n, 'blocked door fronts', bad, 'spots ok', spots_ok, 'lanes walkable', lanes_ok)

# ---- auditoria de level design (alcance a pé, distâncias, becos, variedade)
rep = ld_audit.audit(V)
fatal = []
if bad:
    fatal.append('%d portas com a frente bloqueada' % bad)
if not spots_ok or not lanes_ok:
    fatal.append('NPC/drone/veículo fora de piso andável ou faixa bloqueada')
for k in ('npcs_inalcancaveis', 'portas_inalcancaveis', 'predios_inalcancaveis', 'andares_inalcancaveis', 'cabines_inalcancaveis'):
    if rep[k]:
        fatal.append('%s: %s' % (k, rep[k][:6]))

# ---- faixas: piso de asfalto (velocidade 110) em todas, senão o passo do cliente muda e o carro engasga
roadg = {V.IDS[k] for k in V.IDS if isinstance(V.IDS[k], int) and k.startswith(('asph_', 'dash_', 'zebra_', 'drain_', 'manhole'))}
bad_lane = sorted(p for p in V.LANES if V.tile(*p)['ground'] not in roadg)
print('faixas com piso fora do asfalto 110:', len(bad_lane))
if bad_lane:
    fatal.append('faixa com piso de outra velocidade (o carro engasgaria): %s' % bad_lane[:6])

# ---- estacionados: a pelo menos dois quadros da faixa (o desenho do carro passa de um quadro de altura e um cobriria o outro)
carro = {v for k, v in V.IDS.items() if isinstance(v, int) and k.startswith('carro_')}
parados = {(k[0] - G.X0, k[1] - G.Y0) for k, t in G.tiles.items() if k[2] == 7 and any(V.iid(i) in carro for i in t['items'])}
colados = sorted((x, y) for x, y in parados if any((x + i, y + j) in V.LANES for i in (-1, 0, 1) for j in (-1, 0, 1)))
print('baias:', len(V.STREETS['vagas']), 'vagas;', len(parados), 'quadros com carro estacionado; colados na faixa:', len(colados))
if colados:
    fatal.append('carro estacionado colado na faixa (o que anda passaria por cima): %s' % colados[:6])

# ---- quinas: nenhum quadro de quina de fachada com o piso de dentro à mostra
quina = {v for k, v in V.IDS.items() if isinstance(v, int) and re.match(r'q[glr]?_', k)}
links = G.wall_links(G.edges); abertas = []
for (x, y, z), l in links.items():
    e, s_ = G.estilo.get(((x, y, z), 'N')), G.estilo.get(((x, y, z), 'W'))
    vem = G.estilo.get(((x - 1, y, z), 'N')) if l == {'N', 'E', 'W'} else G.estilo.get(((x, y - 1, z), 'W'))
    terraco = vem and G.STYLES[vem].get('par')                      # quina de torre com a mureta de um terraço encostada
    if l not in ({'N', 'E'}, {'W', 'S'}) and not (len(l) == 3 and terraco and l in ({'N', 'E', 'W'}, {'N', 'S', 'W'})):
        continue
    est = e if l in ({'N', 'E'}, {'N', 'E', 'W'}) else s_
    if est and G.STYLES[est].get('fac') and (x, y, z) not in G.doors and not any(V.iid(i) in quina for i in G.tiles[(x, y, z)]['items']):
        abertas.append((x - G.X0, y - G.Y0, z))
print('quinas de fachada:', sum(any(V.iid(i) in quina for i in t['items']) for t in G.tiles.values()), 'abertas:', len(abertas))
if abertas:
    fatal.append('quina de prédio aberta (mostra o piso de dentro): %s' % sorted(abertas)[:6])

# ---- simulação de trânsito (15 min de jogo com todos os veículos ao mesmo tempo)
tr = traffic_sim.simulate(V, 900)
traffic_sim.print_report(tr)
fatal += traffic_sim.problems(tr)

# ---- dados para o LEIA.txt do kit e para o pôster
info = dict(version=G.VERSION, andares_mobiliados=getattr(G, 'FLOORS_FURNISHED', 0), temple=list(G.TEMPLE_POS),
            npcs=[(name, list(p)) for name, (p, r) in V.SPOTS.items()],
            landmarks=[(nm, x, y, z, ref) for (nm, x, y, z, ref) in G.landmarks],
            vehicles=len(V.VEHICLES), drones=len(V.DRONES), trainers=len(V.TRAINERS), buildings=len(G.buildings),
            pontes=sum(b['crossing'] for b in G.BRIDGES),
            audit={k: rep[k] for k in ('distancias', 'becos_sem_saida', 'becos_com_recompensa', 'nos', 'predios_varios_andares')},
            transito={'pulos': tr['pulos'], 'rotas': len(tr['rotas']), 'passo_ms': tr['passo_ms'],
                      'tipos': sorted({k for k, _, _, _ in V.VEHICLES})})
json.dump(info, open('neon5_out/kit_info.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
if fatal:
    print('FALHOU:', *fatal, sep='\n  ')
    sys.exit(1)
print('validação ok')
