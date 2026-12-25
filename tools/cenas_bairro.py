"""cenas_bairro - os lugares que nasceram dos vazios entre as quadras: beira de canal, cantos do núcleo, passagens, portões e as
lajes gigantes dos megablocos.

Aqui as coordenadas são as do mapa (locais, 0..259), porque estes lugares não têm área própria no neon7: lugar() recorta o chão
livre de um retângulo (sem água, sem asfalto, sem calçada) e guarda em RESERVA, para o cenas_rua não pôr mais nada ali."""
import citykit as K
from citykit import PIDS as P, key, tiles, T
from cenas_rua import Largo, no_alto, Teto
from cenas_pracas import tenta, carro, ret, CORES

RESERVA = set()
CALCADA = set()
FEITOS = []


def lugar(nome, x0, y0, x1, y1):
    pts = {(x, y) for x, y in ret(x0, y0, x1, y1) if (x, y, 7) not in K.inside and K.gnd(x, y) is not None and K.gnd(x, y) not in K.WATER and (x, y) not in CALCADA}
    s = Largo(nome, pts); s.var = CORES; s.x0 = s.y0 = 0; RESERVA.update(pts); FEITOS.append((nome, x0, y0, x1, y1))
    return s


def asfalto(s, pts, k='asph_0'):
    s.pinta(pts, '@' + k)


# ================================================================== núcleo: os quatro cantos e a margem do canal
def cantos():
    s = lugar('Bicicletario da Estacao', 107, 95, 111, 103)
    s.cena('bicicleta_s 108 97; bicicleta_s 108 98; bicicleta_s 108 99; bicicleta_s 108 100; bicicleta_s 108 101; cavalete_2 110 96; trash_bin 107 103; planter 111 95')
    s = lugar('Jardim da Kirin', 147, 95, 151, 102)                    # onde os executivos fingem que descansam
    s.cena('fonte_carpas 148 97; bonsai 147 96; bonsai 151 96; bench 148 101; bench 150 101; planter 147 101; coluna_luz 151 100')
    s = lugar('Mesa dos Mestres', 107, 159, 111, 167)                  # os velhos do dojo jogam aqui depois do treino
    s.cena('''bambu 107 160; bambu 107 161; lanterna_pedra 111 160; cadeira_mad_e 108 162; mesa_xadrez 109 162; cadeira_mad_w 110 162
        mesa_mahjong 109 165; cadeira_mad_s 109 164; cadeira_mad_n 109 166; cadeira_mad_e 108 165; cadeira_mad_w 110 165; gato_preto2_e 107 167; pedra_zen 111 167''')
    s = lugar('Pista do Flin', 143, 159, 151, 167)                     # o fliperama vaza para a rua: pista de luz, som e quem não sabe dançar
    for x in range(145, 150):
        for y in range(161, 165): s.poe('pista_%d' % ((x + 2 * y) % 3), x, y)
    s.cena('''mesa_dj_s 146 160; caixa_som_s 145 160; caixa_som_s 149 160; puff 144 162; puff 144 164; puff 150 162; puff 150 164; jukebox_s 144 159; vending_rosa 150 159
        bench 145 166; bench 147 166; bench 149 166; cavalete_1 151 161; trash_bin 151 166; coluna_luz 144 166''')
    s.alto('bandeirolas-h', 144, 162, 7); s.alto('bandeirolas-h', 144, 165, 7)


def canal():
    s = lugar('Passeio das Cerejeiras', 171, 123, 174, 143)            # sentar de costas para o trânsito
    for i, y in enumerate(range(124, 143, 3)):
        tenta(s, '%s 173 %d' % (('cerejeira', 'bench', 'lanterna_pedra', 'bench')[i % 4], y))
    tenta(s, 'vara_pesca_e 174 130', 'vara_pesca_e 174 141', 'caixa_peixe 173 141', 'pomba 172 134')
    s = lugar('Columbario do Canal', 181, 124, 193, 142)               # a cidade não tem chão para túmulo: cada nicho é uma vida em 40 cm
    s.pinta({p for p in s.pts if p[1] > 124}, 'grama'); s.pinta(ret(186, 124, 188, 142), 'granito')
    for y in (127, 130, 133, 136): s.pinta(ret(182, y + 1, 192, y + 1), 'pedra')
    s.cena('''torii_s 185 124; cerca_viva-h 181 124 4; cerca_viva-h 190 124 4; santuario_s 187 140; lanterna_pedra 186 140; lanterna_pedra 188 140
        nichos-h 181 127 4; nichos-h 190 127 4; nichos-h 181 130 4; nichos-h 190 130 4; nichos-h 181 133 4; nichos-h 190 133 4; nichos-h 181 136 4; nichos-h 190 136 4
        lanterna_pedra 185 127; lanterna_pedra 189 127; lanterna_pedra 185 133; lanterna_pedra 189 133; flores 182 128; flores 184 131; flores 191 131; flores 183 134; flores 192 137; flores 190 128; flores 187 139
        bench 185 137; bench 189 137; cerejeira 184 140; cerejeira 191 140; bambu 193 139; bambu 193 140; pomba 190 141; gato_preto2_w 186 137; bonsai 188 139''')
    s = lugar('Pesqueiro do Canal', 189, 147, 193, 166)                # três quadros de margem, quatro varas e nenhum peixe de verdade
    tenta(s, 'vara_pesca_w 191 151', 'vara_pesca_w 191 154', 'vara_pesca_w 191 159', 'vara_pesca_w 191 162', 'caixa_peixe 193 151', 'lanterna_pedra 193 149', 'bench 193 154', 'lanterna_pedra 193 157', 'bench 193 160', 'fogueira_tambor 193 163',
          'lanterna_pedra 193 165', 'bicicleta_s 190 148')


def drive_in():
    """Cine Nuvem de Prata: a tela de costas para a passarela, três filas de carro com alto-falante na janela, projeção e lanche no fundo."""
    s = lugar('Cine Nuvem de Prata', 171, 147, 185, 165)
    asfalto(s, {p for p in s.pts if p[1] >= 152})
    s.cena('''tela_cinema_s 173 151; falante_poste 175 154; falante_poste 178 154; falante_poste 181 154; falante_poste 175 158; falante_poste 181 158; falante_poste 184 158; falante_poste 175 162; falante_poste 178 162
        cadeira_praia_n 176 158; cadeira_praia_n 177 158; caixote 178 158; guarita_s 180 161; food_truck_lamen_s 172 164; cavalete_1 171 153; coluna_luz 171 157; trash_bin 185 162; bench 183 163; bench 183 164; bicicleta_s 183 161''')
    for c, x, y in (('vermelho', 174, 153), ('preto', 177, 153), ('azul', 180, 153), ('amarelo', 174, 157), ('prata', 180, 157), ('laranja', 183, 157), ('ciano', 174, 161), ('van', 177, 161)): carro(s, c, 'n', x, y)


# ================================================================== Chiba e Chuva
def norte():
    s = lugar('Feira da Nin-Sei', 134, 25, 156, 29)                    # estrela de arremesso, deck quente, remédio sem bula; a porta do hotel fica livre
    for t, x in (('laminas', 135), ('lamen', 139), ('decks', 149), ('remedio', 153)): s.barraca(t, x, 26)
    s.cena('vending_ciano 142 25; vending_rosa 143 25; cavalete_0 147 26; trash_bin 134 28; caixote 138 26; sacos 152 26; terminal 156 26')
    s.alto('lanternas-h', 134, 31, 23)
    s = lugar('Domo das Memorias', 181, 70, 193, 82)                   # quem fabrica lembranças mora sozinha dentro do vidro
    s.pinta({(x, y) for x, y in ret(184, 73, 192, 81) if (x - 188) ** 2 + (y - 77) ** 2 <= 20}, 'pedra')
    s.cena('''domo 186 75; bench 183 76; bench 183 78; bench 192 76; lanterna_pedra 184 73; lanterna_pedra 192 73; lanterna_pedra 184 81; coluna_luz 187 81; coluna_luz 189 81; cavalete_2 191 79
        cerejeira 182 73; cerejeira 193 80; canteiro-h 186 73 5; unicornio 188 81; pomba 185 82; guarda_chuva 182 79''')
    s = lugar('Passeio do Ramal', 196, 80, 220, 82)
    tenta(s, 'cerejeira 198 81', 'bench 200 81', 'lanterna_pedra 202 81', 'cerejeira 212 81', 'bench 214 81', 'lanterna_pedra 216 81', 'banqueta_verm 197 82', 'banqueta_verm 199 82', 'banqueta_verm 201 82', 'cavalete_0 203 82')
    s = lugar('Margem da Piramide', 180, 86, 220, 88)
    tenta(s, 'lanterna_pedra 183 87', 'bench 185 87', 'cerejeira 188 87', 'bench 196 87', 'coluna_luz 198 87', 'bench 200 87', 'cerejeira 203 87', 'bench 211 87', 'lanterna_pedra 213 87', 'cerejeira 216 87', 'vara_pesca_s 199 82')
    no_alto('barco_lamen', 198, 85, 0, 6)                              # o junco encosta no cais: o balcão é a própria margem


# ================================================================== Cidade Murada
def murada():
    """os ofícios de Kowloon: dentista sem diploma, bolinho de peixe para a cidade inteira, mahjong, costura e a água que é de todos."""
    for andares in ((('barraco_a_e', 217, 126), ('barraco_c_e', 217, 127)), (('barraco_d_e', 217, 130), ('barraco_d_e', 217, 130), ('barraco_c_e', 217, 130)), (('barraco_b_e', 217, 133), ('barraco_a_e', 217, 133), ('barraco_d_e', 217, 134)),
                    (('barraco_a_s', 231, 149), ('barraco_b_s', 231, 149), ('barraco_a_s', 231, 149), ('barraco_c_s', 232, 149)), (('barraco_c_s', 226, 149), ('barraco_d_s', 226, 149)),
                    (('barraco_d_s', 214, 151), ('barraco_c_s', 214, 151)), (('barraco_b_s', 196, 163), ('barraco_a_s', 196, 163), ('barraco_d_s', 197, 163)), (('barraco_c_s', 200, 164), ('barraco_d_s', 200, 164))):
        for i, (k, x, y) in enumerate(andares):                        # cortiço: casa em cima de casa, encostada na parede que houver
            if i: no_alto(k, x, y, 0, 7 - i)
            else: lugar('Cortico', x, y, x + 2, y + 2).cena('%s %d %d' % (k, x, y))
    s = lugar('Rua dos Dentistas', 196, 147, 207, 151)
    for x in (197, 201, 205):
        s.cena('armario_med-h %d 147 2; monitor_vital_s %d 147; cadeira_ripper_s %d 148; banqueta_ciano %d 149' % (x, x + 2, x + 1, x)); s.alto('lona_' + ('azul', 'verde', 'azul')[x % 3], x, 147)
    s.cena('biombo-v 200 147 3; biombo-v 204 147 3; cavalete_2 196 150; cadeira_mad_n 202 151; cadeira_mad_n 203 151; trash 207 151')
    s = lugar('Bolinhos de Peixe', 222, 133, 231, 138)
    s.cena('''caixa_peixe 223 133; caixa_peixe 224 133; geladeira_s 225 133; bancada-h 226 133 2; fogao_s 228 133; fogao_s 229 133; pia_banheiro_s 230 133
        esteira-h 223 135 6; sacos 229 135; caixa_peixe 230 135; caixa_peixe 230 136; bobina 222 137; banqueta_verm 224 136; banqueta_verm 226 136; gato_preto2_w 229 137''')
    s.alto('lona_azul', 223, 133); s.alto('lona_verde', 226, 133); s.alto('lona_azul', 229, 133)
    s = lugar('Salao de Mahjong', 204, 162, 218, 165)
    for x in (206, 210, 214):
        s.cena('mesa_mahjong %d 164; cadeira_mad_s %d 163; cadeira_mad_n %d 165; cadeira_mad_e %d 164; cadeira_mad_w %d 164' % (x, x, x, x - 1, x + 1)); s.alto('lanternas-h', x - 1, 164, 3)
    s.cena('estante_bar-h 216 162 2; caixote 218 162; planta_1 204 165')
    s = lugar('Costureiras', 223, 162, 239, 165)
    for x in (224, 227, 230): s.cena('mesa_mad %d 164; banqueta_verm %d 165; sacos %d 164' % (x, x, x + 1))
    s.cena('arara_s 233 164; arara_s 235 164; manequim_0 237 164; manequim_1 238 164; abajur 232 164'); s.alto('varal-h', 224, 164, 6); s.alto('fios-h', 232, 164, 6)
    s = lugar('Casa das Bombas', 241, 155, 245, 165)
    s.cena('caixa_agua 242 156; caixa_agua 244 156; caixa_agua 242 158; caixa_agua 244 158; tubos 241 160; tubos 242 160; gerador 244 160; dutos-v 245 161 4; lava_roupa_s 241 163; lava_roupa_s 242 163; sacos 243 164; cadeira_mad_w 243 162')
    s.alto('varal-h', 241, 162, 5); s.alto('varal-h', 241, 165, 5)


# ================================================================== Kabuki
def kabuki():
    s = lugar('Racha dos Capsulas', 9, 155, 41, 160)                   # 200 metros de reta, semáforo roubado e a polícia a dois quarteirões
    asfalto(s, ret(12, 156, 40, 156) | ret(12, 158, 40, 158)); asfalto(s, ret(12, 157, 40, 157), 'dash_h')
    for y in (156, 157, 158): s.poe('linha_largada', 16, y); s.poe('linha_chegada', 38, y); s.poe('linha_chegada', 39, y)
    carro(s, 'moto', 'e', 14, 156); carro(s, 'moto', 'e', 14, 158)
    s.cena('''semaforo_largada 17 155; caixa_som_s 12 155; caixa_som_s 13 155; fogueira_tambor 19 160; placar_apostas_s 21 155; pneus 27 155; pneus 31 155; pneus 35 155; pneus 23 159; pneus 28 159; pneus 33 159; pneus 37 159
        cavalete_1 11 160; fogueira_tambor 40 155; pneus 40 159; pneus 41 159''')
    s.alto('bandeirolas-v', 16, 155, 5); s.alto('bandeirolas-v', 39, 155, 5)
    s = lugar('Fila da Arena', 65, 153, 71, 160)                       # a corda leva até a porta; o placar decide quem entra feliz
    s.cena('corda-v 67 154 5; corda-v 69 154 5; guarita_s 70 154; placar_apostas_s 65 160; caixa_eletronico_s 71 158; trash_bin 70 160; cavalete_1 66 153')
    s = lugar('Patio dos Lutadores', 65, 162, 90, 166)
    s.cena('''food_truck_taco_s 73 163; banqueta_rosa 73 165; banqueta_rosa 74 165; banqueta_rosa 75 165; mesa_rest 79 164; cadeira_mad_e 78 164; cadeira_mad_w 80 164; saco_pancada 68 162; saco_pancada 69 162; halteres_s 70 162
        bicicleta_s 66 165; caixa_som_s 81 162''')
    for x in (83, 85, 87): carro(s, 'moto', 's', x, 163)
    s.alto('lanternas-h', 72, 167, 10)


# ================================================================== Megablocos e Sprawl
def sul():
    s = lugar('Feira do Vao', 9, 213, 40, 218)                         # domingo entre dois prédios de trinta mil: vende-se o que o vizinho já teve
    for t, x in (('frutas', 18), ('roupas', 22), ('livros', 26), ('tv', 30), ('plantas', 34)): s.barraca(t, x, 214)
    s.cena('lava_roupa_s 10 215; lava_roupa_s 11 215; sacos 12 215; puff 10 217; cadeira_mad_e 38 216; mesa_xadrez 39 216; cadeira_mad_w 40 216; bicicleta_s 13 218; trash_bin 17 216; caixote 33 214; cavalete_2 21 216')
    s.alto('lanternas-h', 17, 218, 21)
    s = lugar('Pista do Vao', 41, 213, 62, 216)                        # a rampa foi porta de elevador em outra vida
    s.cena('halfpipe_s 43 214; caixa_som_s 50 216; bench 51 215; bench 52 215; trash_bin 53 215; sofa_rua_n 50 214; vending_amarelo 59 215; bicicleta_s 60 216')
    s = lugar('As Pilhas', 71, 208, 85, 213)                           # quando o chão acabou, o trailer subiu no telhado do outro
    s.cena('''trailer_a_s 72 210; trailer_b_s 79 210; andaime 76 211; andaime 83 211; gerador 71 213; tubos 72 213; fogueira_tambor 77 213; cadeira_praia_n 76 213; cadeira_mad_w 78 213
        caixa_agua 85 209; sacos 84 213; bicicleta_s 81 213; pneus 85 213''')
    for k, x, z in (('trailer_b_s', 72, 6), ('trailer_a_s', 72, 5), ('trailer_a_s', 79, 6), ('andaime', 76, 6), ('andaime', 83, 6), ('andaime', 76, 5)): no_alto(k, x, 211 if k == 'andaime' else 210, 0, z)
    no_alto('parabolica', 74, 211, 0, 4); no_alto('antena', 81, 211, 0, 5); no_alto('varal-h', 77, 212, 2, 6)


# ================================================================== portões da cidade
def portoes():
    """as três saídas estão fechadas pela Seção 6 até as caçadas: cancela na pista, concreto atrás e uma guarita que não dorme.
    Entra depois do neon_streets, que limpa o asfalto."""
    def peca(k, x, y):
        t = tiles.get(key(x, y, 7))
        if t and t['ground'] is not None and not t['items']: t['items'].append(P[k])
    def fila(base, eixo, x, y, n):
        for i in range(n): peca('%s_%s%s' % (base, eixo, 'f' if i == n - 1 else ''), x + (i if eixo == 'h' else 0), y + (i if eixo == 'v' else 0))
    def guarita(d, x, y):
        for i, (a, b) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))): peca('guarita_%s_%d' % (d, i), x + a, y + b)
    N = K.N
    fila('cancela', 'h', 127, -1, 5); fila('barreira', 'h', 127, -3, 5); guarita('s', 133, -3)
    fila('cancela', 'v', -1, 124, 5); fila('barreira', 'v', -3, 124, 5); guarita('e', -4, 121)
    fila('cancela', 'v', N, 116, 5); fila('barreira', 'v', N + 2, 116, 5); guarita('s', N + 1, 113)


# ================================================================== as duas lajes gigantes: um bairro em cima do prédio
def lajes(L):
    def teto(nome):
        b = L[nome]; z = b['z'] - b['floors']
        return Teto(b, z)
    s = teto('Megabloco H-11')                                          # U: água, festa e energia na barra; horta numa ala, pombal na outra
    s.cena('caixa_agua 1 0; caixa_agua 3 0; caixa_agua 5 0; caixa_agua 7 0; tubos 9 0; gerador 10 0; casa_maquinas 12 1; exaustor 2 3; exaustor 6 3')
    s.cena('''sofa_rua_s 17 0; tv_velha_s 17 3; caixote 19 0; churrasco 22 0; mesa_mad 22 3; cadeira_mad_s 22 2; cadeira_mad_n 22 4; cadeira_mad_e 21 3; cadeira_mad_w 23 3; mesa_mahjong 26 3; cadeira_mad_s 26 2; cadeira_mad_n 26 4; cadeira_mad_e 25 3; cadeira_mad_w 27 3
        caixa_som_s 24 0; caixa_som_s 25 0; cadeira_praia_s 28 0; cadeira_praia_s 30 0; painel_solar-h 34 0 4; painel_solar-h 39 0 4; painel_solar-h 34 2 4; painel_solar-h 39 2 4''')
    for y in (8, 10, 12, 14): tenta(s, 'horta-h 0 %d 4' % y)
    tenta(s, 'sacos 4 7', 'caixa_agua 0 6', 'bench 1 16', 'pomba 3 16', 'gaiolas-h 41 9 3', 'gaiolas-h 41 11 3', 'pomba 42 13', 'pomba 44 12', 'sacos 44 8', 'parabolica 41 6', 'antena 44 6', 'barraca_camping_s 41 14', 'cadeira_praia_s 44 15')
    no_alto('lanternas-h', s.x0 + 16, s.y0 + 5, 14, s.z - 1)
    s = teto('Bloco das Ameixeiras')                                    # o heliponto dos juízes no meio; em volta, a vida que eles atrapalham
    s.heliponto()
    s.cena('horta-h 1 1 4; horta-h 1 3 4; horta-h 1 5 4; horta-h 1 7 4; caixa_agua 6 1; caixa_agua 6 3; sacos 6 5; bench 6 7; quadra 1 15; cesta_s 4 14; bola 5 19; bench 9 17; bench 9 19')
    s.cena('''painel_solar-h 17 1 4; painel_solar-h 17 3 4; painel_solar-h 17 5 4; painel_solar-h 17 7 4; casa_maquinas 10 0; dutos-h 12 1 3; exaustor 10 4; exaustor 13 4
        sofa_rua_s 17 13; tv_velha_s 17 16; churrasco 20 13; mesa_mad 21 16; cadeira_mad_s 21 15; cadeira_mad_n 21 17; cadeira_mad_e 20 16; cadeira_mad_w 22 16; gaiolas-h 17 19 3; pomba 18 21; pomba 20 20; sacos 20 19; antena 22 20; parabolica 22 1; cadeira_praia_s 13 20; cadeira_praia_s 15 20; mesa_centro 14 20''')
    no_alto('varal-h', s.x0 + 16, s.y0 + 11, 7, s.z - 1); no_alto('varal-h', s.x0 + 1, s.y0 + 11, 7, s.z - 1)


def bairro(L, R):
    CALCADA.update((x + a, y + b) for x, y in R for a in range(-2, 3) for b in range(-2, 3))
    cantos(); canal(); drive_in(); norte(); murada(); kabuki(); sul(); lajes(L)
    return len(FEITOS)
