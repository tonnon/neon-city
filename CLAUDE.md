# Neon City — OT Gabbana (Tibia 8.60 / OTX)

Projeto da cidade cyberpunk "Neon City" para o servidor OT Gabbana do Lucas. Fale em português.
O jogo fica em `C:\OT_Gabbana` (Servidor\, Cliente\, MariaDB). Os originais ficam em `C:\OT_Gabbana\Backup_NeonCity`
(criados pelo instalador) e as ferramentas leem os originais de lá automaticamente (`tools/otpaths.py`; ou defina OT_ROOT).

## Fluxo
1. Editar o gerador (tools/).
2. `python tools/make_kit.py` — gera itens/sprites (pack_out), o mapa (neon5_out), os scripts (server_out), valida tudo e atualiza
   `kit/NeonCity_v<VERSION>` (inclusive o LEIA.txt; apaga a pasta da versão anterior). `--sem-pack` reaproveita o pack_out quando sprites/itens não mudaram.
3. Fechar servidor e cliente e rodar `kit/NeonCity_v<VERSION>/INSTALAR.cmd` (DESFAZER.cmd volta tudo ao original).
4. Ligar o servidor (`C:\OT_Gabbana\JOGAR_NO_PC.cmd`) e testar. GOD: conta neuromancer, /goto 15509,15511,7.
Requisitos: Python 3 + `pip install pillow numpy lupa scipy`.

## Arquivos
- tools/neon7.py: a cidade v7 (260x260 em X0=Y0=15380, town 104): geografia, vias, núcleo, 9 distritos (ZONES/district_at),
  metrô z8, rotas dos carros. Usa tools/citykit.py (prédios por união de retângulos com modelo de bordas, salas, escadas,
  preenchimento de quadras). tools/neon2.py é a v6 (legado, só referência).
- tools/neon_streets.py: ruas (asfalto, faixas, faixas de pedestre, meio-fio, mobiliário, vagas).
- tools/neon5.py: vida de rua sobre o neon7: faixas, decoração, posições de NPCs (âncora = landmark ou G.NPC_ANCHOR) e drones.
- tools/server5.py: NPCs (xml+lua), carros/drones NPC, actions, globalevents, spawns.
- tools/pack.py + sprites*.py + vehicles.py: itens novos (server id 32600+), outfits novos (veículos e drones), sprites.
  vehicles.py = veículos em voxel (12 tipos em TYPES, estacionados em PARKED; outfit com 2 camadas: base cinza +
  template de cores, as cores de cada carro vão no XML do NPC); `python tools/vehicles.py` gera a prévia em mapa_out.
  Curvas: cada tipo tem 4 outfits diagonais (vd_<tipo>_ne/se/sw/nw), cada um com a MESMA imagem nas 4 direções;
  neon_veiculo.lua (TURN[base] = {ne,se,sw,nw}, lookFor) troca o outfit ANTES do passo da esquina e volta ao normal
  antes do passo seguinte. Nunca depender da direção que o cliente atribui ao carro na troca (era o "flick").
  Altura: tudo acima das rodas é esticado 1,5x (vehicles.tall/tall_k, cai sozinho para caber no quadro 3x3).
  sprites7.py = peças das pontes. sprites8.py = renderer voxel novo (Vox/render): fachadas fach_urb/fach_mx (andares
  com faixa de vidro e laje), platibandas parap_<cor>, laje, equipamentos de telhado e toda a decoração do Matrix.
  pack.py deduplica sprites iguais. voxcar.py é o renderer antigo (legado).
- Profundidade dos prédios (citykit.build): andares de cima usam a fachada do distrito (fach_mx no Matrix); telhado
  ROOF_IRON/GLASS/TEAL vira laje + platibanda neon (PARAPET_COLOR por distrito); rooftop() sem props = equipamentos
  organizados (fileira de AC ao norte, caixa d'água, antena, claraboias). ROOF_TAR (telhados andáveis) não muda.
- Andares: neon7 seção 12c chama citykit.connect_floors(): escada em cada lance de todo prédio de 2+ andares, do térreo
  ao telhado (alçapão na laje; platibanda bloqueia a passagem). ld_audit 'andares_inalcancaveis' é erro crítico no
  build5. Prédio novo com andares não precisa de escada manual; se tiver uma, o lance é respeitado.
- Matrix (neon7 seção 4): cada quadra tem um tema e só itens do tema; neon5 não põe lixo/poça/respiro no Matrix
  (clean). Nada de outdoor/holograma/poste solto lá.
  Backdoors (quadra 1,2): labirinto branco em 4 andares (regiões por andar ligadas por escadas, portas reais nas
  passagens, parede 'branco'), passarela no z4 até o Corredor do Chaveiro (4 andares). Château (quadra 2,3): galerias
  em volta de um vão sem piso no z6/z5, balaustrada (estilo 'balaustre', RAIL) e escadas feitas à mão.
- Andares de cima: neon7 12c furnish_upper() mobilia cada andar por tema (THEMES; MX_THEMES por nome no Matrix) só
  se o andar continuar conectado; depois connect_floors() põe as escadas (buraco conta como bloqueio e a chegada
  precisa alcançar a maior parte do andar). Andar mobiliado à mão ou com < 20 tiles fica como está.
- tools/tibia.py, catalog.py, render.py (prévia PNG), otbm.py, slice_otbm.py, readotbm.py.
- tools/build5.py: grava o mapa e valida (portas, NPCs, faixas, ld_audit, traffic_sim); sai com erro se algo crítico falhar.
- tools/ld_audit.py: auditoria de level design (alcance a pé, distâncias templo→serviços, becos, variedade, nós).
- tools/traffic_sim.py: simulação de trânsito em ms (reproduz o neon_veiculo.lua com todos os carros: passo de
  1000×110/velocidade + 4 ms, um quadro livre até o carro da frente, pulo só se colado em algo por 10 s).
- tools/map_poster.py: mapa completo (pôster, distritos e andares em 32 px/tile) em mapa_out/. Rodar depois do make_kit.
- .claude/skills/level-design: skill de level design (processo, metas, princípios e como o gerador funciona).
- kit/_modelo: fonte do instalador (INSTALAR/DESFAZER .cmd CRLF, instalar.ps1/desfazer.ps1, sem código compilado para
  não acionar o antivírus), com o marcador __V__; o make_kit troca pela versão. Edite o instalador AQUI, nunca na pasta
  gerada. kit/NeonCity_vN é saída gerada. O instalador grava Backup_NeonCity\versao_instalada.txt e mostra "vA -> vB".

## Regras importantes
- Paredes: canto NW = peça pequena (pole), junção SE = peça L (corner), NE = horizontal, SW = vertical (wall_piece em citykit.py).
- Sprites do Tibia não têm transparência parcial: usar pontilhado. Objetos altos inclinam para cima-esquerda.
- doMoveCreature(cid, dir, 16) — nunca o flag padrão (atravessa paredes).
- Veículos deslizam porque o passo do Lua = tempo de animação do cliente (1000×piso/velocidade). Por isso toda faixa
  tem piso de asfalto ROADG (velocidade 110) e todos os veículos usam a mesma velocidade (700); build5 confere o piso.
  Nada de anel/sombra/peça solta desenhada no chão em volta do carro (eram as "manchas").
- Pontes: rua sobre a água original (WATER0) vira ponte em neon7 (seção 12b, BRIDGES; itens em post_streets);
  só é ponte se houver água dos dois lados do tabuleiro, senão vira cais (guarda-corpo, sem calçada nem pórtico);
  pórtico nunca no asfalto. neon_streets respeita G.NO_FURNITURE e G.NO_PARK.
- Nomes de homenagem, nunca marcas/personagens protegidos.
- Validar: portas livres, NPCs em piso andável, Lua sem erro de sintaxe, simulação de trânsito (build5 faz quase tudo;
  a sintaxe Lua se confere compilando server_out/**/*.lua com lupa).
- Versão: a cada kit novo entregue ao Lucas, suba VERSION em tools/neon7.py (só ali). Pasta do kit, INSTALAR.cmd,
  DESFAZER.cmd, mensagens do instalador, LEIA, mapa e pôster seguem sozinhos.
- Não importar BASE_RECEBIDA_PRIVADA.sql.
