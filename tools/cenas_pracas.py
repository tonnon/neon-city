"""cenas_pracas - a cena de cada praça, mercado, pátio, parque e cais da Neon City.

Uma função por área (PRACAS[nome] = fn(largo)). Coordenadas relativas ao canto noroeste da área. Cada lugar responde a três
perguntas: por que as pessoas vêm aqui, qual é a peça que se vê de longe, e por onde se passa. O miolo dos caminhos fica livre;
o que é parecido fica junto (comida com comida, sucata com sucata). Tudo que pende no ar usa s.alto (andar de cima, sem piso)."""
import citykit as K
from citykit import PIDS as P, key, tiles, T, DESCE
from salas import AVISOS, Sala, NPC, quadros, corrida, tam
from cenas_rua import Largo, guia, no_alto, _segmentos_s, _segmentos_e, Teto

PRACAS = {}
CORES = dict(sofa='preta', polt='verde', cama='azul', banq='verm', planta='planta_1', quadro='quadro_a', cad='cadeira_mad', arc='arcade_0')


def praca(nome):
    def reg(fn):
        PRACAS[nome] = fn
        return fn
    return reg


ret = lambda x0, y0, x1, y1: {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}


def tenta(s, *ops):
    """coloca o que couber, sem reclamar do resto (calçadões estreitos, beiras irregulares). Devolve quantas peças entraram."""
    n0 = len(AVISOS); n = 0
    for q in ops:
        q = q.split(); n += bool(s.poe(q[0], int(q[1]), int(q[2]), *(int(a) for a in q[3:]), folga=False))
    del AVISOS[n0:]
    return n


def carro(s, cor, d, x, y):
    """carro estacionado: um grupo de quadros que bloqueia o tamanho do carro."""
    k = 'carro_%s_%s' % (cor, d)
    if k in P['_grupo']:
        s.poe(k, x, y)


def recorte(nome, x0, y0, x1, y1, z=7):
    """faixa de chão fora das áreas registradas (calçadão entre prédios), pelo retângulo."""
    return Largo(nome, {(x, y) for x, y in ret(x0, y0, x1, y1) if (x, y, z) not in K.inside and K.gnd(x, y, z) is not None}, z)


def na_agua(k, x, y):
    """barco, boia: só onde é água de verdade em toda a base."""
    ch = quadros(k, x, y)
    if all(K.gnd(a, c) in K.WATER and not T(a, c)['items'] for _, a, c in ch):
        for q, a, c in ch: T(a, c)['items'].append(P[q])
        return True
    return False


def telao(b, nome, face, em, z):
    """telão numa fachada: nome_0 no andar z e, se houver, nome_1 no andar de cima; em = primeiro tile da fachada."""
    for k in range(4):
        base = '%s_%d_%s' % (nome, k, 'h' if face == 'S' else 'v')
        if base not in P['_grupo']: break
        seg, f = (_segmentos_s if face == 'S' else _segmentos_e)(b, z - k)
        q = quadros(base, em, f) if face == 'S' else quadros(base, f, em)
        if not all((x if face == 'S' else y) in seg for _, x, y in q):
            AVISOS.append((b.get('name', '?').split(' - ')[0], z - k, 'telao %s fora da fachada %s %d (tem %s..%s)' % (base, face, em, seg[:1], seg[-1:]))); return False
        for i, x, y in q: T(x, y, z - k)['items'].append(P[i])
    return True


# ================================================================== NÚCLEO
@praca('Praca dos Teloes')
def _(s):
    # quem nasce vê o anel holográfico em cima, os telões em volta e uma linha de luz no chão para cada serviço
    s.cena('''coluna_luz 10 12; coluna_luz 10 18; coluna_luz 24 12; coluna_luz 24 18; coluna_luz 14 8; coluna_luz 20 8; coluna_luz 14 22; coluna_luz 20 22
        canteiro-h 5 6 5; cerejeira 4 7; cerejeira 10 5; bench 6 7; bench 8 7; trash_bin 10 7        # quatro ilhas verdes nas diagonais
        canteiro-h 25 6 5; cerejeira 30 7; cerejeira 24 5; bench 26 7; bench 28 7; trash_bin 24 7
        canteiro-h 5 23 5; cerejeira 4 23; cerejeira 10 22; bench 6 24; bench 8 24; trash_bin 10 24
        canteiro-h 25 23 5; cerejeira 30 23; cerejeira 24 22; bench 26 24; bench 28 24; trash_bin 24 24
        totem 13 3; totem 21 27; totem 2 13; totem 29 17                                              # mapa da cidade em cada entrada
        terminal 30 11; terminal 30 19; phone 3 18; phone 4 18
        banca_s 22 2; cavalete_2 21 3
        ramen_cart 9 26; banqueta_verm 8 27; banqueta_verm 9 27; banqueta_verm 10 27
        vending_ciano 23 26; vending_rosa 24 26; vending_amarelo 25 26''')
    s.alto('anel_holo', 16, 14)
    s.alto('holo_bailarina', 6, 20)
    # retirada expressa: uma ilha de cofres do depot à vista de quem nasce, dentro da zona de proteção (o prédio do depot fica logo atrás)
    for x in range(4, 8):
        for y in (14, 15):
            p = (s.x0 + x, s.y0 + y); assert p not in s.ocup, ('cofre', x, y); T(*p)['items'].append((K.LOCKER, K.DEPOT_ID)); s.ocup.add(p)
    s.cena('coluna_luz 3 14; coluna_luz 8 14')
    for x in range(2, 13):
        for y in range(12, 18): T(s.x0 + x, s.y0 + y)['pz'] = True
    guia('ciano', (122, 131), (121, 131)); guia('ciano', (122, 125), (112, 125)); guia('amarelo', (124, 138), (124, 141), (112, 141)); guia('verde', (136, 131), (143, 131))
    guia('rosa', (129, 138), (129, 149)); guia('roxo', (129, 124), (129, 113))


def nucleo(L):
    """fora da praça: a esplanada da torre e os telões das fachadas."""
    s = recorte('Esplanada da Torre', 112, 113, 146, 115)
    s.cena('canteiro-h 5 1 7; canteiro-h 23 1 7; coluna_luz 13 1; coluna_luz 21 1; bench 6 2; bench 8 2; bench 10 2; bench 24 2; bench 26 2; bench 28 2')
    t = L['Torre Tessier']
    telao(t, 'telao_marca', 'S', 127, 6); telao(t, 'telao_colonia', 'S', 115, 6); telao(t, 'telao_olho', 'S', 139, 6)
    telao(t, 'telao_gueixa', 'S', 128, 4)
    telao(L['Banco de Dados Central'], 'telao_carpa', 'E', 120, 6); telao(L['Banco Orbital'], 'telao_marca', 'E', 142, 6)
    telao(L['Hotel Sense/Net'], 'telao_gueixa', 'E', 152, 6); telao(L['Corretora de Dados Kirin'], 'telao_olho', 'S', 153, 6)
    telao(L['Corretora de Dados Kirin'], 'telao_lamen', 'S', 157, 6)
    # respiros entre os prédios do oeste e do leste
    s = recorte('Passagem dos Bancos', 98, 134, 111, 135); tenta(s, 'planter 1 0', 'bench 3 0', 'trash_bin 5 0', 'bench 7 0', 'planter 9 0', 'phone 11 0')
    s = recorte('Beco do Hotel', 98, 148, 111, 148); tenta(s, 'planter 1 0', 'planter 10 0')
    s = recorte('Calcada Kirin', 146, 118, 161, 119); tenta(s, 'planter 1 0', 'planter 13 0', 'bicicleta_s 3 0', 'bicicleta_s 11 0')
    s = recorte('Calcada do Fliper', 146, 147, 161, 148); tenta(s, 'bench 1 0', 'trash_bin 3 0', 'cavalete_1 11 1', 'bicicleta_s 13 1')


@praca('Mercado Central')
def _(s):
    # uma rua para cada fome: comida na frente, ervas e chás, peças e remédios (Kiosk-7), roupa e lâminas (Kaji), bichos e cartomante no fundo
    for j, linha in enumerate((('frutas', 'peixe', 'lamen'), ('plantas', 'sucos', 'cha'), ('pecas', 'remedio', 'bebidas'), ('roupas', 'laminas', 'tv'), ('bichos', 'cartas', 'livros'))):
        for i, t in enumerate(linha):
            s.barraca(t, 2 + 5 * i, 1 + 5 * j, {(1, 2): 'Mercado Central', (1, 3): 'Barraca do Kaji'}.get((i, j)))
        if j % 2: s.alto('lanternas-h', 1, 5 + 5 * j, 16)              # nas ruas sem banquinho embaixo
    s.cena('trash_bin 17 3; caixote 17 8; sacos 17 9; terminal 17 13; trash_bin 17 18; caixa_carga 17 23; caixote 17 24')


@praca('Dojo Neon')
def _(s):
    # jardim murado: torii de frente para a praça, caminho de pedra, água de um lado, jardim seco do outro, tatames no fundo
    s.pinta(ret(14, 0, 16, 9), 'pedra'); s.pinta(ret(20, 4, 26, 8), 'brita')
    s.cena('''torii_s 13 0; cerca_viva-h 0 0 13; cerca_viva-h 18 0 13; cerca_viva-v 0 1 8; cerca_viva-v 30 1 8; cerca_viva-v 0 12 5; cerca_viva-v 30 12 5; cerca_viva-h 0 17 31
        lanterna_pedra 13 2; lanterna_pedra 17 2; lanterna_pedra 13 5; lanterna_pedra 17 5; lanterna_pedra 13 8; lanterna_pedra 17 8
        fonte_carpas 5 3; cerejeira 2 3; cerejeira 10 3; bambu 2 6; bambu 3 6; bambu 2 7; pedra_zen 9 6; bonsai 4 7; bench 6 7; bench 7 7; bench 8 7
        cerejeira 19 2; santuario_s 23 2; lanterna_pedra 22 2; lanterna_pedra 24 2; pedra_zen 21 5; pedra_zen 24 6; pedra_zen 22 7; bonsai 26 4; arvore 28 3; bambu 28 6; bambu 28 7; bambu 27 7; bench 20 8
        biombo-v 5 14 3; biombo-v 9 14 3; biombo-v 13 14 3; biombo-v 17 14 3; biombo-v 21 14 3; biombo-v 25 14 3
        katanas-h 2 11 3; armadura 6 11; boneco_madeira 8 11; boneco_madeira 10 11; saco_pancada 20 11; saco_pancada 22 11; halteres_s 24 11; arsenal_s 26 11; katanas-h 27 11 2
        puff 11 11; puff 12 11; puff 18 11; puff 19 11''')
    s.npc('Dojo Neon', 15, 11)


@praca('Largo do Canal')
def _(s):
    # praça de chegada entre o núcleo e a Chuva: a fonte das carpas, sombra e um lugar para esperar olhando a água
    s.cena('''fonte_carpas 6 8; cerejeira 3 7; cerejeira 11 7; cerejeira 3 12; cerejeira 11 12; canteiro-h 5 6 5; bench 5 12; bench 7 12; bench 9 12
        totem 2 3; banca_s 5 2; cavalete_2 9 3
        ramen_cart 5 16; banqueta_verm 4 17; banqueta_verm 5 17; banqueta_verm 6 17; cadeira_mad_e 9 16; mesa_xadrez 10 16; cadeira_mad_w 11 16
        lanterna_pedra 14 6; assento-v 14 8 5; lanterna_pedra 14 14; coluna_luz 2 1; coluna_luz 2 19; coluna_luz 12 19''')


@praca('Largo do Sprawl')
def _(s):
    # quem dorme na rua fez sala de estar aqui: sofá, tambor aceso, e um contêiner de cada lado cortando o vento
    s.cena('''conteiner_verm_s 1 1; conteiner_azul_s 23 1; sofa_rua_s 13 3; fogueira_tambor 14 5; sofa_rua_n 13 7; cadeira_praia_e 12 5; pneus 16 5; tv_velha_s 16 3
        ramen_cart 6 6; banqueta_verm 5 7; banqueta_verm 6 7; banqueta_verm 7 7; gerador 9 6; sucata_a 1 8; trash 3 9; cacamba_s 24 8; pneus 26 8; bicicleta_s 20 8; caixote 21 5; sacos 22 5''')
    s.barraca('sucos', 7, 1); s.barraca('pecas', 18, 1)
    s.alto('fios-h', 6, 5, 16)


@praca('Largo da Doca')
def _(s):
    # o barco que a maré de 2049 deixou em terra virou canteiro e ponto de encontro
    s.pinta(ret(5, 1, 11, 4), 'brita')
    s.cena('barco_pesca_s 6 2; pedra_zen 5 3; pedra_zen 11 1; bobina 11 4; canteiro-h 6 4 4; bench 6 6; bench 8 6; bench 10 6; totem 1 1; caixa_peixe 2 6; caixa_peixe 3 6; paletes 1 7; bobina 15 7; coluna_luz 3 1; coluna_luz 13 1')
    s.barraca('peixe', 13, 3)


# ================================================================== MATRIX
@praca('Praca do Programa')
def _(s):
    # o programa de treino: a multidão de terno parada no meio do passo, duas correntes, e uma mulher de vermelho contra o fluxo
    s.cena('''chafariz 9 4; arvore 2 2; arvore 6 2; arvore 12 2; arvore 16 2; arvore 2 14; arvore 6 14; arvore 12 14; arvore 16 14; bench 4 2; bench 14 2; bench 4 15; bench 14 15
        phone 1 8; phone 17 8; banca_s 8 15; streetlight 1 5; streetlight 17 5; streetlight 1 11; streetlight 17 11; trash_bin 5 15; trash_bin 13 15; dama_verm_s 9 9''')
    n = 0
    for j, y in enumerate(range(4, 14)):
        for x in range(3 + (j * 3) % 4, 16, 4):
            if abs(x - 9) + abs(y - 9) < 3 or abs(x - 9) < 2 and y < 7 or (s.x0 + x, s.y0 + y) in s.ocup: continue
            s.poe('pedestre_%d_%s' % ((n * 2 + j) % 5, 'n' if x <= 9 else 's'), x, y); n += 1


@praca('Bloco Corrompido')
def _(s):
    # memória corrompida: tudo aqui é uma coisa certa no lugar errado, ou a mesma coisa copiada até travar
    r = K.random.Random(1999)
    for cx, cy, n in ((4, 4, 3), (12, 3, 2), (9, 9, 3), (3, 13, 2), (15, 12, 3)):           # manchas de piso que não carregou
        s.pinta({(cx + a, cy + b) for a in range(-n, n + 1) for b in range(-n, n + 1) if abs(a) + abs(b) <= n and r.random() < .8}, '@piso_glitch')
    s.cena('''streetlight 2 2; streetlight 3 3; streetlight 4 4; streetlight 5 5; streetlight 6 6        # o poste arrastado
        porta_backdoor_h0 9 7; porta_backdoor_h1 10 7                                                    # a porta sem parede
        gato_preto 13 6; gato_preto 13 8                                                                 # deja vu
        pedestre_0_s 11 2; pedestre_0_s 12 2; pedestre_0_s 13 2; pedestre_0_s 14 2                       # o mesmo homem, quatro vezes
        coluna_codigo 16 1; coluna_codigo 16 5; coluna_codigo 16 9; coluna_codigo 16 13; coluna_codigo 1 8; coluna_codigo 1 15
        bench 6 11; bench 7 12; bench 8 13; phone 4 10; phone 4 12; tv_velha_s 11 14; tv_velha_s 12 14; tv_velha_s 13 14; colher 10 11
        arvore 2 11; hydrant 7 2; hydrant 8 2; hydrant 9 2; cadeira_mad_s 12 10; cadeira_mad_n 12 12''')
    s.alto('pedestre_1_s', 9, 13); s.alto('bench', 5, 9)                                                # flutuando a dois metros do chão


@praca('Largo do Codigo')
def _(s):
    # a saída da simulação: pares de colunas de código fazem um portão atrás do outro, e os telefones que tocam ficam aqui
    s.cena('''coluna_codigo 15 1; coluna_codigo 18 1; coluna_codigo 15 6; coluna_codigo 18 6; coluna_codigo 15 11; coluna_codigo 18 11
        arvore 2 16; arvore 6 16; arvore 10 16; bench 4 16; bench 8 16; phone 2 13; phone 4 13; phone 6 13; streetlight 12 16; streetlight 0 14''')


def matrix(L, AREAS):
    """passarelas da simulação: árvore, banco e poste num compasso perfeito demais; e as pegadas do coelho até a toca."""
    ocupa = set().union(*(AREAS[n] for n in ('Praca do Programa', 'Bloco Corrompido', 'Largo do Codigo')))
    GX, GY = (30, 53, 76), (29, 51, 73); ciclo = ('arvore', 'bench', 'streetlight', 'bench'); n = 0
    def pode(x, y):
        return (x, y) not in ocupa and (x, y, 7) not in K.inside and (x, y, 7) not in K.keep_clear and K.free(x, y) and key(x, y, 7) not in K.edges \
            and not any(key(x + a, y + b, 7) in K.doors for a in (-1, 0, 1) for b in (-2, -1, 0, 1, 2)) and K.gnd(x, y) in MXG
    MXG = {P['p_mxgrid']}
    for x in (62, 66):                                                    # o Château recebe entre duas estátuas
        if pode(x, 93): T(x, 93)['items'].append(P['estatua_marmore'])
    for gx in GX:
        for i, y in enumerate(range(9, 94, 4)):
            for lado in (-2, 2):
                if min(abs(y - g) for g in GY) > 2 and pode(gx + lado, y): T(gx + lado, y)['items'].append(P[ciclo[i % 4]]); n += 1
    for gy in GY:
        for i, x in enumerate(range(9, 98, 4)):
            for lado in (-2, 2):
                if min(abs(x - g) for g in GX) > 2 and pode(x, gy + lado): T(x, gy + lado)['items'].append(P[ciclo[(i + 2) % 4]]); n += 1
    for (gx, gy) in ((30, 29), (76, 29), (30, 73), (76, 73)):             # as saídas: um telefone em cada cruzamento
        if pode(gx + 2, gy - 2): T(gx + 2, gy - 2)['items'].append(P['phone'])
    trilha = [(x, 28, 'e') for x in range(20, 88, 2)] + [(88, 28, 'n'), (88, 27, 'n'), (88, 26, 'n')]       # siga o coelho branco
    for x, y, d in trilha:
        t = tiles.get(key(x, y, 7))
        if t and t['ground'] is not None and not any(i for i in t['items']): t['items'].append(P['pata_' + d])
    return n


# ================================================================== CHIBA
@praca('Rua Nin-Sei')
def _(s):
    # três quadros de largura: o comércio encosta na parede norte e o resto é gente passando sob as lanternas
    ciclo = ('cavalete_0', 'vending_ciano', 'arcade_1_s', 'planter', 'cavalete_1', 'trash_bin', 'vending_rosa', 'caixote', 'cavalete_2', 'phone')
    for i, x in enumerate(range(1, 53, 4)):
        tenta(s, '%s %d 0' % (ciclo[i % len(ciclo)], x))
    for i, x in enumerate(range(3, 24, 5)):
        tenta(s, '%s %d 6' % (ciclo[(i * 3 + 1) % len(ciclo)], x))
    for x in range(28, 50, 7): s.alto('lanternas-v', x, 0, 3)
    s.alto('holo_carpa_laranja', 24, 2, z=5)


@praca('Largo Nin-Sei')
def _(s):
    # a noite de Chiba acaba na beira do canal: lámen, cartas e um banco de frente para a água
    s.barraca('lamen', 1, 1); s.barraca('cartas', 9, 1)
    s.cena('''cerejeira 1 9; cerejeira 7 9; bench 3 10; bench 5 10; lanterna_pedra 9 10; lanterna_pedra 11 8; lanterna_pedra 7 12; lanterna_pedra 13 5
        vending_ciano 6 1; vending_rosa 7 1; cavalete_0 5 3; bicicleta_s 2 12; trash_bin 0 6''')
    s.alto('lanternas-h', 1, 6, 9)


@praca('Largo dos Decks')
def _(s):
    # feira de deck usado: ninguém pergunta de quem era
    s.barraca('decks', 0, 0); s.barraca('tv', 6, 0); s.barraca('pecas', 0, 5)
    s.cena('terminal 7 6; terminal 9 6; puff 7 7; puff 9 7; caixote 4 1; trash_bin 4 6')
    s.alto('fios-h', 0, 4, 10)


# ================================================================== CHUVA
@praca('Praca da Piramide')
def _(s):
    # o adro da corporação: simetria, luz fria e um origami que alguém esqueceu de propósito
    s.cena('''coluna_luz 2 1; coluna_luz 8 1; coluna_luz 16 1; coluna_luz 22 1; canteiro-h 3 1 5; canteiro-h 17 1 5; estatua_marmore 9 3; estatua_marmore 15 3
        bench 4 3; bench 6 3; bench 18 3; bench 20 3; unicornio 13 2''')


@praca('Rua dos Animoides')
def _(s):
    # o mercado de animais artificiais: gaiola, aquário e aluguel de ração para quem quer enganar os vizinhos
    s.barraca('bichos', 1, 1); s.barraca('plantas', 8, 1); s.barraca('bichos', 15, 1)
    s.barraca('lamen', 1, 7); s.barraca('bichos', 8, 7, 'Rua dos Animoides'); s.barraca('peixe', 1, 13)
    s.cena('''fonte_carpas 15 7; cerejeira 13 13; bench 15 13; bench 17 13; coruja 13 2; gato_preto2_e 18 15; coruja 6 8; planter 12 10; planter 19 11; phone 6 14; guarda_chuva 12 15''')
    s.alto('lanternas-h', 1, 5, 18); s.alto('lanternas-h', 1, 11, 18)


@praca('Lamen do Dragao')
def _(s):
    # o balcão na chuva: quatro lados, um cozinheiro, e "dois, só dois" (quatro) no pedido
    s.cena('''fogao_s 3 2; geladeira_s 4 2; bancada-h 5 2 2; balcao_bar-v 2 3 3; balcao_bar-h 2 6 6
        banqueta_verm 1 3; banqueta_verm 1 4; banqueta_verm 1 5; banqueta_verm 2 7; banqueta_verm 3 7; banqueta_verm 4 7; banqueta_verm 5 7; banqueta_verm 6 7; banqueta_verm 7 7
        guarda_chuva 0 5; guarda_chuva 8 7; mesa_mad 11 5; cadeira_mad_s 11 4; cadeira_mad_n 11 6; cadeira_mad_e 10 5; cadeira_mad_w 12 5; caixote 0 1; trash 0 2; cavalete_0 9 7; phone 13 7''')
    s.alto('lona_verm', 2, 2); s.alto('lona_verm', 5, 2); s.alto('lanternas-h', 1, 9, 9)
    s.npc('Lamen do Dragao', 4, 4)


@praca('Largo das Pontes')
def _(s):
    s.cena('cerejeira 1 1; bench 2 2; coluna_luz 4 1; coluna_luz 7 1; cerejeira 10 1; totem 9 2; bench 1 5; bench 10 5; lanterna_pedra 3 5; lanterna_pedra 8 5')


@praca('Praca da Chuva')
def _(s):
    # a bailarina dança sobre a fonte desde que o teatro faliu; embaixo, bancos vazios, pombas e um guarda-chuva esquecido
    s.cena('''chafariz 9 3; cerejeira 2 1; cerejeira 16 1; bench 3 3; bench 5 3; bench 14 3; bench 16 3; guarda_chuva 5 4; pomba 7 4; pomba 11 2; pomba 12 4; pomba 8 5; coluna_luz 7 1; coluna_luz 12 1
        phone 18 5; trash_bin 1 5; puddle_rosa 10 5; puddle_ciano 4 5''')
    s.alto('holo_gigante', 8, 0)


# ================================================================== CIDADE MURADA
@praca('Beco da Murada')
def _(s):
    ciclo = ('sacos', 'caixote', 'trash', 'planta_1', 'caixa_carga', 'cavalete_0')
    for i, x in enumerate(range(3, 20, 4)): tenta(s, '%s %d 20' % (ciclo[i % 6], x))
    for i, y in enumerate(range(4, 16, 4)): tenta(s, '%s 25 %d' % (ciclo[(i + 2) % 6], y))
    for i, y in enumerate(range(27, 41, 4)): tenta(s, '%s 27 %d' % (ciclo[(i + 4) % 6], y))


@praca('Praca do Poco')
def _(s):
    # o único pedaço de céu da cidade murada: poço, horta comunitária, xadrez dos velhos e o santuário da esquina
    s.cena('''lanterna_pedra 4 3; lanterna_pedra 8 3; lanterna_pedra 4 7; lanterna_pedra 8 7; horta-h 0 1 4; horta-h 0 3 3
        cadeira_mad_e 9 1; mesa_xadrez 10 1; cadeira_mad_w 11 1; balanco_s 10 4; bench 10 6; santuario_s 1 9; lanterna_pedra 0 9; lanterna_pedra 2 9; puff 1 10
        banca_s 9 9; gaiolas-h 9 11 2; sacos 3 11; pomba 11 7''')
    s.alto('varal-h', 1, 3, 11); s.alto('lanternas-h', 1, 9, 11)


def telhados_da_murada(L):
    """a rota dos telhados: horta e pombal, a sala de estar ao ar livre, e o ninho de quem escuta a cidade inteira."""
    b1, b2, b3 = (next(b for b in K.buildings if b.get('name') == 'Telhado %d' % i) for i in (1, 2, 3))
    def teto(b):
        pts = {(x, y) for x, y in ret(b['bbox'][0] + 1, b['bbox'][1] + 1, b['bbox'][2] - 1, b['bbox'][3] - 1) if K.gnd(x, y, 6) is not None}
        return Teto(b, 6, pts)
    s = teto(b1); s.cena('horta-h 1 1 4; horta-h 1 3 3; caixa_agua 7 0; sacos 6 1; gaiolas-h 5 5 2; pomba 4 5')
    s = teto(b2); s.cena('sofa_rua_s 1 0; tv_velha_s 1 3; caixote 2 3; churrasco 5 0; mesa_mad 4 4; cadeira_mad_n 4 5; antena 0 5')
    s = teto(b3); s.cena('barraca_camping_s 5 0; racks-h 1 0 2; mesa_pc_s 3 0; cad_esc_n 3 1; parabolica 0 0; antena 9 0; antena 9 2; gaiolas-h 7 3 3; coruja 0 6; caixote 9 5; fogueira_tambor 6 5; cadeira_praia_e 5 5')
    s.npc('Ninho do Corvo', 4, 3)


# ================================================================== KABUKI
@praca('Praca do Kabuki')
def _(s):
    s.barraca('roupas', 1, 1); s.barraca('membros', 6, 1); s.barraca('lamen', 11, 1)
    s.cena('''totem 1 6; coluna_luz 6 8; coluna_luz 6 11; vending_ciano 9 8; vending_rosa 10 8; vending_amarelo 11 8; arcade_0_s 13 8; arcade_2_s 14 8
        bench 9 11; bench 11 11; bicicleta_s 13 11; cavalete_1 9 5; trash_bin 8 11; phone 0 11''')
    s.alto('holo_carpa_ciano', 6, 7, z=5); s.alto('bandeirolas-h', 1, 6, 14)


@praca('Mercado Negro')
def _(s):
    # atrás de uma muralha de contêineres: arma sem número, braço sem dono, deck sem nota. Dois exoesqueletos vigiam a entrada leste
    for i, c in enumerate(('verm', 'azul', 'cinza', 'verde', 'amar', 'azul')): s.poe('conteiner_%s_s' % c, 1 + 5 * i, 0)
    for i, c in ((0, 'verde'), (2, 'azul'), (3, 'verm')): s.alto('conteiner_%s_s' % c, 1 + 5 * i, 0)
    for j, linha in enumerate((('armas', 'membros', 'pecas', 'decks'), ('remedio', 'lamen', 'armas', 'bichos'), ('roupas', 'tv', 'cartas', 'membros'))):
        for i, t in enumerate(linha):
            s.barraca(t, 2 + 6 * i, 4 + 6 * j, 'Mercado Negro Kabuki' if (i, j) == (2, 1) else None)
        s.alto(('fios-h', 'lanternas-h', 'fios-h')[j], 1, 9 + 6 * j, 23)
    s.cena('''cabide_androides-h 26 4 4; caixa_som_s 25 4; mesa_cartas 28 7; puff 26 7; puff 27 8; puff 29 8; exo 29 10; exo 29 14
        sofa_rua_s 26 16; fogueira_tambor 27 18; sofa_rua_n 26 20; caixote 29 17; cofre_s 29 20''')


@praca('Garagem dos Nomades')
def _(s):
    # acampamento em roda (trailers por fora, fogo no meio) e, do outro lado, a oficina a céu aberto
    s.cena('''trailer_a_s 2 1; trailer_b_s 9 1; trailer_b_s 2 12; trailer_a_s 15 11; fogueira 9 7; sofa_rua_s 8 5; sofa_rua_n 8 9; cadeira_praia_e 6 7; cadeira_mad_w 12 7; cadeira_praia_s 11 5
        churrasco 15 3; mesa_mad 16 6; cadeira_mad_e 15 6; cadeira_mad_w 17 6; cadeira_mad_n 16 7; cadeira_mad_s 16 5; barraca_camping_s 8 12; barraca_camping_s 11 12; gerador 1 5; tubos 1 6; caixa_agua 1 9; bicicleta_s 18 2
        elevador_carro_s 25 1; motor 29 1; caixa_ferramentas_s 30 1; pneus 31 1; pneus 32 1; bancada-h 25 5 4; pneus 30 5
        guindaste 40 1; sucata_a 44 2; sucata_b 44 5; bobina 43 7; paletes 44 8; fogueira_tambor 22 8; caixote 21 10; conteiner_amar_s 34 1; caixa_carga 36 4; caixa_carga 37 4''')
    for i, c in enumerate(('laranja', 'preto', 'van', 'prata')): carro(s, c, 'e', 25 + 5 * i, 9)
    for i, c in enumerate(('vermelho', 'azul', 'amarelo')): carro(s, c, 'e', 25 + 5 * i, 13)
    s.alto('varal-h', 4, 5, 9); s.alto('lanternas-h', 4, 11, 12)


# ================================================================== MEGABLOCOS
@praca('Patio do H-11')
def _(s):
    # o quintal de trinta mil pessoas: quadra, brinquedos, macarrão e a árvore que é só luz porque a de verdade morreu
    s.cena('''quadra 1 2; cesta_s 4 1; bola 5 6; bench 1 9; bench 3 9; bench 5 9; bicicleta_s 1 11
        arvore_holo 12 6; canteiro-h 10 4 2; canteiro-h 14 4 2; bench 10 8; bench 14 8; pomba 11 9; planter 9 6; planter 16 6
        balanco_s 18 2; escorregador_s 20 2; bench 18 4; bench 20 4; vending_rosa 22 7; vending_ciano 23 7
        sofa_rua_s 4 11; fogueira_tambor 5 13; caixote 7 12; phone 15 12; trash_bin 16 12''')
    s.barraca('lamen', 18, 7)
    s.alto('varal-h', 1, 1, 9); s.alto('varal-h', 15, 1, 9); s.alto('lanternas-h', 9, 11, 8)


@praca('Parque Sintetico')
def _(s):
    # as últimas árvores: as holográficas nas bordas, as quatro cerejeiras de verdade em volta do lago, e um santuário no fim do caminho
    s.pinta(ret(9, 0, 10, 11) | ret(9, 21, 10, 30) | (ret(6, 12, 13, 20) - ret(7, 13, 12, 19)) | ret(0, 16, 5, 16) | ret(14, 16, 19, 16), 'pedra'); s.pinta(ret(2, 5, 6, 8), 'terra')
    s.cena('''arvore_holo 2 2; arvore_holo 6 1; arvore_holo 13 1; arvore_holo 17 2; arvore_holo 17 11; arvore_holo 2 23; arvore_holo 17 23; arvore_holo 3 32; arvore_holo 16 32
        cerejeira 5 11; cerejeira 15 12; cerejeira 5 21; cerejeira 15 21; bench 7 11; bench 12 11; bench 7 21; bench 12 21; lanterna_pedra 8 9; lanterna_pedra 11 9; lanterna_pedra 8 24; lanterna_pedra 11 24
        escorregador_s 2 6; balanco_s 5 7; bench 3 9; bola 6 9; mesa_mad 15 6; cadeira_mad_s 15 5; cadeira_mad_n 15 7; cadeira_mad_e 14 6; cadeira_mad_w 16 6; churrasco 17 7
        torii_s 7 27; santuario_s 9 31; santuario_s 10 31; lanterna_pedra 8 31; lanterna_pedra 11 31; bambu 6 30; bambu 6 31; bambu 7 32; bambu 13 30; bambu 13 31; bambu 12 32; bonsai 9 33; bonsai 10 33
        pedra_zen 3 26; pedra_zen 5 28; pedra_zen 15 27; gato_preto2_w 14 25; pomba 12 23; arvore 1 13; arvore 1 19; arvore 18 19''')


# ================================================================== SPRAWL
@praca('Praca da Sucata')
def _(s):
    # o tanque da guerra que ninguém rebocou: virou estátua, escorregador e ponto de encontro
    s.pinta(ret(4, 4, 8, 8), 'brita')
    s.cena('tanque_pensante_s 5 5; sucata_a 2 3; pneus 9 3; bench 4 10; bench 8 10; fogueira_tambor 2 7; cadeira_mad_e 1 7; cadeira_praia_n 2 8; gerador 10 7; bola 9 9; caixote 10 4; coluna_luz 4 2; coluna_luz 8 2')


@praca('Largo da Estacao Sprawl')
def _(s):
    s.cena('ponto_onibus_s 1 1; bench 2 3; trash_bin 5 1; totem 6 3; vending_rosa 12 1; vending_ciano 13 1; banca_s 15 1; bench 15 3; bicicleta_s 1 4; cavalete_0 14 4')


@praca('Ferro-Velho')
def _(s):
    # do portão, uma rua reta: pilhas de lata à esquerda, contêineres e carros mortos à direita, o guindaste no fundo e o Rato no escritório
    s.cena('''sucata_a 1 1; sucata_b 4 1; sucata_a 7 1; sucata_b 1 5; sucata_a 4 5; pneus 7 5; pneus 8 5; pneus 7 6; sucata_b 1 9; motor 4 9; motor 5 9; sucata_a 7 9
        conteiner_verm_s 16 1; conteiner_cinza_s 20 1; conteiner_verde_s 16 5; conteiner_azul_s 20 5
        guindaste 2 14; sucata_b 7 15; pneus 9 18; sucata_a 1 19; sucata_b 4 19; sucata_a 7 20; exo 10 13; tubos 1 23; bobina 3 23; bobina 4 23; sucata_a 6 23; pneus 9 24
        sucata_b 1 26; sucata_a 4 26; sucata_b 7 27; fogueira_tambor 11 27; cadeira_mad_e 10 27; robo_cobrador_s 10 22; cacamba_s 21 17; gerador 16 18; sucata_a 18 17; pneus 23 12''')
    s.alto('conteiner_amar_s', 16, 1); s.alto('conteiner_azul_s', 16, 5); s.alto('ima', 8, 15)
    for i, c in enumerate(('prata', 'azul')): carro(s, c, 'e', 15 + 5 * i, 9)
    for i, c in enumerate(('laranja', 'preto')): carro(s, c, 'e', 15 + 5 * i, 13)
    s.npc('Ferro-Velho do Rato', 12, 18)


# ================================================================== PORTO
@praca('Patio dos Armazens')
def _(s):
    s.cena('empilhadeira_s 1 1; caixa_carga 5 1; caixa_carga 6 1; caixa_carga 6 2; paletes 1 5; paletes 2 5; caixote 1 6; bobina 5 6; bobina 6 6')


@praca('Doca Leste')
def _(s):
    s.cena('conteiner_azul_s 0 0; conteiner_verm_s 6 0; guindaste 1 4; bobina 5 5; paletes 6 4; cabeco 10 3; cabeco 8 6; caixa_carga 11 1')
    s.alto('conteiner_cinza_s', 0, 0)


@praca('Cais do Barqueiro')
def _(s):
    # quem vai embora espera aqui
    tenta(s, 'banca_s 4 1', 'totem 3 1', 'bench 4 4', 'bench 6 4', 'cabeco 1 7', 'lanterna_pedra 8 2', 'catraca_s 6 7', 'catraca_s 8 7', 'bobina 9 4', 'caixote 10 4', 'cabeco 6 12')
    s.alto('lona_azul', 4, 3); s.alto('lona_azul', 7, 3)


@praca('Cais')
def _(s):
    # pilhas de contêiner em blocos (com um segundo andar de contêiner em cima), guindastes nos píeres, amarras na beira
    X, Y = s.x0, s.y0; cores = ('verm', 'azul', 'verde', 'cinza', 'amar'); n = 0
    for bx, by, nx, ny in ((2, 21, 3, 2), (22, 20, 3, 2), (62, 19, 2, 2), (70, 20, 1, 2)):
        for j in range(ny):
            for i in range(nx):
                c = cores[(n * 3 + j) % 5]
                if tenta(s, 'conteiner_%s_s %d %d' % (c, bx + 5 * i, by + 3 * j)) and (i + j) % 2 == 0:
                    s.alto('conteiner_%s_s' % cores[(n * 3 + j + 2) % 5], bx + 5 * i, by + 3 * j)
                n += 1
    tenta(s, 'guindaste 11 26', 'guindaste 24 27', 'guindaste 36 19', 'empilhadeira_s 18 19', 'empilhadeira_s 34 24', 'paletes 20 25', 'paletes 20 26', 'caixa_peixe 7 28', 'caixa_peixe 9 28', 'caixa_peixe 19 28', 'caixa_peixe 30 28',
          'bobina 3 28', 'bobina 15 28', 'bobina 28 28', 'caixa_carga 38 14', 'caixa_carga 39 14', 'bobina 36 5', 'bobina 37 5', 'paletes 40 6', 'caixote 41 6', 'empilhadeira_s 38 9', 'cacamba_s 36 1', 'tubos 43 3', 'tubos 43 4',
          'fogueira_tambor 38 21', 'sofa_rua_s 36 23')
    for (x, y) in sorted(s.pts):                                             # cabeços de amarração na beira d'água, a cada 5 quadros
        if (x + 2 * y) % 5 == 0 and any(K.gnd(x + a, y + b) in K.WATER for a, b in ((0, 1), (1, 0), (-1, 0))) and (x, y) not in s.ocup and (x, y, 7) not in K.keep_clear and K.free(x, y):
            s._grava([('cabeco', x, y)])


def baia(L):
    """o que boia: barcos de pesca nos píeres, lancha do barqueiro, boias na barra, o dirigível e a ilha do farol."""
    n = 0
    for k, x, y in (('barco_pesca_s', 151, 227), ('barco_pesca_s', 151, 232), ('barco_pesca_s', 141, 229), ('barco_pesca_s', 163, 230), ('lancha_s', 175, 227), ('lancha_s', 175, 231), ('barco_pesca_s', 182, 211), ('lancha_s', 192, 217),
                    ('boia', 185, 233), ('boia', 200, 240), ('boia', 176, 243), ('boia', 230, 250), ('boia', 240, 230), ('lancha_s', 207, 224), ('barco_pesca_s', 196, 246), ('boia', 212, 252), ('boia', 246, 216)):
        n += na_agua(k, x, y)
    for x, y, z in ((184, 206, 3), (176, 52, 3), (128, 60, 3)): n += bool(no_alto('dirigivel', x, y, 0, z))
    s = recorte('Ilha do Farol', 214, 230, 231, 246)
    tenta(s, 'pedra_zen 2 6', 'pedra_zen 12 3', 'pedra_zen 13 11', 'bench 10 6', 'bench 12 6', 'arvore 13 8', 'lanterna_pedra 7 5', 'lanterna_pedra 10 4', 'caixa_peixe 11 10', 'bicicleta_s 9 13', 'horta-h 10 12 3', 'pomba 11 8')
    return n


# ================================================================== CIDADE INTEIRA
def tetos_especiais(L):
    """os três telhados que contam história: o heliponto da Torre, o do Saguão (o resgate) e a luz do Farol."""
    def teto(nome):
        b = L[nome]; z = b['z'] - b['floors']; return Teto(b, z) if z in b['levels'] else None
    s = teto('Torre Tessier')
    if s:
        s.heliponto(); s.cena('casa_maquinas 0 0; ar_cond 2 0; ar_cond 3 0; antena -1 0; antena -1 -1; parabolica -3 1')
    b = L['Torre Tessier']                                                      # jardim suspenso da corporação, à vista da praça
    s = Teto(b, 5, b['levels'][5]['terraco'])
    s.cena('''canteiro-h 0 12 13; canteiro-h 18 12 13; cerejeira 2 11; cerejeira 7 11; cerejeira 11 11; cerejeira 20 11; cerejeira 24 11; cerejeira 29 11; bench 4 11; bench 9 11; bench 22 11; bench 26 11
        canteiro-v 0 0 9; bonsai 3 1; bonsai 3 4; bonsai 3 7; coluna_luz 13 11; coluna_luz 17 11; fonte_carpas 26 1; sofa_preta_s 26 5; mesa_centro 26 7; planta_1 25 5; planta_1 29 5; cadeira_praia_s 28 7; canteiro-v 30 0 9''')
    s = teto('Saguao do Edificio')
    if s:
        s.heliponto(); tenta(s, 'casa_maquinas 6 0', 'ar_cond 0 6', 'ar_cond 1 6', 'antena 8 8', 'parabolica 8 6')
    s = teto('Chateau do Merovingio')                                           # jardim francês: simétrico, podado e inútil, como o dono gosta
    if s:
        Largo.pinta(s, ret(0, 0, s.w - 1, s.h - 1), 'granito')
        s.cena('''fonte_carpas 4 4; estatua_marmore 2 3; estatua_marmore 8 3; estatua_marmore 2 7; estatua_marmore 8 7; canteiro-h 0 0 4; canteiro-h 7 0 4; cerca_viva-v 0 2 3; cerca_viva-v 0 6 3; cerca_viva-v 10 2 3
            bench 5 1; bonsai 5 0; mesa_rest 5 9; cadeira_mad_e 4 9; cadeira_mad_w 6 9; bonsai 0 10; planter 3 10; planter 7 10; coluna_luz 2 9; coluna_luz 8 9''')
    s = teto('Farol da Baia')
    if s:
        tenta(s, 'farol_luz 2 0', 'farol_luz 1 0', 'antena 0 0')


def pracas(A, W, R, L):
    feitas = 0
    for nome, pts in A.items():
        if nome in PRACAS and pts:
            s = Largo(nome, {p for p in pts if (p[0], p[1], 7) not in K.inside and K.gnd(p[0], p[1]) not in K.WATER}); s.var = CORES
            PRACAS[nome](s); feitas += 1
        else:
            AVISOS.append((nome, 7, 'praca sem cena'))
    nucleo(L); matrix(L, A); telhados_da_murada(L); baia(L); tetos_especiais(L)
    from cenas_bairro import bairro                 # os lugares que ocupam os vazios entre as quadras
    return feitas + bairro(L, R)
