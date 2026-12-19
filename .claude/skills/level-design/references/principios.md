# Princípios de level design para cidades (com fontes)

Índice: 1 Imagem da cidade (Lynch) · 2 Hub-and-spoke e weenies · 3 Cidades de MMO · 4 Linguagem de
padrões (Alexander) · 5 Space syntax · 6 Loops e becos · 7 Compressão e alívio · 8 Marcos, trilhas e
revelação · 9 Orgânico x grade · 10 Verticalidade e camadas · 11 Legibilidade top-down · 12 Detalhe
segue o ritmo · 13 NPCs como marcos

Cada item: **ideia** → **por que funciona** → **como aplicar no Tibia/Neon City**.

---

## 1. Os cinco elementos de Kevin Lynch (The Image of the City, 1960)
- **Ideia**: as pessoas guardam uma cidade como vias (paths), bordas (edges: muros, orlas), distritos
  (áreas com caráter próprio), nós (cruzamentos/praças onde se decide) e marcos (objetos de referência).
- **Por quê**: é assim que o mapa mental se forma; cidades "imagináveis" são fáceis de navegar e de lembrar.
  Um estudo com jogos de mundo aberto (Wellesley) achou que jogadores lembram sobretudo de **marcos e
  bordas**, e que **NPCs** funcionam como um sexto elemento.
- **Aplicação**: toda zona nova deve declarar sua borda (canal, muralha, avenida, orla), seu nó (praça),
  seu marco (prédio alto, holograma, estátua) e seus NPCs-âncora. Marcos dão importância aos nós; os nós
  dão sentido aos marcos — coloque o marco *no* nó ou terminando a via que chega nele.
- Fontes: [The Image of the City](https://en.wikipedia.org/wiki/The_Image_of_the_City) ·
  [The Image of the Open World Game](https://cs.wellesley.edu/~pmwh/mvmap/papers/open_world_elements/open_world_elements.html) ·
  [Realism and legibility in open world level design](https://gamedeveloper.com/design/realism-and-legibility-in-open-world-level-design)

## 2. Hub-and-spoke e "weenies" (Disneyland, Scott Rogers GDC 2009)
- **Ideia**: uma via de entrada linear revela um marco central (o castelo); ao chegar no hub, novos marcos
  aparecem nas entradas de cada "land" e puxam o visitante para escolher. Hub central + raios para áreas temáticas.
- **Por quê**: o hub reduz a decisão a "qual raio?", e o marco à distância dá motivação sem setas.
- **Aplicação**: templo numa praça-hub; cada raio (avenida ou passeio diagonal) termina num marco do
  distrito; a avenida que chega ao hub termina num prédio icônico (vista terminada). Use um marco alto
  (torre com andares) visível de várias ruas.
- Fontes: [Level Layout, Disneyland Style](https://www.above-the-garage.com/wienies/) ·
  [Disneyland (Level Design Book)](https://book.leveldesignbook.com/studies/irl/disneyland) ·
  [Miracle of the Hub](https://www.csus.edu/indiv/s/shawg/articles/theme_parks/miracle.html) ·
  [GDC 2011: Motivating Players in Open World Games (Burgess)](http://blog.joelburgess.com/2011/03/gdc-2011-transcript-motivating-players.html)

## 3. Cidades de MMO: serviços agrupados, mas sem gargalo
- **Ideia**: as capitais que funcionam agrupam banco, leilão, correio e estalagem a poucos passos; a crítica
  recorrente é que juntar tudo *e* os portões no mesmo ponto cria engarrafamento. Serviços precisam de
  arquitetura distinta para não sumirem no cenário. Um hub dominante com cidades-satélite dá a vida social mais saudável.
- **Aplicação**: cluster de serviços em volta do templo (depot, banco, correio, poções) com várias entradas;
  portões e áreas de evento afastados do cluster; cada serviço com silhueta/cor própria e placa.
- Fontes: [So You Want to Build an MMO 8/18](https://medium.com/@alexander.bakharev_16063/so-you-want-to-build-an-mmo-8-18-world-design-level-architecture-c07798d17f1c) ·
  [Best city in an MMORPG (discussão)](https://forums.mmorpg.com/discussion/49705/best-city-in-an-mmorpg/p2) ·
  [WoW needs better city planners (discussão)](https://us.forums.blizzard.com/en/wow/t/world-of-warcraft-needs-better-city-planners/2281994)

## 4. A Pattern Language (Christopher Alexander)
- **Activity Nodes (30)**: concentre atividade em nós espaçados, cada um com uma pequena praça cercada de
  usos que se apoiam (lojas + serviço + lugar de ficar).
- **Small Public Squares (61)**: praças pequenas ficam cheias; grandes demais parecem desertas.
- **Promenade (31), Shopping Street, Night Life, T Junctions (50), Main Gateways (53)**: uma rua de passeio,
  uma rua comercial, vida noturna concentrada, cruzamentos em T (menos conflito, mais vista), portões marcados.
- **Aplicação**: praças de 10–20 tiles de lado (não 40); rua comercial principal; distrito noturno com bares
  juntos; portões da cidade com pórtico e marco.
- Fontes: [Summary of the Pattern Language](https://www.patternlanguage.com/apl/aplsample/aplsamplesummary.htm) ·
  [Pattern 30](https://urbigenous.net/a-pattern-language/pattern-030.html)

## 5. Space syntax: comércio onde a rede é mais integrada
- **Ideia**: ruas mais "integradas" (menos mudanças de direção para chegar a todas as outras; eixos longos e
  largos) concentram fluxo de pedestres e comércio.
- **Aplicação**: lojas de uso frequente na avenida principal e nas ruas que ligam o hub aos portões;
  becos e fundos de quadra para usos raros, segredos e residências.
- Fontes: [Space syntax](https://en.wikipedia.com/wiki/Space_syntax) ·
  [KTH: integração e aluguel comercial](https://www.kth.se/polopoly_fs/1.131785.1550157545!/Menu/general/column-content/attachment/3-3.pdf)

## 6. Loops em vez de becos
- **Ideia**: loop comunica "siga"; beco comunica "pare". Loops fazem o espaço parecer maior e economizam
  construção. Beco só quando leva a algo (recompensa, segredo, vista).
- **Aplicação**: toda rua/beco conecta em dois pontos; quarteirões atravessáveis; o auditor conta becos.
- Fontes: [Loopy design](https://www.gamedeveloper.com/design/loopy-design-encourages-longer-play-sessions) ·
  [Loops (Valve Developer Wiki)](https://developer.valvesoftware.com/wiki/Loops_(level_design))

## 7. Compressão e alívio (ritmo espacial)
- **Ideia**: espaço estreito aumenta tensão e velocidade; espaço aberto dá alívio, admiração e tempo para
  planejar. Ruas estreitas devem se alternar com praças, estacionamentos, rios (Bulavina, GDC 2024).
- **Aplicação**: becos da Cidade Murada desembocando num largo; orla da baía depois do porto; praça do templo
  depois da avenida.
- Fontes: [Level design room shapes](https://www.gamedeveloper.com/design/level-design-room-shapes) ·
  [Examining game pace](https://www.gamedeveloper.com/design/examining-game-pace-how-single-player-levels-tick) ·
  [GDC 2024 Urban Planning in Games (resumo)](https://igdshare.org/content/gdc2024-urban-planning-games)

## 8. Marcos em trilha, tamanhos variados e revelação gradual
- **Ideia**: em Breath of the Wild, formas triangulares de tamanhos variados escondem e revelam; os jogadores
  seguem uma trilha de marcos, não uma linha. Variar o tamanho dos obstáculos cria diversidade.
- **Aplicação**: alterne prédios grandes e pequenos; esconda o próximo marco atrás de uma quina e revele ao virar;
  coloque "migalhas" (hologramas, placas, NPCs) entre marcos.
- Fontes: [How Nintendo solved Zelda's open world problem](https://gmtk.substack.com/p/how-nintendo-solved-zeldas-open-world) ·
  [BotW: gravity to go forward](https://gamedeveloper.com/design/breath-of-the-wild-open-world-analysis-gravity-to-go-forward)

## 9. Orgânico x grade
- **Ideia**: cidades crescidas organicamente não têm padrão retangular regular; geradores procedurais
  costumam usar grade no centro planejado e traçado orgânico na periferia; hierarquia de vias (expressa →
  primária → secundária → acesso). Em mapas de tiles: evite mais de 3 peças iguais seguidas, evite vazios
  grandes e também evite "encher" para disfarçar layout ruim.
- **Aplicação**: grade só onde ela tem motivo temático (o distrito "simulação"); labirinto na cidade murada;
  superquadras nos megablocos; canais no distrito da chuva; trilhas orgânicas no ferro-velho.
- Fontes: [Galin et al. — procedural road networks](https://www.cs.purdue.edu/homes/bbenes/papers/Galin11CGF.pdf) ·
  [Lechner et al.](https://ccl.northwestern.edu/testsite/rp/cities/papers/cities.tr.pdf) ·
  [RPG Maker: Mapping towns](https://www.rpgmakerweb.com/blog/mapping-towns)

## 10. Verticalidade e camadas
- **Ideia**: cidades cyberpunk críveis empilham ruas, passarelas e telhados; em câmera de cima (The Ascent) não
  há marcos no horizonte, então a verticalidade e a luz substituem o horizonte.
- **Aplicação**: telhados nos prédios (andar de cima desenhado deslocado no cliente), torres com andares reais,
  passarelas entre telhados, metrô no subsolo, uma rota secreta pelos telhados.
- Fontes: [The Ascent: urban cyberpunk world](https://wireframe.raspberrypi.com/articles/exploring-the-urban-cyberpunk-world-of-the-ascent) ·
  [Night City: how it was built](https://domusweb.it/en/architecture/gallery/2020/12/21/night-city-how-the-cyberpunk-2077s-megalopolis-was-built.html)

## 11. Legibilidade em visão de cima e no minimapa
- **Ideia**: o jogador de Tibia navega pela tela (15×11 tiles) e pelo minimapa. Cor do piso, cor da luz e
  forma das bordas são os marcos que ele vê. Sinalização consistente ajuda (Legible London); auxílio demais
  sobrecarrega — seja explícito, mas com uma linguagem visual única.
- **Aplicação**: cada distrito com piso e neon próprios (o minimapa fica colorido por distrito); avenidas com
  faixa luminosa; placas na entrada de cada local; praças com piso diferente da calçada.
- Fontes: [Legible London](https://en.wikipedia.org/wiki/Legible_London) ·
  [GDC 2018 level design roundtable](https://www.gamedeveloper.com/design/gdc-2018-level-design-workshop-an-expert-roundtable-q-a)

## 12. O detalhe segue o ritmo do jogo
- **Ideia**: onde o jogador anda devagar (hub, mercado), mais detalhe; onde passa rápido (anel, expressa),
  formas grandes e proporção.
- **Aplicação**: props densos no hub e nos mercados; anel com mobiliário em ritmo regular e nada mais.

## 13. NPCs como marcos
- **Ideia**: o mesmo estudo de Wellesley mostra NPCs como referência de memória espacial.
- **Aplicação**: cada nó tem um NPC com fala característica; NPCs com voz (voices) perto de entradas puxam
  o jogador; vendedores ficam visíveis da rua (porta virada para o fluxo).

---

## Boas práticas da comunidade OpenTibia (OTLand)
- Comece pelo templo (o prédio mais importante); não faça templo enorme e vazio; não faça tudo quadrado.
- Depot com a mesma linguagem de paredes do templo; depot compacto, com andares se precisar crescer;
  impeça empurrar jogadores para fora do locker (baias).
- Fontes: [Temple mapping beginner](https://otland.net/threads/tibia-ot-temple-mapping-beginner.261384/) ·
  [How to create a good RPG city](https://otland.net/f480/how-create-good-rpg-city-4848/) ·
  [Cities with RPG touch](https://otland.net/threads/cities-with-rpg-touch-part-i.273230/)
