"""Build the cyberpunk object pack: new sprites + Tibia.dat entries + items.otb + items.xml."""
import struct, sys, os
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import tibia, vehicles as VH


class Preguica:
    """módulo de arte cujas funções viram pedidos de render (feitos em paralelo no render_all)."""

    def __init__(self, nome):
        self._n = nome; self._m = __import__(nome)

    def __getattr__(self, k):
        v = getattr(self._m, k)
        return (lambda *a, **kw: (self._n, k, a, kw)) if callable(v) else v


S, S5, S6, S7, S8 = (Preguica(n) for n in ('sprites', 'sprites5', 'sprites6', 'sprites7', 'sprites8'))

import otpaths as P
DAT_IN, SPR_IN, OTB_IN, XML_IN = P.DAT, P.SPR, P.OTB, P.XML
FIRST_SID = 32600

# dat flags (8.60): 2 OnBottom, 12 NotWalkable, 13 NotMoveable, 17 Hangable, 21 Light, 27 AnimateAlways, 28 Minimap
SOLID = dict(dat=[2, 12, 13], otb=0x2001, top=2)
SIGN = dict(dat=[13, 17], otb=0x10000, top=None)
FLOAT = dict(dat=[13], otb=0x0, top=None)
PICK = dict(dat=[16], otb=0x60, top=None)
GROUND = dict(dat=[13, 30], otb=0x0, top=None, group=1, speed=130)
ROADG = dict(dat=[13, 30], otb=0x0, top=None, group=1, speed=110)
# parede (fachada dos andares de cima): como as paredes originais (bloqueia passagem, projétil e caminho)
WALL = dict(dat=[2, 12, 13, 14, 15], otb=0x2007, top=2)
# parapeito do telhado e peças coladas na parede: desenhados como parede, mas sem bloquear
TRIM = dict(dat=[2, 13], otb=0x2000, top=2)
# platibanda do telhado (o telhado tem escada): bloqueia a passagem, mas deixa passar magia/flecha
RAIL = dict(dat=[2, 12, 13], otb=0x2001, top=2)
# v12: vão de porta sempre aberto e tudo que passa por cima da cabeça no mesmo quadro (desenhado depois das criaturas)
ARCH = dict(dat=[3, 13], otb=0x2000, top=3)
# piso de passarela que NÃO esconde os andares de cima de quem passa embaixo (dat 22 = DontHide)
DECK = dict(dat=[13, 22, 30], otb=0x0, top=None, group=1, speed=130)
# desenho rente ao chão (tapete, faixa, pegada): borda, desenhada logo depois do piso e antes de tudo
CHAO = dict(dat=[1, 13], otb=0x2000, top=1)
# bloqueia o passo sem a marca OnBottom: suspenso ou empilhado num andar de cima, não esconde os prédios
CAIXA = dict(dat=[12, 13], otb=0x1, top=None)
# armário do depot: bloqueia, abre como recipiente e é um depot para o servidor (o mapa grava o depot da cidade em cada um)
DEPOT = dict(dat=[2, 4, 12, 13], otb=0x2001, top=2, xml='<attribute key="type" value="depot" />')
WATERG = dict(dat=[12, 13, 14 + 1, 30], otb=0x5, top=None, group=1, speed=130)

# escadas novas: o servidor troca de andar pelo atributo floorchange do items.xml
SOBE = dict(dat=[13], otb=0x0, top=None, xml='<attribute key="floorchange" value="north" />')
DESCE = dict(dat=[13, 30], otb=0x0, top=None, group=1, speed=130, xml='<attribute key="floorchange" value="down" />')
OBJ = []   # each: key, name, desc, frames(list of PIL images), kind, light(level,color) or None, minimap


def add(key, name, desc, frames, kind, light=None, minimap=None, px=1, py=1, pz=1):
    """frames = imagens (ou L(...), renderizado em paralelo) na ordem quadro -> pz -> py -> px. px/py/pz = padrão do dat:
    o cliente escolhe a imagem pela posição do quadro no mapa (x % px, y % py, z % pz)."""
    OBJ.append(dict(key=key, name=name, desc=desc, frames=frames, kind=kind, light=light, minimap=minimap, pat=(px, py, pz)))


def L(mod, fn, *args, **kw):
    """imagem preguiçosa: o build() chama mod.fn(*args, **kw) num processo auxiliar (rendera.py)."""
    return (mod, fn, args, kw)


# carros estacionados (modelos de tools/vehicles.py com as cores aplicadas)
for key, kind, cols, nm in VH.PARKED:
    for facing in ('east', 'south'):
        add(f'car_{key}_{facing}', nm, 'Estacionado. O alarme pisca em neon.', [L('vehicles', 'item_sprite', kind, cols, facing)],
            SOLID, (2, 215), 129)
for facing in ('east', 'south'):
    add(f'spinner_{facing}', 'viatura voadora', 'Uma viatura voadora da policia. Nao encoste.',
        [L('vehicles', 'item_sprite', 'spinner', VH.TYPES['spinner'][1][0], facing, lift=5 + f, frame=f) for f in (0, 1)], SOLID, (3, 180), 129)
add('billboard', 'telao holografico', 'Anuncios sem fim, dia e noite.', [S.billboard(f) for f in range(3)], SOLID, (5, 184), 186)
for col in ('rosa', 'ciano'):
    add(f'hologram_{col}', 'holograma publicitario', 'Uma propaganda gigante em holograma.', [S.hologram(col, f) for f in range(4)], SOLID, (5, S.LIGHT[col]), 186)
for col in ('ciano', 'rosa', 'amarelo'):
    add(f'vending_{col}', 'maquina de venda', 'Vende bebidas sinteticas e lamen instantaneo.', [S.vending(col)], SOLID, (3, S.LIGHT[col]), 186)
add('phone', 'cabine telefonica', 'Um telefone toca la dentro... e uma saida?', [S.phone_booth()], SOLID, (3, 31), 186)
for col in ('rosa', 'ciano', 'roxo'):
    add(f'pole_{col}', 'poste de neon', 'Um poste com tubo de neon.', [S.neon_pole(col)], SOLID, (6, S.LIGHT[col]), 186)
add('drone', 'drone de vigilancia', 'Ele esta te observando.', [S.drone(f) for f in (0, 1)], FLOAT, (1, 180), None)
for col in ('amarelo', 'ciano'):
    add(f'barrier_{col}', 'barreira de transito', 'Area isolada.', [S.barrier(col)], SOLID, None, 186)
SIGN_COLORS = ('rosa', 'ciano', 'verde', 'amarelo', 'vermelho', 'roxo')
for i, col in enumerate(SIGN_COLORS):
    add(f'sign_h_{col}', 'letreiro neon', 'Letreiro em neon. Os caracteres piscam.', [S.neon_sign_h(col, 10 + i, f) for f in (0, 1)], SIGN, (4, S.LIGHT[col]), None)
for i, col in enumerate(SIGN_COLORS):
    add(f'sign_v_{col}', 'letreiro neon', 'Letreiro vertical em neon.', [S.neon_sign_v(col, 20 + i, f) for f in (0, 1)], SIGN, (4, S.LIGHT[col]), None)


# ---- v5 street life ----
add('vent', 'grade de vapor', 'Vapor quente sobe do subsolo.', [S5.vent(f) for f in range(4)], FLOAT, None, None)
for col in ('rosa', 'ciano'):
    add(f'puddle_{col}', 'poca de neon', 'A chuva reflete os letreiros.', [S5.puddle(col, f) for f in range(3)], FLOAT, (2, S.LIGHT[col]), None)
add('terminal', 'terminal publico', 'Um terminal da rede. Talvez de para invadir...', [S5.terminal(f) for f in range(3)], SOLID, (3, 31), 186)
add('trash', 'sacos de lixo', 'Lixo da megacidade.', [S5.trash()], SOLID, None, 186)
add('koi', 'holograma de carpa', 'Uma carpa holografica nada no ar.', [S5.koi(f) for f in range(4)], FLOAT, (4, 35), None)
add('datachip', 'chip de dados', 'Um chip criptografado. Nao e da sua conta o que tem dentro.', [S5.datachip(f) for f in range(2)], PICK, (1, 31), None)
add('ramen_cart', 'carrinho de lamen', 'Lamen quente, chuva fria.', [S5.ramen_cart()], SOLID, (3, 180), 186)

# ---- v6 street kit ----
for v in range(4):
    add(f'asph_{v}', 'asfalto', 'Asfalto molhado da megacidade.', [S6.asphalt(v)], ROADG, None, 86)
add('dash_h', 'faixa', 'Faixa amarela da avenida.', [S6.lane_dash(False)], ROADG, None, 86)
add('dash_v', 'faixa', 'Faixa amarela da avenida.', [S6.lane_dash(True)], ROADG, None, 86)
add('zebra_h', 'faixa de pedestres', 'Atravesse com cuidado.', [S6.zebra(False)], ROADG, None, 129)
add('zebra_v', 'faixa de pedestres', 'Atravesse com cuidado.', [S6.zebra(True)], ROADG, None, 129)
add('manhole', 'tampa de bueiro', 'Vapor sai pelas frestas.', [S6.manhole()], ROADG, None, 86)
for sd in 'NSEW':
    add(f'drain_{sd}', 'boca de lobo', 'Escoa a chuva que nunca para.', [S6.drain(sd)], ROADG, None, 86)
SIDE_KEYS = []
for v in range(3):
    add(f'side_{v}', 'calcada', 'Calcada de concreto.', [S6.sidewalk(v)], GROUND, None, 172)
for c in ('N', 'S', 'E', 'W', 'NW', 'NE', 'SW', 'SE', 'NS', 'EW', 'NSW', 'NSE', 'NEW', 'SEW'):
    add(f'side_c{c}', 'meio-fio', 'Calcada com meio-fio.', [S6.sidewalk(len(c), c)], GROUND, None, 172)
for nb in ('NW', 'NE', 'SW', 'SE'):
    add(f'side_n{nb}', 'calcada', 'Calcada de esquina.', [S6.sidewalk(1, '', nb)], GROUND, None, 172)
add('streetlight', 'poste de luz', 'Luz de LED fria sobre a rua.', [S6.streetlight()], SOLID, (6, 215), 186)
add('tlight_a', 'semaforo', 'Verde, amarelo, vermelho. Ninguem respeita.', [S6.traffic_light(f, 'a') for f in range(12)], SOLID, (2, 180), 186)
add('tlight_b', 'semaforo', 'Verde, amarelo, vermelho. Ninguem respeita.', [S6.traffic_light(f, 'b') for f in range(12)], SOLID, (2, 180), 186)
add('bench', 'banco', 'Um banco de metal frio.', [S6.bench()], SOLID, None, 186)
add('planter', 'floreira', 'Uma arvore podada num vaso de concreto.', [S6.planter()], SOLID, None, 186)
add('hydrant', 'hidrante', 'Hidrante vermelho.', [S6.hydrant()], SOLID, None, 186)
add('bollard_ciano', 'balizador', 'Balizador com luz neon.', [S6.bollard('ciano')], SOLID, (2, 35), 186)
add('bollard_rosa', 'balizador', 'Balizador com luz neon.', [S6.bollard('rosa')], SOLID, (2, 184), 186)
add('trash_bin', 'lixeira', 'Lixeira publica.', [S6.trash_bin()], SOLID, None, 186)

# ---- v7 pontes ----
for kd in ('h', 'v', 'post'):
    add(f'bridge_rail_{kd}', 'guarda-corpo', 'Guarda-corpo da ponte com filete de neon. Nao se debruce.',
        [S7.bridge_rail(kd)], SOLID, (2, 35), 186)
for face in ('s', 'e'):
    add(f'bridge_side_{face}', 'lateral da ponte', 'Concreto e neon sobre a agua escura.', [S7.bridge_side(face)], FLOAT, None, None)
add('bridge_side_s_p', 'pilar da ponte', 'Um pilar de concreto some na agua.', [S7.bridge_side('s', True)], FLOAT, None, None)
for sd in 'wens':
    add(f'bridge_joint_{sd}', 'junta de dilatacao', 'A ponte respira aqui.', [S7.bridge_joint(sd)], FLOAT, None, None)
add('bridge_lamp', 'poste da ponte', 'Luz fria de LED sobre o canal.', [S7.bridge_lamp()], FLOAT, (5, 35), None)
add('bridge_pylon', 'portico da ponte', 'Marca o inicio da ponte. A luz vermelha pisca para os spinners.',
    [S7.bridge_pylon()], SOLID, (3, 35), 186)

# ---- v8: profundidade dos prédios (fachadas com janelas por andar, parapeito, laje, cobertura) ----
for st, nm in (('urb', 'fachada'), ('mx', 'fachada espelhada')):
    for i in range(3):
        add(f'fach_{st}_h{i}', nm, 'Janelas de um andar de cima. Alguem trabalha ate tarde.', [S8.facade('h', st, i)], WALL, None, 129)
        add(f'fach_{st}_v{i}', nm, 'Janelas de um andar de cima. Alguem trabalha ate tarde.', [S8.facade('v', st, i + 1)], WALL, None, 129)
    add(f'fach_{st}_corner', nm, 'Quina do predio.', [S8.facade('corner', st, 2)], WALL, None, 129)
    add(f'fach_{st}_pole', nm, 'Quina do predio.', [S8.facade('pole', st)], WALL, None, 129)
for col in ('ciano', 'rosa', 'verde', 'amarelo', 'roxo'):
    for pc in ('h', 'v', 'corner', 'pole'):
        add(f'parap_{col}_{pc}', 'parapeito', 'A borda do telhado, com um filete de neon.', [S8.parapet(pc, col, col == 'verde')],
            RAIL, (2, S.LIGHT[col]) if pc == 'pole' else None, None)
for i in range(3):
    add(f'laje_{i}', 'laje', 'Laje impermeabilizada do telhado.', [S8.roof_slab(i)], GROUND, None, 86)
add('laje_mx', 'laje', 'Laje preta. A grade da simulacao aparece ate aqui.', [S8.roof_slab(0, True)], GROUND, None, 86)
add('ar_cond', 'condensadora', 'Zumbe dia e noite.', [S8.ac_unit()], SOLID, None, 129)
add('caixa_agua', "caixa d'agua", 'Agua para o predio inteiro.', [S8.water_tank()], SOLID, None, 129)
add('antena', 'antena', 'A luz vermelha pisca para os spinners.', [S8.antenna(f) for f in (0, 1)], SOLID, (2, 180), 129)
add('claraboia', 'claraboia', 'Luz entra por aqui durante o dia.', [S8.skylight()], FLOAT, None, None)
# ---- v8: Matrix ----
for i in range(3):
    add(f'mx_piso_{i}', 'piso da simulacao', 'Placas pretas. As juntas brilham em verde.', [S8.mx_floor(i)], GROUND, None, 24)
add('mx_fluxo', 'fluxo de codigo', 'O codigo corre por baixo do vidro.', [S8.code_floor(f) for f in range(4)], GROUND, None, 30)
add('piso_branco', 'piso branco', 'Branco infinito. Aqui podemos ser qualquer coisa.', [S8.white_floor(0)], GROUND, None, 215)
add('piso_glitch', 'piso corrompido', 'Este pedaco nao carregou direito.', [S8.glitch_floor(f) for f in range(3)], GROUND, None, 30)
add('trilho_h', 'trilho', 'O trem nunca para nesta estacao.', [S8.track_floor('h')], GROUND, None, 86)
add('plataforma', 'borda da plataforma', 'Nao ultrapasse a faixa amarela.', [S8.platform_edge('s')], GROUND, None, 210)
add('coluna_codigo', 'coluna de codigo', 'Voce ja nao ve o codigo. Ve loura, morena, ruiva...', [S8.code_pillar(f) for f in range(4)],
    SOLID, (4, 31), 30)
add('poltrona_s', 'poltrona de couro', 'Sente-se. Voce deve estar se sentindo como Alice.', [S8.armchair('s')], SOLID, None, 186)
add('poltrona_n', 'poltrona de couro', 'Sente-se. Voce deve estar se sentindo como Alice.', [S8.armchair('n')], SOLID, None, 186)
add('mesinha', 'mesinha', 'Um copo d\'agua. Ninguem bebeu.', [S8.side_table()], SOLID, None, 186)
add('tv_antiga', 'televisor antigo', 'Bem-vindo ao deserto do real.', [S8.crt_tv(f) for f in (0, 1)], SOLID, (2, 31), 186)
add('pilulas', 'pedestal das pilulas', 'Pilula azul: a historia acaba. Pilula vermelha: o buraco do coelho.', [S8.pill_pedestal()],
    SOLID, (3, 180), 186)
add('gato_preto', 'gato preto', 'Um gato preto passou... e passou de novo. Deja vu.', [S8.black_cat(f) for f in (0, 1)], FLOAT, None, None)
add('fogao', 'fogao', 'Cheiro de biscoito.', [S8.oven()], SOLID, None, 186)
add('biscoitos', 'biscoitos', 'Faco mais quando terminar. Pegue um.', [S8.cookie_tray()], FLOAT, None, None)
add('mesa_pc', 'mesa com computador', 'O monitor verde pisca: siga o coelho branco.', [S8.desk_pc()], SOLID, (2, 31), 186)
add('cadeira_pc', 'cadeira de escritorio', 'Ainda quente.', [S8.office_chair()], FLOAT, None, None)
add('parede_monitores', 'parede de monitores', 'Cada tela mostra uma escolha diferente.', [S8.monitor_wall(f) for f in range(3)],
    SOLID, (3, 31), 186)
add('capsula', 'capsula', 'Alguem dorme aqui dentro, sonhando um mundo inteiro.', [S8.pod(f) for f in (0, 1)], SOLID, (3, 184), 186)
add('coluna_lobby', 'coluna de marmore', 'Cheia de marcas de bala.', [S8.lobby_column()], SOLID, None, 186)
add('detector', 'detector de metais', 'Biiip. Por favor, retire todos os objetos metalicos.', [S8.metal_detector()], FLOAT, (2, 31), None)
add('chafariz', 'chafariz', 'Voce esta ouvindo o que eu digo ou olhando a mulher de vermelho?', [S8.fountain(f) for f in (0, 1)],
    SOLID, None, 186)
add('estatua_vermelho', 'estatua', 'A mulher de vermelho. Olhe de novo.', [S8.statue_red()], SOLID, None, 186)
add('mesa_restaurante', 'mesa posta', 'Causa e efeito. Tudo comeca com uma escolha.', [S8.restaurant_table()], SOLID, None, 186)
add('porta_chaveiro', 'porta', 'Cada porta leva a um lugar. Esta esta trancada.', [S8.keymaker_door()], TRIM, None, None)
add('chaves', 'painel de chaves', 'Centenas de chaves. Uma delas abre a porta certa.', [S8.key_rack()], TRIM, None, None)
add('colher', 'colher', 'Nao tente entortar a colher. Isso e impossivel.', [S8.spoon_stand()], SOLID, (1, 31), 186)
add('telefone_disco', 'telefone', 'Esta tocando. Atenda para sair.', [S8.phone_old()], SOLID, None, 186)
# ---- v10: Backdoors (corredores brancos de portas), Château do Merovíngio, andares da Matrix ----
for pc in ('h', 'v', 'corner', 'pole'):
    add(f'parede_branca_{pc}', 'parede branca', 'Branca, lisa, sem fim. Aqui o codigo e mais fino.', [S8.white_wall(pc)], WALL, None, 215)
    add(f'balaustre_{pc}', 'balaustrada', 'Pedra antiga. La embaixo, o salao da escadaria.', [S8.balustrade(pc)], RAIL, None, None)
for ax in ('h', 'v'):
    for vv in (0, 1):
        add(f'porta_backdoor_{ax}{vv}', 'porta', 'Uma das portas dos fundos da Matrix. Esta nao abre daqui.',
            [S8.backdoor(ax, vv)], TRIM, (1, 31) if vv else None, None)
add('estatua_marmore', 'estatua de marmore', 'Antiga como o Merovingio. Os olhos parecem seguir voce.', [S8.marble_statue(0)], SOLID, None, 186)
add('estatua_lanca', 'estatua de marmore', 'Um guerreiro de pedra com uma lanca de verdade.', [S8.marble_statue(1)], SOLID, None, 186)
add('armadura', 'armadura', 'Os capangas do Merovingio arrancaram armas daqui na luta da escadaria.', [S8.armor_stand()], SOLID, None, 186)
add('armas_antigas', 'armas antigas', 'Espadas, machados e um escudo. Todas afiadas.', [S8.weapon_rack()], TRIM, None, None)
add('lareira', 'lareira', 'O fogo nunca se apaga no Chateau.', [S8.fireplace(f) for f in (0, 1)], SOLID, (4, 199), 186)
for kd in ('v', 'h', 'c'):
    add(f'tapete_{kd}', 'tapete vermelho', 'Passadeira do Chateau.', [S8.carpet(kd)], GROUND, None, 186)
add('cadeira_conexao', 'cadeira de conexao', 'O plugue entra na nuca. Respire fundo.', [S8.jack_chair()], SOLID, None, 186)
add('rack_servidor', 'rack de servidores', 'Milhares de mentes rodando aqui dentro.', [S8.server_rack(f) for f in (0, 1)],
    SOLID, (2, 30), 186)


# ---- v12: arte nova nas chaves antigas (os ids não mudam) e, no fim, os itens novos ----
import types, itens12
KINDS = types.SimpleNamespace(SOLID=SOLID, SIGN=SIGN, FLOAT=FLOAT, PICK=PICK, GROUND=GROUND, ROADG=ROADG, WALL=WALL, TRIM=TRIM,
                              RAIL=RAIL, ARCH=ARCH, DECK=DECK, WATERG=WATERG, CHAO=CHAO, CAIXA=CAIXA, SOBE=SOBE, DESCE=DESCE, DEPOT=DEPOT)
itens12.trocar(OBJ, L)
itens12.registrar(add, L, KINDS)
# estacionados: um grupo de quadros por carro e direção (cada quadro coberto bloqueia; a frente aponta para e, s, w ou n)
import objetos
for key, kind, cols, nm in VH.PARKED:
    for rumo in VH.RETAS:
        nx, ny = VH.grupo_tam(kind, rumo); objetos.GRUPO[f'carro_{key}_{rumo}'] = (nx, ny)
        for i in range(nx * ny):
            add(f'carro_{key}_{rumo}_{i}', nm, 'Estacionado. O alarme pisca em neon.', [L('vehicles', 'quadro_estacionado', key, rumo, i)], SOLID, (2, 215) if i == 0 else None, 129)
itens12.registrar_v13(add, L, KINDS)


# ---- outfits (creatures): looktypes appended after the original outfits ----
# frames[fase][direção N,E,S,W] -> tupla de camadas (imagem base, template de cores); animate_always
OUTFITS = []
for kind in ('vigia', 'entrega', 'policia'):
    OUTFITS.append(('drone_' + kind, [[(S5.drone_outfit(kind, f),)] * 4 for f in range(4)], True))
# veículos: 16 outfits seguidos por carro (tipo + cor), um para cada direção de 22,5 em 22,5 graus, na ordem de VH.RUMOS (o neon_veiculo.lua
# soma o número da direção ao primeiro). A mesma imagem vale para as 4 posições do outfit: o desenho nunca depende da direção que o
# cliente ou o servidor atribuem ao NPC. Fases só nas direções retas: 0 parado, 1..3 rodas girando.
for kind, i in VH.UNIDADES:
    for rumo in VH.RUMOS:
        OUTFITS.append((VH.look_key(kind, i, rumo), L('vehicles', 'outfit', kind, i, rumo), VH.KINDS[kind][1] and rumo in VH.RETAS))


# ---------------------------------------------------------------- sprite encoding (rendera.py, em paralelo)
def render_all():
    """codifica todas as imagens de OBJ e OUTFITS em processos auxiliares; devolve (itens, outfits) já em registros .spr."""
    import rendera
    from concurrent.futures import ProcessPoolExecutor
    jobs = [o['frames'] for o in OBJ]
    out_jobs = [f if isinstance(f, tuple) else [im for fimgs in f for limgs in fimgs for im in limgs] for _, f, _ in OUTFITS]
    n = max(1, min(10, (os.cpu_count() or 4) - 4))
    main = sys.modules['__main__']; arq = main.__dict__.pop('__file__', None)   # o processo auxiliar não reimporta este script
    try:
        with ProcessPoolExecutor(n) as ex:
            import objetos
            list(ex.map(objetos.prepara, sorted(objetos.UNID), chunksize=1))      # cada peça grande é desenhada uma vez só
            list(ex.map(VH.prepara, VH.TAREFAS, chunksize=1))                     # e cada carro, em todas as cores
            r = list(ex.map(rendera.job, jobs + out_jobs, chunksize=2))
    finally:
        if arq:
            main.__file__ = arq
    return r[:len(jobs)], r[len(jobs):]


def build():
    dat = open(DAT_IN, 'rb').read()
    sig, ni, no, ne, nm = struct.unpack_from('<IHHHH', dat, 0)
    spr_count = struct.unpack_from('<I', open(SPR_IN, 'rb').read(8), 4)[0]
    # locate the end of the item section
    p = 12
    for _ in range(100, ni + 1):
        while True:
            f = dat[p]; p += 1
            if f == 0xFF: break
            if f in (0x00, 0x08, 0x09, 0x19, 0x1C, 0x1D, 0x20): p += 2
            elif f in (0x15, 0x18): p += 4
        w, h = dat[p], dat[p + 1]; p += 2
        if w > 1 or h > 1: p += 1
        l, a, b, c, fr = dat[p:p + 5]; p += 5
        p += 4 * w * h * l * a * b * c * fr
    items_end = p
    q = p
    for _ in range(no):
        while True:
            f = dat[q]; q += 1
            if f == 0xFF: break
            if f in (0x00, 0x08, 0x09, 0x19, 0x1C, 0x1D, 0x20): q += 2
            elif f in (0x15, 0x18): q += 4
        w, h = dat[q], dat[q + 1]; q += 2
        if w > 1 or h > 1: q += 1
        l, a, b, c, fr = dat[q:q + 5]; q += 5
        q += 4 * w * h * l * a * b * c * fr
    outfits_end = q
    new_sprites = []   # encoded records
    seen = {}          # registro codificado -> id (sprites idênticos são gravados uma vez só)

    def sprite_id(rec):
        if rec is None:
            return 0
        if rec not in seen:
            new_sprites.append(rec); seen[rec] = spr_count + len(new_sprites)
        return seen[rec]
    entries = bytearray(); otb_nodes = []; xml = []; ids = {}
    ITEMS, OUTF = render_all()
    for k, o in enumerate(OBJ):
        cid = ni + 1 + k; sid = FIRST_SID + k
        assert o['key'] not in ids, ('chave repetida', o['key'])
        ids[o['key']] = sid
        w, h, _ = ITEMS[k][0]
        px, py, pz = o['pat']
        assert all(q[:2] == (w, h) for q in ITEMS[k]) and len(ITEMS[k]) % (px * py * pz) == 0, ('imagens', o['key'], len(ITEMS[k]))
        fr = len(ITEMS[k]) // (px * py * pz)
        spr_ids = [sprite_id(rec) for q in ITEMS[k] for rec in q[2]]
        e = bytearray()
        if o['kind'].get('speed'):
            e.append(0); e += struct.pack('<H', o['kind']['speed'])
        flags = list(o['kind']['dat'])
        if o['light']: flags.append(21)
        if fr > 1: flags.append(27)
        if o['minimap'] is not None: flags.append(28)
        for f in sorted(set(flags)):
            e.append(f)
            if f == 21: e += struct.pack('<HH', *o['light'])
            if f == 28: e += struct.pack('<H', o['minimap'])
        e.append(0xFF)
        e += bytes([w, h])
        if w > 1 or h > 1: e.append(32 * max(w, h))
        e += bytes([1, px, py, pz, fr])
        e += struct.pack('<%dI' % len(spr_ids), *spr_ids)
        entries += e
        # otb node data (unescaped)
        nd = bytearray(struct.pack('<I', o['kind']['otb']))
        nd += bytes([0x10]) + struct.pack('<HH', 2, sid)
        nd += bytes([0x11]) + struct.pack('<HH', 2, cid)
        if o['minimap'] is not None: nd += bytes([0x21]) + struct.pack('<HH', 2, o['minimap'])
        if o['light']: nd += bytes([0x2A]) + struct.pack('<HHH', 4, *o['light'])
        if o['kind']['top']: nd += bytes([0x2B]) + struct.pack('<HB', 1, o['kind']['top'])
        if o['kind'].get('speed'): nd += bytes([0x14]) + struct.pack('<HH', 2, o['kind']['speed'])
        otb_nodes.append((o['kind'].get('group', 0), bytes(nd)))
        extra = '<attribute key="weight" value="20" />' if o['kind'] is PICK else o['kind'].get('xml', '')
        xml.append(f'<item id="{sid}" article="um" name="{o["name"]}"><attribute key="description" value="{o["desc"]}" />{extra}</item>')
    oentries = bytearray(); looktypes = {}
    for k, (okey, frames, anim) in enumerate(OUTFITS):
        looktypes[okey] = no + 1 + k
        w, h, _ = OUTF[k][0]
        # ordem do dat: fase -> direção (patternX) -> camada -> altura -> largura (tile 0 = canto inferior direito)
        if isinstance(frames, tuple):          # uma camada; uma imagem por fase, igual nas 4 direções (veículos v12)
            layers, nfr = 1, len(OUTF[k])
            spr_ids = [sprite_id(rec) for q in OUTF[k] for _ in range(4) for rec in q[2]]
        else:
            layers, nfr = len(frames[0][0]), len(frames)
            spr_ids = [sprite_id(rec) for q in OUTF[k] for rec in q[2]]
        e = bytearray()
        if anim: e.append(27)
        e.append(0xFF)
        e += bytes([w, h])
        if w > 1 or h > 1: e.append(32 * max(w, h))
        e += bytes([layers, 4, 1, 1, nfr])
        e += struct.pack('<%dI' % len(spr_ids), *spr_ids)
        oentries += e
    new_dat = bytearray(dat[:items_end]) + entries + dat[items_end:outfits_end] + oentries + dat[outfits_end:]
    struct.pack_into('<H', new_dat, 4, ni + len(OBJ))
    struct.pack_into('<H', new_dat, 6, no + len(OUTFITS))
    ids['_looktypes'] = looktypes
    # para o gerador do mapa: chaves que não bloqueiam a passagem e o tamanho (quadros) das peças grandes
    import objetos
    ids['_solto'] = sorted(o['key'] for o in OBJ if 12 not in o['kind']['dat'])
    ids['_grupo'] = {u: list(n) for u, n in objetos.GRUPO.items()}
    # otb: rebuild file from the parsed tree
    otb = open(OTB_IN, 'rb').read()
    root = tibia.parse_nodes(otb, 4)
    def esc(b):
        out = bytearray()
        for x in b:
            if x in (0xFD, 0xFE, 0xFF): out.append(0xFD)
            out.append(x)
        return bytes(out)
    out = bytearray(otb[:4]) + b'\xfe' + bytes([root.type]) + esc(bytes(root.data))
    for ch in root.children:
        out += b'\xfe' + bytes([ch.type]) + esc(bytes(ch.data)) + b'\xff'
    for grp, nd in otb_nodes:
        out += b'\xfe' + bytes([grp]) + esc(nd) + b'\xff'
    out += b'\xff'
    x = open(XML_IN, 'rb').read().decode('utf-8-sig')
    i = x.rindex('</items>')
    new_xml = x[:i] + '\n' + '\n'.join(xml) + '\n' + x[i:]
    blob = struct.pack('<II', spr_count, len(new_sprites)) + b''.join(struct.pack('<I', len(r)) + r for r in new_sprites)
    return dict(dat=bytes(new_dat), otb=bytes(out), xml=new_xml, blob=blob, ids=ids, spr_count=spr_count,
                n_sprites=len(new_sprites), n_items=len(OBJ), old_items=ni)


def patch_spr(src, dst, blob):
    """Reference implementation of the Windows patcher (used to test)."""
    old_count, add = struct.unpack_from('<II', blob, 0)
    recs = []; p = 8
    for _ in range(add):
        ln = struct.unpack_from('<I', blob, p)[0]; recs.append(blob[p + 4:p + 4 + ln]); p += 4 + ln
    s = open(src, 'rb').read()
    sig, cnt = struct.unpack_from('<II', s, 0)
    assert cnt == old_count
    offs = list(struct.unpack_from('<%dI' % cnt, s, 8))
    shift = 4 * add
    head_end = 8 + 4 * cnt
    data = s[head_end:]
    new_offs = [o + shift if o else 0 for o in offs]
    pos = head_end + shift + len(data)
    for r in recs:
        new_offs.append(pos); pos += len(r)
    with open(dst, 'wb') as f:
        f.write(struct.pack('<II', sig, cnt + add))
        f.write(struct.pack('<%dI' % len(new_offs), *new_offs))
        f.write(data)
        for r in recs: f.write(r)


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    r = build()
    open(os.path.join(out, 'Tibia.dat'), 'wb').write(r['dat'])
    open(os.path.join(out, 'items.otb'), 'wb').write(r['otb'])
    open(os.path.join(out, 'items.xml'), 'w', encoding='utf-8', newline='').write(r['xml'])
    open(os.path.join(out, 'novos_sprites.bin'), 'wb').write(r['blob'])
    import json
    json.dump(r['ids'], open(os.path.join(out, 'ids.json'), 'w'), indent=1)
    print('items', r['n_items'], 'sprites', r['n_sprites'], 'old items', r['old_items'], 'old sprites', r['spr_count'])
