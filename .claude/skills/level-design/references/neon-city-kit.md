# Como o gerador da Neon City está organizado (v7)

## Índice
1. Arquivos e fluxo
2. Coordenadas e modelo de tile
3. Primitivas do citykit (e as armadilhas de cada uma)
4. Como o neon7 monta a cidade
5. Vida de rua, NPCs e veículos (neon5)
6. Validação: build5, ld_audit, traffic_sim
7. Receita para mudar um distrito
8. Versão do kit

## 1. Arquivos e fluxo
| Arquivo | Papel |
|---|---|
| `tools/citykit.py` | Primitivas: estado global (tiles, edges, doors, inside, keep_clear, reserved, landmarks, buildings, nodes), prédios por união de retângulos, salas, escadas, preenchimento de quadras, cercamento de túneis, peças de parede. |
| `tools/neon7.py` | **A cidade.** Geografia, vias, núcleo, os 9 distritos, metrô, `ZONES`, `district_at`, rotas dos carros (`ROUTES`, `FLEET`), decoração pós-ruas (`post_streets`). |
| `tools/neon_streets.py` | Calçadas (faixa de 2 tiles), asfalto com faixas e faixas de pedestre, meio-fio, mobiliário, vagas. |
| `tools/neon5.py` | Vida de rua sobre o neon7: faixas dos carros, decoração, pontos dos NPCs (`NPCS`), drones, veículos, treinadores, reparo de passagens (`ld_audit.repair`) e terminais na ponta dos becos. |
| `tools/build5.py` | Grava o OTBM e os recortes do instalador, roda todas as validações e escreve `neon5_out/kit_info.json`. Sai com código 1 se algo crítico falhar. |
| `tools/server5.py` | NPCs (xml+lua), carros/drones NPC, actions, globalevents, spawns (inclui os treinadores como monstros) e manifesto. |
| `tools/make_kit.py` | Tudo em sequência: pack → build5 → server5 → copia para `kit/NeonCity_v<VERSION>` (modelos do instalador em `kit/_modelo`, marcador `__V__`) → gera `LEIA.txt`. `--sem-pack` reaproveita o `pack_out` quando sprites e itens não mudaram (economiza ~3 min). |
| `tools/ld_audit.py` | Auditoria de level design (alcance, distâncias, becos, variedade, uso do solo, nós). `--json` para saída de máquina. |
| `tools/traffic_sim.py` | Simulação de trânsito em milissegundos que reproduz o `neon_veiculo.lua` com todos os carros ao mesmo tempo. |
| `tools/vehicles.py` | Veículos em voxel (12 tipos em `TYPES`, estacionados em `PARKED`): render nas 4 direções por rotação real, 4 fases (rodas), outfit com 2 camadas (base cinza + template de cores). `python tools/vehicles.py` gera a prévia. |
| `tools/sprites7.py` | Peças das pontes (guarda-corpo, lateral com pilares, juntas, poste, pórtico). |
| `tools/sprites8.py` | Renderer voxel novo (`Vox` + `render`): fachadas `fach_urb`/`fach_mx` (cada andar com laje, peitoril, faixa de vidro e verga), platibandas `parap_<cor>`, lajes, equipamentos de telhado (AC, caixa d'água, antena, claraboia) e toda a decoração do Matrix. `preview()` gera `mapa_out/pecas_v8.png`. Objetos altos: no máximo ~1 andar (32 px) e sólidos, senão viram "tora deitada" na projeção 45°. |
| `tools/map_poster.py` | Pôster completo, recortes por distrito e por andar em `mapa_out/`. Rode depois do make_kit. |
| `tools/neon2.py` | Legado (v6). Só serve de referência. |

Ambiente: `neon5`, `ld_audit.py` e `traffic_sim.py` precisam de `NEON_ASSETS=<proj>/pack_out` e
`NEON_PACK_IDS=<proj>/pack_out/ids.json`. O make_kit e o map_poster definem essas variáveis sozinhos.
Dependências: `pip install pillow numpy lupa scipy`.

## 2. Coordenadas e modelo de tile
- Coordenadas locais 0..259, com `X0 = Y0 = 15380`. Absoluto = local + 15380. Há uma margem `OUT = 6` em volta.
- Templo em local (129,131) = `/goto 15509,15511,7`. Town 104.
- Andares: z7 é o térreo, z8 o subsolo (metrô, hangar, esgoto) e z6, z5, z4, z3 são andares e telhados.
  O cliente desenha cada andar acima deslocado (−1,−1). Props de telhado e toldos em z6 vão com +1 para
  aparecerem sobre o tile certo.
- `tiles[(x_abs, y_abs, z)] = {'ground', 'items', 'pz'}`. Um item pode ser `int`, `('desc', id, texto)` ou `(id, depot_id)`.
- Paredes são **bordas**. Uma borda 'N' no tile (x,y) é uma peça horizontal entre (x,y−1) e (x,y), e uma
  borda 'W' é uma peça vertical entre (x−1,y) e (x,y). A peça fica no próprio tile e o bloqueia.
  `finalize()` escolhe a peça pelas ligações: canto NW = poste, junção SE = L, só NE = horizontal, só SW = vertical.

## 3. Primitivas do citykit (e as armadilhas)
- `room(x0,y0,x1,y1)`: paredes no contorno (colunas x0 e x1, linhas y0 e y1) e interior x0+1..x1−1 × y0+1..y1−1.
  **Duas salas lado a lado (x1 de uma = x0 da outra) compartilham a coluna de parede.** Se você pular
  uma delas para abrir um saguão, a vizinha continua desenhando a parede compartilhada. Pule as duas ou
  mova a porta. Foi esse o bug da passarela do Bloco das Ameixeiras.
- `build(rects, doors_=[(lado, pos)])`: planta = união de retângulos com o mesmo contorno de `room`. As
  portas são calculadas **antes** de construir. Sem porta válida (parede reta com interior de um lado e
  rua do outro), devolve `None` e não constrói nada. Portas só ficam em parede reta. A frente e o fundo de
  cada porta entram em `keep_clear`.
- `can_build(rects, m)` recusa: fora do mapa, `reserved`, água, tile com item, borda existente,
  `keep_clear` e prédio a menos de `m` tiles. Use `reserve(pts, m)` para proteger praças, margens de canal
  e calçadas, porque a máscara do `infill` só é testada no ponto inicial.
- `infill(area, sizes, gap, shapes, front=…, open_p, mask)`: varre linha a linha e encaixa prédios de
  tamanho e forma sorteados (retângulo, L, T, recorte). A porta vai para o lado com maior nota de `front()`
  (3 rua/praça, 1 beco, 0 não), com bônus para o sul. `open_p` deixa respiros.
- `stairs(x,y,z)`: UP_STAIRS em (x,y,z) e buraco em (x,y,z−1). Chega-se em cima em (x,y−1,z−1).
  **Nunca empilhe escadas na mesma (x,y) em andares seguidos**, porque o buraco de uma cai sobre a outra.
  Desloque (ex.: 15→18, 11→13). O tile de chegada precisa ter piso. Em telhado, ponha um andaime de grade antes.
- `connect_floors(roofs=True)` (chamada no fim do neon7, antes do `finalize`): escada em cada lance de todo prédio
  de 2+ andares até o telhado, em (x,y) diferentes a cada andar, encostada na parede e longe da porta, com
  degrau, chegada e saída livres e alcançáveis pela porta. Lances já feitos à mão são respeitados. Rode-a depois
  de mobiliar os interiores (ela escolhe tiles livres). O `ld_audit` confere cada andar e telhado
  (`andares_inalcancaveis`, crítico no build5).
- `hole_down(x,y,z)`: buraco em z e escada em z+1. Embaixo, sai-se em (x,y+1).
- `enclose(pts, z)`: paredes em volta de um conjunto de pisos (túneis do metrô). A faixa de ligação
  **precisa incluir o tile da escada**, senão a parede cai em cima dela.
- `landmark(nome, x, y, z, ref)` dá nome a um local (pôster, LEIA, âncora de NPC). `node(nome, x, y)` é
  uma praça ou largo contado pela auditoria. `sign()` põe uma placa com texto.

## 4. Como o neon7 monta a cidade (ordem importa)
1. Geografia: canal em diagonal (`CANAL`, `canal_x(y)`), baía com costa diagonal, bacia redonda, ilha.
2. Vias: anel externo (w5), anel interno em cruz (w7), avenidas em "T" desencontradas (w7), ruas com
   cotovelo (w5). `road()` e `water()` pintam e reservam.
3. Núcleo: praça octogonal do templo com 4 eixos. Ao redor ficam depot, banco, mercado, dojo de treino,
   estação central, Kirin, hotel e a Torre Tessier, que fecha a vista da Avenida Norte (marco alto com heliponto).
4. Distritos, cada um com padrão próprio, função, marco, nó e segredo: Matrix (grade intencional com
   falhas), Chiba (denso, beco Nin-Sei), Chuva (canais, Pirâmide), Murada (labirinto murado e rota pelos
   telhados), Kabuki (rua de lojas), Megablocos (H-11 em U, passarela e parque), Sprawl (diagonal e
   sucata), Porto (armazéns, píeres, cais e farol).
5. Metrô (z8): anel sob o anel interno e 4 estações (Central, Sprawl, Kabuki, Chuva).
5b. Pontes (seção 12b): todo trecho de rua sobre a água original (`WATER0`, gravada antes das ruas) vira
   ponte: calçadas sobre a água dos dois lados, guarda-corpo nas bordas, lateral de concreto sobre a água ao
   sul/leste (os lados que a câmera enxerga), juntas nas cabeceiras e pórticos em terra. O piso entra aqui; os
   itens entram em `post_streets`. `NO_FURNITURE`/`NO_PARK` impedem mobiliário e carros parados no tabuleiro.
   Só é travessia (`crossing`) se houver água dos dois lados do tabuleiro; a ponta de rua que só avança sobre
   a margem vira cais: guarda-corpo (estendido até a terra firme) e lateral, sem calçada, junta nem pórtico.
5c. Profundidade (citykit `build`, flag `DEPTH` = pack com os itens v8): andares de cima usam a fachada do
   distrito (`fach_mx` no Matrix, `fach_urb` no resto); telhado ROOF_IRON/GLASS/TEAL vira laje + platibanda
   neon na cor de `PARAPET_COLOR[zona]`. ROOF_TAR (telhados andáveis da Murada) não muda. `rooftop(..., props=None)`
   põe equipamentos organizados (fileira de AC na borda norte, caixa d'água no NE, antena se ≥3 andares,
   claraboias na linha do meio); passar `props` explícito volta ao sorteio antigo. Nunca use o mesmo piso no
   chão e no telhado (era o que deixava o Matrix "flat").
5e. Backdoors e Château (Matrix): ver as funções `backdoors()`, `backdoor_bridge()` e `chateau()` do neon7. O
   labirinto usa células em coordenadas ímpares com paredes por borda (`_bd_medge`, estilo `branco`); as
   escadas são folhas forçadas do labirinto de cada andar (N = chegada, S = escada) e ligam regiões distintas.
   O vão do Château é feito tirando o piso (`tiles.pop`) no z6/z5 e contornando com `edge(..., 'balaustre')`.
5f. Andares mobiliados: `furnish_upper()` (neon7 12c) antes de `connect_floors()`. Tema por andar em `THEMES`;
   cada peça entra por `_Floor.put`, que recusa se o andar perder a conexão.
5d. Matrix (seção 4): grade de quadras 4×4, eixos de passeio com fluxo de código (`MX_FLOW`) e totem de código em
   cada cruzamento. Cada quadra tem um tema e só itens do tema (Construto, Saguão, Escritório, Coelho Branco,
   Programa de Treino, Bloco Corrompido, déjà vu, Restaurante, Estação Limbo, torres gêmeas, Corredor do
   Chaveiro, Sala do Arquiteto, Oráculo, Usina de Cápsulas, Doca). O neon5 não põe lixo, poça nem respiro no
   Matrix (`clean`). Nada de outdoor, holograma ou poste rosa solto lá.
6. `finalize()` transforma bordas em peças de parede.
7. Use `named(nome, rects, porta, zona, homenagem, …)` para prédios com nome: constrói, garante a porta,
   põe o landmark no tile de fora da porta e uma placa ao lado.
8. Use `fill_zone(área, zona, **kw)` para o enchimento: infill principal e uma segunda passada de
   quiosques 4–6 para fechar os vazios.
9. `ZONES` lista (chave, nome, subtítulo, cor, bbox) de cada distrito. `district_at(x,y)` classifica um tile
   (núcleo → murada → porto → chuva → chiba/matrix → kabuki/mega → sprawl). O pôster e a auditoria usam os dois.

## 5. Vida de rua, NPCs e veículos (neon5)
- `neon_streets.apply` refaz as calçadas e **remove sucata (postes, drones, carros, lampiões) de tiles
  z7 que não estejam "inside"**. Decoração de rua entra em `post_streets()` (neon7), que roda depois.
  O KEEP preserva água, asfalto, buracos, escadas e o piso das passarelas (madeira e grade).
- Formato de `NPCS`: `(nome, âncora, 'inside'|'outside'|'any', raio)`. A âncora é o prefixo de um landmark ou
  uma chave de `G.NPC_ANCHOR` (posição explícita). A busca (`spot`) anda a pé a partir da âncora e pega o
  primeiro piso livre do tipo pedido. **Cuidado:** com 'inside' ela pode entrar no prédio vizinho se ele
  estiver tão perto quanto o seu (aconteceu com o mercado aberto ao lado da estação). Nesses casos use
  `NPC_ANCHOR`. Renomeou um local? Atualize as âncoras.
- Rotas dos carros: polígonos fechados com lados retos (`ROUTES`), já deslocados para a faixa da direita
  com `offset_poly(poly, 1)`. O neon5 garante que todo tile de faixa é asfalto. A quantidade de carros por
  rota fica em `FLEET`.
- `FLEET` lista tipos de `vehicles.TYPES` por rota; cada unidade de um tipo pega a próxima combinação de cores
  (vai no XML do NPC, então um modelo vira vários carros).
- No servidor, cada carro tem o próprio laço de `addEvent` com passo = `ceil(1000*110/velocidade) + 4` ms, o
  tempo exato que o cliente leva para animar o passo no asfalto: por isso eles deslizam. Consequências:
  **toda faixa precisa de piso de asfalto ROADG (velocidade 110)** e todos os veículos usam a mesma velocidade
  (700), senão o de trás engasga atrás do da frente. O carro só anda se o 2º quadro à frente (ao longo da rota)
  não tem outro veículo; pula para frente só se ficar colado em algo que não é jogador por 10 s.
- Os carros usam `doMoveCreature(cid, dir, 16)`: nunca o flag padrão, que atravessa parede.
- Curvas: cada tipo tem 4 outfits diagonais (`vd_<tipo>_ne/se/sw/nw`), cada um com a mesma imagem nas 4 direções.
  No `neon_veiculo.lua`, `TURN[base] = {ne, se, sw, nw}` e `lookFor()` escolhem a diagonal pela dupla (direção
  anterior, direção nova); o outfit muda ANTES do `doMoveCreature` da esquina e volta ao base antes do passo
  seguinte. A versão antiga (2 outfits cw/ccw escolhidos pela direção da criatura, trocados depois do passo)
  dava o "flick" para o lado contrário.
- Altura dos veículos: `vehicles.tall()` estica tudo acima de 6 px (rodas) em 1,5×; `tall_k()` reduz o fator por
  tipo para caber no quadro 3×3 (frente/costas, diagonal e item estacionado de 64 px).

## 6. Validação
`build5.py` falha (e o make_kit para) se houver:
- porta com frente ou fundo bloqueado;
- NPC, drone ou veículo fora de piso andável, ou faixa bloqueada;
- NPC, porta, prédio ou cabine de treino inalcançável a pé a partir do templo (`ld_audit`);
- faixa com piso que não seja o asfalto de velocidade 110;
- na simulação de trânsito: carro fora da rota, carro travado de vez, carro colado no da frente, faixa usada
  nos dois sentidos, NPC ou drone nascendo na faixa, rota sem nenhuma volta completa (`traffic_sim`, 15 min).

`ld_audit.py` também mede (sem falhar) as metas da SKILL.md:
- distâncias templo → depot, banco, comida/poções, treino, loja de equipamento, metrô, barco e táxi;
- becos sem saída com e sem recompensa;
- áreas ao ar livre sem acesso;
- variedade (`cv_area`, `maior_repeticao`, andares);
- uso do solo por zona e espaçamento dos nós.

Os números da v7 servem de referência: depot 18, banco 34, comida/poções 27, treino 21, loja 62,
0 becos sem recompensa, 25 nós (mediana de 35 tiles entre vizinhos), 22 carros sem nenhum destravamento.

Os scripts gerados se validam assim:
- **Lua:** compile cada `server_out/**/*.lua` com `lupa` (`load(src)` sem executar).
- **XML:** `xml.etree` em cada `.xml`. Os três fragmentos (`neon_spawns.xml`, `neon_actions.xml` e
  `neon_globalevents.xml`) não têm raiz única: embrulhe-os em `<r>…</r>` para validar.

## 7. Receita para mudar um distrito
1. Edite a seção do distrito no `neon7.py`. Prefira parâmetros por zona (tamanhos, formas, `gap`, `open_p`)
   a casos especiais espalhados.
2. Teste rápido (2–3 s): `python -c "import neon7"` dentro de `tools/`. Os asserts de `named()` pegam
   prédio sem porta.
3. Validação completa (~1–2 min): `python tools/make_kit.py --sem-pack`.
4. Imagem (~1 min): `python tools/map_poster.py`. Olhe `mapa_out/neoncity_poster_preview.jpg`,
   `mapa_out/distritos/<n>_<zona>.png` e `mapa_out/andares/z<N>.png`. Para inspecionar um ponto, recorte
   `mapa_out/cache/z<N>.png` (32 px/tile, origem no local −6): pixel = (local + 6) × 32.
5. Registre o antes e o depois das métricas no relatório para o usuário.

## 8. Versão do kit
A cada kit novo entregue ao usuário, suba `VERSION` em `tools/neon7.py`: é a única fonte. O make_kit gera
`kit/NeonCity_v<VERSION>` (e apaga a pasta da versão anterior), copia os modelos de `kit/_modelo` trocando
`__V__` pela versão (título/texto do INSTALAR.cmd e DESFAZER.cmd, mensagens do instalar.ps1/desfazer.ps1) e a
versão também vai para o OTBM, o LEIA.txt e o pôster. Mudanças no instalador se fazem em `kit/_modelo`
(.cmd ASCII CRLF; instalar.ps1 UTF-8 com BOM, CRLF), nunca na pasta gerada. O instalador grava
`Backup_NeonCity\versao_instalada.txt` e mostra "Versao instalada antes: vA -> agora: vB". O `LEIA.txt` é gerado
pelo make_kit a partir do `kit_info.json`: não edite à mão.
Quem roda o INSTALAR.cmd é o usuário, com servidor e cliente fechados.
