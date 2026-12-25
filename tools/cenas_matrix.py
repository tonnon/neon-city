"""Matrix: as três estruturas feitas à mão (labirinto das Backdoors, escadaria do Château e a nave no subsolo).
A mobília das outras salas fica no cenas.py."""
import random
import citykit as K
from citykit import *          # noqa: F401,F403

Z = 'matrix'
P = PIDS
STEP = {'N': (0, -1), 'S': (0, 1), 'E': (1, 0), 'W': (-1, 0)}


def _wall(x, y, z, side, st='branco'):
    if (key(x, y, z), side) not in estilo:
        edge(x, y, z, side, st)


# ---------------------------------------------------------------- Backdoors
# A camada escondida do código: térreo = saguão branco de portas; z6, z5 e z4 = labirintos cujas REGIÕES só se ligam por
# escada (o corte alterna vertical/horizontal/vertical), então o caminho sobe e desce. No z4 uma passarela atravessa a rua
# até o Corredor do Chaveiro. As grades encolhem com os andares (regra da projeção).
BD_RECT = (34, 55, 48, 69)
GRID = {6: (list(range(37, 48, 2)), list(range(58, 69, 2))), 5: (list(range(37, 48, 2)), list(range(58, 69, 2))),
        4: (list(range(39, 48, 2)), list(range(60, 69, 2)))}
REG = {6: lambda x, y: 'L' if x <= 41 else 'R', 5: lambda x, y: 'T' if y <= 60 or (x >= 45 and y <= 64) else 'B', 4: lambda x, y: 'L' if x <= 41 else 'R'}
SAIDA = (47, 62)           # célula do z4 que sai para a passarela


def backdoors(named, branco):
    rnd = random.Random(1999)
    b = named('Backdoors - as portas dos fundos da Matrix.', [BD_RECT], ('S', 41), Z, 'Matrix: os corredores escondidos', floor=branco,
              floors=4, kind='backdoors', inner='branco', tower=[(1, 2, 2, 0, 0), (3, 4, 4, 0, 0)],
              sign_text='Backdoors: as portas dos fundos da Matrix. Nem toda porta leva a algum lugar.')
    b['roof'] = None              # camada fechada do código: não há saída para o telhado
    cells = {z: [(x, y) for y in GRID[z][1] for x in GRID[z][0]] for z in GRID}
    # escadas: (andar de baixo, região embaixo, região em cima)
    plan = [(7, None, 'L'), (6, 'L', 'T'), (5, 'T', 'R'),          # caminho: saguão -> z6 L -> z5 T -> z4 R -> passarela
            (6, 'L', 'B'), (6, 'R', 'B'), (5, 'B', 'L')]           # desvios: z5 B liga z6 L ao z6 R e sobe ao z4 L (sem saída)
    folhas = {6: {}, 5: {}, 4: {}}                                  # célula -> única passagem ('N' chegada, 'S' escada)
    at = []
    for (zl, rl, ru) in plan:
        zu = zl - 1
        cand = []
        for (x, y) in cells[zu]:
            if (x, y - 2) not in cells[zu] or not (REG[zu](x, y) == ru == REG[zu](x, y - 2)):
                continue
            if zl != 7 and ((x, y) not in cells[zl] or (x, y + 2) not in cells[zl] or not (REG[zl](x, y) == rl == REG[zl](x, y + 2))):
                continue
            if zl == 7 and not (x, y + 1) in b['inner']:
                continue
            if (x, y) in folhas[zu] or (x, y - 2) in folhas[zu] or (zu == 4 and (x, y) in (SAIDA, (SAIDA[0], SAIDA[1] + 2))):
                continue
            if zl != 7 and ((x, y) in folhas[zl] or (x, y + 2) in folhas[zl]):
                continue
            cand.append((x, y))
        assert cand, ('backdoors: sem lugar para a escada', zl, rl, ru)
        x, y = rnd.choice(cand)
        folhas[zu][(x, y)] = 'N'
        if zl != 7:
            folhas[zl][(x, y)] = 'S'
        at.append((x, y, zl))
    for z in (6, 5, 4):
        reg, lv, cs = REG[z], folhas[z], cells[z]
        aberto = set()
        for r in sorted(set(reg(*c) for c in cs)):
            livres = [c for c in cs if reg(*c) == r and c not in lv]
            seen = {livres[0]}; st = [livres[0]]
            while st:                                            # labirinto perfeito (DFS) dentro da região
                c = st[-1]
                nb = [(c[0] + 2 * dx, c[1] + 2 * dy) for dx, dy in STEP.values()]
                nb = [n for n in nb if n in cs and reg(*n) == r and n not in lv and n not in seen]
                if not nb:
                    st.pop(); continue
                n = rnd.choice(nb)
                aberto.add(frozenset((c, n))); seen.add(n); st.append(n)
            assert len(seen) == len(livres), ('regiao partida', z, r)
        for c, d in lv.items():
            n = (c[0] + 2 * STEP[d][0], c[1] + 2 * STEP[d][1])
            assert n in cs and reg(*n) == reg(*c) and n not in lv, ('folha sem vizinho', z, c, d)
            aberto.add(frozenset((c, n)))
        sem_porta = {(x, y - 1) for (x, y, zl) in at if zl == z + 1} | {(x, y + 1) for (x, y, zl) in at if zl == z}
        for (x, y) in cs:
            for (nx, ny, wx, wy, vert) in ((x + 2, y, x + 1, y, True), (x, y + 2, x, y + 1, False)):
                if (nx, ny) not in cs:
                    continue
                passa = frozenset(((x, y), (nx, ny))) in aberto
                porta = passa and (wx, wy) not in sem_porta and rnd.random() < 0.35
                if passa and not porta:
                    continue
                if vert:
                    _wall(wx, y - 1, z, 'W'); _wall(wx, y, z, 'W')
                else:
                    _wall(x - 1, wy, z, 'N'); _wall(x, wy, z, 'N')
                if porta:
                    doors[key(wx, wy, z)] = 'W' if vert else 'N'
                    keep_clear.update({(wx - 1, wy, z), (wx + 1, wy, z)} if vert else {(wx, wy - 1, z), (wx, wy + 1, z)})
                elif rnd.random() < (0.35 if vert else 0.55):
                    put(wx, wy, P['porta_backdoor_%s%d' % ('v' if vert else 'h', rnd.random() < 0.3)], z)
    for (x, y, zl) in at:
        stairs(x, y, zl)
    for x in range(35, 48, 2):                                    # saguão: o corredor das mil portas começa aqui
        put(x, 55, P['porta_backdoor_h%d' % (x % 3 == 0)])
    for y in range(57, 68, 2):
        put(34, y, P['porta_backdoor_v%d' % (y % 3 == 0)])
    sign(43, 66, 'Cada porta leva a um lugar. Suba: o caminho sobe e desce. A saida e uma ponte branca.')
    landmark('Backdoors (labirinto de portas e escadas)', 41, 64, 7, 'Matrix Reloaded: as backdoors')
    b['pronto'] = {7, 6, 5, 4}
    # passarela no z4 (guarda-corpo baixo: dá para ver a rua lá embaixo), da saída do labirinto ao Corredor do Chaveiro
    km = K.buildings[[q['name'] and q['name'].startswith('Corredor do Chaveiro') for q in K.buildings].index(True)]
    y = SAIDA[1]
    x0 = BD_RECT[2]; x1 = min(p[0] for p in km['levels'][4]['walls'])
    for x in range(x0, x1 + 1):
        for yy in (y - 1, y, y + 1):
            if (x, yy, 4) not in inside or gnd(x, yy, 4) is None:
                ground(x, yy, [P['deck_concreto']], 4)
                inside.add((x, yy, 4))
    for x in range(x0, x1):
        _wall(x, y - 1, 4, 'N', 'pa_mx'); _wall(x, y + 1, 4, 'N', 'pa_mx')
    for wx in (x0, x1):
        for yy in (y - 1, y):
            unedge(wx, yy, 4, 'W')
            altura.pop((key(wx, yy, 4), 'W'), None)
        keep_clear.update({(wx - 1, y, 4), (wx, y, 4), (wx + 1, y, 4)})
    km['levels'][4]['ponte'] = (x1, y)
    landmark('Ponte das Backdoors (z4)', (x0 + x1) // 2, y, 4, 'atalho para o Chaveiro')
    return b


# ---------------------------------------------------------------- Château
# O salão da luta da escadaria: três andares com galerias abertas em volta de um vão (de cima se vê o salão).
VAO = {6: (61, 81, 69, 88), 5: (62, 82, 69, 88)}          # contorno da balaustrada; o vão é o miolo


def chateau(named):
    b = named('Chateau do Merovingio - a escadaria.', [(57, 77, 72, 92)], ('E', 90), Z, 'Matrix Reloaded: a luta da escadaria', floor=MARBLE,
              floors=3, kind='chateau', inner='madeira', fam='vila', doors_more=[('S', 64)],
              sign_text='Chateau do Merovingio. Causa e efeito: nao ha como escapar dele.')
    for z, (rx0, ry0, rx1, ry1) in VAO.items():
        for y in range(ry0 + 1, ry1):
            for x in range(rx0 + 1, rx1):
                tiles.pop(key(x, y, z), None)
                b['levels'][z]['inner'].discard((x, y))
        for x in range(rx0, rx1):
            edge(x, ry0, z, 'N', 'balaustre'); edge(x, ry1, z, 'N', 'balaustre')
        for y in range(ry0, ry1):
            edge(rx0, y, z, 'W', 'balaustre'); edge(rx1, y, z, 'W', 'balaustre')
    for (x, y, z) in ((62, 90, 7), (68, 90, 7), (60, 85, 6), (71, 85, 6)):
        stairs(x, y, z)
    landmark('Escadaria do Chateau', 65, 89, 7, 'Matrix Reloaded: Chateau Showdown')
    b['pronto'] = {7, 6, 5}
    return b


# ---------------------------------------------------------------- a nave (subsolo da Doca)
NAVE = (78, 74, 97, 88)


def hangar(b):
    """z8: a nave Nabucodonosor pousada no túnel de esgoto; desce-se pela escotilha da doca."""
    sx, sy = 82, 79
    hole_down(sx, sy, 7, floor_below=IRON)
    room(*NAVE, z=8, floor=IRON, style='i_metal', all_ground=True, lamps=False)
    landmark('Convés do Nabucodonosor (subsolo)', sx, sy + 1, 8, 'Matrix: o convés da nave')
