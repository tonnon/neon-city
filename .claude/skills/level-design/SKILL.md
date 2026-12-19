---
name: level-design
description: Level design avançado de cidades e mapas para a Neon City (Tibia 8.60/OTX, mapa gerado em Python). Use sempre que o pedido envolver desenhar, reestruturar, avaliar ou melhorar o layout da cidade, de um distrito, rua, praça, prédio, interior, hunt, rota de NPC/veículo, fluxo de jogadores, navegação, posição de serviços (templo, depot, banco, lojas, treino, viagem) ou o mapa/minimapa — mesmo quando o usuário não fala "level design" (ex.: "está muito quadrado", "a cidade está sem graça", "onde coloco o banco?", "melhora esse distrito", "o mapa está confuso", "quero mais coisa pra fazer na cidade").
---

# Level design avançado — Neon City

Uma cidade principal de MMO não é cenário: é a ferramenta que o jogador mais usa. Ela precisa
(1) resolver as tarefas repetidas em poucos passos, (2) ser lembrada e navegada sem esforço,
(3) dar vontade de explorar e (4) ter cara própria em cada canto. Esta skill transforma pesquisa de
urbanismo e de level design em um processo aplicável ao gerador Python do projeto.

Leia conforme a necessidade:
- `references/principios.md` — os princípios com o porquê, a tradução para tiles do Tibia e as fontes.
- `references/cidade-hub-mmo.md` — o que uma cidade principal precisa ter (serviços, fluxos, conteúdo que prende).
- `references/tibia-ot.md` — restrições técnicas do Tibia 8.60/OTX que mudam decisões de design.
- `references/neon-city-kit.md` — como o gerador está organizado (citykit, neon7, zonas, validação, pôster).

## Processo (siga na ordem; cada etapa produz algo verificável)

### 1. Diagnóstico — medir antes de opinar
- Rode `python tools/ld_audit.py` (precisa do pack: `NEON_ASSETS`, ver neon-city-kit.md). Ele mede
  alcançabilidade a partir do templo, distâncias templo→serviços, becos sem saída, variedade de prédios,
  espaço aberto por zona, distância entre nós e repetição. Leia o relatório antes de propor mudanças.
- Gere a imagem: `python tools/map_poster.py` e olhe `mapa_out/neoncity_poster_preview.jpg` e os recortes
  por distrito. Descreva os problemas com o vocabulário abaixo (vias, bordas, distritos, nós, marcos,
  ritmo, legibilidade), não com "feio/bonito".

### 2. Intenção — o que o jogador faz aqui
Para a cidade e para cada distrito, escreva em uma linha: fantasia (como deve se sentir), funções
(o que se faz ali), público (nível/vocação), e o que o traz de volta. Um distrito sem função vira
enchimento; enchimento é o que deixa a cidade "quadrada".

### 3. Estrutura macro — do diagrama ao tile
Desenhe na ordem em que uma cidade real nasce, porque cada camada justifica a seguinte:
1. **Geografia e bordas**: água, muralha, desníveis. Bordas fortes (baía, canal, muralha) dão forma
   e orientação; uma cidade só com ruas retas não tem silhueta.
2. **Hierarquia de vias**: anel/expressa → avenidas radiais → ruas → becos/passarelas. Avenidas
   desalinhadas (em "T") e terminadas em um marco criam vistas; uma grade uniforme não cria nenhuma.
3. **Hub central**: o templo (spawn) numa praça que é o nó principal, com os serviços repetitivos a
   poucos passos e um marco alto visível (o "weenie"). Dos lados do hub saem os raios para os distritos.
4. **Distritos**: tamanhos diferentes, padrões de quadra diferentes (grade, labirinto, superquadra,
   canais, orgânico) e paleta própria (piso, parede, cor de neon, cor no minimapa).
5. **Nós e marcos**: um nó (praça/largo) a cada 2–3 telas de caminhada, cada distrito com um marco
   visível e um ponto de atividade.

### 4. Ritmo e microdesign
- Alterne **compressão e alívio**: beco estreito → praça; rua densa → orla aberta. A sensação de
  "chegada" vem do contraste.
- Fachadas viradas para a rua, portas no lado público, recuos variados, prédios de tamanhos e formas
  diferentes (L, U, T, pátio), quinas que viram a esquina. Evite mais de 3 prédios iguais seguidos.
- Verticalidade: telhados, passarelas, andares, metrô. Em visão de cima não há horizonte, então altura
  (andares desenhados deslocados no cliente), cor e piso fazem o papel de marco.
- Loops, não becos: todo caminho deve voltar a outro; um beco só existe se tiver recompensa
  (segredo, NPC, baú, vista).
- Cada distrito: 1 marco, 1 nó, 1 atividade repetível, 1 segredo, 1 transição clara de entrada.

### 5. Implementação no gerador
- Layout em `tools/neon7.py` (usa `tools/citykit.py`). Locais com nome são `landmark()`; NPCs se
  ancoram neles por prefixo de nome (`neon5.NPCS`) ou por posição explícita (`G.NPC_ANCHOR`), quando o
  prédio vizinho fica tão perto quanto o certo. Mudou o nome de um local? Atualize as âncoras.
- Antes de mexer em salas, escadas ou túneis, leia as armadilhas em `references/neon-city-kit.md`
  (paredes compartilhadas, escadas empilhadas, faixa do metrô sobre a escada).
- Prefira parâmetros por zona (tamanhos, formas, recuo, densidade) a ifs espalhados.
- Respeite as regras do CLAUDE.md (paredes, pontilhado nos sprites, `doMoveCreature(cid, dir, 16)`,
  nomes de homenagem).

### 6. Validação e iteração
- Técnica: `python tools/make_kit.py --sem-pack` (sem `--sem-pack` quando sprites/itens mudaram). Falha se
  houver porta bloqueada, NPC fora do piso, algo inalcançável a pé (inclusive cada andar e telhado de prédio
  com 2+ andares) ou problema na simulação de trânsito
  (`tools/traffic_sim.py`). Depois compile os Lua com lupa. Auditoria de design: `tools/ld_audit.py`.
  Imagem: `tools/map_poster.py`.
- Itere em ciclos curtos: mude uma coisa, meça, olhe a imagem. Registre no relatório o antes/depois.

## Metas numéricas (ponto de partida, ajuste com teste de jogo)
| Medida | Meta |
|---|---|
| Templo → depot | ≤ 20 tiles de caminhada |
| Templo → banco, poções, comida, ferramentas | ≤ 35 tiles |
| Templo → qualquer loja de equipamento | ≤ 70 tiles (ou viagem rápida) |
| NPCs, portas, locais alcançáveis a pé (ou por viagem) | 100% |
| Distância entre nós (praças/largos) | 25–45 tiles |
| Becos sem saída sem recompensa | 0 |
| Variedade de área dos prédios (coef. de variação) | ≥ 0,45 por distrito denso |
| Espaço aberto por distrito (praça, orla, pátio) | 15–40% |
| Saídas do templo | ≥ 2 (evita congestionamento) |

## Antipadrões que denunciam "cidade quadrada"
- Cidade dividida em células iguais por avenidas contínuas que atravessam o mapa todo.
- Quarteirões do mesmo tamanho, prédios do mesmo tamanho, recuos iguais, tudo alinhado.
- Enchimento sem função ocupando todo o espaço livre (sem praças, pátios, orla, respiros).
- Serviços espalhados longe do templo; templo enorme e vazio.
- Distritos que só mudam a cor do piso; nenhum marco visível; nenhuma rua termina em nada.
- Caminho único entre dois pontos; becos vazios; grandes vazios sem props.

## Formato da resposta ao propor ou revisar um layout
1. Diagnóstico (3–6 problemas, cada um com a medida ou a evidência visual).
2. Intenção (fantasia e funções).
3. Proposta macro (bordas, vias, hub, distritos, nós, marcos) — em lista ou diagrama ASCII.
4. Detalhes de ritmo e conteúdo por distrito.
5. Mudanças no código (arquivos/funções) e como validar.
