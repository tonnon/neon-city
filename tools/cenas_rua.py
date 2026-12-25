"""cenas_rua - tudo que fica do lado de fora: telhados, praças e mercados, fachadas (letreiro do que funciona lá dentro),
becos e a camada suspensa (lonas, lanternas, fios, varais) entre os prédios.

Camada suspensa: peças FLOAT/CAIXA no andar de cima, em tile SEM piso. Elas são desenhadas por cima da rua (um tile para
noroeste por andar), nunca bloqueiam, não recebem clique e não escondem andares. Coordenadas: a mesma do que está embaixo."""
import random
import citykit as K
from citykit import PIDS as P, key, tiles, T, doors, keep_clear, edges, estilo, piso, SOBE, DESCE
from salas import Sala, V, AVISOS, corrida, quadros, tam, semente, NPC
from temas import TEMAS


# ================================================================== áreas abertas
class Largo(Sala):
    """praça, mercado ou pátio: a mesma linguagem das salas, sem exigir que o chão continue inteiro (o ld_audit confere)."""

    def __init__(s, nome, pts, z=7):
        pts = {p for p in pts if K.gnd(p[0], p[1], z) is not None}
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        b = dict(name=nome, levels={z: dict(inner=pts, walls=set())}, bbox=(min(xs), min(ys), max(xs), max(ys)), inner_st='i_metal')
        super().__init__(b, z, pts)

    def inteira(s, extra=()): return True
    def ilhas(s): return []

    def pinta(s, pts, t):
        """troca o piso de tiles da praça (coordenadas da praça). t = textura de pisos.py ou '@chave' de um piso do pacote."""
        for (x, y) in pts:
            p = (s.x0 + x, s.y0 + y)
            if p in s.pts and tiles[key(p[0], p[1], s.z)]['ground'] not in DESCE:
                tiles[key(p[0], p[1], s.z)]['ground'] = P[t[1:] if t[0] == '@' else 'p_' + t]

    def alto(s, k, x, y, n=0, z=None):
        """pendura no ar (andar de cima), sobre o tile (x, y) da praça."""
        return no_alto(k, s.x0 + x, s.y0 + y, n, z if z is not None else s.z - 1)

    def barraca(s, tipo, x, y, npc=None):
        """barraca de feira de 3 x 3: mercadoria atrás, o vendedor no meio e o balcão na frente, com a lona por cima."""
        fundo, frente, lona = BARRACAS[tipo]
        ok = all((s.x0 + x + i, s.y0 + y + j) in s.pts and (s.x0 + x + i, s.y0 + y + j) not in s.ocup and (s.x0 + x + i, s.y0 + y + j, s.z) not in keep_clear
                 for i in range(3) for j in range(3))
        if not ok:
            AVISOS.append((s.nome, s.z, 'barraca %s %d,%d' % (tipo, x, y))); return False
        for i, q in enumerate(fundo.split('|')):
            q = q.split(); s.poe(q[0], x + int(q[1]), y, int(q[2]) if len(q) > 2 else 0)
        for q in frente.split('|'):
            q = q.split(); dy = 3 if q[0].startswith(('banqueta', 'cadeira', 'assento')) else 2
            s.poe(q[0], x + int(q[1]), y + dy, int(q[2]) if len(q) > 2 else 0)
        s.alto('lona_' + lona, x, y)
        s.reserva |= {(s.x0 + x + i, s.y0 + y + 1) for i in range(3)}
        if npc: s.npc(npc, x + 1, y + 1)
        return True


BARRACAS = {  # tipo: (fundo, frente, cor da lona). Cada item: peça coluna [tamanho]
    'frutas': ('caixote 0|sacos 1|caixote 2', 'frutas-h 0 3', 'verde'),
    'peixe': ('caixa_peixe 0|geladeira_s 1|caixa_peixe 2', 'peixe_gelo-h 0 3', 'azul'),
    'pecas': ('estante_pecas-h 0 3', 'balcao_metal-h 0 3', 'roxo'),
    'remedio': ('armario_med-h 0 3', 'balcao_loja-h 0 3', 'verde'),
    'plantas': ('planta_0 0|planta_1 1|bonsai 2', 'canteiro-h 0 3', 'verde'),
    'lamen': ('fogao_s 0|bancada-h 1 2', 'balcao_bar-h 0 3|banqueta_verm 0|banqueta_verm 1|banqueta_verm 2', 'verm'),
    'roupas': ('arara_s 0|manequim_0 2', 'balcao_loja-h 0 3', 'roxo'),
    'tv': ('tv_velha_s 0|estante_som_s 1|tv_velha_s 2', 'balcao_loja-h 0 3', 'azul'),
    'bichos': ('gaiolas-h 0 3', 'aquario-h 0 3', 'verde'),
    'armas': ('arsenal_s 0|exo 1|arsenal_s 2', 'balcao_metal-h 0 3', 'verm'),
    'membros': ('membros-h 0 3', 'mesa_olhos_s 0|bancada-h 2 1', 'azul'),
    'livros': ('estante_livros-h 0 3', 'balcao_loja-h 0 3', 'verm'),
    'decks': ('racks-h 0 1|console_s 1|racks-h 2 1', 'balcao_loja-h 0 3', 'azul'),
    'bebidas': ('estante_bar-h 0 3', 'balcao_bar-h 0 3|banqueta_ciano 0|banqueta_ciano 1|banqueta_ciano 2', 'roxo'),
    'cha': ('estante_loja-h 0 3', 'balcao_recep-h 0 3', 'verde'),
    'cartas': ('altar_s 0|bonsai 2', 'mesa_cartas 1|cadeira_e 0', 'roxo'),
    'sucos': ('geladeira_s 0|vending_amarelo 1|caixote 2', 'frutas-h 0 3', 'verm'),
    'laminas': ('katanas-h 0 3', 'balcao_loja-h 0 3', 'verm'),
}


def no_alto(k, x, y, n=0, z=6):
    chao = corrida(k[:-2], k[-1], x, y, n) if k[-2:] in ('-h', '-v') else quadros(k, x, y)
    for q, a, c in chao:
        t = tiles.get(key(a, c, z))
        if q not in P or (t is not None and (t['ground'] is not None or t['items'])) or key(a, c, z) in edges or (a, c, z) in K.inside:
            return False
    for q, a, c in chao:
        T(a, c, z)['items'].append(P[q])
    return True


def guia(cor, *pontos):
    """linha de luz no chão ligando a praça a um serviço: um ponto a cada 2 tiles."""
    n = 0
    for (ax, ay), (bx, by) in zip(pontos, pontos[1:]):
        dx = (bx > ax) - (bx < ax); dy = (by > ay) - (by < ay); x, y = ax, ay
        while True:
            t = tiles.get(key(x, y, 7))
            if n % 2 == 0 and t and t['ground'] is not None and not t['items'] and (x, y, 7) not in K.inside:
                t['items'].append(P['guia_' + cor])
            n += 1
            if (x, y) == (bx, by): break
            x += dx; y += dy


# ================================================================== vinhetas de rua (bolsões entre prédios e cantos de praça)
V('r_banco', 'C', 3, 2, 'canteiro-h 0 0 3; bench 0 1; trash_bin 2 1')
V('r_banca', 'C', 3, 2, 'banca_s 0 0')
V('r_xadrez', 'C', 3, 1, 'cadeira_mad_e 0 0; mesa_xadrez 1 0; cadeira_mad_w 2 0')
V('r_tambor', 'C', 3, 3, 'sofa_rua_s 0 0; sacos 2 0; fogueira_tambor 1 2')
V('r_arvore', 'C', 3, 2, 'cerejeira 1 0; bench 0 1; planter 2 1')
V('r_arvore2', 'C', 2, 2, 'arvore 0 0; bench 1 1')
V('r_vending', 'C', 3, 1, 'vending_ciano 0 0; vending_rosa 1 0; vending_amarelo 2 0')
V('r_lamen', 'C', 3, 2, 'ramen_cart 1 0; banqueta_verm 0 1; banqueta_verm 1 1; banqueta_verm 2 1')
V('r_orelhao', 'C', 2, 1, 'phone 0 0; trash_bin 1 0')
V('r_carga', 'C', 3, 2, 'caixote 0 0; caixa_carga 1 0; paletes 0 1; sacos 1 1; trash 2 1')
V('r_sucata', 'C', 3, 2, 'sucata_a 0 0; pneus 2 0; motor 2 1')
V('r_cacamba', 'C', 3, 1, 'cacamba_s 0 0; trash 2 0')
V('r_santuario', 'C', 3, 2, 'lanterna_pedra 0 0; santuario_s 1 0; lanterna_pedra 2 0; puff 1 1')
V('r_jardim', 'C', 3, 3, 'bambu 0 0; pedra_zen 1 0; lanterna_pedra 2 0; bench 1 2')
V('r_fliper', 'C', 3, 1, 'arcade_1_s 0 0; arcade_3_s 1 0; garra_s 2 0')
V('r_mesas', 'C', 3, 3, 'mesa_mad 1 1; cadeira_mad_s 1 0; cadeira_mad_n 1 2; cadeira_mad_e 0 1; cadeira_mad_w 2 1')
V('r_terminal', 'C', 2, 1, 'terminal 0 0; totem 1 0')
V('r_brinca', 'C', 3, 2, 'balanco_s 0 0; bench 2 1')
V('r_horta', 'C', 3, 2, 'horta-h 0 0 3; sacos 0 1')
V('r_pombal', 'C', 3, 2, 'gaiolas-h 0 0 2; cadeira_mad_w 2 1; pomba 0 1')
V('r_gerador', 'C', 3, 1, 'gerador 0 0; tubos 1 0; bobina 2 0')
V('r_conteiner', 'C', 4, 2, 'conteiner_azul_s 0 0')
V('r_conteiner2', 'C', 4, 2, 'conteiner_verm_s 0 0')
V('r_bikes', 'C', 4, 1, 'bicicleta_s 0 0; bicicleta_s 2 0')
V('r_musico', 'C', 3, 2, 'caixa_som_s 0 0; banqueta_rosa 1 0; caixa_som_s 2 0; pomba 1 1')
V('r_tvs', 'C', 3, 2, 'tv_velha_s 0 0; estante_som_s 1 0; tv_velha_s 2 0; puff 1 1')
V('r_cartas', 'C', 3, 3, 'mesa_cartas 1 1; cadeira_mad_s 1 0; cadeira_mad_n 1 2; caixote 2 1')
V('r_sinuca', 'C', 3, 3, 'banqueta_verm 0 0; sinuca_s 0 1; banqueta_verm 2 2; cavalete_1 2 0')
V('r_arara', 'C', 4, 2, 'arara_s 0 0; manequim_0 2 0; manequim_1 3 0; cavalete_1 0 1')
V('r_livros', 'C', 4, 2, 'estante_livros-h 0 0 3; puff 3 0; caixote 1 1')
V('r_eletrica', 'C', 3, 1, 'caixa_ferramentas_s 0 0; tubos 1 0; bobina 2 0')
V('r_banco24', 'C', 2, 1, 'caixa_eletronico_s 0 0; trash_bin 1 0')
V('r_cafe', 'C', 4, 2, 'cavalete_2 0 0; cadeira_mad_e 1 0; mesa_rest 2 0; cadeira_mad_w 3 0; planta_1 0 1')
V('r_feira', 'C', 3, 2, 'frutas-h 0 0 3; sacos 0 1; caixote 2 1')
V('r_flores', 'C', 4, 1, 'planta_0 0 0; planta_1 1 0; planta_2 2 0; cavalete_0 3 0')
V('r_gato', 'C', 2, 1, 'caixote 0 0; gato_preto2_e 1 0')
V('r_colchao', 'C', 3, 2, 'cama_cinza_e 0 0; sacos 2 0; trash 2 1')
V('r_tenda', 'C', 3, 3, 'barraca_camping_s 0 0; fogueira_tambor 2 1; caixote 0 2')
V('r_balcao', 'C', 3, 2, 'balcao_bar-h 0 0 3; banqueta_ciano 0 1; banqueta_ciano 1 1; banqueta_ciano 2 1')
V('r_lavadora', 'C', 3, 1, 'lava_roupa_s 0 0; lava_roupa_s 1 0; sacos 2 0')
V('r_antenas', 'C', 3, 1, 'parabolica 0 0; antena 1 0; gerador 2 0')
V('r_aquario', 'C', 3, 1, 'aquario-h 0 0 3')
V('r_carpas', 'C', 3, 3, 'fonte_carpas 0 0')
V('r_treino', 'C', 3, 1, 'saco_pancada 0 0; boneco_madeira 1 0; halteres_s 2 0')
V('r_peixe', 'C', 3, 2, 'caixa_peixe 0 0; caixa_peixe 1 0; bobina 2 0; sacos 0 1')
V('r_motores', 'C', 3, 2, 'motor 0 0; motor 1 0; caixa_ferramentas_s 2 0; pneus 0 1')
V('r_churrasco', 'C', 3, 2, 'churrasco 0 0; mesa_centro 1 1; cadeira_praia_s 2 0')
V('r_cooler', 'C', 3, 1, 'ar_cond 0 0; ar_cond 1 0; tubos 2 0')
V('r_grua', 'C', 3, 3, 'guindaste 0 0')
V('r_vendinha', 'C', 3, 3, 'barraco_c_s 0 0; sacos 2 1; caixote 2 0; cadeira_mad_w 2 2')
V('r_barraco', 'C', 3, 3, 'barraco_d_s 0 0; sacos 2 1; gato_preto2_w 2 2')
V('r_barraco2', 'C', 3, 3, 'barraco_a_s 0 0; cadeira_mad_n 1 2; bicicleta_s 2 2')
V('r_empilha', 'C', 4, 2, 'empilhadeira_s 0 0; paletes 2 0; caixa_carga 3 0; paletes 2 1')
BOLSOES = {  # o que ocupa as sobras de cada distrito; a mesma cena só se repete longe da anterior
    'chiba': ('r_lamen', 'r_vending', 'r_tvs', 'r_xadrez', 'r_fliper', 'r_sinuca', 'r_banca', 'r_bikes', 'r_banco24', 'r_tambor', 'r_cartas', 'r_orelhao', 'r_balcao', 'r_carga', 'r_gato', 'r_eletrica', 'r_musico', 'r_livros'),
    'chuva': ('r_arvore', 'r_jardim', 'r_cafe', 'r_lamen', 'r_flores', 'r_santuario', 'r_banca', 'r_carpas', 'r_xadrez', 'r_banco', 'r_aquario', 'r_orelhao', 'r_musico', 'r_mesas', 'r_bikes', 'r_livros', 'r_banco24', 'r_gato'),
    'murada': ('r_vendinha', 'r_barraco', 'r_barraco2', 'r_xadrez', 'r_lavadora', 'r_horta', 'r_treino', 'r_pombal', 'r_colchao', 'r_santuario', 'r_mesas', 'r_cooler', 'r_feira', 'r_gerador', 'r_flores', 'r_gato', 'r_carga', 'r_tvs', 'r_aquario'),
    'kabuki': ('r_tambor', 'r_balcao', 'r_arara', 'r_vending', 'r_sinuca', 'r_lamen', 'r_fliper', 'r_motores', 'r_mesas', 'r_tvs', 'r_banco24', 'r_vendinha', 'r_carga', 'r_bikes', 'r_cartas', 'r_churrasco', 'r_orelhao', 'r_musico', 'r_sucata'),
    'mega': ('r_brinca', 'r_mesas', 'r_feira', 'r_xadrez', 'r_vending', 'r_arvore2', 'r_horta', 'r_churrasco', 'r_tambor', 'r_lavadora', 'r_bikes', 'r_banco'),
    'sprawl': ('r_barraco2', 'r_sucata', 'r_tambor', 'r_barraco', 'r_tenda', 'r_horta', 'r_gerador', 'r_colchao', 'r_antenas', 'r_conteiner', 'r_pombal', 'r_motores', 'r_churrasco', 'r_carga', 'r_eletrica', 'r_treino', 'r_conteiner2', 'r_tvs', 'r_gato'),
    'porto': ('r_empilha', 'r_carga', 'r_peixe', 'r_conteiner', 'r_eletrica', 'r_gerador', 'r_cacamba', 'r_conteiner2', 'r_tambor', 'r_cooler', 'r_gato'),
    'core': ('r_banco', 'r_arvore2', 'r_cafe', 'r_banco24', 'r_arvore', 'r_flores', 'r_bikes', 'r_carpas'),
    'matrix': (),
}
LONGE = 34        # quadros entre duas cenas iguais

# ================================================================== telhados
V('t_ac', 'C', 3, 1, 'ar_cond 0 0; ar_cond 1 0; ar_cond 2 0')
V('t_ac2', 'C', 2, 1, 'ar_cond 0 0; ar_cond 1 0')
V('t_maq', 'C', 2, 2, 'casa_maquinas 0 0')
V('t_exa', 'C', 2, 2, 'exaustor 0 0')
V('t_duto', 'C', 4, 1, 'dutos-h 0 0 4')
V('t_solar', 'C', 4, 1, 'painel_solar-h 0 0 4')
V('t_solar3', 'C', 3, 1, 'painel_solar-h 0 0 3')
V('t_agua', 'C', 1, 1, 'caixa_agua 0 0')
V('t_para', 'C', 1, 1, 'parabolica 0 0')
V('t_ant', 'C', 1, 1, 'antena 0 0')
V('t_clara', 'C', 3, 1, 'claraboia 0 0; claraboia 1 0; claraboia 2 0')
V('t_horta', 'C', 3, 1, 'horta-h 0 0 3')
V('t_festa', 'C', 3, 3, 'churrasco 0 0; caixa_som_s 2 0; cadeira_praia_s 1 0; mesa_mad 1 1; cadeira_mad_e 0 1; cadeira_mad_w 2 1; cadeira_mad_n 1 2')
V('t_sol', 'C', 3, 2, 'cadeira_praia_s 0 0; mesa_centro 1 0; cadeira_praia_s 2 0; guarda_chuva 1 1')
V('t_sofa', 'C', 3, 2, 'sofa_rua_s 0 0; caixote 2 0; tv_velha_s 2 1')
V('t_pombal', 'C', 3, 2, 'gaiolas-h 0 0 3; sacos 0 1; pomba 1 1; pomba 2 1')
V('t_treino', 'C', 3, 1, 'saco_pancada 0 0; halteres_s 1 0; boneco_madeira 2 0')
V('t_jardim', 'C', 4, 3, 'canteiro-h 0 0 4; bench 1 1; cerejeira 3 2; planter 0 2')
V('t_lagrimas', 'C', 3, 2, 'pomba 0 0; guarda_chuva 1 0; pomba 2 1')
V('t_ninho', 'C', 3, 2, 'racks-h 0 0 1; mesa_pc_s 1 0; antena 2 0; cad_esc_n 1 1; cabos 0 1')
TETOS = {
    'core': (('heli', 't_maq', 't_ac', 't_exa', 't_ant'), ('t_maq', 't_solar', 't_solar', 't_ac', 't_para'), ('t_jardim', 't_maq', 't_ac', 't_ant'), ('t_exa', 't_ac', 't_duto', 't_clara', 't_para')),
    'matrix': (('t_ac', 't_ac', 't_ant', 't_maq'), ('t_clara', 't_ac', 't_exa', 't_ant'), ('t_solar', 't_solar', 't_maq')),
    'chiba': (('out', 't_ac', 't_agua', 't_ant'), ('t_festa', 't_ac2', 't_para', 't_agua'), ('t_maq', 't_solar3', 't_ant', 't_ac2'), ('t_horta', 't_horta', 't_agua', 'varal'), ('t_exa', 't_duto', 't_para', 't_ac2'),
              ('t_ninho', 't_ac2', 't_para', 't_agua'), ('t_sol', 't_agua', 't_ac', 't_ant')),
    'chuva': (('t_lagrimas', 't_exa', 't_ac2', 't_ant'), ('out', 't_agua', 't_ac2'), ('t_maq', 't_duto', 't_para'), ('t_clara', 't_ac', 't_agua', 't_ant'), ('t_pombal', 't_agua', 't_ac2'), ('t_sofa', 't_exa', 't_para')),
    'murada': (('t_horta', 'varal', 't_agua', 't_ant'), ('t_pombal', 't_agua', 't_para'), ('varal', 't_sofa', 't_ant', 't_agua'), ('t_treino', 't_agua', 't_ac2'), ('t_ninho', 't_ant', 't_para')),
    'kabuki': (('out', 't_ac', 't_ant'), ('t_festa', 't_agua', 't_para'), ('t_treino', 't_sofa', 't_agua'), ('t_maq', 't_duto', 't_ac2'), ('t_solar3', 't_exa', 't_ant')),
    'mega': (('t_solar', 't_solar', 't_solar', 't_maq', 't_horta', 't_horta', 't_agua', 't_agua', 'varal'),),
    'sprawl': (('t_sofa', 't_agua', 't_ant'), ('t_horta', 't_agua', 't_para'), ('t_solar3', 't_agua'), ('t_pombal', 't_ant')),
    'porto': (('t_exa', 't_clara', 't_duto', 't_ant'), ('t_clara', 't_clara', 't_ac2', 't_agua'), ('t_maq', 't_exa', 't_para')),
}
MALHA = {  # lotes das lajes gigantes
    'mega': ('t_horta', 't_agua', 't_solar', 'varal', 't_ac', 't_sofa', 't_horta', 't_para', 't_pombal', 't_solar3', 't_festa', 't_ant', 't_maq', 'varal', 't_treino', 't_agua', 't_exa'),
    'kabuki': ('t_ac', 't_exa', 't_festa', 't_duto', 't_maq', 't_solar', 't_clara', 't_ant', 't_sofa', 't_ac', 't_agua', 't_para'),
}
OUTDOORS = 0


def telhados():
    """cada laje tem um uso: máquinas, energia, horta, festa, pombal, outdoor virado para a rua ou heliponto."""
    global OUTDOORS
    n, conta = 0, {}
    for b in K.buildings:
        zn = b['zone'] or 'core'; i = conta.get(zn, 0); conta[zn] = i + 1
        if b.get('kind') == 'telhado_andavel' or b.get('name') in SEM_TETO:
            continue
        z = b['z'] - b['floors']; lv = b['levels'].get(z)
        if not lv or lv['kind'] != 'telhado':
            continue
        s = Teto(b, z)
        if len(s.pts) > 200:                             # laje de megabloco: um bairro em cima do prédio, lote a lote
            s.malha(MALHA.get(zn, MALHA['mega'])); n += 1
            continue
        for k in TETOS[zn][i % len(TETOS[zn])]:
            if k == 'heli':
                s.heliponto()
            elif k == 'out':
                OUTDOORS += s.outdoor(OUTDOORS % 4)
            elif k == 'varal':
                s.varal()
            else:
                s.centro(k, maxn=1)
        cheio = s.densidade()
        for k in ('t_ac2', 't_ant', 't_para', 't_agua', 't_ac', 't_duto', 't_clara'):           # laje grande: mais equipamento, em fileiras
            if cheio < 0.16 and s.w >= 5:
                s.centro(k, maxn=2); cheio = s.densidade()
        n += 1
        for zt, l2 in b['levels'].items():                                                       # terraços: jardim suspenso de quem trabalha no prédio
            if l2.get('terraco') and l2['kind'] == 'piso':
                t = Teto(b, zt, l2['terraco'])
                for k in (('t_jardim', 't_sol', 't_ac', 't_ac2') if zn in ('core', 'chuva') else ('t_festa', 't_ac', 't_agua', 't_sol')):
                    t.centro(k, maxn=2)
                n += 1
    return n


SEM_TETO = {'Chateau do Merovingio - a escadaria.', 'Torre Tessier - Corporacao Tessier. Saguao aberto: passe por dentro para a Avenida Norte.', 'Farol da Baia - a luz que guia os barcos na neblina.',
            'Saguao do Edificio - colunas de marmore e detectores de metal.', 'Megabloco H-11 - 6 andares de apartamentos.', 'Bloco das Ameixeiras - 6 andares em volta do atrio.'}


class Teto(Sala):
    def outdoor(s, i):
        """painel na beira sul da laje, de frente para a rua."""
        for dx in range((s.w - 4) // 2, -1, -1):
            for y in (s.h - 1, s.h - 2):
                ch = quadros('outdoor_%d_s' % i, s.x0 + dx, s.y0 + y)
                if s.w >= 4 and not s._erro(ch) and s.inteira({(a, c) for _, a, c in ch}):
                    s._grava(ch); return 1
        return 0

    def malha(s, lista, pw=6, ph=5):
        """lotes de pw x ph cobrindo a laje inteira, cada um com um uso, corredores de 1 a 2 quadros entre eles."""
        i = 0
        for y in range(1, s.h - 2, ph):
            for x in range(1 + (y // ph % 2) * 2, s.w - 2, pw):
                for d in range(len(lista)):
                    k = lista[(i + d) % len(lista)]
                    if k == 'varal':
                        if no_alto('varal-h', s.x0 + x, s.y0 + y + 1, 4, s.z - 1): break
                    elif s.vinheta(k, s.x0 + x, s.y0 + y): break
                i += d + 1

    def heliponto(s):
        meio = sorted(((x, y) for y in range(0, s.h - 4) for x in range(0, s.w - 4)), key=lambda p: abs(p[0] + 2 - (s.w - 1) / 2) + abs(p[1] + 2 - (s.h - 1) / 2))
        for x, y in meio:
                q = [(s.x0 + x + i, s.y0 + y + j) for i in range(5) for j in range(5)]
                if all(p in s.pts and p not in s.ocup and tiles[key(p[0], p[1], s.z)]['ground'] not in DESCE for p in q):
                    s._grava(quadros('heliponto', s.x0 + x, s.y0 + y)); s.reserva |= set(q); return True
        return False

    def varal(s):
        """roupa no varal, um andar acima da laje, de um lado ao outro."""
        n = min(6, s.w)
        for y in range(s.y0 + 1, s.y1, 3):
            no_alto('varal-h', s.x0 + (s.w - n) // 2, y, n, s.z - 1)


# ================================================================== fachadas
def _livre_z(x, y, z):
    t = tiles.get(key(x, y, z))
    return t is None or (t['ground'] is None and not t['items'] and key(x, y, z) not in edges)


def _segmentos_s(b, z):
    """colunas x com fachada sul na linha mais ao sul do andar z (tiles que têm a peça de parede) e a linha."""
    lv = b['levels'].get(z)
    if not lv: return [], None
    y1 = max(p[1] for p in lv['walls'])
    return [x for (x, y) in sorted(lv['walls']) if y == y1 and (key(x - 1, y, z), 'N') in estilo and key(x, y, z) not in doors], y1


def _segmentos_e(b, z):
    lv = b['levels'].get(z)
    if not lv: return [], None
    x1 = max(p[0] for p in lv['walls'])
    return [y for (x, y) in sorted(lv['walls']) if x == x1 and (key(x, y - 1, z), 'W') in estilo and key(x, y, z) not in doors], x1


def _vaga(b, z, face, n, longe=None):
    """n tiles seguidos e sem nada na fachada; longe = o mais perto possível dessa coordenada. Devolve a lista ou None."""
    seg, f = (_segmentos_s if face == 'S' else _segmentos_e)(b, z)
    limpo = [q for q in seg if not any(isinstance(i, int) and i in TRIMS for i in T(*((q, f) if face == 'S' else (f, q)), z)['items'])]
    r = [limpo[i:i + n] for i in range(len(limpo) - n + 1) if limpo[i + n - 1] - limpo[i] == n - 1]
    if not r: return None
    c = longe if longe is not None else (seg[0] + seg[-1]) / 2
    return min(r, key=lambda q: abs((q[0] + q[-1]) / 2 - c)), f


TRIMS = {v for k, v in P.items() if isinstance(v, int) and k.startswith(('placa_', 'telao_', 'grafite_', 'dragao_neon'))}
LETREIRO = {  # lugares com nome: letreiro e toldo da entrada
    'Bar Chatsu': ('bar', 'roxo'), 'Ono-Sanda Decks': ('decks', 'azul'), 'Hotel-Capsula Ceu de TV': ('capsula', 'azul'), 'Clinica Clandestina do Dr. Waje': (None, None),
    'Delegacia dos Cacadores': ('delegacia', None), 'Bar do Taffy': ('boate', 'roxo'), 'Bar Pos-Vida': ('bar', 'verm'), 'Clinica do Doc Vik': ('vidente', 'roxo'), 'Couraca Neon': ('armas', None),
    'Oficina dos Nomades': ('oficina', None), 'Arena Pacifica': ('escola', 'verm'), 'Hotel Sense/Net': ('hotel', 'azul'), 'Banco Orbital': ('cambio', None), 'Fliperama do Flin': ('fliper', 'azul'),
    'Estacao Central do Metro': ('metro', None), 'Estacao Sprawl do Metro': ('metro', None), 'Megabloco H-11': ('aluga', None), 'Bloco das Ameixeiras': ('mercado', None), 'Escritorio do Rato': ('oficina', None),
    'Restaurante do Merovingio': (None, None), 'Banco de Dados Central': (None, None)}


def placa(b, nome, dx, dy, typ, z=7):
    """letreiro 2 x 1 ao lado da porta (dx, dy), na mesma fachada."""
    if typ == 'N':
        seg, y1 = _segmentos_s(b, z)
        if dy != y1: return _placa_interna(b, nome, dx, dy, z)
        for d in (2, 3, 1, -3, -4, -2):
            if dx + d in seg and dx + d + 1 in seg and (d > 0 or dx + d + 1 < dx):
                for q, x, y in quadros('placa_%s_h' % nome, dx + d, dy): T(x, y, z)['items'].append(P[q])
                return dx + d
    else:
        seg, x1 = _segmentos_e(b, z)
        if dx != x1: return None
        for d in (1, 2, -2, -3):
            if dy + d in seg and dy + d + 1 in seg and (d > 0 or dy + d + 1 < dy):
                for q, x, y in quadros('placa_%s_v' % nome, dx, dy + d): T(x, y, z)['items'].append(P[q])
                return dy + d
    return None


def _placa_interna(b, nome, dx, dy, z):
    """porta no pátio de entrada recortado: a parede da porta não é a última fachada."""
    for d in (1, 2, -2, -3):
        if all((key(dx + d + i - 1, dy, z), 'N') in estilo and key(dx + d + i, dy, z) not in doors for i in (0, 1)):
            for q, x, y in quadros('placa_%s_h' % nome, dx + d, dy): T(x, y, z)['items'].append(P[q])
            return dx + d
    return None


def toldo(b, cor, dx, dy, typ, larg=3):
    n = 0
    if typ == 'N':
        ini = dx - larg // 2
        q = [(k, x, y) for k, x, y in corrida('toldo_' + cor, 'h', ini, dy + 1, larg) if key(x, y, 7) in tiles and (x, y, 7) not in K.inside]
    else:
        ini = dy - larg // 2
        q = [(k, x, y) for k, x, y in corrida('toldo_' + cor, 'v', dx + 1, ini, larg) if key(x, y, 7) in tiles and (x, y, 7) not in K.inside]
    if len(q) == larg:
        for k, x, y in q: T(x, y, 7)['items'].append(P[k]); n += 1
    return n


def fachadas(L):
    """letreiro do que funciona no térreo, toldo na porta, lâminas nos andares, telões nas fachadas grandes."""
    n = dict(placas=0, toldos=0, laminas=0, teloes=0, grafites=0); nomes = {id(b): k for k, b in L.items()}; conta = {}
    for b in K.buildings:
        zn = b['zone'] or 'core'; i = conta.get(zn, 0); conta[zn] = i + 1; nome = nomes.get(id(b))
        if zn == 'matrix' or b.get('kind') in ('telhado_andavel', 'armazem', 'fabrica') and zn != 'porto':
            continue
        if not b['doors']: continue
        dx, dy, typ = b['doors'][0]
        if nome in LETREIRO: pl, tl = LETREIRO[nome]
        elif nome: pl, tl = None, None
        else:
            t = TEMAS.get(b.get('usos', {}).get(7)); pl, tl = (t.placa, t.toldo) if t else (None, None)
        if pl and placa(b, pl, dx, dy, typ) is not None: n['placas'] += 1
        if tl: n['toldos'] += bool(toldo(b, tl, dx, dy, typ))
        if zn in ('porto', 'core') : continue
        r = random.Random(semente(b['bbox'], 'fachada')); topo = b['z'] - b['floors'] + 1
        # telão: só em fachada sul larga, um a cada tantos prédios
        if zn in ('chiba', 'kabuki', 'chuva') and b['floors'] >= 3 and i % 4 == 1:
            for tel, w, al in (('telao_gueixa', 4, 2), ('telao_carpa', 4, 2), ('telao_lamen', 2, 2), ('telao_olho', 3, 1), ('telao_colonia', 5, 1))[(i // 4) % 5:]:
                va = [_vaga(b, 6 - k, 'S', w) for k in range(al)]
                if all(va) and va[0][0][0] == va[-1][0][0] and 6 - al + 1 >= topo:
                    for k in range(al):
                        for q, x, y in quadros('%s_%d_h' % (tel, k), va[k][0][0], va[k][1]): T(x, y, 6 - k)['items'].append(P[q])
                    n['teloes'] += 1; break
        # lâminas: letreiros verticais saindo da fachada, um por andar
        if zn in ('chiba', 'kabuki', 'chuva', 'murada') or (zn == 'mega' and i % 2):
            for face in ('S', 'E'):
                lam = (i * 5 + (face == 'E') * 3) % 12
                for z in range(6, max(topo - 1, 3), -1):
                    seg, f = (_segmentos_s if face == 'S' else _segmentos_e)(b, z)
                    if len(seg) < 4: break
                    c = seg[-2] if (i + (face == 'E')) % 2 else seg[1]
                    p = (c, f + 1) if face == 'S' else (f + 1, c)
                    if (r.random() < .8 or z == 6) and _livre_z(p[0], p[1], z):
                        T(p[0], p[1], z)['items'].append(P['lamina_%d_%s' % (lam, 'e' if face == 'S' else 's')]); n['laminas'] += 1
                    lam = (lam + 1) % 12
        # grafite nas faces de serviço (leste) do térreo
        if zn in ('murada', 'sprawl', 'kabuki', 'mega') and i % 2 == 0:
            va = _vaga(b, 7, 'E', 2)
            if va and typ != 'W':
                for q, x, y in quadros('grafite_%d_v' % (i // 2 % 4), va[1], va[0][0]): T(x, y, 7)['items'].append(P[q])
                n['grafites'] += 1
    return n


# ================================================================== vãos entre prédios: fios, lanternas, varais
SUSPENSO = {'chiba': ('lanternas', 'fios', 'lanternas', 'bandeirolas'), 'chuva': ('fios', 'lanternas', 'fios'), 'murada': ('varal', 'fios', 'varal', 'lanternas'), 'kabuki': ('bandeirolas', 'fios', 'lanternas'),
            'mega': ('varal', 'fios'), 'sprawl': ('fios', 'varal'), 'porto': ('fios',), 'core': ()}


def _parede_z(x, y, z):
    return (x, y, z) in K.inside or key(x, y, z) in edges


def suspensos(R, zona):
    """liga fachadas vizinhas de beco, de parede a parede (vão de 2 a 8): na altura do 1o andar um cordão a cada 4 tiles e, nos
    distritos apertados, outro nível no 2o andar. Na Cidade Murada o céu é de fios: um cordão a cada 2 tiles."""
    n = {'lanternas': 0, 'fios': 0, 'varal': 0, 'bandeirolas': 0}
    for z in (6, 5):
        usados = set()
        for (x, y, _) in sorted(k for k in K.inside if k[2] == z):
            for eixo, (dx, dy) in (('h', (1, 0)), ('v', (0, 1))):
                q = y if eixo == 'h' else x
                if q % 2 != (z == 6) or _parede_z(x + dx, y + dy, z):
                    continue
                m = 1
                while m <= 9 and not _parede_z(x + dx * m, y + dy * m, z): m += 1
                vao = [(x + dx * j, y + dy * j) for j in range(1, m)]
                if not 2 <= len(vao) <= 8 or any(p in usados or not _livre_z(p[0], p[1], z) or tiles.get(key(p[0], p[1], 7)) is None for p in vao):
                    continue
                if sum(p in R for p in vao) > 0 and len(vao) < 5: continue
                zn = zona(*vao[0]); L = SUSPENSO.get(zn, ())
                if not L or (z == 5 and zn not in ('murada', 'chiba', 'kabuki', 'chuva')) or (q % 4 != (1 if z == 6 else 2) and zn != 'murada'): continue
                k = L[((x if eixo == 'v' else y) // 4 + (x + y) // 7 + (z == 5)) % len(L)]
                if no_alto('%s-%s' % (k, eixo), vao[0][0], vao[0][1], len(vao), z):
                    n[k] += 1; usados.update(vao)
    return n


# ================================================================== becos e sobras
def becos(R, zona, reservado):
    """encostados na face de serviço (leste) dos prédios: caçamba, lixo, caixas. Só onde sobram 2 tiles de passagem."""
    n = 0
    for i, b in enumerate(K.buildings):
        zn = b['zone']
        if zn in ('matrix', 'core', None) or not b['doors']: continue
        seg, x1 = _segmentos_e(b, 7); opc = {'chiba': ('cacamba_e', 'trash', 'caixote'), 'chuva': ('trash', 'cacamba_e', 'planter'), 'murada': ('sacos', 'trash', 'caixote', 'tubos'), 'kabuki': ('cacamba_e', 'pneus', 'trash'),
                                             'mega': ('cacamba_e', 'trash_bin'), 'sprawl': ('pneus', 'tubos', 'trash', 'sacos'), 'porto': ('paletes', 'caixote', 'bobina', 'tubos')}[zn]
        for j, y in enumerate(seg):
            if y % 5 != (i % 5): continue
            k = opc[(i + j) % len(opc)]; q = quadros(k, x1 + 1, y)
            if any((x + d, c) in R or (x + d, c) in reservado for _, x, c in q for d in (0, 1, 2)): continue
            if all(K.free(x + d, c) and (x + d, c, 7) not in keep_clear and (x + d, c, 7) not in K.inside for _, x, c in q for d in (0, 1, 2)):
                for a, x, c in q: T(x, c, 7)['items'].append(P[a])
                n += 1
    return n


def bolsoes(R, W, zona, reservado):
    """sobras entre prédios viram pequenos lugares de encontro. 1a passada: encostados numa fachada (é onde uma máquina de
    refrigerante ou um carrinho param de verdade), com 2 quadros livres na frente; 2a: soltos, só onde há folga em toda a volta."""
    from salas import VIN, _pecas
    livre = set()
    for k, t in tiles.items():
        p = (k[0] - K.X0, k[1] - K.Y0)
        if (k[2] == 7 and t['ground'] is not None and not t['items'] and 1 <= p[0] < K.N - 2 and 1 <= p[1] < K.N - 2 and p not in R and p not in W and p not in reservado
                and (p[0], p[1], 7) not in K.inside and (p[0], p[1], 7) not in keep_clear and k not in edges and t['ground'] not in DESCE):
            livre.add(p)
    calcada = {(x + a, y + b) for x, y in R for a in range(-2, 3) for b in range(-2, 3)}                 # a calçada fica para quem anda
    usos, n, feito = {}, [0, 0], set()
    def tenta(x, y, solto, longe):
        L = BOLSOES.get(zona(x, y), ())
        for nome in sorted(L, key=lambda q: (len(usos.get(q, ())), L.index(q))):
            v = VIN[nome]
            if any(abs(x - a) + abs(y - c) < longe for a, c in usos.get(nome, ())): continue
            m = 2 if solto else 1
            area = [(x + a, y + c) for a in range(-m, v.w + m) for c in range(-m if solto else 0, v.h + 2)]
            base = [(x + a, y + c) for a in range(v.w) for c in range(v.h)]
            if not all(p in livre and p not in feito for p in area) or any(p in calcada for p in base): continue
            if not solto and not all((x + a, y - 1, 7) in K.inside and key(x + a, y - 1, 7) not in doors for a in range(v.w)): continue
            for k, a, c in _pecas(v.ops, CORES_RUA, x, y)[0]: T(a, c, 7)['items'].append(P[k])
            f = 5 if solto else 2
            feito.update((x + a, y + c) for a in range(-f, v.w + f) for c in range(-f, v.h + f)); usos.setdefault(nome, []).append((x, y)); n[solto] += 1
            return
    for longe in (LONGE, LONGE * 2 // 3):                                                                # 2a volta: repete mais perto, só no que ainda sobrou
        for solto in (0, 1):
            for (x, y) in sorted(livre, key=lambda p: (p[1] // 3, p[0])): tenta(x, y, solto, longe)
    return sum(n)


CORES_RUA = dict(sofa='preta', polt='verde', cama='azul', banq='verm', planta='planta_1', quadro='quadro_a', cad='cadeira_mad', arc='arcade_0')
