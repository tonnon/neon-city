# Tibia 8.60 / OTX: restrições que mudam o design

## Escala e câmera
- A tela mostra 15×11 tiles. "Uma tela" é a unidade natural de distância: um nó a cada 2–3 telas
  (30–45 tiles) mantém sempre algo novo à vista.
- Andar na diagonal é permitido, mas o jogador costuma andar em linhas retas; passeios diagonais em escada
  (degraus de 1–2 tiles) quebram a grade visualmente sem atrapalhar.
- Não há horizonte: marcos precisam ser vistos *dentro da tela* ou pelo minimapa.

## Andares (z)
- z7 é o térreo, z6..z0 sobem, z8+ descem. Andares acima são desenhados deslocados um tile para
  cima-esquerda por andar: uma torre de 4 andares vira uma pilha visível — é o melhor marco que existe no Tibia.
- Telhado = tiles no z6 sobre o prédio. Fora do prédio o jogador vê o telhado; ao entrar, o cliente esconde os
  andares de cima. Sem telhado, a cidade parece maquete (interiores expostos).
- Escadas do projeto: `stairs(x, y, z)` põe a escada no z e o buraco no z-1; chega-se em (x, y-1, z-1).

## Paredes e portas (regra do projeto)
- Modelo de bordas: canto NW = peça pequena (pole), junção SE = peça L (corner), NE = horizontal,
  SW = vertical (`wall_piece`). Formas em L/U/T funcionam com o mesmo modelo (`poly_room`).
- Porta precisa de tile andável dos dois lados; não ponha objeto no tile em frente.

## Minimapa
- Cada piso tem uma cor de minimapa: pisos diferentes por distrito deixam o minimapa legível.
- Água e muros aparecem como bordas fortes — use-os para dar forma à cidade.

## Proteção, depot e serviços
- Templo e depot são PZ (`pz=True`). Monstros não podem nascer em PZ — salas de treino ficam fora da PZ.
- Locker do depot: item com depot id da cidade (104). Baias de 1 tile com separadores impedem empurrões.
- Mailbox: item 2593.
- NPCs: XML + Lua. Banco pode usar `bank.lua` do servidor; lojas usam ShopModule.
- Monstros de treino do servidor: "Trainer Fire", "Trainer Ice", "Trainer Earth" etc. (hp gigante, dano -1).

## Veículos e drones (NPCs que andam)
- Rotas são polígonos com lados alinhados aos eixos, em faixas de asfalto (mão direita: deslocamento de 1 tile
  para a direita do sentido). Use `doMoveCreature(cid, dir, 16)` — o flag padrão atravessa paredes.

## Sprites
- Sem transparência parcial: use pontilhado. Objetos altos inclinam para cima-esquerda.

## Instalação
- O mapa é recortado (área 15374..15645) e inserido no Styller.otbm pelo instalador; não saia dessa área.
