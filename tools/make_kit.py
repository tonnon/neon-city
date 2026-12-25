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
shutil.rmtree('server_out', ignore_errors=True)
tarefas = [(a, subprocess.Popen([py, os.path.join(HERE, a[0]), *a[1:]], env=env)) for a in (('build5.py',), ('server5.py', 'server_out'))]      # mapa e scripts não dependem um do outro
falhou = [a[0] for a, p in tarefas if p.wait() != 0]
assert not falhou, 'falhou: %s' % falhou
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
novos = [m.group(0) for m in re.finditer(r'<item id="(\d+)"[^\n]*?</item>', x) if int(m.group(1)) >= 32600]
ids_novos = {v for v in json.load(open('pack_out/ids.json')).values() if isinstance(v, int)}
assert len(novos) == len(ids_novos), ('items.xml incompleto no kit', len(novos), len(ids_novos))      # até a v11 só saíam os ids 326xx
open(os.path.join(KIT, 'novos_itens.xml'), 'w', encoding='utf-8', newline='\n').write('\n'.join(novos))
sv = os.path.join(KIT, 'servidor'); shutil.rmtree(sv, ignore_errors=True); os.makedirs(sv)
shutil.copytree('server_out/data', os.path.join(sv, 'data'))
for f in ('neon_spawns.xml', 'neon_actions.xml', 'neon_globalevents.xml'):
    shutil.copy(os.path.join('server_out', f), sv)
m = json.load(open('server_out/manifest.json'))
open(os.path.join(sv, 'arquivos.txt'), 'w', newline='\r\n').write('\n'.join(f.replace('/', '\\') for f in m['files']) + '\n')
# catálogo dos veículos como estão no jogo (o antigo catalogo_veiculos_drones.png mostrava os carros velhos)
import vehicles
vehicles.preview(KIT)
if os.path.exists(os.path.join(KIT, 'catalogo_veiculos_drones.png')):
    os.remove(os.path.join(KIT, 'catalogo_veiculos_drones.png'))

# ---- LEIA.txt (gerado: novidades + NPCs e lugares com /goto)
info = json.load(open('neon5_out/kit_info.json', encoding='utf-8'))
V_ = info['version']
assert V_ == VERSION, (V_, VERSION)
L = [f'NEON CITY v{V_} - QUINAS, OBJETOS E VAGAS', '=' * 36, '',
     'Coloque esta pasta em C:\\OT_Gabbana\\%s (pode apagar a pasta da versao anterior).' % KIT_NAME,
     '1. Feche o servidor e o cliente.',
     '2. Rode INSTALAR.cmd (funciona por cima das versoes anteriores: sempre parte dos originais do backup).',
     '3. Ligue o servidor e o cliente. Com o GOD: /goto %d,%d,%d' % tuple(info['temple']),
     'Para desfazer tudo: DESFAZER.cmd', '',
     f'O QUE MUDOU NA v{V_}',
     '',
     '- As quinas dos predios fecham: a fachada vai ate a borda em todos os andares e nao aparece mais o piso de dentro.',
     '- A mureta dos telhados fica no prumo da fachada nos quatro lados.',
     '- Objetos redesenhados em pe, com a inclinacao dos objetos do Tibia e contorno mais nitido (moveis, plantas, estatuas,',
     '  armaduras, colunas, fontes, maquinas).',
     '- Os carros estacionados ficam em baias recortadas na calcada. Quem anda na faixa nao passa mais por cima deles.',
     '',
     'O QUE VEIO NA v12',
     '',
     'Profundidade',
     '- Todos os %d predios foram refeitos com volume: cada andar tem a propria fachada (janelas acesas, varandas,' % info['buildings'],
     '  letreiros), os de cima recuam em relacao ao de baixo e a sombra cai na rua. Da calcada se ve quantos andares ha.',
     '- Cada distrito tem o seu tipo de fachada, de piso e de telhado. O Chateau virou um palacio de pedra.',
     '- Lanternas, varais, fios, faixas, letreiros e dirigiveis passam por cima da rua, na altura do 1o e do 2o andar.',
     '- Telhados com uso: heliponto, horta, pombal, festa, painel solar, jardim. Todo andar se alcanca por escada ou',
     '  elevador, do terreo ao telhado (%d predios de 2 ou mais andares).' % info['audit'].get('predios_varios_andares', 0),
     '',
     'Veiculos',
     '- %d veiculos de 12 tipos, redesenhados com a mesma vista dos veiculos originais do Tibia, em 16 direcoes.' % info['vehicles'],
     '- Acabou o defeito da imagem virar para o lado errado no meio do caminho. Eram dois problemas: o servidor virava',
     '  todo NPC parado para o sul uma vez por segundo, e os passos chegavam ao cliente fora de ritmo.',
     '- Param atras de quem estiver na pista, buzinam e seguem quando a pista abre. Veja veiculos_catalogo.png.',
     '',
     'Lugares',
     '- Os vazios viraram lugares com motivo para existir: drive-in, columbario, domo das memorias, racha de motos, fila',
     '  da arena, feira da Nin-Sei, pista de danca do Flin, pista de skate, pilhas de trailers, jardins, pesqueiro e os',
     '  corticos, dentistas e oficinas da Cidade Murada.',
     '- Os interiores contam uma cena. No Construto: as duas poltronas, a TV e as pilulas. Tambem: o clube do Coelho',
     '  Branco, a cozinha da Oraculo, a sala do Arquiteto, a usina de capsulas, o conves da nave, a clinica do ripperdoc,',
     '  o ringue da Arena, o escritorio no topo da Piramide, as celas da delegacia.',
     '- As tres saidas da cidade estao fechadas com cancela e guarita ate as areas de caca ficarem prontas.',
     '',
     'Servicos',
     '- Cofres do depot no meio da praca do templo (%s passos). Banco a %s, comida e pocoes a %s, treino a %s.'
     % tuple(info['audit']['distancias'].get(k) for k in ('depot', 'banco', 'comida/ferramentas/pocoes', 'treino')),
     '- Kaji (Mercado Central): armas de iniciante, flechas e couro, a %s passos do templo.' % info['audit']['distancias']['lojas']['Kaji'],
     '',
     'Conserto do instalador',
     '- Ate a v11 ele registrava no servidor so os 100 primeiros objetos novos. Agora registra todos (%d).' % len(novos),
     '',
     'NPCS E ATIVIDADES',
     '- Banqueira Orbital (Banco Orbital): deposit, withdraw, balance, transfer.',
     '- Sarja (Couraca Neon, Kabuki): armaduras, capacetes, pernas e escudos (compra e venda).',
     '- Sensei Kuro e %d bonecos de treino no Dojo Neon, ao lado do templo.' % info['trainers'],
     '- Barqueiro (Cais do Barqueiro): barco para Styller por 100 gold.',
     '- Faroleira (Farol da Baia, na ilha): conta onde fica o segredo dos telhados.',
     '- Corvo (Ninho do Corvo, nos telhados da Cidade Murada): recompensa unica para quem achar.',
     '- Metro com 4 estacoes (Central, Sprawl, Kabuki, Chuva): operadores levam por 20 gold, ou va a pe pelo tunel.',
     '- Kiosk-7: corda, pa, mochila, pocoes basicas e tochas. Taxi voador: heliponto da Torre Tessier.',
     '- %d drones que escaneiam quem passa.' % info['drones'],
     '- Lojas: Doc Vik (pocoes), Dr. Waje (runas), Ono-Sanda (wands/rods), Mestre do Lamen e Ratzo (comida),',
     '  Pan Nomade (armas), Wakaku (compra loot), Hassan (doces e pelucias).',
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
