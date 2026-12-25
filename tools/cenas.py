"""cenas - o que existe em cada lugar da Neon City, e por quê.

Ordem de uso (neon7, seção 12c): estrutura() abre os vãos dos átrios; interiores() mobilia andar por andar (os lugares com
nome por LUGARES, o resto pelos temas de USOS); telhados(), pracas() e rua() cuidam do lado de fora."""
import random
import citykit as K
from citykit import PIDS as P, key, tiles
from salas import Sala, AVISOS, NPC, semente, vazio
from temas import TEMAS, USOS
from cenas_lugares import LUGARES
import cenas_rua, cenas_pracas, cenas_bairro


def estrutura(L):
    """vãos dos átrios: de cima se vê o que acontece embaixo (e de baixo, as galerias). Cada andar é desenhado um tile para
    noroeste, então o vão anda um tile para sudeste a cada andar e o poço fica alinhado na tela."""
    b = L['Arena Pacifica']                               # o ringue visto das duas galerias
    for z, d in ((6, 1), (5, 2)): vazio(b, z, (71 + d, 137 + d, 80 + d, 146 + d))
    b = L['Bloco das Ameixeiras']                         # o átrio de quatro galerias sobre a praça interna
    for z, d in ((6, 1), (5, 2), (4, 3), (3, 4)): vazio(b, z, (18 + d, 230 + d, 31 + d, 243 + d))
    vazio(L['Usina de Capsulas'], 6, (38, 82, 46, 89))    # a passarela sobre as fileiras de cápsulas


def usos_do_predio(b, i):
    """temas dos andares de um prédio comum: térreo com comércio, miolo, topo. i = ordem do prédio no distrito."""
    terreo, meio, topo = USOS[b['zone']]
    n = b['floors']; r = [terreo[i % len(terreo)]]
    for k in range(1, n):
        r.append(topo[(i + k) % len(topo)] if k == n - 1 and n > 2 else meio[(i * 7 + k * 3) % len(meio)])
    return r


def interiores(L):
    """mobilia todos os andares. Devolve quantos andares ganharam cena."""
    feitos = 0; conta = {}
    nomes = {id(b): n for n, b in L.items()}
    for b in K.buildings:
        nome = nomes.get(id(b))
        if nome in LUGARES:
            feitos += LUGARES[nome](b) or 0
            continue
        i = conta.get(b['zone'], 0); conta[b['zone']] = i + 1
        for k, t in enumerate(usos_do_predio(b, i)):
            z = b['z'] - k
            if z in b.get('pronto', ()) or z not in b['levels'] or b['levels'][z]['kind'] != 'piso':
                continue
            s = Sala(b, z); TEMAS[t](s, random.Random(semente(b['bbox'], z, t))); feitos += 1
            b.setdefault('usos', {})[z] = t
    return feitos


telhados = cenas_rua.telhados
pracas = cenas_pracas.pracas


def rua(L, A, R, W, zona):
    """depois do neon_streets (calçadas, faixas e postes prontos): fachadas, camada suspensa, becos e sobras entre prédios."""
    reservado = set().union(cenas_bairro.RESERVA, *A.values())
    n = cenas_rua.fachadas(L)
    n.update(cenas_rua.suspensos(R, zona))
    n['becos'] = cenas_rua.becos(R, zona, reservado)
    cenas_bairro.portoes()
    n['bolsoes'] = cenas_rua.bolsoes(R, W, zona, reservado)
    return n
