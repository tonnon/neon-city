"""cenas_lugares - o interior de cada lugar com nome, andar por andar. Coordenadas da sala (0,0 = canto noroeste do interior);
a linguagem das cenas está no salas.py. Regra: cada objeto está ali porque alguém o usa. As homenagens são de clima e de
cena (duas poltronas, a TV e as pílulas), sem nomes nem marcas protegidos."""
import random
import citykit as K
from citykit import PIDS as P, key, T
from salas import Sala, V, semente, variantes, vazio
from temas import TEMAS, pista

LUGARES = {}
LOCKER, DEPOT_ID, MAILBOX = K.LOCKER, K.DEPOT_ID, K.MAILBOX


def lugar(*nomes):
    def reg(fn):
        for n in nomes: LUGARES[n] = fn
        return fn
    return reg


def S(b, z, piso=None, parede=None):
    s = Sala(b, z)
    if piso: s.piso(piso)
    if parede: s.reveste(parede)
    return s


def usa(b, z, tema, s=None):
    """aplica um tema pronto ao andar (ou a um cômodo)."""
    s = s or Sala(b, z); TEMAS[tema](s, random.Random(semente(b['bbox'], z, tema))); b.setdefault('usos', {})[z] = tema
    return s


def usos(b, **andares):
    for z, t in andares.items(): usa(b, int(z[1:]), t)


# ---- vinhetas que só estes lugares usam
V('pilulas', 'C', 5, 3, 'tv_velha_s 2 0; poltrona_verm_e 0 2; mesa_pilulas 2 2; poltrona_verm_w 4 2')
V('plug', 'C', 1, 2, 'cadeira_plug_s 0 0')
V('casulo', 'C', 1, 2, 'casulo_s 0 0')
V('interrog', 'C', 4, 3, 'cad_esc_s 1 0; mesa_interrog_s 1 1; cadeira_n 1 2; cadeira_n 2 2')
V('vk', 'C', 2, 3, 'poltrona_preta_s 0 0; mesa_vk_s 0 1; poltrona_preta_n 0 2')
V('xadrez', 'C', 3, 1, 'poltrona_verm_e 0 0; mesa_xadrez 1 0; poltrona_verm_w 2 0')
V('cela', 'N', 2, 3, 'cama_cinza_s 0 0; vaso_sanitario_s 1 0')
V('estatuas', 'C', 1, 1, 'estatua_marmore 0 0')


# ================================================================== MATRIX
@lugar('O Construto')
def _(b):
    s = S(b, 7)                                   # o programa de carregamento: branco sem fim, duas poltronas, a TV, as pílulas e as armas
    s.cena('''arsenal_s 0 0 *6 1; arsenal_s 9 0 *6 1; arsenal_s 0 2 *5 1; arsenal_s 10 2 *5 1; telefone_fixo 7 0
              @pilulas 5 5; arsenal_s 0 10 *4 1; arsenal_s 10 10 *3 1''')
    s.npc('O Construto', 5, 7)
    s = S(b, 6, 'tatame', 'shoji')                # programa de luta: o dojo
    s.cena('''katanas-h 1 0 4; altar_s 6 0; katanas-h 9 0 4; boneco_madeira 1 3; boneco_madeira 1 7; saco_pancada 12 2; lanterna_pedra 0 12; lanterna_pedra 9 12
              bonsai 5 0; bonsai 8 0; biombo-h 3 10 3; <quadro_a 5''')
    a, c = S(b, 5, 'carpete_vinho', 'papel').divide('v', 8, porta=5)      # o quarto do hotel e, ao lado, a sala do equipamento
    a.cena('''estante_livros-h 0 0 2; lareira2_s 3 0; ^cortina 2; ^cortina 5; abajur 6 0; tapete_persa 3 2; poltrona_verm_e 2 3; mesa_pilulas 4 4; poltrona_verm_w 6 3
              <espelho_falso 4; <espelho_falso 5; telefone_fixo 0 8; sofa_verm_s 3 7; planta_1 7 11''')
    c.piso('metal').cena('racks-h 0 0 1; monitores-h 1 0 2; racks-h 3 0 1; cad_esc_n 1 1; cadeira_plug_s 1 3; cabos 0 3; cabos 2 3; monitor_vital_s 0 2')
    s = S(b, 4, 'metal', 'metal')                 # a sala do operador
    s.cena('''operador_s 4 1; racks-h 0 0 3; racks-h 8 0 4; cadeira_plug_s 1 4 *5 2; cabos 2 4 *4 2; cabos 2 5 *4 2; monitor_vital_s 0 4; caixa_ferramentas_s 0 9; exo 2 8; gerador 6 9''')
    return 4


@lugar('Saguao do Edificio')
def _(b):
    s = S(b, 7, 'granito')                        # colunas, raio-x, detector: ninguém entra armado
    s.cena('''coluna_lobby 3 1 *1,3 0 3; coluna_lobby 10 1 *1,3 0 3; balcao_recep-h 5 2 4; cad_esc_s 6 1; cad_esc_s 7 1; ^relogio 6; planta_1 0 0; planta_1 13 0
              balcao_recep-h 2 10 3; cad_esc_s 3 9; detector 6 10; mesa_raio_x_s 7 10; banco_led-v 0 3 5; banco_led-v 13 3 5; ^quadro_b 1; ^quadro_b 11''')
    usa(b, 6, 'escritorio')
    a, c = S(b, 5, 'concreto_escuro', 'metal').divide('v', 6, porta=8)    # interrogatório: "o que adianta um telefone se você não pode falar?"
    a.cena('^espelho_falso 1; ^espelho_falso 2; ^espelho_falso 3; ^espelho_falso 4; @interrog 1 2; abajur 0 0; arquivo-h 0 8 2')
    c.cena('monitores-h 0 0 4; cad_esc_n 1 1; cad_esc_n 2 1; mesa_pc_s 0 4; cad_esc_n 0 5; armario_metal-h 2 4 1')
    usa(b, 4, 'vigilancia')
    s = S(b, 3, 'carpete_cinza', 'claro')         # a sala do prisioneiro: soro, três cadeiras e a cidade na janela
    s.cena('cadeira_ripper_s 4 3; monitor_vital_s 3 3; bancada-h 5 3 1; cadeira_s 1 5; cadeira_s 2 5; cadeira_w 7 6; armario_med-h 0 0 3; ^cortina 5; ^cortina 7; ^quadro_b 4; planta_2 9 0; tv_velha_s 3 0')
    return 5


@lugar('Escritorio de Software')
def _(b):
    s = S(b, 7)
    s.cena('''@cubiculo 1 1 *4,2 3 3; balcao_recep-h 5 9 4; cad_esc_s 6 8; cad_esc_s 7 8; assento-h 1 12 3; planta_1 0 12; vending_ciano 13 0; ^relogio 6; ^cartaz_2 3; terminal 11 10; <quadro_b 9''')
    s = S(b, 6); s.cena('@cubiculo 0 1 *4,3 3 3; vending_rosa 12 0; ^relogio 5; planta_0 0 12; arquivo-h 4 11 4; telefone_fixo 10 11')
    usos(b, z5='diretoria', z4='servidores', z3='reunioes')
    return 5


@lugar('Toca do Coelho Branco')
def _(b):
    s = S(b, 7, 'carpete_vinho', 'escuro')        # o clube: siga o coelho até a pista
    s.cena('''caixa_som_s 4 0; mesa_dj_s 6 0; caixa_som_s 10 0; ^coelho_neon 2; ^coelho_neon 13; estante_bar-v 0 1 8; balcao_bar-v 2 2 6; banqueta_rosa 3 2 *1,6 0 1
              mastro 5 2; mastro 11 2; @cabine_e 14 1; @cabine_e 14 5; sofa_verm_s 1 11; mesa_neon 3 11; caixa_som_s 10 11; jukebox_s 12 11''')
    pista(s, 7, 6, 5, 4)
    s = S(b, 6, 'carpete_vinho', 'rosa')          # camarotes
    s.cena('''@estar 1 1; @estar 6 1; @estar 1 6; sinuca_s 7 7; estante_bar-h 10 0 4; ^cartaz_3 5; arcade_0_s 0 10; arcade_1_s 1 10; arcade_2_s 2 10; planta_1 0 0; caixa_som_s 9 0''')
    a, c = S(b, 5, 'madeira', 'tijolo').divide('v', 7, porta=9)           # o quarto 101: a tela acorda sozinha
    a.cena('''cama_cinza_s 0 0; criado_s 1 0; mesa_pc_s 3 0; monitores-h 4 0 2; racks-h 6 0 1; cad_esc_n 3 1; cabos 4 1; cabos 5 1; ^cartaz_0 2; estante_livros-v 0 4 3
              sacos 0 10; tv_velha_s 4 5; poltrona_verde_n 4 7; telefone_fixo 6 4; <coelho_neon 8''')
    c.piso('carpete_cinza').cena('^relogio 1; planta_2 0 0; geladeira_s 2 0; fogao_s 3 0; bancada-h 4 0 1; mesa_mad 2 3; cadeira_mad_e 1 3; cadeira_mad_w 3 3; sofa_azul_s 1 8')
    usa(b, 4, 'roupas')
    return 4


def _dejavu(b, i):
    """o mesmo prédio duas vezes: tudo idêntico, menos o gato (e o relógio)."""
    n = 0
    for z, txt in ((7, '''estante_livros-h 0 0 3; tv_velha_s 4 0; tapete_persa 1 3; poltrona_verde_e 0 4; mesa_xadrez 1 5; poltrona_verde_w 3 4; abajur 0 8; planta_1 5 5; <quadro_a 3'''),
                   (6, 'cama_cinza_s 0 0; criado_s 1 0; mesa_pc_s 3 0; cad_esc_n 3 1; guarda_roupa-h 0 4 2; ^quadro_b 2; <quadro_a 6'),
                   (5, 'geladeira_s 0 0; fogao_s 1 0; bancada-h 2 0 1; ^prat_temperos 1; mesa_mad 1 4; cadeira_mad_e 0 4')):
        s = Sala(b, z, var=variantes('dejavu')); s.piso('xadrez' if z != 6 else 'carpete_cinza'); s.reveste('papel'); s.cena(txt)
        s.poe('gato_preto2_%s' % 'ew'[i], (4, 2, 2)[7 - z], (6, 6, 6)[7 - z]); s.pend_n(('relogio', 'quadro_a')[i], 3, False); n += 1
    return n


lugar('Deja Vu 1')(lambda b: _dejavu(b, 0)); lugar('Deja Vu 2')(lambda b: _dejavu(b, 1))


@lugar('Restaurante do Merovingio')
def _(b):
    s = S(b, 7)                                   # a mesa do anfitrião no fundo, vinho dos dois lados, clientes na frente
    s.cena('''estante_bar-h 0 0 4; estante_bar-h 11 0 4; tapete_persa 5 1; tapete_persa 7 1; mesa_longa-h 5 2 5; trono_s 7 1; poltrona_verm_s 5 1; poltrona_verm_s 9 1; poltrona_verm_n 6 3; poltrona_verm_n 8 3
              ^quadro_a 6; ^quadro_a 8; coluna_lobby 4 2; coluna_lobby 10 2; @mesa4 0 5 *3,1 4 0; @mesa4 0 9; @mesa4 9 9; piano_s 12 2; banco_piano 12 4; planta_1 4 12; planta_1 8 12''')
    q, c = S(b, 6, 'carpete_vinho').quartos(4)    # reservados e o banheiro de mármore
    q[0].piso('azulejo').reveste('azulejo').cena('vaso_sanitario_s 0 0; pia_banheiro_s 1 0; pia_banheiro_s 2 0; ^espelho_falso 2')
    q[1].norte(['karaoke', 'jukebox']); c.cantos('planta_1', 'planta_1')
    if len(q) > 2: q[2].norte(['chefe2'])
    s = S(b, 5, 'madeira'); s.cena('''estante_livros-h 0 0 4; lareira2_s 5 0; ^quadro_a 5; estante_livros-h 8 0 4; tapete_persa 5 2; poltrona_verde_e 4 3; mesa_xadrez 6 3; poltrona_verde_w 8 3
              piano_s 1 6; banco_piano 1 8; <quadro_a 3; <quadro_b 7; estatua_marmore 11 3; sofa_verm_s 6 7; mesa_centro 6 8''')
    s = S(b, 4, 'pedra', 'tijolo'); s.norte(['estante_bar:4-12'], junto=True); s.fileiras('estante_bar', passo=3, y0=3, margem=1); s.cantos('caixote', 'caixote')      # adega
    return 4


@lugar('Estacao Limbo')
def _(b):
    for z in (7, 6, 5):                           # a estação entre os mundos: subir a escada leva à mesma estação
        s = S(b, z)
        for x in range(s.w): s.poe('trilho_h', x, 0, folga=True); s.poe('trilho_h', x, 1); s.poe('plataforma', x, 2)
        s.cena('coluna_lobby 2 4; coluna_lobby 6 4; coluna_lobby 10 4; assento-h 1 7 4; assento-h 7 7 4; vending_ciano 0 4; terminal %d 4; ^cartaz_0 2; ^relogio 5; ^cartaz_2 8; <cartaz_1 6' % (s.w - 2))
        s.pend_n('placa_metro', s.w - 4, False)
    return 3


@lugar('Corredor do Chaveiro')
def _(b):
    s = S(b, 7)                                   # a oficina: chaves em todas as paredes
    s.cena('''bancada_chaveiro_s 5 0; cad_esc_n 6 1; estante_pecas-h 9 0 3; cama_cinza_s 13 0; criado_s 12 0; mesa_mad 9 4; {cad}_e 8 4; caixa_ferramentas_s 10 4; cofre_s 2 5; bancada-v 0 6 4; banqueta_ciano 1 7
              tapete_redondo 4 7; motor 11 8; ^relogio 4''')
    for x in (0, 1, 2, 3, 5, 6, 7, 9, 10, 11): s.pend_n('chaves_parede', x)
    for y in range(0, 6): s.pend_w('chaves_parede', y)
    n = 1                                         # mil portas, cada uma dá em outro lugar
    mundos = [('grama', 'arvore 1 1; pedra_zen 0 4; pomba 2 4'), ('azulejo', 'banheira_s 0 0; pia_banheiro_s 0 2; planta_1 1 4'), ('carpete_vinho', 'cofre_s 0 0; tapete_persa 0 2; trono_s 1 2'),
              ('tatame', 'buda 1 0; puff 1 2; bonsai 0 0'), ('madeira', 'piano_s 0 0; banco_piano 0 2; abajur 2 0'), ('mxgrid', 'telefone_fixo 1 1; tv_velha_s 0 0'),
              ('concreto', 'moto_verm_s 0 1; caixa_ferramentas_s 0 3'), ('carpete_azul', 'tv_plana_s 0 0; sofa_creme_n 0 2; planta_0 2 0')]
    for z in (6, 5):
        r = S(b, z).quartos(3)
        for i, q in enumerate(r[0] if r else ()):
            g, txt = mundos[(i + (6 - z) * 3) % len(mundos)]; q.piso(g); q.cena(txt)
        if r: r[1].decora(['relogio', 'chaves_parede'], 2); n += 1
    s = S(b, 4); s.cena('cofre_s 1 0; estante_livros-h 4 0 4; ^relogio 9; mesa_pc_s 8 0; cad_esc_n 8 1; planta_1 0 0; sofa_preta_s 2 6; mesa_centro 2 7; tapete_redondo 5 5'); s.decora(['chaves_parede'], 2)
    return n + 1


@lugar('Sala do Arquiteto')
def _(b):
    s = S(b, 7)                                   # todas as escolhas, em todas as telas
    s.cena('monitores-h 0 0 15; monitores-v 0 1 10; monitores-h 2 3 3; monitores-h 10 3 3; poltrona_creme_s 7 5; monitores-h 3 6 2; monitores-h 10 6 2; planta_1 2 11; planta_1 12 11')
    s = S(b, 6); s.norte(['racks:6-14'], junto=True); s.fileiras('racks', passo=3, y0=3, margem=2); s.cantos('terminal')
    s = S(b, 5); s.cena('coluna_luz 3 2; coluna_luz 9 2; coluna_luz 3 7; coluna_luz 9 7; mesa_holo 6 4; holo_globo 6 1; ^quadro_b 2; ^quadro_b 10')     # a Fonte
    s = S(b, 4); s.cena('monitores-h 0 0 12; monitores-v 0 1 8; mesa_chefe_s 5 4; cad_esc_s 5 3; cadeira_n 5 5; cadeira_n 6 5; bonsai 8 3')
    return 4


@lugar('Cozinha da Oraculo')
def _(b):
    a, c = S(b, 7, 'azulejo').divide('h', 6, porta=4)        # cozinha ao fundo, sala de espera dos escolhidos na frente
    a.cena('''geladeira_s 1 0; fogao_s 2 0; bancada-h 3 0 4; ^prat_temperos 3; ^prat_temperos 5; biscoitos 4 0; mesa_mad 3 3; cadeira_mad_e 2 3; cadeira_mad_w 4 3; planta_0 0 0; ^relogio 8; ^cortina 10
              ^cortina 11; estante_livros-h 9 0 1; mesa_centro 11 2; poltrona_creme_e 10 2; poltrona_creme_w 12 2; planta_1 14 0; <quadro_a 2''')
    a.npc('Cozinha da Oraculo', 3, 1)
    c.piso('madeira').reveste('papel').cena('''tv_velha_s 1 0; estante_livros-h 8 0 3; bonecos_s 11 0; tapete_persa 1 2; puff 1 2; puff 3 2; colher 2 3; mesa_centro 2 2; sofa_creme_n 1 4; planta_2 0 0; abajur 0 6
              tapete_persa 9 2; sofa_azul_s 9 2; poltrona_creme_w 12 3; ^quadro_b 3; ^quadro_a 9; <quadro_b 3''')
    usa(b, 6, 'apto')
    for z in (5, 4):
        r = S(b, z, 'madeira').quartos(5)
        for i, q in enumerate(r[0] if r else ()): TEMAS[('kitnet', 'apto_tatame', 'apto_musico')[(i + z) % 3]](q, q.r)
        if r: r[1].cantos('planta_1')
    return 4


@lugar('Backdoors')
def _(b):
    s = Sala(b, 7)                                # o saguão branco antes do labirinto: um porteiro, cadeiras e portas iguais
    s.cena('''balcao_recep-h 7 3 4; cad_esc_s 8 2; telefone_fixo 11 3; assento-h 0 7 3; assento-h 0 9 3; planta_1 0 0; planta_1 12 0; planta_1 0 12; planta_1 12 12; detector 6 9; cofre_s 10 7; estatua_marmore 2 2; estatua_marmore 10 10; tapete_redondo 5 5
              gato_preto2_e 9 12; abajur 3 9''')
    return 0


@lugar('Usina de Capsulas')
def _(b):
    s = S(b, 7)                                   # o deserto do real: gente cultivada em fileiras
    s.cena('casulo_s 0 0 *7,3 2 3; casulo_s 8 9 *2 2; casulo_s 0 9 *2 2; cabos 1 0 *6,3 2 3; cabos 1 1 *6,3 2 3; tubos 4 9; gerador 5 9; monitor_vital_s 0 12')
    s = S(b, 6); s.cena('casulo_s 0 0 *6 2; casulo_s 0 3 *1,4 0 2; cabos 1 0 *5 2; cabos 1 1 *5 2; tubos 12 0; gerador 0 12; monitor_vital_s 12 2; console_s 3 11; cad_esc_n 3 12; racks-h 5 11 4')
    s = S(b, 5, 'metal', 'metal'); s.cena('sentinela_s 5 4; monitores-h 1 0 4; cad_esc_n 2 1; racks-h 7 0 4; tanque_bio 1 4; tanque_bio 1 7; casulo_s 9 3; casulo_s 3 9; cabos 2 5; cabos 8 5; gerador 0 11')
    return 3


@lugar('Doca do Nabucodonosor')
def _(b):
    s = S(b, 7)                                   # o hangar: as armaduras, as ferramentas e a escotilha da nave
    s.cena('exo 5 1 *3 2; bancada-h 5 4 3; caixa_ferramentas_s 8 4; motor 10 4; gerador 0 5; caixote 0 7; caixa_carga 1 7; tubos 0 0; paletes 7 7; bobina 8 7; ^chaves_parede 6; ^cartaz_1 9; <chaves_parede 3; barrier_amarelo 0 1; barrier_amarelo 4 1')
    usa(b, 6, 'republica')
    n = dict(levels={8: dict(inner={(x, y) for x in range(79, 97) for y in range(75, 88)}, walls=set())}, bbox=(78, 74, 97, 88), name='A nave', inner_st='i_metal')
    s = Sala(n, 8)                                # o convés: operador, cadeiras de conexão, rancho e o que sobrou de um sentinela
    s.cena('''operador_s 8 0; racks-h 5 0 3; racks-h 11 0 3; cadeira_plug_s 6 3 *4 2; cabos 7 3 *3 2; cabos 7 4 *3 2; monitor_vital_s 14 3; console_s 15 0; console_s 17 0; cad_esc_n 15 1; cad_esc_n 17 1
              mesa_longa-h 1 9 4; assento-h 1 10 4; geladeira_s 0 7; bancada-h 1 7 2; sentinela_s 13 9; caixa_ferramentas_s 12 9; exo 16 6; beliche_s 7 8; beliche_s 9 8; armario_metal-h 8 8 1; tubos 0 0; gerador 17 11''')
    return 3


@lugar('Chateau do Merovingio')
def _(b):
    s = S(b, 7)                                   # o salão da escadaria: estátuas, armaduras e as armas que saem da parede
    s.cena('''armadura 1 0; armadura 4 0; armadura 9 0; armadura 12 0; ^armas_antigas 2; ^armas_antigas 3; ^armas_antigas 10; ^armas_antigas 11; lareira2_s 6 0; ^quadro_a 6; tapete_persa 6 2 *1,4 0 2
              estatua_marmore 2 3; estatua_lanca 11 3; estatua_marmore 2 7; estatua_lanca 11 7; mesa_chefe_s 0 4; poltrona_verm_e 0 6; poltrona_verm_w 13 5; planta_1 0 13; planta_1 8 13; <quadro_a 9; <armas_antigas 2''')
    s = S(b, 6); s.cena('estatua_marmore 0 0; estatua_lanca 12 0; ^quadro_a 3; ^quadro_b 6; ^quadro_a 9; armadura 5 0; armadura 7 0; <armas_antigas 3; <armas_antigas 9; planta_1 0 12; poltrona_verm_s 6 12')
    s = S(b, 5); s.cena('estante_livros-h 0 0 5; estante_livros-h 7 0 5; estatua_marmore 5 0; ^quadro_a 6; <quadro_b 2; <quadro_a 8; abajur 0 11; poltrona_verde_e 1 11; mesa_centro 2 11; planta_1 6 11')
    return 3


# ================================================================== NÚCLEO
@lugar('Torre Tessier')
def _(b):
    s = S(b, 7)                                   # o saguão atravessa o prédio (eixo x = 15..17): recepção a leste, espera a oeste
    s.cena('''coluna_lobby 3 3 *3,2 5 5; coluna_lobby 19 3 *3,2 5 5; catraca_s 15 10 *3 1; mesa_holo 9 5; tapete_persa 8 4; tapete_persa 8 6; nichos-h 21 0 7; balcao_recep-h 21 2 6; cad_esc_s 22 1; cad_esc_s 24 1
              aquario-h 1 0 6; ^quadro_b 9; ^quadro_a 12; ^relogio 19; @estar 4 10; @estar 9 10; planta_1 0 0; planta_1 14 0; planta_1 18 0; planta_1 32 0; @estar 20 5; @estar 25 5; robo_cobrador_s 21 10
              canteiro-h 25 12 4; terminal 19 13; terminal 13 13; caixa_eletronico_s 30 0; caixa_eletronico_s 31 0; banco_led-v 0 2 6''')
    s = S(b, 6, 'carpete_cinza')                  # analistas, corredor de vidro e a sala de treinamento
    s.cena('@cubiculo 13 1 *5,3 3 3; arquivo-h 10 0 3; ^relogio 11; geladeira_s 29 0; bancada-h 30 0 1; vending_ciano 31 0; @reuniao 1 7; tv_plana_s 2 0; planta_1 0 0; planta_1 5 0; assento-h 1 3 4; racks-h 13 10 6; planta_2 21 10; @estar 23 10; ^quadro_b 25; ^cartaz_2 17; <quadro_a 8')
    s = S(b, 5, 'carpete_vinho', 'madeira')       # a diretoria e a demonstração que deu errado: "você tem vinte segundos"
    s.cena('mesa_reuniao-h 2 3 9; cad_esc_s 2 2 *9 1; cad_esc_n 2 4 *9 1; cad_esc_e 1 3; robo_cobrador_s 13 2; tv_plana_s 5 0; ^quadro_b 2; ^quadro_a 9; estante_bar-h 12 0 3; bonsai 15 0; planta_1 0 0; planta_1 3 7; planta_1 13 7')
    s = S(b, 4, 'grade', 'metal')                 # o núcleo da inteligência: a cabeça que fala
    s.norte(['racks:5-8', 'racks:4-8']); s.cena('mesa_holo 7 3; holo_globo 6 3; holo_globo 9 3; racks-h 1 3 4; racks-h 1 6 4; racks-h 11 6 3; cabos 6 4; cabos 7 5; cabos 8 5; cabos 9 4; console_s 12 2; cad_esc_n 12 3')
    s = S(b, 3, 'madeira', 'madeira')               # a vila da família: biblioteca, criogenia
    s.cena('estante_livros-h 0 0 7; casulo_s 9 0; casulo_s 11 0; casulo_s 13 0; monitor_vital_s 10 0; monitor_vital_s 12 0; tapete_persa 2 2; poltrona_verde_e 1 3; mesa_xadrez 3 3; poltrona_verde_w 5 3; piano_s 8 4; banco_piano 8 6; ^quadro_a 8; bonsai 0 6; coruja 6 5')
    s = S(b, 2, 'carpete_vinho', 'madeira')       # a cobertura
    s.cena('katanas-h 1 0 3; ^quadro_a 6; mesa_chefe_s 6 2; trono_s 6 1; cadeira_n 6 3; cadeira_n 7 3; bonsai 4 0; bonsai 9 0; estante_bar-h 11 0 4; @estar 12 2; coruja 4 2; armadura 0 0; armadura 16 0; <quadro_a 2')
    return 6


@lugar('Banco de Dados Central')
def _(b):
    s = S(b, 7)
    L = (LOCKER, DEPOT_ID)
    def arm(x, y):                                # armário do depot: de cada ponto livre se alcança um
        p = (s.x0 + x, s.y0 + y)
        assert p in s.pts and p not in s.ocup and (p[0], p[1], 7) not in K.keep_clear, ('depot', x, y)
        T(p[0], p[1], 7)['items'].append(L); s.ocup.add(p)
    for y in range(1, 15):
        arm(0, y)
    for x in (3, 4, 7, 8):
        for y in range(2, 6): arm(x, y)
        for y in range(9, 13): arm(x, y)
    for (x, y) in ((11, 1), (11, 2)): arm(x, y)
    T(s.x0 + 12, s.y0 + 10, 7)['items'].append(MAILBOX); s.ocup.add((s.x0 + 12, s.y0 + 10)); T(s.x0 + 5, s.y0 + 13, 7)['items'].append(MAILBOX); s.ocup.add((s.x0 + 5, s.y0 + 13))
    s.cena('racks-h 0 0 10; holo_globo 6 7; terminal 11 10; ^relogio 11; planta_1 12 0'); s.reserva |= s.pts
    usa(b, 6, 'servidores'); s = S(b, 5, 'grade', 'metal'); s.norte(['racks:5-11'], junto=True); s.cena('gelo_net_s 2 3; gelo_net_s 5 3; monitor_vital_s 3 3; monitor_vital_s 6 3; cabos 2 5; cabos 5 5; racks-v 0 3 6; console_s 4 8; cad_esc_n 4 9')
    usos(b, z4='vigilancia', z3='escritorio')
    return 5


@lugar('Banco Orbital')
def _(b):
    s = S(b, 7)                                   # cofres atrás do balcão, fila com corda, caixas eletrônicos
    s.cena('cofres-h 0 0 9; balcao_recep-h 1 2 8; cad_esc_s 3 1; cad_esc_s 7 1; corda-h 2 5 6; corda-h 1 7 6; caixa_eletronico_s 10 0; caixa_eletronico_s 11 0; planta_1 12 0; ^relogio 9; assento-v 0 5 3; planta_1 0 9; terminal 9 9; holo_globo 9 6')
    s.npc('Banco Orbital', 5, 1)
    s = S(b, 6, 'carpete_vinho', 'madeira'); r = s.quartos(4)              # gerentes
    for q in (r[0] if r else ()): q.norte(['chefe2']); q.decora(['quadro_b'], 2)
    s = S(b, 5, 'metal', 'metal'); s.norte(['cofres:4-11'], junto=True); s.fileiras('cofres', passo=3, y0=3, margem=1); s.cantos('caixa_carga')      # a caixa-forte
    usa(b, 4, 'diretoria')
    return 4


@lugar('Hotel Sense/Net')
def _(b):
    s = S(b, 7); s.cena('nichos-h 0 0 5; balcao_recep-h 0 2 4; cad_esc_s 2 1; piano_s 7 0; banco_piano 7 2; ^quadro_a 6; planta_1 5 0; planta_1 10 0; tapete_persa 1 4; sofa_creme_s 1 4; mesa_centro 1 5; poltrona_creme_w 3 5; aquario-h 5 5 3')
    usos(b, z6='andar_hotel', z5='andar_hotel', z4='apto')
    return 4


@lugar('Estacao Central do Metro')
def _(b):
    s = S(b, 7)                                   # bilheteria, catracas e a descida para a plataforma
    s.cena('grade-v 5 0 3; catraca_s 2 3; catraca_s 3 3; catraca_s 4 3; nichos-h 7 0 4; balcao_recep-h 7 2 4; cad_esc_s 9 1; assento-h 1 7 4; vending_ciano 0 6; vending_rosa 0 7; terminal 8 7; ^relogio 6; ^placa_metro 2; <cartaz_0 4; planta_1 11 0; trash_bin 9 7')
    s.npc('Bilheteria Central', 8, 1)
    s = S(b, 6, 'metal', 'escuro'); s.cena('monitores-h 0 0 9; cad_esc_n 2 1; cad_esc_n 5 1; mesa_holo 3 3; racks-h 0 6 4; armario_metal-v 0 1 3; ^relogio 9; planta_2 10 0; cad_esc_e 2 4; cad_esc_w 5 4')      # controle das linhas
    return 2


@lugar('Corretora de Dados Kirin')
def _(b):
    s = S(b, 7)                                   # o pregão: um telão de cotações e duas ilhas de corretores
    s.cena('monitores-h 0 0 13; mesa_holo 6 2; @cubiculo 0 5 *2,2 3 3; @cubiculo 8 5 *2,1 3 3; holo_globo 3 2; holo_globo 10 2; sofa_preta_s 8 9; mesa_centro 8 10; planta_1 0 12; terminal 3 12; <relogio 3; <quadro_b 8')
    usos(b, z6='servidores', z5='reunioes', z4='estudio_net', z3='escritorio', z2='diretoria')
    return 6


@lugar('Fliperama do Flin')
def _(b):
    s = S(b, 7)                                   # máquinas em ilhas, garra na entrada e a última partida ainda acesa
    s.cena('arcade_0_s 0 0; arcade_1_s 1 0; arcade_2_s 2 0; arcade_3_s 3 0; garra_s 5 0; garra_s 6 0; arcade_0_s 8 0; arcade_2_s 9 0; arcade_1_s 10 0; arcade_3_s 11 0; ^placa_jogos 5; @ilha_arcade 1 3; @ilha_arcade 9 3; caixa_eletronico_s 12 0; vending_rosa 0 6; jukebox_s 4 5')
    s = S(b, 6, 'carpete_vinho', 'madeira')       # o apartamento em cima da loja: sofá, sinuca e uma foto antiga
    s.cena('estante_livros-h 0 0 2; tv_plana_s 3 0; estante_som_s 5 0; tapete_persa 3 1; sofa_verm_n 3 3; mesa_centro 4 2; estante_bar-h 7 0 3; arcade_1_s 11 0; sinuca_s 7 3; ^quadro_a 6; planta_1 6 0')
    s = S(b, 5, 'mxgrid', 'escuro')               # a sala secreta: o laser, o terminal e a grade que respira
    s.cena('racks-h 0 0 3; console_s 4 0; cad_esc_n 4 1; racks-h 5 0 2; monitores-h 7 0 3; mesa_holo 6 2; cabos 5 2; cabos 4 2; cabos 5 3; coluna_luz 1 2; tv_velha_s 3 0')
    return 3


# ================================================================== CHIBA
@lugar('Ono-Sanda Decks')
def _(b):
    s = S(b, 7)
    s.cena('estante_loja-h 0 0 6; balcao_loja-h 0 2 5; cad_esc_s 1 1; estante_pecas-v 0 4 4; @mostra_deck 9 1 *2 3; antena_int 14 0; racks-h 11 5 2; terminal 3 7; ^cartaz_0 9; ^cartaz_3 12; console_s 9 5; cad_esc_n 9 6')
    s.npc('Ono-Sanda Decks', 3, 1)
    usos(b, z6='oficina_andar', z5='servidores', z4='estudio_net', z3='apto')
    return 5


@lugar('Clinica Clandestina do Dr. Waje')
def _(b):
    s = S(b, 7)                                   # sem placa, sem perguntas
    s.cena('armario_med-h 0 0 3; membros-h 3 0 4; monitor_vital_s 1 3; cadeira_ripper_s 2 3; bancada-h 3 3 1; banqueta_ciano 3 4; gavetas_frias-v 0 4 4; ^ar_parede 7; assento-h 9 5 4; mesa_centro 10 7; vending_ciano 13 5; terminal 8 8; planta_2 7 0; <relogio 2')
    s.npc('Clinica Clandestina', 2, 2)
    s = S(b, 6); s.cena('maca_paciente_s 0 0; monitor_vital_s 1 0; maca_s 3 0; monitor_vital_s 4 0; biombo-h 0 3 2; maca_paciente_s 9 5; monitor_vital_s 10 5; cadeira_s 11 5; ^ar_parede 5; armario_med-h 0 6 2; pia_banheiro_s 6 0')
    s = S(b, 5); s.cena('tanque_bio 0 0; tanque_bio 2 0; tanque_bio 0 3; armario_med-h 4 0 2; mesa_olhos_s 8 5; banqueta_ciano 8 6; armario_med-h 10 5 2; ^ar_parede 3')
    usa(b, 4, 'kitnet')
    return 4


@lugar('Hotel-Capsula Ceu de TV')
def _(b):
    s = S(b, 7)                                   # recepção, armários, banho e as primeiras cápsulas
    s.cena('''nichos-h 7 0 6; balcao_recep-h 7 2 5; cad_esc_s 8 1; armario_metal-v 0 0 8; banco_led-v 2 2 5; chuveiro_s 1 0; chuveiro_s 2 0; chuveiro_s 3 0; pia_banheiro_s 4 0; biombo-v 5 0 3; capsulas_hotel-h 14 0 6; capsulas_hotel-h 14 3 6; capsulas_hotel-h 14 6 6
              vending_ciano 0 10; vending_rosa 0 11; vending_amarelo 0 12; sofa_preta_s 4 9; mesa_centro 4 10; sofa_preta_n 4 11; tv_velha_s 6 8; ^relogio 13; planta_1 13 0; planta_1 12 13; terminal 14 10; totem 8 6; sofa_azul_s 9 6; mesa_centro 9 7; poltrona_creme_w 11 7; armario_metal-h 13 9 4; telefone_fixo 7 9''')
    s.npc('Hotel-Capsula', 9, 1)
    usos(b, z6='andar_capsulas', z5='andar_capsulas', z4='andar_capsulas', z3='banho_publico', z2='karaoke')
    return 6


@lugar('Bar Chatsu')
def _(b):
    s = S(b, 7)                                   # o balcão comprido, o braço mecânico do barman, a mesa do fundo
    s.cena('''estante_bar-h 1 0 11; balcao_bar-h 1 2 10; banqueta_{banq} 1 3 *10 1; @cabine 0 6; @neon2 4 6; @neon2 10 6; sinuca_s 12 4; arcade_1_s 13 0; arcade_3_s 14 0; jukebox_s 15 0; caixa_som_s 0 0; membros-h 12 0 1; ^cartaz_1 13; ^cartaz_3 15; <cartaz_0 4''')
    s.npc('Bar Chatsu', 5, 1)
    usos(b, z6='cassino', z5='andar_hotel', z4='apto_musico')
    return 4


# ================================================================== CHUVA
@lugar('Piramide Tyrus')
def _(b):
    s = S(b, 7, 'granito')                        # o salão dourado: a coruja, o teste de empatia e as criações em exposição
    s.cena('''coluna_lobby 7 3 *2,4 4 4; coluna_lobby 17 3 *2,4 4 4; coruja 14 1; estatua_marmore 11 0; estatua_marmore 17 0; tapete_persa 13 3 *1,6 0 2; @vk 13 4; ^quadro_a 14; aquario-h 0 0 6; ^quadro_b 8; ^quadro_b 20; aquario-h 23 0 6
              tanque_bio 0 7 *1,3 0 3; tanque_bio 3 7 *1,3 0 3; bonecos_s 5 7; @estar 24 4; @estar 24 9; nichos-h 18 0 4; bonsai 12 0; bonsai 16 0; balcao_recep-h 19 14 5; cad_esc_s 21 13; planta_1 12 16; planta_1 16 16; unicornio 14 9; planta_1 0 16''')
    s = S(b, 6, 'azulejo_verde', 'azulejo')       # genética: olhos, pele, memória
    s.cena('''mesa_olhos_s 5 0; mesa_olhos_s 8 0; armario_med-h 11 0 5; bancada-h 17 0 5; tanque_bio 6 4 *5 3; tanque_bio 6 7 *5 3; @cirurgia 20 4; @cirurgia 20 8; ^ar_parede 23; gavetas_frias-h 6 10 6; armario_med-v 3 1 4; banqueta_ciano 18 1; banqueta_ciano 20 1; planta_1 24 0; racks-h 14 10 5''')
    s = S(b, 5, 'metal', 'metal')                 # os modelos desligados
    s.norte(['cabide_androides:4-10', 'gavetas_frias:4-9']); s.fileiras('cabide_androides', passo=3, y0=3, margem=2); s.cantos('terminal', 'monitor_vital_s')
    s = S(b, 4, 'madeira', 'papel'); s.norte(['arquivo:4-8', 'estante_livros:4-8']); s.cena('mesa_reuniao-h 2 5 4; cad_esc_s 2 4 *4 1; cad_esc_n 2 6 *4 1; mesa_pc_s 10 3; cad_esc_n 10 4; coruja 8 4; planta_1 0 7')
    s = S(b, 3, 'carpete_vinho', 'papel')         # o quarto do criador: velas, xadrez, a última jogada
    s.cena('criado_s 4 0; cama_casal_s 5 0; abajur 7 0; ^quadro_a 5; @xadrez 6 4; estante_livros-h 8 0 3; coruja 11 0; abajur 5 4; abajur 9 4; tapete_persa 6 3')
    s = S(b, 2, 'granito', 'papel'); s.cena('mesa_chefe_s 3 1; poltrona_preta_s 3 0; cadeira_n 3 2; coruja 6 0; bonsai 1 0; ^quadro_a 4')
    return 6


@lugar('Delegacia dos Cacadores')
def _(b):
    s = S(b, 7)                                   # balcão, mesas dos detetives, o mural do caso e a gaiola dos detidos
    s.cena('''balcao_recep-h 0 6 6; cad_esc_s 2 5; cad_esc_s 4 5; assento-h 5 9 2; ^quadro_caso 1; ^quadro_caso 2; ^quadro_caso 3; mesa_pc_s 1 1; cad_esc_n 1 2; mesa_pc_s 4 1; cad_esc_n 4 2; arquivo-h 6 0 6; ^relogio 13; @cubiculo 10 1 *2,2 4 4
              vending_ciano 17 0; vending_amarelo 16 0; arquivo-h 14 0 2; terminal 0 9; grade-h 9 11 4; grade-h 14 11 1; cama_cinza_e 8 14; cama_cinza_e 8 16; vaso_sanitario_s 11 13; telefone_fixo 8 8; planta_2 13 0; <cartaz_2 3''')
    s.npc('Delegacia dos Cacadores', 3, 5)
    s = S(b, 6); s.cena('@reuniao 2 2; ^quadro_caso 1; ^quadro_caso 3; ^quadro_caso 4; ^quadro_caso 6; tv_plana_s 11 0; armas_parede-h 13 0 3; @cubiculo 10 4 *2,1 3 3; arquivo-v 0 1 5; planta_1 9 0; armario_metal-h 9 11 4; saco_pancada 14 11')
    s = S(b, 5, 'azulejo', 'claro'); s.cena('@vk 3 2; ^espelho_falso 3; ^espelho_falso 4; @interrog 10 2; ^espelho_falso 11; ^espelho_falso 12; monitores-h 7 0 2; cad_esc_n 7 1; monitor_vital_s 1 3; guarda_chuva 0 0; unicornio 6 0; coluna_luz 9 9')
    s = S(b, 4, 'concreto_escuro', 'metal'); r = s.parte(0, 0, 14, 7).quartos(3, hall=1)     # celas
    for q in (r[0] if r else ()): q.norte(['cela']); q.decora(['cartaz_0'], 9)
    return 4


@lugar('Bar do Taffy')
def _(b):
    s = S(b, 7)                                   # o palco da serpente, mesas em volta, balcão ao fundo
    s.cena('''estante_bar-h 0 0 8; balcao_bar-h 0 2 7; banqueta_{banq} 0 3 *7 1; caixa_som_s 10 0; mastro 12 1; mastro 14 1; caixa_som_s 16 0; aquario-h 11 0 5; ^cartaz_3 9; @mesa4 10 4; @mesa4 14 3; @neon2 4 6; @cabine_e 16 7 ; @neon2 8 9; @neon2 12 9
              jukebox_s 17 0; planta_1 7 12; arcade_2_s 8 12; <cartaz_1 5''')
    pista(s, 5, 2, 11, 2)
    s = S(b, 6, 'madeira_clara', 'rosa')          # camarim: espelho, chuveiro, lantejoulas
    s.cena('pia_banheiro_s 0 0; pia_banheiro_s 1 0; ^espelho_falso 0; ^espelho_falso 1; chuveiro_s 3 0; chuveiro_s 4 0; biombo-v 5 0 3; guarda_roupa-h 7 0 3; manequim_0 11 0; manequim_1 12 0; @arara 8 3 *2,2 4 2; sofa_verm_s 1 4; mesa_centro 1 5; aquario-h 13 0 2; bonecos_s 9 8; abajur 8 8; sofa_creme_s 11 8; mesa_centro 11 9; ^cartaz_3 11')
    s = S(b, 5); s.cena('@chefe 6 0; cofre_s 1 0; estante_bar-h 11 0 4; ^quadro_a 3; @cartas 1 3; planta_1 0 0; sofa_verm_s 9 6; mesa_centro 9 7; <cartaz_1 3')
    return 3


# ================================================================== CIDADE MURADA / KABUKI
@lugar('Secao 6')
def _(b):
    s = S(b, 7)                                   # a garagem dos tanques que pensam
    s.cena('tanque_pensante_s 0 1; tanque_pensante_s 7 1; racks-h 4 0 3; caixa_ferramentas_s 0 5; motor 1 5; terminal 9 5; armario_metal-v 0 6 3; ^relogio 1; ^cartaz_2 8')
    s = S(b, 6, 'metal', 'escuro'); s.cena('monitores-h 0 0 7; mesa_holo 3 3; cad_esc_e 2 3; cad_esc_e 2 4; cad_esc_w 5 3; cad_esc_w 5 4; cad_esc_n 3 5; racks-h 7 0 3; ^quadro_caso 8; arquivo-h 0 7 3')
    s = S(b, 5, 'azulejo', 'claro'); s.cena('casulo_s 1 1; casulo_s 3 1; monitor_vital_s 2 1; cabide_androides-h 5 0 3; bancada-h 0 5 2; membros-h 0 0 1; cabos 2 2; armario_med-h 3 5 2')
    s = S(b, 4, 'metal', 'metal'); s.cena('armas_parede-h 0 0 4; arsenal_s 5 0; arsenal_s 6 0; exo 0 3; balcao_metal-h 3 2 3; manequim_1 3 5')
    usa(b, 3, 'diretoria')
    return 5


@lugar('Bar Pos-Vida')
def _(b):
    s = S(b, 7)                                   # um necrotério que virou bar: gavetas na parede, balcão no centro, lendas nas mesas
    s.cena('''gavetas_frias-h 0 0 9; mesa_dj_s 10 0; caixa_som_s 9 0; caixa_som_s 13 0; gavetas_frias-h 14 0 9; balcao_bar-h 8 6 7; balcao_bar-v 8 7 2; balcao_bar-h 8 9 6; estante_bar-h 10 7 3; banqueta_ciano 8 5 *7 1; banqueta_ciano 8 10 *6 1; banqueta_ciano 7 6 *1,4 0 1
              @cabine 0 2; @cabine 0 6; @cabine 0 10; @cabine_e 21 2; @cabine_e 21 6; @neon2 3 3; @neon2 3 7; @neon2 3 11; maca_s 17 3; maca_s 17 7; banqueta_rosa 16 3; banqueta_rosa 18 3; banqueta_rosa 16 7; banqueta_rosa 18 7
              jukebox_s 20 11; sofa_verm_s 15 12; mesa_centro 15 13; planta_2 9 15; planta_2 13 15; sinuca_s 5 14''')
    pista(s, 7, 2, 8, 2); s.npc('Bar Pos-Vida', 11, 8)
    r = S(b, 6, 'carpete_vinho', 'tijolo').parte(6, 0, 21, 8).quartos(4)     # os escritórios dos agenciadores, um em cada porta
    for i, q in enumerate(r[0] if r else ()): q.norte([('chefe2', 'gelo', 'karaoke', 'chefe2')[i % 4], 'mesa_pc']); q.decora(['cartaz_%d' % (i % 4)], 3)
    s = Sala(b, 6); s.cena('''sofa_preta_s 0 6; mesa_centro 0 7; sofa_preta_n 0 8; caixa_eletronico_s 0 11; caixa_eletronico_s 1 11; planta_2 0 14; sinuca_s 4 11; @cartas 7 10; @cartas 11 10; estante_bar-h 15 9 3; balcao_bar-h 15 11 3; banqueta_verm 15 12 *3 1
              gavetas_frias-h 0 0 4; <cartaz_1 3; <cartaz_2 10''')
    usos(b, z5='cassino', z4='andar_hotel')
    return 4


@lugar('Clinica do Doc Vik')
def _(b):
    a, c = S(b, 7).divide('h', 7, porta=3)        # na frente a loja de incensos e tarô; atrás dela, a cadeira do ripper
    a.piso('azulejo_verde').cena('''monitores-h 4 0 4; armario_med-h 0 0 3; membros-h 9 0 3; monitor_vital_s 4 3; cadeira_ripper_s 5 3; bancada-h 6 3 1; banqueta_ciano 6 4; cad_esc_n 5 1; saco_pancada 11 3; halteres_s 12 5; tv_velha_s 8 0; <cartaz_1 3; bancada-v 0 3 2; ^relogio 9''')
    a.npc('Clinica do Doc Vik', 5, 2)
    c.cena('estante_livros-h 0 0 2; altar_s 5 0; santuario_s 4 0; santuario_s 7 0; estante_loja-h 9 0 3; @tarot 1 3; balcao_loja-h 8 4 3; cad_esc_s 9 3; bonsai 8 0; coruja 0 7; buda 11 4; ^cortina 9; <cortina 2; <cortina 3')
    s = S(b, 6, 'azulejo', 'azulejo'); s.norte(['leito_p', 'leito', 'leito', 'leito_p']); s.cena('biombo-h 0 5 3; biombo-h 6 5 3; maca_s 1 7; monitor_vital_s 2 7; armario_med-v 0 9 4; assento-h 4 12 3; planta_1 3 14')
    usos(b, z5='apto', z4='apto_tatame')
    return 4


@lugar('Couraca Neon')
def _(b):
    s = S(b, 7)
    s.cena('armas_parede-h 0 0 5; armadura 6 0; armadura 8 0; exo 10 0; balcao_metal-h 0 2 5; manequim_1 1 6 *3,3 3 3; arsenal_s 10 3; arsenal_s 10 5; ^cartaz_1 7; ^cartaz_2 9; <armas_antigas 4; <armas_antigas 8; biombo-h 0 14 2; halteres_s 8 14')
    s.npc('Couraca Neon', 2, 1)
    s = S(b, 6, 'concreto_escuro', 'tijolo'); s.norte(['oficina', 'solda', 'estante_pecas:2-4']); s.cena('exo 2 4; exo 5 4; bancada-h 1 7 3; caixa_ferramentas_s 4 7; membros-h 0 10 3; gerador 0 14; tubos 1 14; manequim_1 6 10')
    s = S(b, 5, 'concreto', 'metal'); s.cena('manequim_1 1 1; manequim_1 4 1; manequim_1 7 1; corda-h 0 9 4; balcao_metal-h 0 11 4; armas_parede-v 0 3 4; caixa_carga 8 5; ^cartaz_0 2; ^cartaz_0 5')      # o estande de tiro
    usos(b, z4='deposito', z3='diretoria')
    return 5


@lugar('Oficina dos Nomades')
def _(b):
    s = S(b, 7)
    s.cena('caixa_ferramentas_s 0 0; bancada-h 1 0 3; motor 4 0; estante_pecas-h 6 0 5; elevador_carro_s 1 3; elevador_carro_s 1 7; pneus 0 6; pneus 5 3; moto_verm_s 6 3; gerador 0 10; balcao_metal-h 6 7 3; ^chaves_parede 1; ^chaves_parede 2; ^cartaz_1 8; <chaves_parede 4; <cartaz_2 8; tubos 5 0')
    s.npc('Oficina dos Nomades', 7, 6)
    usos(b, z6='armas', z5='republica')
    return 3


@lugar('Arena Pacifica')
def _(b):
    s = S(b, 7)                                   # o ringue no centro do vão, arquibancada nos quatro lados
    x0, y0, x1, y1 = 6, 4, 13, 11                 # cordas (entrada pelo canto do desafiante, ao sul)
    s.parte(x0, y0, x1, y1).piso('tatame')
    s.cena('corner_ringue 6 4; corner_ringue 13 4; corner_ringue 6 11; corner_ringue 13 11; corda-h 7 4 6; corda-h 7 11 2; corda-h 11 11 2; corda-v 6 5 6; corda-v 13 5 6; pista_1 9 7; pista_1 10 8')
    s.cena('''igreja-h 5 0 10; igreja-h 5 2 10; igreja-h 5 13 4; igreja-h 11 13 4; igreja-h 5 15 4; igreja-h 11 15 4; banco_led-v 4 4 8; banco_led-v 2 4 8; banco_led-v 15 4 8; banco_led-v 17 4 8; caixa_som_s 0 0; caixa_som_s 19 0
              tv_plana_s 2 0; tv_plana_s 16 0; caixa_eletronico_s 0 12; caixa_eletronico_s 0 13; estante_bar-h 8 19 5; balcao_bar-h 8 21 4; banqueta_verm 8 22 *4 1; jukebox_s 19 18; sinuca_s 14 20; sofa_rua_s 9 24; ^cartaz_1 6; ^cartaz_3 12''')
    s = S(b, 6); s.cena('banco_led-v 1 3 7; banco_led-h 4 0 9; assento-v 17 3 7; caixa_eletronico_s 0 0; vending_amarelo 18 0; caixa_som_s 15 0; igreja-h 5 14 9; estante_bar-h 8 18 5; balcao_bar-h 8 20 4; sinuca_s 9 22; <cartaz_0 4; <cartaz_1 8')
    s = S(b, 5); s.cena('banco_led-v 0 2 8; halteres_s 0 11; halteres_s 1 11; saco_pancada 3 11; boneco_madeira 1 13; saco_pancada 3 13; esteira_corrida_s 6 14; esteira_corrida_s 8 14; esteira_corrida_s 10 14; cadeira_ripper_s 14 14; monitor_vital_s 13 14; bancada-h 15 14 1; armario_med-h 15 17 1; armario_metal-h 7 18 5; banco_led-h 7 20 4; chuveiro_s 13 18; chuveiro_s 14 18; igreja-h 4 0 10; ^cartaz_1 3; ^cartaz_0 7')      # academia e enfermaria
    usa(b, 4, 'cassino')
    return 4


# ================================================================== MEGABLOCOS
AP = ('apto_musico', 'kitnet', 'estudio_net', 'apto_tatame', 'kitnet', 'atelier', 'republica')


@lugar('Megabloco H-11')
def _(b):
    lojas = ('lavanderia', 'mercadinho', 'lamen', 'jogos', 'roupas', 'farmacia', 'penhor')
    n = 0
    for z in (7, 6, 5, 4, 3, 2):
        s = S(b, z, 'concreto'); k = 7 - z
        nb = s.parte(0, 0, -1, 10 - k)                                      # o corpo norte: corredor com uma porta por apartamento
        r = nb.quartos(6, hall=2)
        for i, q in enumerate(r[0] if r else ()):
            TEMAS[lojas[i % 7] if z == 7 else AP[(i * 3 + z) % 7]](q, q.r)
        if r: r[1].cantos('planta_1', 'vending_ciano')
        for lado, (xa, xb) in enumerate(((0, 10 - k), (-11, -1))):           # alas: áreas comuns que mudam a cada andar
            a = s.parte(xa, 12 - k, xb, -1)
            t = (('karaoke', 'mercadinho'), ('escritorio', 'academia'), ('templo', 'republica'), ('hidroponia', 'oficina_andar'), ('casa_cha', 'academia'), ('diretoria', 'vigilancia'))[k][lado]
            TEMAS[t](a, a.r)
        n += 1
    b.setdefault('usos', {}).update({7: 'galeria', 6: 'apartamentos', 5: 'apartamentos', 4: 'apartamentos', 3: 'apartamentos', 2: 'gangue'})
    return n


@lugar('Bloco das Ameixeiras')
def _(b):
    lojas = ('mercadinho', 'lamen', 'farmacia', 'roupas', 'lavanderia', 'jogos')
    n = 0
    for z in (7, 6, 5, 4, 3):
        s = S(b, z, 'concreto'); k = 7 - z
        r = s.parte(0, 0, -1, 7 - (k + 1) // 2 + 1).quartos(6, corredor=1, hall=1)
        for i, q in enumerate(r[0] if r else ()):
            TEMAS[lojas[(i + k) % 6] if z == 7 else AP[(i * 2 + z) % 7]](q, q.r)
        if z == 7:                                                         # o fundo do átrio: praça interna com brinquedos e feira
            s.cena('''escorregador_s 9 12; balanco_s 14 12; canteiro-h 9 16 3; canteiro-h 16 16 3; fonte_carpas 12 17; bench 10 20; bench 17 20; vending_ciano 0 12; vending_rosa 0 13; vending_amarelo 0 14; caixa_eletronico_s 0 17
              banca_s 2 11; banca_s 2 15; banca_s 2 18; caixote 6 11; sacos 6 15; @mesa4 2 21; @mesa4 2 25; @mesa4 6 25; @mesa4 10 25; sinuca_s 20 25; sinuca_s 24 21; arcade_0_s 21 11; arcade_1_s 22 11; arcade_2_s 23 11; arcade_3_s 24 11
              ramen_cart 23 16; banqueta_verm 22 17; banqueta_verm 23 17; banqueta_verm 24 17; sofa_rua_s 25 24; totem 21 19; cerejeira 9 22; cerejeira 19 22; planta_1 0 28; planta_1 0 10; bonsai 6 18''')
        else:
            y0 = 10 - k // 2
            for j, (ya, yb) in enumerate(((y0, y0 + 6), (y0 + 8, y0 + 14))):       # dois apartamentos por ala, porta para a galeria
                q = s.comodo(0, ya, 5, yb, 'E', yb - 1)
                if q: TEMAS[AP[(k * 2 + j) % 7]](q, q.r)
            s.cena('banco_led-h 9 -2 6; planta_1 8 -2; planta_1 16 -2; cerca_viva-v -2 11 5; vending_ciano -1 9; bench 1 -2')
        n += 1
    s = S(b, 2, 'carpete_vinho', 'escuro')        # a cobertura de quem manda no bloco
    s.cena('''monitores-h 1 0 7; cad_esc_n 3 1; mesa_chefe_s 11 3; trono_s 11 2; cadeira_n 11 4; cadeira_n 12 4; armas_parede-h 15 0 6; @estar 4 5; @estar 16 5; sinuca_s 4 11; @cartas 8 10; @cartas 13 10; estante_bar-v 0 3 8; balcao_bar-v 2 4 6; banqueta_verm 3 5 *1,4 0 1
              gelo_net_s 18 11; monitor_vital_s 19 11; racks-h 20 11 3; cofre_s 22 3; planta_1 0 0; planta_1 24 0; mesa_dj_s 10 16; caixa_som_s 9 16; caixa_som_s 13 16; sofa_verm_n 4 21; sofa_verm_n 7 21; sofa_verm_n 14 21; ^quadro_a 11; ^cartaz_1 13; exo 6 23; exo 20 20; tanque_golfinho_s 18 16; aquario-v 24 7 5; coruja 14 3''')
    pista(s, 7, 3, 8, 17)
    q = s.comodo(0, 13, 5, 19, 'E', 16)            # o quarto do chefe
    if q: q.piso('madeira').reveste('madeira').cena('criado_s 0 0; cama_casal_s 1 0; abajur 3 0; guarda_roupa-h 4 0 2; ^quadro_a 1; tapete_persa 1 3; poltrona_verm_n 2 5; tv_velha_s 0 5')
    b.setdefault('usos', {}).update({7: 'atrio', 2: 'cobertura'})
    return n + 1


# ================================================================== SPRAWL E PORTO
@lugar('Escritorio do Rato')
def _(b):
    s = S(b, 7); s.cena('cofre_s 0 0; ^cartaz_1 3; estante_pecas-v 0 1 6; bancada-h 5 4 2; balcao_metal-h 2 5 2; motor 7 4; sacos 3 8; sofa_rua_s 4 7; tv_velha_s 2 2; caixa_ferramentas_s 9 4')
    s = S(b, 6, 'madeira', 'metal'); s.cena('cama_cinza_s 0 0; criado_s 1 0; mesa_pc_s 0 4; cad_esc_n 0 5; monitores-h 5 4 2; racks-h 7 4 2; sacos 4 7; ^cartaz_0 2')
    return 2


@lugar('Estacao Sprawl do Metro')
def _(b):
    s = S(b, 7); s.cena('nichos-h 0 0 1; assento-v 0 4 4; catraca_s 1 5; catraca_s 2 5; catraca_s 3 5; grade-v 4 1 4; balcao_recep-h 8 7 3; estante_loja-h 8 5 3; vending_ciano 0 10; vending_amarelo 1 10; terminal 5 10; ^cartaz_1 1; ^relogio 3; <cartaz_0 9')
    s.npc('Estacao Sprawl do Metro', 9, 6)
    s = S(b, 6, 'metal', 'metal'); s.norte(['vigia', 'solteiro', 'mesa_pc']); s.oeste(['armario_metal:2-3', 'estante_pecas:1-2']); s.centro('jantar2', maxn=1)
    return 2


def _armazem(b, cena7, *cima):
    s = S(b, 7); s.norte(['porta_palete:3-20'], junto=True); s.cena(cena7)
    for z, t in zip((6, 5), cima): usa(b, z, t)
    return 1 + len(cima)


lugar('Armazem 1')(lambda b: _armazem(b, 'moto_verm_s 8 3; caixa_ferramentas_s 6 3; motor 12 3; porta_palete-h 0 3 5; caixa_carga 14 3; caixote 15 3; caixote 15 4; empilhadeira_s 2 5; paletes 13 6; bobina 5 6; pneus 6 6; sofa_rua_s 14 6', 'escritorio_doca', 'republica'))
lugar('Armazem 2')(lambda b: _armazem(b, 'tanque_golfinho_s 5 4; racks-h 2 4 2; console_s 9 4; cad_esc_n 9 5; cabos 4 5; cabos 8 5; porta_palete-h 0 8 5; porta_palete-h 0 11 4; sofa_rua_n 8 9; fogueira_tambor 10 9; antena_int 12 4; tv_velha_s 10 7', 'estudio_net', 'deposito'))
lugar('Armazem 3')(lambda b: _armazem(b, 'cabide_androides-h 0 3 4; cadeira_ripper_s 6 3; monitor_vital_s 5 3; bancada-h 7 3 1; membros-h 0 6 3; gavetas_frias-h 5 6 4; caixote 0 9; caixa_carga 1 9; tanque_bio 4 9; tanque_bio 7 9; empilhadeira_s 0 12', 'laboratorio', 'camara_fria'))
lugar('Armazem 4')(lambda b: _armazem(b, 'arsenal_s 0 2; caixa_carga 2 2; caixote 3 2; armas_parede-v 0 3 2; mesa_mad 5 2; cadeira_w 6 2', 'escritorio_doca', 'vigilancia'))
lugar('Armazem 5')(lambda b: _armazem(b, 'peixe_gelo-h 1 3 5; caixa_peixe 7 3; caixa_peixe 8 3; peixe_gelo-h 1 6 4; empilhadeira_s 9 5; paletes 10 2; gerador 0 7', 'camara_fria', 'escritorio_doca'))


@lugar('Doca 7')
def _(b):
    s = S(b, 7)                                   # triagem de carga: esteiras, empilhadeira, balança
    s.cena('porta_palete-h 0 0 15; esteira-h 1 3 11; caixa_carga 13 3; esteira-h 1 7 11; caixote 0 3; caixote 0 7; terminal 13 8; empilhadeira_s 2 10; empilhadeira_s 10 10; paletes 0 10; paletes 0 12; bobina 1 12; caixa_carga 4 12; caixote 5 12; sacos 9 12; <relogio 5; <cartaz_2 9')
    usos(b, z6='escritorio_doca', z5='vigilancia')
    return 3


@lugar('Fabrica de Androides')
def _(b):
    s = S(b, 7)                                   # a linha: membros, montagem, banho, cabide
    s.cena('membros-h 0 0 4; cabide_androides-h 5 0 6; esteira-h 0 3 9; bancada-h 0 5 2; exo 3 5; bancada-h 5 5 2; exo 8 5; esteira-h 0 8 9; casulo_s 1 10; casulo_s 3 10; monitor_vital_s 2 10; tanque_bio 7 11; tanque_bio 9 11; terminal 11 6; ^ar_parede 4')
    s = S(b, 6, 'azulejo', 'claro'); s.cena('@vk 2 2; ^espelho_falso 2; ^espelho_falso 3; mesa_olhos_s 6 0; armario_med-h 8 0 2; @cirurgia 5 4; monitores-h 0 7 3; cad_esc_n 1 8; bonecos_s 5 9; ^relogio 5')
    s = S(b, 5, 'metal', 'metal'); s.norte(['cabide_androides:4-10'], junto=True); s.fileiras('cabide_androides', passo=3, y0=3, margem=1); s.cantos('terminal')
    return 3


@lugar('Farol da Baia')
def _(b):
    for z, p_, w_, txt in ((7, 'madeira', 'madeira', 'cabeco 0 0; bobina 1 0; armario_metal-h 2 0 1; ^relogio 3; caixa_peixe 0 4; <quadro_b 2'), (6, 'azulejo', 'azulejo', 'geladeira_s 0 0; fogao_s 1 0; bancada-h 2 0 1; ^prat_temperos 1; mesa_mad 2 3; cadeira_mad_n 2 4'),
                           (5, 'madeira', 'papel', 'cama_azul_s 1 0; criado_s 2 0; guarda_roupa-h 3 0 1; ^quadro_b 2'), (4, 'madeira', 'madeira', 'estante_livros-h 0 0 4; poltrona_verde_n 2 2; abajur 3 2; tapete_redondo 2 2'),
                           (3, 'metal', 'metal', 'racks-h 1 0 2; console_s 3 0; cad_esc_n 3 1; antena_int 4 0; ^relogio 2'), (2, 'madeira', 'claro', 'bancada-h 1 0 2; ^cartaz_2 1; telefone_fixo 3 0; poltrona_preta_s 2 3')):
        S(b, z, p_, w_).cena(txt)
    Sala(b, 7).npc('Farol da Baia', 2, 2)
    return 6
