"""Itens novos da v12, registrados pelo pack.py DEPOIS dos antigos (ids estáveis): pisos em textura 4x4 com sombra,
fachadas por família, paredes internas, platibandas, portas-vão e os objetos de cena (objetos.py)."""
import pisos as P, fachadas as F

# cor no minimapa (cubo 6x6x6: r*36 + g*6 + b)
mm = lambda r, g, b: r * 36 + g * 6 + b
MM = dict(asfalto=86, calcada=172, granito=mm(2, 2, 3), led=mm(1, 2, 3), placa=mm(1, 3, 3), metal=mm(2, 3, 3), grade=86, madeira=mm(3, 2, 1),
          madeira_clara=mm(4, 3, 1), tatame=mm(4, 4, 2), azulejo=mm(4, 5, 5), azulejo_verde=mm(2, 4, 3), xadrez=172, carpete_vinho=mm(3, 0, 1),
          carpete_azul=mm(0, 1, 4), carpete_cinza=86, concreto=129, concreto_escuro=86, terra=mm(2, 2, 1), pedra=mm(1, 1, 2), grama=mm(0, 3, 0),
          brita=43, manta=43, zinco=mm(2, 2, 3), mxgrid=mm(0, 1, 0), mxlaje=43)
PARADE = 43            # paredes: cinza-escuro
RUA_OLD = {'asph_0': 'asfalto', 'asph_1': 'asfalto', 'asph_2': 'asfalto', 'asph_3': 'asfalto'}


def trocar(OBJ, L):
    """arte nova nas chaves da v6-v8 que continuam em uso."""
    new = {k: L('pisos', 'pat', t) for k, t in RUA_OLD.items()}
    for k in ('dash_h', 'dash_v', 'zebra_h', 'zebra_v', 'manhole', 'drain_N', 'drain_S', 'drain_E', 'drain_W'):
        new[k] = L('pisos', 'pat_rua', k)
    for i in range(3):
        new['side_%d' % i] = L('pisos', 'pat', 'calcada')
    for c in ('N', 'S', 'E', 'W', 'NW', 'NE', 'SW', 'SE', 'NS', 'EW', 'NSW', 'NSE', 'NEW', 'SEW'):
        new['side_c' + c] = L('pisos', 'pat_meiofio', c)
    for c in ('NW', 'NE', 'SW', 'SE'):
        new['side_n' + c] = L('pisos', 'pat_bico', c)
    new.update({'laje_0': L('pisos', 'pat', 'brita'), 'laje_1': L('pisos', 'pat', 'manta'), 'laje_2': L('pisos', 'pat', 'manta'),
                'laje_mx': L('pisos', 'pat', 'mxlaje'), 'mx_piso_0': L('pisos', 'pat', 'mxgrid'), 'mx_piso_1': L('pisos', 'pat', 'mxgrid'),
                'mx_piso_2': L('pisos', 'pat', 'mxgrid')})
    for o in OBJ:
        if o['key'] in new:
            q = P.padrao('asfalto') if o['key'] in RUA_OLD or o['key'].startswith(('dash_', 'zebra_', 'manhole', 'drain_')) else 4
            o['frames'] = new.pop(o['key']); o['pat'] = (q, q, 1)
    assert not new, new
    import objetos as O                     # mobiliário de rua, máquinas e equipamentos de telhado redesenhados
    velhos = {o['key']: o for o in OBJ}
    for k, d in O.TROCA.items():
        velhos[k]['frames'] = L('objetos', 'desenha', d)


def registrar(add, L, K):
    # ---- pisos (id por textura e por luz: _n _w _nw = junto a parede; _sa _sb = sombra do prédio a oeste)
    for t in P.TEX:
        if t == 'asfalto':
            continue
        for s in P.SUF:
            add(f'p_{t}{s}', P.NOME[t], 'Piso.', L('pisos', 'pat', t, s), K.GROUND, None, MM[t], P.padrao(t), P.padrao(t))
    for c in ('E', 'NE', 'SE'):
        for s in ('_sa', '_sb'):
            add(f'side_c{c}{s}', 'meio-fio', 'Calcada com meio-fio.', L('pisos', 'pat_meiofio', c, s), K.GROUND, None, 172, 4, 4)
    add('p_agua', 'agua', 'Escura, funda e cheia de neon.', L('pisos', 'pat_agua'), K.WATERG, None, mm(0, 1, 3), 4, 4)
    for t in ('grade', 'metal', 'concreto'):
        add(f'deck_{t}', 'passarela', 'Passarela suspensa.', L('pisos', 'pat', t), K.DECK, None, MM[t], 4, 4)
    # ---- fachadas: 'f_' andares de cima, 'g_' térreo com vitrine, 'l_' térreo de serviço
    for f, d in F.FAM.items():
        nm = d['nome']
        ds = 'Janelas acesas. Alguem mora, trabalha ou se esconde ali.'
        add(f'f_{f}_h', nm, ds, L('fachadas', 'upper_pz', f, 'x'), K.WALL, None, PARADE, 4, 1, 4)
        add(f'f_{f}_v', nm, ds, L('fachadas', 'upper_pz', f, 'y'), K.WALL, None, PARADE, 1, 4, 4)
        add(f'f_{f}_corner', nm, 'Quina do predio.', L('fachadas', 'corner_piece', f, 'corner'), K.WALL, None, PARADE)
        for k, kd in (('g', 'loja'), ('l', 'lisa')):
            lt = (3, 206) if k == 'g' else None
            add(f'{k}_{f}_h', nm, 'Vitrine de rua.' if k == 'g' else 'Parede de servico.', L('fachadas', 'base', f, 'x', kd), K.WALL, lt, PARADE, 4, 1)
            add(f'{k}_{f}_v', nm, 'Vitrine de rua.' if k == 'g' else 'Parede de servico.', L('fachadas', 'base', f, 'y', kd), K.WALL, lt, PARADE, 1, 4)
        add(f'g_{f}_corner', nm, 'Quina do predio.', L('fachadas', 'corner_piece', f, 'corner', True), K.WALL, None, PARADE)
        for pc in ('ne', 'sw'):                       # onde a parede interna (norte/oeste) encontra a fachada: visto da rua é a quina do prédio
            add(f'q_{f}_{pc}', nm, 'Quina do predio.', L('fachadas', 'quina', f, pc), K.WALL, None, PARADE, *((4, 1, 4) if pc == 'sw' else (1, 4, 4)))
        for pc in ('h', 'v', 'corner', 'pole', 'ne', 'sw'):
            add(f'pa_{f}_{pc}', 'platibanda', 'A borda do telhado.', L('fachadas', 'parapet', pc, d['neon'], d.get('borda', d['wall2'])), K.RAIL, None, 86)
        for ax, a in (('h', 'x'), ('v', 'y')):
            kd, col = F.PORTA[f]
            add(f'd_{f}_{ax}', 'entrada', 'Aberta.', L('fachadas', 'door', a, kd, col, d['wall']), K.ARCH, (4, F.LUZ[col]), None)
    # ---- paredes internas (norte, oeste e divisorias) e seus vaos
    for f, d in F.INT.items():
        add(f'i_{f}_h', d['nome'], 'Parede.', L('fachadas', 'inner_wall', f, 'x'), K.WALL, None, PARADE, 4, 1)
        add(f'i_{f}_v', d['nome'], 'Parede.', L('fachadas', 'inner_wall', f, 'y'), K.WALL, None, PARADE, 1, 4)
        for pc in ('corner', 'pole', 'ne', 'sw'):
            add(f'i_{f}_{pc}', d['nome'], 'Parede.', L('fachadas', 'inner_piece', f, pc), K.WALL, None, PARADE)
        for ax, a in (('h', 'x'), ('v', 'y')):
            kd, col = F.PORTA_INT[f]
            add(f'di_{f}_{ax}', 'passagem', 'Aberta.', L('fachadas', 'door', a, kd, col, d['wall']), K.ARCH, None, None)
    # ---- objetos de cena
    import objetos as O
    for o in O.TODOS:
        if o['key'] in O.V13:
            continue
        add(o['key'], o['name'], o['desc'], L('objetos', 'desenha', o['key']), getattr(K, o['kind']), o['light'], o['minimap'], *o['pat'])


def registrar_v13(add, L, K):
    """itens da v13, sempre depois de todos os outros (os ids da v12 não mudam)."""
    import objetos as O
    for f, d in F.FAM.items():
        nm = d['nome']
        for k in 'gl':                                # quinas do térreo com vitrine e do térreo de serviço
            for pc in ('ne', 'sw'):
                add(f'q{k}_{f}_{pc}', nm, 'Quina do predio.', L('fachadas', 'quina', f, pc, k), K.WALL, None, PARADE, *((4, 1) if pc == 'sw' else (1, 4)))
        add(f'qr_{f}', nm, 'Quina da torre.', L('fachadas', 'quina_reta', f), K.WALL, None, PARADE)
        for pc in ('h', 'v', 'nw', 'ne', 'sw', 'c_nw', 'c_ne', 'c_sw'):
            add(f'pb_{f}_{pc}', 'platibanda', 'A borda do telhado.', L('fachadas', 'platibanda', pc, d['neon'], d.get('borda', d['wall2'])), K.RAIL, None, 86)
    for lado in 'NSEW':                               # baias de estacionamento: a linha branca fica do lado da pista
        add(f'vaga_{lado}', 'vaga', 'Zona azul. O parquimetro foi hackeado.', L('pisos', 'pat_rua', f'vaga_{lado}'), K.ROADG, None, 86, P.padrao('asfalto'), P.padrao('asfalto'))
    for o in O.TODOS:
        if o['key'] in O.V13:
            add(o['key'], o['name'], o['desc'], L('objetos', 'desenha', o['key']), getattr(K, o['kind']), o['light'], o['minimap'], *o['pat'])
