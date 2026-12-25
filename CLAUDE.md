# Neon City — OT Gabbana (Tibia 8.60 / OTX)

Projeto da cidade cyberpunk "Neon City" para o servidor OT Gabbana do Lucas. Fale em português.
O jogo fica em `C:\OT_Gabbana` (Servidor\, Cliente\, MariaDB). Os originais ficam em `C:\OT_Gabbana\Backup_NeonCity`
(criados pelo instalador) e as ferramentas leem os originais de lá automaticamente (`tools/otpaths.py`; ou defina OT_ROOT).

## Fluxo
1. Editar o gerador (tools/).
2. `python tools/make_kit.py` — gera itens/sprites (pack_out), o mapa (neon5_out), os scripts (server_out), valida tudo e atualiza
   `kit/NeonCity_v<VERSION>` (inclusive o LEIA.txt; apaga a pasta da versão anterior). `--sem-pack` reaproveita o pack_out quando sprites/itens não mudaram.
3. Fechar servidor e cliente e rodar `kit/NeonCity_v<VERSION>/INSTALAR.cmd` (DESFAZER.cmd volta tudo ao original).
4. Jogar pelo VS Code: tarefa "Neon City: jogar (meu PC)" (Ctrl+Shift+B) = `tools/jogo.ps1 jogar`: liga MariaDB, servidor
   e cliente, sempre no PC do Lucas (127.0.0.1; nunca apontar para o servidor de outra pessoa). GOD: conta neuromancer ("GOD Neuromancer").
5. Ao pedir um teste, posicione o GOD no ponto exato em vez de mandar dar /goto:
   `powershell -NoProfile -ExecutionPolicy Bypass -File tools/jogo.ps1 goto <x,y,z | templo | rua | construto | murada | ...>`.
   Deslogado: grava no banco (entra lá no próximo login). Logado: o globalevent neon_dev_goto.lua (instalado pelo jogo.ps1
   num bloco NEON DEV do globalevents.xml) lê Servidor\data\neon_goto.txt e teleporta em ~1 s. Lugares fixos em $LUGARES.
Requisitos: Python 3 + `pip install pillow numpy lupa scipy`.

## Arquivos
- tools/neon7.py: a cidade v7 (260x260 em X0=Y0=15380, town 104): geografia, vias, núcleo, 9 distritos (ZONES/district_at),
  metrô z8, rotas dos carros. Usa tools/citykit.py (prédios por união de retângulos com modelo de bordas, salas, escadas,
  preenchimento de quadras). tools/neon2.py é a v6 (legado, só referência).
- tools/neon_streets.py: ruas (asfalto, faixas, faixas de pedestre, meio-fio, mobiliário, vagas). Carro estacionado fica a 2 quadros ou
  mais da faixa, em baias recortadas na calçada (recorta_baias): a 1 quadro, o carro que anda aparece por cima dele. O build5 confere.
- tools/neon5.py: vida de rua sobre o neon7: faixas, decoração, posições de NPCs (âncora = landmark ou G.NPC_ANCHOR) e drones.
- tools/server5.py: NPCs (xml+lua), carros/drones NPC, actions, globalevents, spawns.
- tools/pack.py: itens (server id 32600+; os 204 primeiros são da v11 e não mudam de id), outfits e sprites. Peças da v12, todas em
  voxel (vox9.py): pisos.py, fachadas.py (famílias em FAM: corp, urbano, mega, tijolo, chuva, lata, porto, mx, vila), itens12.py
  (registro) e objetos*.py (mobília e cena). objetos.py traz a linguagem: `@ob(chave, nome, desc, kind, dirs, n)` e `@linha`;
  kind CAIXA = bloqueia sem esconder os andares de cima (empilhável), CHAO = tapete/marca, ARCH = passa por cima do jogador.
  Câmera dos objetos: CAM (a altura sobe na tela e deita só 0,4 px para a esquerda); a de 45° (`arq=True`) é só para o que acompanha
  parede (CAIXA, toldos, letreiros). Objeto em 45° parece achatado no chão. A peça não pode passar da borda direita/inferior do quadro
  (o cliente corta). Item novo entra no fim (itens12.registrar_v13 / objetos.V13) para os ids antigos não mudarem.
  sprites*.py e voxcar.py são legado.
- tools/vehicles.py: 12 tipos de veículo com câmera própria (a dos veículos originais do Tibia, não a dos prédios). 16 rumos = 16
  outfits seguidos (RUMOS: e, ese, se ... ene; lookType = base + rumo), cada um com a MESMA imagem nas 4 direções.
- Trânsito (server5.py gera neon_veiculo.lua; as constantes vivem só em tools/traffic_sim.py). Não desfazer:
  1. O npc.cpp vira todo NPC com walkinterval 0 para o sul uma vez por segundo. Era essa a "piscada" do carro: por isso o XML dos
     veículos tem walkinterval 2000000000 e a imagem não depende da direção.
  2. O servidor só envia pacotes a cada 62,5 ms (relógio de 15,625 ms). Passo reto = 187,5 ms (addEvent 180, velocidade 603), curva =
     375 ms (addEvent 117 x 3, velocidade 298). Fora desses múltiplos o carro treme.
  3. setCreatureSpeed derruba este servidor em quem não é jogador: use doChangeSpeed.
  Curva = um passo diagonal com 3 rumos intermediários. O corpo cobre 2 quadros (NEON_ROAD). Parado atrás de jogador, buzina e espera.
- Profundidade: andares recuam só pelo norte e oeste (citykit.erode); as faces sul e leste ficam alinhadas, senão o cliente esconde os
  andares de quem anda na rua. As quinas SO e NE usam um quadro cheio de fachada (fachadas.quina; `qr_` nas torres a prumo): só a parede
  inclinada deixa um triângulo do piso de dentro à mostra. Platibanda: 'pa_' nas bordas sul/leste, 'pb_' nas norte/oeste (_platibanda).
  O build5 falha se houver quina aberta. Peça suspensa sobre a rua vai no z6..z3 SEM piso (FLOAT/CAIXA/ARCH): nunca esconde andar.
  Porta em parede norte ou oeste não se vê de fora: prefira sul e leste. Sombra dos prédios cai para leste.
- Andares: neon7 12c monta estrutura, escadas (citykit.connect_floors; elevador, lance, rolante, madeira), interiores, telhados e praças,
  nessa ordem. ld_audit 'andares_inalcancaveis' é erro crítico no build5.
- Cenas (tudo que tem motivo para estar ali): cenas.py (ordem), salas.py (linguagem: `peca x y; corrida-h x y n; ^quadro col; <quadro
  linha; @vinheta x y`; o que não cabe vira aviso), temas.py (andares genéricos), cenas_lugares.py (prédios com nome), cenas_matrix.py,
  cenas_pracas.py (praças e telhados especiais), cenas_rua.py (sobras, telhados, letreiros, cordões), cenas_bairro.py (lugares feitos nos
  vazios, em coordenadas do mapa). O neon_streets limpa o asfalto depois das cenas: o que fica na pista entra em cenas.rua().
- tools/foto.py: prévia como o cliente mostra (`python tools/foto.py saida.jpg escala x0,y0,x1,y1[,z[,zmin]]`), segundos em vez de minutos.
- Matrix (neon7 seção 4): cada quadra tem um tema e só itens do tema; neon5 não põe lixo/poça/respiro no Matrix
  (clean). Nada de outdoor/holograma/poste solto lá.
  Backdoors (quadra 1,2): labirinto branco em 4 andares (regiões por andar ligadas por escadas, portas reais nas
  passagens, parede 'branco'), passarela no z4 até o Corredor do Chaveiro (4 andares). Château (quadra 2,3): galerias
  em volta de um vão sem piso no z6/z5, balaustrada (estilo 'balaustre', RAIL) e escadas feitas à mão.
- tools/tibia.py, catalog.py, render.py (prévia PNG), otbm.py, slice_otbm.py, readotbm.py.
- tools/build5.py: grava o mapa e valida (portas, NPCs, faixas, ld_audit, traffic_sim); sai com erro se algo crítico falhar.
- tools/ld_audit.py: auditoria de level design (alcance a pé, distâncias templo→serviços, becos, variedade, nós).
- tools/traffic_sim.py: simulação de trânsito em ms com todos os carros, igual ao neon_veiculo.lua. `bloqueios` põe jogadores na pista.
- tools/map_poster.py: mapa completo (pôster, distritos e andares em 32 px/tile) em mapa_out/. Rodar depois do make_kit.
- .claude/skills/level-design: skill de level design (processo, metas, princípios e como o gerador funciona).
- kit/_modelo: fonte do instalador (INSTALAR/DESFAZER .cmd CRLF, instalar.ps1/desfazer.ps1, sem código compilado para
  não acionar o antivírus), com o marcador __V__; o make_kit troca pela versão. Edite o instalador AQUI, nunca na pasta
  gerada. kit/NeonCity_vN é saída gerada. O instalador grava Backup_NeonCity\versao_instalada.txt e mostra "vA -> vB".

## Regras importantes
- Paredes: canto NW = peça pequena (pole), junção SE = peça L (corner), NE = horizontal, SW = vertical (wall_piece em citykit.py).
- Sprites do Tibia não têm transparência parcial: usar pontilhado. Objetos altos inclinam para cima-esquerda.
- doMoveCreature(cid, dir, 16) — nunca o flag padrão (atravessa paredes).
- Toda faixa tem piso de asfalto ROADG (velocidade 110); build5 confere. Nada de anel/sombra/peça solta desenhada no chão em volta
  do carro (eram as "manchas").
- Pontes: rua sobre a água original (WATER0) vira ponte em neon7 (seção 12b, BRIDGES; itens em post_streets);
  só é ponte se houver água dos dois lados do tabuleiro, senão vira cais (guarda-corpo, sem calçada nem pórtico);
  pórtico nunca no asfalto. neon_streets respeita G.NO_FURNITURE e G.NO_PARK.
- Nomes de homenagem, nunca marcas/personagens protegidos.
- Validar: portas livres, NPCs em piso andável, Lua sem erro de sintaxe, simulação de trânsito (build5 faz quase tudo;
  a sintaxe Lua se confere compilando server_out/**/*.lua com lupa).
- Versão: a cada kit novo entregue ao Lucas, suba VERSION em tools/neon7.py (só ali). Pasta do kit, INSTALAR.cmd,
  DESFAZER.cmd, mensagens do instalador, LEIA, mapa e pôster seguem sozinhos.
- Não importar BASE_RECEBIDA_PRIVADA.sql.
