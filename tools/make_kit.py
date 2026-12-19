"""Rebuild everything and refresh kit/NeonCity_v<VERSION>: python tools/make_kit.py
(pack -> map -> server scripts -> kit). Then run kit/NeonCity_v<VERSION>/INSTALAR.cmd.
A versão vem só de VERSION em tools/neon7.py: a pasta do kit, o INSTALAR.cmd/DESFAZER.cmd e as mensagens do
instalador saem dos modelos em kit/_modelo (marcador __V__). Pastas de versões antigas em kit/ são apagadas.
--sem-pack: reaproveita o pack_out existente (sprites/itens não mudaram) e refaz só mapa, scripts e kit."""
import os, sys, json, re, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import otpaths as P
os.chdir(PROJ)
VERSION = int(re.search(r'^VERSION\s*=\s*(\d+)', open(os.path.join(HERE, 'neon7.py'), encoding='utf-8').read(), re.M).group(1))
KIT_NAME = 'NeonCity_v%d' % VERSION
KIT = os.path.join(PROJ, 'kit', KIT_NAME)
MODELO = os.path.join(PROJ, 'kit', '_modelo')
py = sys.executable


def run(*args, env=None):
    print('>', ' '.join(args)); subprocess.check_call([py] + list(args), env=env)


if '--sem-pack' in sys.argv and os.path.exists('pack_out/ids.json'):
    print('> pack_out reaproveitado (--sem-pack): so mapa, scripts e kit')
else:
    run(os.path.join(HERE, 'pack.py'), 'pack_out')
    import pack
    pack.patch_spr(P.SPR, 'pack_out/Tibia.spr', open('pack_out/novos_sprites.bin', 'rb').read())
env = dict(os.environ, NEON_ASSETS=os.path.abspath('pack_out'), NEON_PACK_IDS=os.path.abspath('pack_out/ids.json'))
run(os.path.join(HERE, 'build5.py'), env=env)
shutil.rmtree('server_out', ignore_errors=True)
run(os.path.join(HERE, 'server5.py'), 'server_out', env=env)
# pasta do kit com a versão atual; as de versões antigas saem (são só saída gerada)
for d in os.listdir(os.path.join(PROJ, 'kit')):
    if re.fullmatch(r'NeonCity(_v\d+)?', d) and d != KIT_NAME:
        shutil.rmtree(os.path.join(PROJ, 'kit', d)); print('> pasta antiga removida: kit/' + d)
os.makedirs(KIT, exist_ok=True)
for f in os.listdir(MODELO):                    # INSTALAR/DESFAZER .cmd e .ps1 com a versão (bytes: mantém CRLF e BOM)
    b = open(os.path.join(MODELO, f), 'rb').read().replace(b'__V__', str(VERSION).encode())
    open(os.path.join(KIT, f), 'wb').write(b)
for f in ('Tibia.dat', 'items.otb', 'novos_sprites.bin'):
    shutil.copy(os.path.join('pack_out', f), KIT)
for f in ('neon_area.bin', 'neon_town.bin'):
    shutil.copy(os.path.join('neon5_out', f), KIT)
x = open('pack_out/items.xml', encoding='utf-8').read()
open(os.path.join(KIT, 'novos_itens.xml'), 'w', encoding='utf-8', newline='\n').write('\n'.join(re.findall(r'<item id="326\d\d".*?</item>', x)))
sv = os.path.join(KIT, 'servidor'); shutil.rmtree(sv, ignore_errors=True); os.makedirs(sv)
shutil.copytree('server_out/data', os.path.join(sv, 'data'))
for f in ('neon_spawns.xml', 'neon_actions.xml', 'neon_globalevents.xml'):
    shutil.copy(os.path.join('server_out', f), sv)
m = json.load(open('server_out/manifest.json'))
open(os.path.join(sv, 'arquivos.txt'), 'w', newline='\r\n').write('\n'.join(f.replace('/', '\\') for f in m['files']) + '\n')
# catálogo dos veículos como estão no jogo (o antigo catalogo_veiculos_drones.png mostrava os carros velhos)
import vehicles
vehicles.preview(KIT, gif=False)
if os.path.exists(os.path.join(KIT, 'catalogo_veiculos_drones.png')):
    os.remove(os.path.join(KIT, 'catalogo_veiculos_drones.png'))

# ---- LEIA.txt (gerado: novidades + NPCs e lugares com /goto)
info = json.load(open('neon5_out/kit_info.json', encoding='utf-8'))
V_ = info['version']
assert V_ == VERSION, (V_, VERSION)
L = [f'NEON CITY v{V_} - A CIDADE REESTRUTURADA', '=' * 44, '',
     'Coloque esta pasta em C:\\OT_Gabbana\\%s (pode apagar a pasta da versao anterior).' % KIT_NAME,
     '1. Feche o servidor e o cliente.',
     '2. Rode INSTALAR.cmd (funciona por cima das versoes anteriores: sempre parte dos originais do backup).',
     '3. Ligue o servidor e o cliente. Com o GOD: /goto %d,%d,%d' % tuple(info['temple']),
     'Para desfazer tudo: DESFAZER.cmd', '',
     f'O QUE MUDOU NA v{V_}',
     '- Cidade redesenhada do zero: nada de quarteiroes iguais. Templo numa praca octogonal no centro, com',
     '  depot (%s passos), banco (%s), mercado com comida/ferramentas/pocoes (%s) e dojo de treino (%s) ao redor.'
     % tuple(info['audit']['distancias'].get(k) for k in ('depot', 'banco', 'comida/ferramentas/pocoes', 'treino')),
     '- Torre Tessier fecha a vista da Avenida Norte e tem saguao de passagem; heliponto no topo (taxi voador).',
     '- Anel interno em cruz + anel externo; avenidas chegam em "T" desencontradas; ruas com cotovelo.',
     '- Bordas fortes: canal em diagonal cortando a cidade, baia com costa diagonal, bacia redonda e a ilha do farol.',
     '- Cada distrito com padrao proprio: Matrix (grade perfeita de proposito, com falhas e deja vu), Chiba',
     '  (quadras densas e o beco Nin-Sei), Chuva (canais e pontes, Piramide de 3 andares), Cidade Murada',
     '  (labirinto murado com rota secreta pelos telhados), Kabuki (rua principal de lojas), Megablocos',
     '  (H-11 em U com passarela suspensa e o Parque Sintetico), Sprawl (diagonal e sucata), Porto (armazens,',
     '  pieres, cais e farol).',
     '- %d predios de tamanhos e formas variadas (L, recortes, T), %d pracas e largos, metro com 4 estacoes.'
     % (info['buildings'], info['audit']['nos']['quantidade']),
     '- Becos sem saida agora sempre tem um terminal hackeavel no fim (%d).' % info['audit']['becos_com_recompensa'],
     '- Transito novo: %d veiculos de 12 tipos (sedan, taxi, viatura, hatch, esportivo, superesportivo, van,'
     % info['vehicles'],
     '  picape, viatura voadora e 3 motos com piloto), cada um com cores proprias e rodas girando. Eles deslizam',
     '  de quadro em quadro (passo de %d ms, igual a animacao do cliente), mantem distancia do carro da frente e'
     % info['transito'].get('passo_ms', 162),
     '  buzinam se voce parar na pista. Sem manchas no chao em volta dos carros. Veja veiculos_catalogo.png.',
     '- Pontes de verdade onde as ruas cruzam o canal (%d): calcadas sobre a agua, guarda-corpo neon, lateral de'
     % info.get('pontes', 0),
     '  concreto com pilares, juntas de dilatacao, postes e porticos nas cabeceiras.',
     '- Todos os predios de 2 ou mais andares (%d) agora tem escada em cada andar, do terreo ao telhado. No'
     % info['audit'].get('predios_varios_andares', 0),
     '  telhado sai-se por um alcapao dentro da platibanda (que nao deixa cair). Antes, os andares de cima nao',
     '  tinham escada.',
     '- Curvas suaves de verdade: na esquina o carro faz o passo inteiro ja na diagonal (45 graus) e so depois',
     '  segue reto. A imagem da diagonal e a mesma em qualquer direcao e entra antes do passo: acabou o "flick"',
     '  para o lado contrario. Carros mais altos (lateral 1,5x), com volume como os objetos do mapa.',
     '- Backdoors (Matrix, quadra ao lado do Chaveiro): labirinto branco de portas e escadas em 4 andares; as',
     '  escadas ligam regioes diferentes de cada andar (o caminho sobe e desce, ha becos sem saida) e no 4o andar',
     '  uma passarela branca atravessa a rua ate o Corredor do Chaveiro.',
     '- Chateau do Merovingio (a luta da escadaria): salao de marmore com passadeira vermelha, escadarias',
     '  simetricas, galerias com balaustrada em volta do vao (de cima se ve o salao), estatuas, armaduras, armas',
     '  antigas e lareiras.',
     '- Andares de cima mobiliados (%d andares): no Matrix, escritorios do programador, sala dos operadores com'
     % info.get('andares_mobiliados', 0),
     '  cadeiras de conexao, racks de servidores, capsulas, o apartamento da Oraculo, o salao do Merovingio e os',
     '  corredores de portas do Chaveiro; nos outros distritos, apartamentos, escritorios, depositos, oficinas e',
     '  quartos de hotel.',
     '- Predios com profundidade: cada andar tem fachada com faixa de vidro, laje marcada e janelas acesas aqui e',
     '  ali; telhados viraram laje cinza com platibanda neon na cor do distrito e equipamentos organizados',
     '  (fileira de ar-condicionado, caixa d\'agua, antena com luz de balizamento, claraboias).',
     '- Distrito Matrix refeito: piso de grade verde com fluxo de codigo nos eixos, totens de codigo nos',
     '  cruzamentos e cada quadra com um tema (Construto, Saguao com detectores, Escritorio, Programa de Treino,',
     '  Restaurante, Estacao Limbo, Corredor do Chaveiro, Sala do Arquiteto, Oraculo, Usina de Capsulas),',
     '  sem lixo, poca ou outdoor solto.',
     '',
     'NOVOS NPCs E ATIVIDADES',
     '- Banqueira Orbital (Banco Orbital): deposit, withdraw, balance, transfer.',
     '- Sarja (Couraca Neon, Kabuki): armaduras, capacetes, pernas e escudos (compra e venda).',
     '- Sensei Kuro e %d bonecos de treino no Dojo Neon, ao lado do templo.' % info['trainers'],
     '- Barqueiro (Cais do Barqueiro): barco para Styller por 100 gold.',
     '- Faroleira (Farol da Baia, na ilha): conta onde fica o segredo dos telhados.',
     '- Corvo (Ninho do Corvo, nos telhados da Cidade Murada): recompensa unica para quem achar.',
     '- Metro com 4 estacoes (Central, Sprawl, Kabuki, Chuva): operadores levam por 20 gold, ou va a pe pelo tunel.',
     '- Kiosk-7 agora vende pocoes basicas e tochas; taxi voador com mais destinos (piramide, porto, parque).',
     '',
     'O QUE JA TINHA',
     '- %d drones que escaneiam quem passa.' % info['drones'],
     '- Lojas: Doc Vik (pocoes), Dr. Waje (runas), Ono-Sanda (wands/rods), Mestre do Lamen e Ratzo (comida),',
     '  Pan Nomade (armas), Kiosk-7 (corda, pa, mochila), Wakaku (compra loot), Hassan (doces e pelucias).',
     '- Madame Rouge (contrato de entrega, 1h), Morfeu (pilula vermelha/azul), A Oraculo (biscoito diario),',
     '  Detetive Gaff (teste Voight-Kampff), cabines telefonicas, maquinas de venda, teloes e terminais.',
     '', 'NPCS (/goto)']
for name, (x, y, z) in info['npcs']:
    L.append('  %-22s /goto %d,%d,%d' % (name, x, y, z))
L += ['', 'LUGARES (/goto x,y,z)', '-' * 30]
seen = set()
for nm, x, y, z, ref in info['landmarks']:
    k = nm.split(' - ')[0]
    if k in seen:
        continue
    seen.add(k)
    L.append(nm)
    L.append('    /goto %d,%d,%d    homenagem: %s' % (x, y, z, ref))
txt = '\n'.join(L) + '\n'
open(os.path.join(KIT, 'LEIA.txt'), 'w', encoding='latin-1', errors='replace', newline='\r\n').write(txt)
print('Kit atualizado em', KIT)
