"""temas - vinhetas (conjuntos com função) e temas (o uso de um andar): moradia, trabalho, lazer, comércio.
Um tema recebe a Sala e a mobilia; o que vai em cada distrito está em USOS. As cenas dos lugares com nome ficam no cenas.py."""
from salas import V, Sala
from citykit import PIDS as P, key, doors

# ================================================================== vinhetas
# ---- casa
V('coz4', 'N', 4, 2, 'geladeira_s 0 0; fogao_s 1 0; bancada-h 2 0 2; ^prat_temperos 2')
V('coz3', 'N', 3, 2, 'geladeira_s 0 0; fogao_s 1 0; bancada-h 2 0 1; ^prat_temperos 1')
V('coz2', 'N', 2, 2, 'geladeira_s 0 0; fogao_s 1 0; ^prat_temperos 1')
V('casal', 'N', 4, 3, 'criado_s 0 0; cama_casal_s 1 0; abajur 3 0; ^{quadro} 1')
V('casal3', 'N', 3, 3, 'criado_s 0 0; cama_casal_s 1 0; ^{quadro} 1')
V('solteiro', 'N', 2, 3, 'cama_{cama}_s 0 0; criado_s 1 0')
V('beliches', 'N', 3, 3, 'beliche_s 0 0; armario_metal-h 1 0 1; beliche_s 2 0')
V('beliche', 'N', 2, 3, 'beliche_s 0 0; armario_metal-h 1 0 1')
V('roupeiro', 'N', 2, 2, 'guarda_roupa-h 0 0 2')
V('mesa_pc', 'N', 1, 2, 'mesa_pc_s 0 0; cad_esc_n 0 1')
V('canto_pc', 'N', 2, 2, 'mesa_pc_s 0 0; cad_esc_n 0 1; {planta} 1 0')
V('tv_sala', 'N', 3, 4, 'tv_plana_s 0 0; estante_som_s 2 0; tapete_persa 0 1; mesa_centro 1 2; sofa_{sofa}_n 0 3; abajur 2 3')
V('tv_sala2', 'N', 3, 3, 'tv_plana_s 0 0; {planta} 2 0; tapete_redondo 0 1; sofa_{sofa}_n 0 2')
V('tv_velha', 'N', 2, 3, 'tv_velha_s 0 0; estante_som_s 1 0; poltrona_{polt}_n 0 2')
V('tv_oeste', 'W', 4, 2, 'tv_plana_e 0 0; tapete_redondo 1 0; sofa_{sofa}_w 3 0')
V('jantar', 'C', 3, 3, 'mesa_mad 1 1; {cad}_s 1 0; {cad}_n 1 2; {cad}_e 0 1; {cad}_w 2 1')
V('jantar2', 'C', 3, 1, 'mesa_mad 1 0; {cad}_e 0 0; {cad}_w 2 0')
V('estar', 'C', 3, 3, 'tapete_persa 0 0; sofa_{sofa}_s 0 0; mesa_centro 0 1; sofa_{sofa}_n 0 2; poltrona_{polt}_w 2 1')
V('tatame_cha', 'C', 3, 3, 'mesa_centro 1 1; puff 1 0; puff 1 2; puff 0 1; puff 2 1')
V('leitura', 'N', 3, 2, 'estante_livros-h 0 0 3; poltrona_{polt}_s 0 1; abajur 2 1')
V('piano', 'N', 3, 3, 'piano_s 0 0; banco_piano 0 2; estante_som_s 2 0')
V('banho', 'N', 3, 2, 'vaso_sanitario_s 0 0; pia_banheiro_s 1 0; chuveiro_s 2 0')
V('banho2', 'N', 2, 2, 'vaso_sanitario_s 0 0; pia_banheiro_s 1 0')
V('chuveiro', 'N', 1, 2, 'chuveiro_s 0 0')
V('pia', 'N', 1, 2, 'pia_banheiro_s 0 0')
V('lareira', 'N', 4, 4, 'planta_1 0 0; lareira2_s 1 0; planta_1 3 0; tapete_persa 0 1; poltrona_{polt}_e 0 2; mesa_centro 1 3; poltrona_{polt}_w 3 2; ^quadro_a 1')
# ---- trabalho e tecnologia
V('cubiculo', 'C', 2, 2, 'mesa_pc_s 0 0; arquivo-h 1 0 1; cad_esc_n 0 1')
V('chefe', 'N', 4, 4, 'estante_livros-h 0 0 4; cad_esc_s 1 1; mesa_chefe_s 1 2; cadeira_n 1 3; cadeira_n 2 3')
V('chefe2', 'N', 3, 3, 'cad_esc_s 0 0; {planta} 2 0; mesa_chefe_s 0 1; cadeira_n 0 2; ^{quadro} 0')
V('reuniao', 'C', 6, 3, 'mesa_reuniao-h 1 1 4; cad_esc_s 1 0; cad_esc_s 2 0; cad_esc_s 3 0; cad_esc_s 4 0; cad_esc_n 1 2; cad_esc_n 2 2; cad_esc_n 3 2; cad_esc_n 4 2; cad_esc_e 0 1; cad_esc_w 5 1')
V('reuniao4', 'C', 4, 3, 'mesa_reuniao-h 1 1 2; cad_esc_s 1 0; cad_esc_s 2 0; cad_esc_n 1 2; cad_esc_n 2 2; cad_esc_e 0 1; cad_esc_w 3 1')
V('copa', 'N', 3, 2, 'geladeira_s 0 0; bancada-h 1 0 1; vending_ciano 2 0')
V('net5', 'N', 5, 2, 'racks-h 0 0 1; console_s 1 0; monitores-h 2 0 2; racks-h 4 0 1; cad_esc_n 1 1; cabos 2 1; cabos 3 1')
V('net3', 'N', 3, 2, 'racks-h 0 0 1; console_s 1 0; racks-h 2 0 1; cad_esc_n 1 1; cabos 0 1; cabos 2 1')
V('gelo', 'N', 3, 3, 'monitor_vital_s 0 0; gelo_net_s 1 0; racks-h 2 0 1; cabos 0 1; cabos 2 1')
V('vigia', 'N', 4, 2, 'monitores-h 0 0 4; cad_esc_n 1 1; cad_esc_n 2 1')
V('cirurgia', 'C', 3, 3, 'monitor_vital_s 0 0; cadeira_ripper_s 1 0; bancada-h 2 0 1; banqueta_ciano 2 1')
V('leito', 'N', 2, 3, 'maca_s 0 0; monitor_vital_s 1 0')
V('leito_p', 'N', 2, 3, 'maca_paciente_s 0 0; monitor_vital_s 1 0')
V('analise', 'N', 4, 2, 'bancada-h 0 0 2; armario_med-h 2 0 2; banqueta_ciano 0 1')
V('olhos', 'N', 3, 2, 'mesa_olhos_s 0 0; armario_med-h 2 0 1; banqueta_ciano 0 1')
V('tanque', 'C', 1, 1, 'tanque_bio 0 0')
V('oficina', 'N', 4, 2, 'caixa_ferramentas_s 0 0; bancada-h 1 0 2; motor 3 0; ^chaves_parede 1')
V('solda', 'N', 3, 2, 'bancada-h 0 0 2; caixa_ferramentas_s 2 0; banqueta_ciano 0 1; ^chaves_parede 0')
# ---- lazer e salão
V('mesa4', 'C', 3, 3, 'mesa_rest 1 1; cadeira_s 1 0; cadeira_n 1 2; cadeira_e 0 1; cadeira_w 2 1')
V('mesa2', 'C', 3, 1, 'mesa_rest 1 0; cadeira_e 0 0; cadeira_w 2 0')
V('neon2', 'C', 3, 1, 'mesa_neon 1 0; banqueta_{banq} 0 0; banqueta_{banq} 2 0')
V('cabine', 'W', 2, 3, 'sofa_{sofa}_s 0 0; mesa_neon 0 1; sofa_{sofa}_n 0 2')
V('cabine_e', 'E', 2, 3, 'sofa_{sofa}_s 0 0; mesa_neon 1 1; sofa_{sofa}_n 0 2')
V('sinuca', 'C', 2, 1, 'sinuca_s 0 0')
V('cartas', 'C', 3, 3, 'mesa_cartas 1 1; cadeira_s 1 0; cadeira_n 1 2; cadeira_e 0 1; cadeira_w 2 1')
V('arcades4', 'N', 4, 2, 'arcade_0_s 0 0; arcade_1_s 1 0; arcade_2_s 2 0; arcade_3_s 3 0')
V('arcades2', 'N', 2, 2, 'arcade_2_s 0 0; arcade_3_s 1 0')
V('ilha_arcade', 'C', 2, 3, 'arcade_0_w 0 0; arcade_1_e 1 0; arcade_2_w 0 1; arcade_3_e 1 1; arcade_1_w 0 2; arcade_0_e 1 2')
V('garra', 'N', 1, 2, 'garra_s 0 0')
V('jukebox', 'N', 1, 2, 'jukebox_s 0 0')
V('palco', 'N', 5, 2, 'caixa_som_s 0 0; mesa_dj_s 1 0; caixa_som_s 4 0')
V('palquinho', 'N', 3, 2, 'mesa_dj_s 0 0')
V('pesos', 'N', 3, 2, 'halteres_s 0 0; halteres_s 1 0; saco_pancada 2 0')
V('corrida', 'N', 1, 3, 'esteira_corrida_s 0 0')
V('altar', 'N', 4, 3, 'santuario_s 0 0; altar_s 1 0; santuario_s 3 0; puff 1 2; puff 2 2')
V('buda', 'N', 3, 3, 'lanterna_pedra 0 0; buda 1 0; lanterna_pedra 2 0; puff 1 2')
V('karaoke', 'N', 3, 3, 'tv_plana_s 0 0; caixa_som_s 2 0; sofa_{sofa}_n 0 2')
# ---- comércio e carga
V('manequim_a', 'C', 1, 1, 'manequim_0 0 0')
V('manequim_b', 'C', 1, 1, 'manequim_1 0 0')
V('arara', 'C', 2, 1, 'arara_s 0 0')
V('provador', 'N', 2, 2, 'biombo-h 0 0 2; ^cortina 0; ^cortina 1')
V('caixa_el', 'N', 1, 2, 'caixa_eletronico_s 0 0')
V('lavar', 'N', 1, 2, 'lava_roupa_s 0 0')
V('banheira', 'C', 2, 1, 'banheira_s 0 0')
V('banheira_n', 'N', 2, 2, 'banheira_s 0 0')
V('carga', 'C', 2, 2, 'caixa_carga 0 0; caixote 1 0; sacos 0 1; caixote 1 1')
V('caixotes', 'C', 2, 1, 'caixote 0 0; caixa_carga 1 0')
V('empilha', 'C', 2, 1, 'empilhadeira_s 0 0')
V('elev_carro', 'C', 3, 2, 'elevador_carro_s 0 0')
V('costura', 'N', 3, 2, 'mesa_mad 0 0; manequim_0 1 0; manequim_1 2 0; {cad}_n 0 1')
V('caixa', 'E', 2, 2, 'balcao_loja-v 0 0 2')

# ================================================================== temas
TEMAS = {}


# o que completa uma sala que ficou vazia (plantas em L, andares grandes), por tipo de uso
EXTRA = {'casa': (['mesa_pc', 'estante_livros:1-3', 'tv_velha', 'roupeiro'], ['estante_livros:1-3'], ['estar', 'tatame_cha', 'treino', 'jantar2', 'sinuca']),
         'trabalho': (['mesa_pc', 'arquivo:1-4', 'canto_pc', 'mesa_pc'], ['arquivo:1-3', 'estante_livros:1-3'], ['estar', 'reuniao4', 'ilha_arquivo', 'cubiculo', 'jantar2']),
         'loja': (['estante_loja:2-5'], ['estante_loja:2-4'], ['ilha_loja', 'caixotes', 'ilha_loja']),
         'lazer': (['arcades2', 'jukebox', 'caixa_el'], ['assento:2-3'], ['mesa4', 'sinuca', 'neon2', 'mesa4']),
         'oficina': (['estante_pecas:2-5', 'solda'], ['estante_pecas:2-4'], ['carga', 'bancada_ilha', 'caixotes', 'carga'])}
V('treino', 'C', 3, 2, 'halteres_s 0 0; saco_pancada 2 0; tapete_redondo 0 0')
V('ilha_arquivo', 'C', 3, 1, 'arquivo-h 0 0 3')
V('bancada_ilha', 'C', 3, 2, 'bancada-h 0 0 3; banqueta_ciano 1 1')
V('ilha_loja', 'C', 3, 1, 'estante_loja-h 0 0 3')
V('espera_roupa', 'C', 3, 2, 'arara_s 0 0; banqueta_ciano 0 1; banqueta_ciano 1 1; sacos 2 0')


class Tema:
    def __init__(s, nome, fn, piso, parede, placa, toldo, cat):
        s.nome, s.fn, s.piso, s.parede, s.placa, s.toldo, s.cat = nome, fn, piso, parede, placa, toldo, cat

    def __call__(s, sala, r):
        if s.piso: sala.piso(s.piso if isinstance(s.piso, str) else r.choice(s.piso))
        if s.parede: sala.reveste(s.parede if isinstance(s.parede, str) else r.choice(s.parede))
        s.fn(sala, r)
        if s.cat and len({p for p in sala.pts if key(p[0], p[1], sala.z) in doors}) == 0: sala.completa(*EXTRA[s.cat])


def tema(nome, piso=None, parede=None, placa=None, toldo=None, cat='loja'):
    def reg(fn):
        TEMAS[nome] = Tema(nome, fn, piso, parede, placa, toldo, cat); return fn
    return reg


# ---- moradia
def quarto(s, r):
    s.norte([r.choice(('casal', 'casal3')) if s.w >= 4 else 'solteiro', 'solteiro', 'roupeiro', 'canto_pc', 'guarda_roupa:1-2'][:4])
    s.oeste(['estante_livros:1-3']); s.decora(['{quadro}', 'cartaz_1'], 4)


def sala_estar(s, r):
    s.norte(['coz4', 'coz3', 'coz2'][0 if s.w >= 6 else 1 if s.w >= 4 else 2:][:1] + (['tv_sala2'] if s.w >= 7 else []))
    if not s.oeste(['tv_oeste']): s.centro('estar', maxn=1)
    s.centro('jantar', maxn=1) or s.centro('jantar2', maxn=1); s.cantos('{planta}', 'abajur'); s.decora(['quadro_b', 'relogio', 'cartaz_2'], 4)


@tema('apto', piso=('madeira', 'madeira_clara', 'carpete_cinza'), parede=('papel', 'claro', 'madeira'), cat='casa')
def _(s, r):
    d = s.w >= 9 and s.h >= 5 and s.divide('v', list(range(4, s.w - 4)), porta=-2)
    if not d:
        return kitnet(s, r)
    d[0].piso(r.choice(('carpete_azul', 'carpete_vinho', 'carpete_cinza'))); quarto(d[0], r); sala_estar(d[1], r)


@tema('kitnet', piso=('madeira', 'carpete_cinza', 'azulejo'), parede=('papel', 'azulejo', 'rosa'), cat='casa')
def kitnet(s, r):
    s.norte(['solteiro', 'coz3' if s.w >= 6 else 'coz2', 'mesa_pc']); s.oeste(['tv_oeste', 'estante_livros:1-2'] if s.w >= 6 else ['estante_livros:1-2'])
    s.centro('jantar2', maxn=1); s.cantos('{planta}', 'sacos'); s.decora(['cartaz_0', 'cartaz_3', 'relogio'], 4)


@tema('republica', piso='concreto', parede=('metal', 'tijolo'), cat='casa')
def _(s, r):
    s.norte(['beliches', 'beliche', 'beliches', 'beliche']); s.sul(['armario_metal:2-4'] if s.h >= 7 else []); s.centro('jantar', maxn=1) or s.centro('jantar2', maxn=2); s.decora(['cartaz_0', 'cartaz_1', 'cartaz_2'], 4)


@tema('apto_tatame', piso='tatame', parede='shoji', cat='casa')
def _(s, r):
    s.norte(['buda' if r.random() < .5 else 'solteiro', 'guarda_roupa:1-2', 'coz2']); s.centro('tatame_cha', maxn=1); s.cantos('bonsai', 'abajur'); s.oeste(['katanas:2-2'])


@tema('apto_musico', piso='madeira', parede=('tijolo', 'rosa'), cat='casa')
def _(s, r):
    s.norte(['piano', 'solteiro', 'coz2']); s.oeste(['tv_oeste', 'estante_livros:1-2']); s.centro('estar', maxn=1) or s.centro('jantar2', maxn=1); s.cantos('caixa_som_s', 'caixa_som_s'); s.decora(['cartaz_1', 'cartaz_3'], 3)


@tema('estudio_net', piso='carpete_cinza', parede=('escuro', 'metal'), cat='casa')
def _(s, r):
    s.norte(['net5' if s.w >= 9 else 'net3', 'gelo', 'solteiro']); s.oeste(['racks:2-4']); s.centro('jantar2', maxn=1); s.cantos('antena_int', 'sacos'); s.decora(['cartaz_0', 'ar_parede'], 3)


# ---- trabalho
@tema('escritorio', piso='carpete_cinza', parede=('claro', 'metal'), cat='trabalho')
def _(s, r):
    s.norte(['copa', 'arquivo:2-5']); s.centro('cubiculo', (3, 3)); s.cantos('{planta}', '{planta}'); s.decora(['relogio', 'quadro_b', 'ar_parede'], 4)


@tema('diretoria', piso='carpete_vinho', parede='madeira', cat='trabalho')
def _(s, r):
    s.norte(['chefe' if s.h >= 6 else 'chefe2', 'estante_bar:1-3']); s.centro('estar', maxn=1); s.cantos('bonsai', '{planta}'); s.decora(['quadro_a', 'quadro_b'], 3)


@tema('reunioes', piso='carpete_cinza', parede='claro', cat='trabalho')
def _(s, r):
    s.norte(['arquivo:1-2', 'copa']); s.centro('reuniao' if s.w >= 8 else 'reuniao4', maxn=1); s.cantos('{planta}', '{planta}'); s.decora(['quadro_b', 'relogio'], 3)


@tema('servidores', piso='grade', parede='metal', cat='trabalho')
def _(s, r):
    s.norte(['net3', 'racks:2-6']); s.fileiras('racks', passo=2, y0=3, margem=1); s.decora(['ar_parede'], 3)


@tema('laboratorio', piso='azulejo_verde', parede='azulejo', cat='trabalho')
def _(s, r):
    s.norte(['analise', 'olhos', 'armario_med:1-3']); s.centro('cirurgia', maxn=1); s.centro('tanque', (2, 3), maxn=4); s.oeste(['gavetas_frias:2-4']); s.decora(['ar_parede', 'relogio'], 4)


@tema('vigilancia', piso='metal', parede='escuro', cat='trabalho')
def _(s, r):
    s.norte(['vigia', 'racks:1-4']); s.centro('reuniao4', maxn=1); s.oeste(['armario_metal:1-3']); s.cantos('antena_int'); s.decora(['quadro_caso', 'relogio'], 3)


@tema('atelier', piso='madeira_clara', parede='rosa', cat='trabalho')
def _(s, r):
    s.norte(['costura', 'guarda_roupa:1-3', 'costura']); s.centro('arara', (3, 2), maxn=4); s.cantos('manequim_1', 'abajur'); s.decora(['cartaz_1', 'quadro_b'], 3)


@tema('oficina_andar', piso='concreto', parede=('tijolo', 'metal'), cat='oficina')
def _(s, r):
    s.norte(['oficina', 'estante_pecas:1-4']); s.centro('caixotes', (3, 2), maxn=3); s.oeste(['estante_pecas:1-3']); s.cantos('gerador', 'tubos'); s.decora(['chaves_parede', 'cartaz_2'], 3)


@tema('deposito', piso='concreto', parede=('tijolo', 'metal'), cat='oficina')
def _(s, r):
    s.norte(['estante_pecas:3-12'], junto=True); s.fileiras('porta_palete', passo=3, y0=3, margem=1); s.centro('empilha', maxn=1); s.cantos('caixote', 'sacos', 'caixa_carga')


@tema('camara_fria', piso='azulejo', parede='azulejo', cat=None)
def _(s, r):
    s.norte(['gavetas_frias:2-8']); s.fileiras('peixe_gelo', passo=3, y0=3, margem=1); s.decora(['ar_parede'], 2); s.cantos('caixa_peixe', 'caixa_peixe')


@tema('hidroponia', piso='grade', parede='metal', cat=None)
def _(s, r):
    s.norte(['racks:1-2', 'horta:2-6']); s.fileiras('horta', passo=2, y0=2, margem=1); s.cantos('gerador', 'sacos'); s.decora(['ar_parede'], 3)


# ---- lazer
@tema('cassino', piso='carpete_vinho', parede=('escuro', 'madeira'), cat='lazer')
def _(s, r):
    s.norte(['arcades4' if s.w >= 8 else 'arcades2', 'caixa_el', 'jukebox']); s.centro('cartas', (4, 4), maxn=6) or s.centro('sinuca', maxn=2); s.cantos('{planta}', '{planta}'); s.decora(['cartaz_1', 'quadro_a'], 3)


@tema('academia', piso='madeira_clara', parede='tijolo', cat='lazer')
def _(s, r):
    s.norte(['corrida', 'corrida', 'corrida', 'pesos', 'pesos']); s.fileiras('banco_led', passo=4, y0=5, margem=2, maxn=1); s.cantos('saco_pancada', 'boneco_madeira', 'saco_pancada'); s.decora(['espelho_falso', 'cartaz_0'], 3)


@tema('karaoke', piso='carpete_azul', parede='rosa', cat='lazer')
def _(s, r):
    s.norte(['karaoke', 'karaoke', 'karaoke']); s.centro('neon2', (4, 2), maxn=4); s.oeste(['cabine']); s.decora(['cartaz_3', 'cartaz_1'], 3)


@tema('templo', piso='madeira', parede='madeira', placa='templo', cat=None)
def _(s, r):
    s.norte(['altar' if s.w >= 5 else 'buda'], um=True); s.fileiras('igreja', passo=2, y0=4, margem=1); s.cantos('lanterna_pedra', 'lanterna_pedra', 'bonsai'); s.oeste(['nichos:2-4'])


# ---- comércio (térreo, com letreiro)
@tema('lamen', piso='pedra', parede='madeira', placa='lamen', toldo='verm', cat='lazer')
def _(s, r):
    s.balcao('bancada', 'balcao_bar', 'banqueta_verm'); s.oeste(['cabine']); s.centro('mesa2', (4, 2), maxn=6); s.cantos('{planta}', 'sacos'); s.decora(['cartaz_2', 'relogio', 'cartaz_0'], 3)


@tema('bar', piso='madeira', parede=('escuro', 'tijolo'), placa='bar', toldo='roxo', cat='lazer')
def _(s, r):
    s.balcao('estante_bar', 'balcao_bar', 'banqueta_{banq}'); s.oeste(['cabine', 'cabine']); s.leste(['cabine_e']); s.centro('sinuca', maxn=1); s.centro('neon2', (4, 2), maxn=4); s.cantos('jukebox_s', 'caixa_som_s'); s.decora(['cartaz_1', 'cartaz_3'], 3)


@tema('decks', piso='placa', parede='escuro', placa='decks', toldo='azul')
def _(s, r):
    s.balcao('estante_loja', 'balcao_loja'); s.oeste(['estante_pecas:2-5']); s.centro('mostra_deck', (3, 3), maxn=4); s.cantos('terminal', 'antena_int'); s.decora(['cartaz_0', 'ar_parede'], 3)


V('mostra_deck', 'C', 2, 2, 'console_s 0 0; racks-h 1 0 1; cad_esc_n 0 1')


@tema('farmacia', piso='azulejo', parede='azulejo', placa='farmacia', toldo='verde')
def _(s, r):
    s.balcao('armario_med', 'balcao_loja'); s.oeste(['estante_loja:2-5']); s.fileiras('estante_loja', passo=3, y0=6, margem=2, maxn=2); s.cantos('terminal'); s.decora(['cartaz_2', 'relogio'], 3)


@tema('penhor', piso='madeira', parede='tijolo', placa='penhor', toldo='verm')
def _(s, r):
    s.balcao('estante_loja', 'grade'); s.oeste(['armas_parede:2-3', 'estante_loja:1-3']); s.centro('tesouros', (3, 2), maxn=4); s.cantos('armadura', 'caixa_som_s'); s.decora(['relogio', 'quadro_a', 'quadro_b'], 2)


V('tesouros', 'C', 2, 1, 'arcade_1_s 0 0; estante_som_s 1 0')


@tema('implantes', piso='azulejo_verde', parede='azulejo', placa='implantes', cat=None)
def _(s, r):
    d = s.h >= 8 and s.divide('h', [4, 5, 3], porta=-3)
    a, b = d or (s, s)
    a.norte(['membros:2-4', 'analise', 'armario_med:1-2']); a.centro('cirurgia', maxn=2); a.decora(['ar_parede'], 3)
    b.centro('espera', maxn=2) if d else None; b.cantos('{planta}', 'terminal')


V('espera', 'C', 3, 2, 'assento-h 0 0 3; mesa_centro 1 1')


@tema('jogos', piso='carpete_azul', parede='rosa', placa='jogos', toldo='roxo', cat='lazer')
def _(s, r):
    s.norte(['arcades4', 'garra', 'arcades4', 'arcades2', 'caixa_el']); s.centro('ilha_arcade', (4, 4), maxn=6); s.cantos('vending_ciano', 'vending_rosa'); s.decora(['cartaz_3', 'cartaz_0'], 3)


@tema('oficina', piso='concreto_escuro', parede='tijolo', placa='oficina', cat='oficina')
def _(s, r):
    s.norte(['oficina', 'estante_pecas:2-6']); s.centro('elev_carro', maxn=1); s.oeste(['estante_pecas:1-4']); s.cantos('gerador', 'pneus', 'tubos'); s.decora(['chaves_parede', 'cartaz_1'], 3)


@tema('banho_publico', piso='azulejo', parede='azulejo', placa='banho', toldo='azul', cat=None)
def _(s, r):
    s.norte(['chuveiro', 'chuveiro', 'chuveiro', 'armario_metal:2-5']); s.centro('banheira', (3, 2), maxn=6); s.oeste(['banco_led:2-4']); s.cantos('{planta}', '{planta}'); s.decora(['ar_parede', 'relogio'], 3)


@tema('vidente', piso='carpete_vinho', parede='madeira', placa='vidente', toldo='roxo', cat=None)
def _(s, r):
    s.norte(['altar', 'estante_livros:2-4']); s.centro('tarot', maxn=1); s.cantos('coruja', 'abajur', 'bonsai'); s.decora(['cortina', 'quadro_b'], 2)


V('tarot', 'C', 3, 3, 'tapete_persa 0 0; mesa_cartas 1 1; poltrona_verm_s 1 0; puff 1 2; puff 0 1; puff 2 1')


@tema('acougue', piso='azulejo', parede='azulejo', placa='acougue', toldo='verm')
def _(s, r):
    s.balcao('gavetas_frias', 'peixe_gelo'); s.oeste(['peixe_gelo:2-4']); s.centro('caixotes', (3, 2), maxn=2); s.cantos('caixa_peixe', 'sacos'); s.decora(['relogio', 'cartaz_2'], 3)


@tema('casa_cha', piso='tatame', parede='shoji', placa='cha', toldo='verde', cat='lazer')
def _(s, r):
    s.balcao('estante_loja', 'balcao_recep', n=5); s.centro('tatame_cha', (4, 4), maxn=6); s.cantos('bonsai', 'bambu', 'lanterna_pedra'); s.decora(['quadro_a'], 3)


@tema('dojo', piso='tatame', parede='madeira', placa='escola', cat=None)
def _(s, r):
    s.norte(['katanas:2-4', 'altar', 'katanas:2-3']); s.oeste(['armas_parede:2-3']); s.centro('boneco', (4, 3), maxn=4); s.cantos('saco_pancada', 'bonsai')


V('boneco', 'C', 1, 1, 'boneco_madeira 0 0')


@tema('mercadinho', piso='azulejo', parede='claro', placa='mercado', toldo='verde')
def _(s, r):
    s.norte(['peixe_gelo:2-4', 'estante_loja:2-6']); s.fileiras('estante_loja', passo=3, y0=3, margem=2); s.oeste(['frutas:2-5']); s.cantos('vending_amarelo', 'caixa_eletronico_s'); s.decora(['cartaz_2', 'relogio'], 3)


@tema('roupas', piso='madeira_clara', parede='rosa', placa='roupa', toldo='roxo')
def _(s, r):
    s.norte(['provador', 'guarda_roupa:1-3', 'costura']); s.centro('arara', (3, 2), maxn=6); s.cantos('manequim_0', 'manequim_1', 'manequim_0'); s.decora(['espelho_falso', 'cartaz_1'], 3)


@tema('lavanderia', piso='azulejo', parede='azulejo', placa='lavanderia', toldo='azul')
def _(s, r):
    s.norte(['lavar'] * min(9, s.w - 1), junto=True); s.centro('espera_roupa', (4, 3), maxn=3); s.cantos('vending_ciano', '{planta}'); s.decora(['relogio', 'cartaz_0'], 3)


@tema('otica', piso='azulejo_verde', parede='claro', placa='olho')
def _(s, r):
    s.norte(['olhos', 'analise', 'armario_med:1-3']); s.centro('cirurgia', maxn=1); s.oeste(['nichos:2-4']); s.centro('tanque', (2, 2), maxn=3); s.cantos('{planta}', 'unicornio'); s.decora(['cartaz_3', 'relogio'], 3)


@tema('animais', piso='pedra', parede='madeira', placa='animais', toldo='verde')
def _(s, r):
    s.balcao('gaiolas', 'balcao_loja'); s.oeste(['aquario:2-5']); s.fileiras('gaiolas', passo=3, y0=6, margem=2, maxn=2); s.cantos('coruja', 'sacos'); s.decora(['cartaz_2'], 3)


@tema('armas', piso='metal', parede='metal', placa='armas')
def _(s, r):
    s.balcao('armas_parede', 'balcao_metal'); s.oeste(['armas_parede:2-5']); s.centro('vitrine_arma', (3, 3), maxn=4); s.cantos('exo', 'manequim_1'); s.decora(['cartaz_1', 'ar_parede'], 3)


V('vitrine_arma', 'C', 1, 1, 'arsenal_s 0 0')


@tema('boate', piso='carpete_vinho', parede='escuro', placa='boate', toldo='roxo', cat=None)
def _(s, r):
    s.norte(['palco' if s.w >= 7 else 'palquinho'], um=True); pista(s); s.oeste(['cabine']); s.leste(['cabine_e']); s.cantos('caixa_som_s', 'caixa_som_s'); s.decora(['cartaz_3', 'cartaz_1'], 3)


def pista(s, w=None, h=None, x=None, y=None):
    """pista de dança iluminada com globo no meio (só chão: nada bloqueia)."""
    w = w or max(3, s.w - 5); h = h or max(3, s.h - 5); x = (s.w - w) // 2 if x is None else x; y = 3 if y is None else y
    from citykit import T
    n = 0
    for j in range(h):
        for i in range(w):
            p = (s.x0 + x + i, s.y0 + y + j)
            if p in s.pts and p not in s.ocup and not T(p[0], p[1], s.z)['items']:
                T(p[0], p[1], s.z)['items'].append(P['pista_%d' % ((i + j) % 3)]); s.reserva.add(p); n += 1
    p = (s.x0 + x + w // 2, s.y0 + y + h // 2)
    if p in s.pts: T(p[0], p[1], s.z)['items'].append(P['globo_luz'])
    return n


@tema('hospedaria', piso='carpete_cinza', parede='papel', placa='hotel', toldo='azul')
def _(s, r):
    s.balcao('nichos', 'balcao_recep', n=5); s.oeste(['tv_oeste', 'assento:2-3']); s.centro('estar', maxn=1); s.cantos('{planta}', '{planta}', 'vending_rosa'); s.decora(['quadro_a', 'relogio'], 3)


@tema('andar_hotel', piso='carpete_vinho', parede=('papel', 'madeira'), cat=None)
def andar_hotel(s, r):
    d = s.quartos(4)
    if not d:
        return kitnet(s, r)
    for q in d[0]:
        q.piso(r.choice(('carpete_azul', 'carpete_cinza', 'madeira'))); q.norte(['solteiro', 'mesa_pc', 'pia'] if q.w < 5 else ['casal', 'pia']); q.decora(['{quadro}', 'cartaz_1'], 3)
    d[1].cantos('{planta}', 'vending_ciano')


@tema('andar_capsulas', piso='carpete_cinza', parede='metal', cat=None)
def _(s, r):
    s.norte(['capsulas_hotel:3-20'], junto=True); s.fileiras('capsulas_hotel', passo=3, y0=3, margem=1); s.cantos('vending_ciano', 'vending_rosa'); s.decora(['relogio'], 4)


@tema('capsulas_loja', piso='carpete_cinza', parede='metal', placa='capsula')
def _(s, r):
    s.balcao('nichos', 'balcao_recep', n=4, lado=-1); s.oeste(['armario_metal:2-4']); s.fileiras('capsulas_hotel', passo=3, y0=5, margem=2); s.cantos('vending_ciano', 'vending_amarelo'); s.decora(['relogio', 'cartaz_0'], 3)


@tema('cambio', piso='granito', parede='claro', placa='cambio')
def _(s, r):
    s.balcao('cofres', 'balcao_recep'); s.oeste(['assento:2-4']); s.centro('fila', maxn=1); s.cantos('caixa_eletronico_s', 'caixa_eletronico_s', '{planta}'); s.decora(['relogio', 'quadro_b'], 3)


V('fila', 'C', 4, 1, 'corda-h 0 0 4')


# ---- porto e sprawl
@tema('armazem', piso='concreto', parede='metal', cat='oficina')
def _(s, r):
    s.norte(['porta_palete:3-12'], junto=True); s.fileiras('porta_palete', passo=3, y0=3, margem=2); s.centro('empilha', maxn=1); s.centro('carga', (3, 3), maxn=4); s.cantos('caixa_carga', 'paletes', 'bobina')


@tema('escritorio_doca', piso='madeira', parede='metal', cat='trabalho')
def _(s, r):
    s.norte(['mesa_pc', 'arquivo:1-3', 'copa', 'mesa_pc']); s.centro('jantar', maxn=1); s.oeste(['armario_metal:1-3']); s.cantos('caixa_ferramentas_s', 'sacos'); s.decora(['quadro_caso', 'relogio', 'cartaz_2'], 3)


@tema('capela', piso='madeira', parede='metal', placa='templo', cat=None)
def _(s, r):
    s.norte(['altar' if s.w >= 5 else 'buda'], um=True); s.fileiras('igreja', passo=2, y0=4, margem=1); s.cantos('abajur', 'abajur')


# ================================================================== o que funciona em cada distrito
# (térreos com letreiro, andares do meio, último andar). O gerador percorre as listas em ordem: vizinhos nunca repetem.
USOS = {
    'chiba': (('lamen', 'implantes', 'capsulas_loja', 'decks', 'bar', 'jogos', 'penhor', 'farmacia', 'vidente', 'roupas', 'casa_cha', 'lavanderia', 'cambio', 'karaoke'),
              ('kitnet', 'estudio_net', 'apto', 'cassino', 'oficina_andar', 'andar_capsulas', 'apto_tatame', 'atelier', 'servidores', 'karaoke', 'laboratorio', 'apto_musico'),
              ('estudio_net', 'apto', 'diretoria', 'hidroponia', 'apto_tatame')),
    'chuva': (('casa_cha', 'otica', 'lamen', 'hospedaria', 'animais', 'roupas', 'mercadinho', 'bar', 'templo', 'penhor', 'farmacia', 'banho_publico'),
              ('andar_hotel', 'laboratorio', 'apto', 'apto_musico', 'atelier', 'kitnet', 'reunioes', 'apto_tatame', 'escritorio', 'deposito'),
              ('apto_musico', 'diretoria', 'apto', 'vigilancia')),
    'murada': (('lavanderia', 'acougue', 'implantes', 'lamen', 'templo', 'oficina', 'farmacia', 'mercadinho', 'dojo', 'banho_publico'),
               ('kitnet', 'republica', 'camara_fria', 'apto', 'cassino', 'oficina_andar', 'estudio_net', 'hidroponia'),
               ('hidroponia', 'kitnet', 'estudio_net', 'apto_tatame')),
    'kabuki': (('boate', 'armas', 'roupas', 'penhor', 'bar', 'farmacia', 'dojo', 'jogos'), ('apto', 'cassino', 'kitnet', 'estudio_net', 'academia'), ('apto', 'diretoria', 'vigilancia')),
    'sprawl': (('oficina', 'mercadinho', 'bar', 'capela', 'penhor', 'lavanderia', 'republica', 'acougue'), ('republica', 'kitnet', 'oficina_andar', 'hidroponia', 'estudio_net', 'deposito'),
               ('hidroponia', 'vigilancia', 'kitnet')),
    'porto': (('armazem',), ('escritorio_doca', 'republica', 'deposito'), ('escritorio_doca', 'vigilancia')),
    'core': (('mercadinho',), ('escritorio', 'reunioes'), ('diretoria',)),
    'matrix': (('mercadinho',), ('kitnet',), ('kitnet',)),
    'mega': (('mercadinho',), ('apto', 'kitnet'), ('apto',)),
}
