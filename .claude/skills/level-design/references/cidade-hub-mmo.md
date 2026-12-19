# O que uma cidade principal de MMO precisa ter

Use como checklist ao criar ou revisar a cidade. Marque o que existe, onde está (coordenada) e a
distância de caminhada até o templo (o auditor `tools/ld_audit.py` calcula).

## 1. Tarefas repetidas (o "loop de manutenção") — perto do templo
| Serviço | Por que perto | Meta |
|---|---|---|
| Templo (spawn) com 2+ saídas | todo login/morte começa aqui | — |
| Depot com baias (lockers) + mailbox | guardar loot a cada volta da hunt | ≤ 20 tiles |
| Banco (deposit/withdraw/transfer) | ouro entra e sai a cada viagem | ≤ 35 |
| Poções/runas básicas | reabastecer antes de sair | ≤ 35 |
| Comida e ferramentas (corda, pá) | consumíveis | ≤ 35 |
| Comprador de loot | vender após a hunt | ≤ 50 |
| Viagem rápida (táxi, metrô, barco) | conectar distritos e outras cidades | um ponto no hub |

## 2. Progressão e equipamento — na rua comercial
- Armas e munição, armaduras/escudos/elmos/pernas/botas, wands e rods, runas completas, poções completas.
- Agrupe por "rua comercial" com vitrines viradas para a avenida mais integrada (space syntax).

## 3. Atividades que prendem o jogador
- **Treino**: sala de treino com baias (monstros de treino), longe do caos, mas fácil de achar.
- **PvP / evento**: arena; praça de eventos com telões.
- **Quests e repetíveis**: contratos (entrega), diárias (biscoito, teste), enigmas espaciais.
- **Exploração**: segredos (telhados, subsolo, ilha), colecionáveis, cabines/atalhos, lore em placas.
- **Social**: bares e praças pequenas onde se para; bancos e mesas.
- **Economia de rua**: máquinas de venda, terminais hackeáveis, mercados de rua.

## 4. Fluxo
- Separe o fluxo de serviço (templo↔depot↔banco) do fluxo de saída (hub↔portões↔hunts) para evitar gargalo.
- Portões com nó e marco; caminho do templo até cada portão legível (avenida + placas).
- Distritos ligados entre si sem obrigar a passar pelo centro (anel externo, travessas).

## 5. Identidade por distrito (cada um precisa de)
1. Fantasia em uma frase. 2. Borda que o separa. 3. Padrão de quadra próprio. 4. Paleta (piso, parede, neon,
cor no minimapa). 5. Marco. 6. Nó (praça/largo) com NPC. 7. Atividade repetível. 8. Segredo.
9. Transição de entrada (pórtico, ponte, escada, mudança de piso).

## 6. Sinais de que falta conteúdo
- Regiões grandes sem NPC, sem placa e sem objeto interativo.
- Prédios sem porta ou sem nada dentro em sequência.
- Ruas que só ligam enchimento a enchimento.
