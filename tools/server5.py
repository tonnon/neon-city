"""Gera o conteudo de servidor da Neon City v7: NPCs, veiculos, drones, bonecos de treino, actions, globalevents, spawns."""
import os, sys, json
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import neon5 as V
G = V.G
OUT = sys.argv[1]
IDS = V.IDS; LOOK = V.LOOK

NPC_DIR = os.path.join(OUT, 'data/npc'); SCR = os.path.join(NPC_DIR, 'scripts')
ACT = os.path.join(OUT, 'data/actions/scripts'); GLB = os.path.join(OUT, 'data/globalevents/scripts')
for d in (SCR, ACT, GLB):
    os.makedirs(d, exist_ok=True)
FILES = []


def w(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='latin-1', newline='\r\n') as f:
        f.write(text)
    FILES.append(path)


def lpos(p):
    return '{x=%d, y=%d, z=%d}' % p


def xesc(s):
    return s.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')


ST = dict(fixer=47700, alvo=47701, prox=47702, oraculo=47703, pilula=47704, vk=47705, hack=47706, corvo=47707)
CHIP = IDS['datachip']

# ------------------------------------------------------------------ shared lib
w('data/npc/scripts/neon_lib.lua', f'''-- Neon City: funcoes compartilhadas pelos NPCs
NEON = NEON or {{}}
NEON.ST = {{fixer = {ST['fixer']}, alvo = {ST['alvo']}, prox = {ST['prox']}, oraculo = {ST['oraculo']}, pilula = {ST['pilula']}, vk = {ST['vk']}, corvo = {ST['corvo']}}}
NEON.CHIP = {CHIP}
NEON.ENTREGAS = {{'Doc Vik', 'Ratzo', 'Wakaku', 'Ono-Sanda', 'Hassan'}}

function NEON.std(npcHandler)
	function onCreatureAppear(cid) npcHandler:onCreatureAppear(cid) end
	function onCreatureDisappear(cid) npcHandler:onCreatureDisappear(cid) end
	function onCreatureSay(cid, type, msg) npcHandler:onCreatureSay(cid, type, msg) end
	function onThink() npcHandler:onThink() end
end

function NEON.say(keywordHandler, npcHandler, words, text)
	keywordHandler:addKeyword(words, StdModule.say, {{npcHandler = npcHandler, onlyFocus = true, text = text}})
end

-- entrega do contrato da Madame Rouge: chamado pelos NPCs destinatarios
function NEON.receberEntrega(cid, npcName, npcHandler)
	local alvo = getCreatureStorage(cid, NEON.ST.alvo)
	if getCreatureStorage(cid, NEON.ST.fixer) ~= 1 or NEON.ENTREGAS[alvo] ~= npcName then
		npcHandler:say('Chip? Que chip? Nao sei do que voce esta falando, choom.', cid)
		return true
	end
	if doPlayerRemoveItem(cid, NEON.CHIP, 1) then
		doCreatureSetStorage(cid, NEON.ST.fixer, 2)
		doSendMagicEffect(getThingPosition(cid), CONST_ME_MAGIC_GREEN)
		npcHandler:say('Ah, o pacote da Rouge. Limpo, sem rastreio. Volte la e pegue seu pagamento.', cid)
	else
		npcHandler:say('Cade o chip? Nao me diga que voce perdeu a mercadoria...', cid)
	end
	return true
end

function NEON.viajar(cid, npcHandler, pos, preco, texto)
	if isPlayerPzLocked(cid) then
		npcHandler:say('Com sangue na roupa voce nao embarca. Espere a poeira baixar.', cid)
		return true
	end
	if preco > 0 and not doPlayerRemoveMoney(cid, preco) then
		npcHandler:say('Sem creditos, sem corrida. Sao ' .. preco .. ' gold.', cid)
		return true
	end
	npcHandler:releaseFocus(cid)
	doSendMagicEffect(getThingPosition(cid), CONST_ME_TELEPORT)
	doTeleportThing(cid, pos)
	doSendMagicEffect(pos, CONST_ME_TELEPORT)
	doPlayerSendTextMessage(cid, MESSAGE_INFO_DESCR, texto)
	return true
end
''')

LIB = "dofile('data/npc/scripts/neon_lib.lua')\n"
HEAD = '''local keywordHandler = KeywordHandler:new()
local npcHandler = NpcHandler:new(keywordHandler)
NpcSystem.parseParameters(npcHandler)
NEON.std(npcHandler)
'''
SHOP = '''local shop = ShopModule:new()
npcHandler:addModule(shop)
'''


def npc_xml(fname, name, script, look, greet, radius=1, walk=2000, voices=(), extra_params=(), speed=None):
    if isinstance(look, int):
        lk = f'<look type="{look}" head="0" body="0" legs="0" feet="0" addons="0"/>'
    else:
        t, h, b, l, f, a = look
        lk = f'<look type="{t}" head="{h}" body="{b}" legs="{l}" feet="{f}" addons="{a}"/>'
    v = ''
    if voices:
        v = '\t<voices>\n' + ''.join(f'\t\t<voice text="{xesc(t)}" interval2="{iv}" margin="{mg}" yell="no"/>\n' for t, iv, mg in voices) + '\t</voices>\n'
    params = [('message_greet', greet)] + list(extra_params)
    p = ''.join(f'\t\t<parameter key="{k}" value="{xesc(val)}"/>\n' for k, val in params)
    sp = f' speed="{speed}"' if speed else ''
    w(f'data/npc/{fname}.xml', f'''<?xml version="1.0" encoding="ISO-8859-1"?>
<npc name="{xesc(name)}" script="{script}" walkinterval="{walk if radius else 0}" floorchange="0"{sp}>
	<health now="100" max="100"/>
	{lk}
{v}	<parameters>
{p}	</parameters>
</npc>
''')


def shop_lines(buy=(), sell=()):
    out = []
    for names, iid, price, label in buy:
        out.append(f"shop:addBuyableItem({{{', '.join(repr(n) for n in names)}}}, {iid}, {price}, 1, '{label}')")
    for names, iid, price, label in sell:
        out.append(f"shop:addSellableItem({{{', '.join(repr(n) for n in names)}}}, {iid}, {price}, 1, '{label}')")
    return '\n'.join(out).replace('"', "'") + '\n'


def talk(pairs):
    return ''.join(f"NEON.say(keywordHandler, npcHandler, {{{', '.join(repr(k) for k in ks)}}}, {json.dumps(t, ensure_ascii=False)})\n" for ks, t in pairs)


SPAWNS = []    # (name_file, pos, radius)
TRAVEL_HOOK = '''
function creatureSayCallback(cid, type, msg)
	if not npcHandler:isFocused(cid) then
		return false
	end
%s
	return true
end
npcHandler:setCallback(CALLBACK_MESSAGE_DEFAULT, creatureSayCallback)
npcHandler:addModule(FocusModule:new())
'''

DELIVERY = '''	if msgcontains(msg, 'chip') or msgcontains(msg, 'entrega') or msgcontains(msg, 'pacote') then
		return NEON.receberEntrega(cid, '%s', npcHandler)
	end
'''


def shop_npc(name, look, greet, buy=(), sell=(), chat=(), voices=(), delivery=False, radius=None):
    fname = name
    pos, r = V.SPOTS[name]
    script = 'neon_' + name.lower().replace(' ', '_').replace('.', '').replace('-', '_') + '.lua'
    body = LIB + HEAD + SHOP + shop_lines(buy, sell) + talk(chat)
    if delivery:
        body += TRAVEL_HOOK % (DELIVERY % name)
    else:
        body += 'npcHandler:addModule(FocusModule:new())\n'
    w('data/npc/scripts/' + script, body)
    npc_xml(fname, name, script, look, greet, radius=r if radius is None else radius, voices=voices)
    SPAWNS.append((fname, pos, r if radius is None else radius))


# ------------------------------------------------------------------ shops
POT = [(['health potion'], 7618, 45, 'health potion'), (['mana potion'], 7620, 50, 'mana potion'),
       (['strong health'], 7588, 100, 'strong health potion'), (['strong mana'], 7589, 80, 'strong mana potion'),
       (['great health'], 7591, 190, 'great health potion'), (['great mana'], 7590, 120, 'great mana potion'),
       (['great spirit'], 8472, 190, 'great spirit potion'), (['ultimate health'], 8473, 310, 'ultimate health potion'),
       (['antidote'], 8474, 50, 'antidote potion')]
shop_npc('Doc Vik', (325, 0, 86, 0, 0, 1),
         'Bem-vindo a clinica, |PLAYERNAME|. Implantes, remendos e {pocoes} de nanorreparo. Diga {trade} pra ver o estoque.',
         buy=POT + [(['life ring'], 2168, 900, 'life ring')],
         sell=[(['normal flask'], 7636, 5, 'empty small potion flask'), (['strong flask'], 7634, 10, 'empty strong potion flask'),
               (['great flask'], 7635, 15, 'empty great potion flask')],
         chat=[(['pocoes', 'pocao'], 'Nanorreparo engarrafado. Mesmo efeito das pocoes la de fora, so que com mais neon.'),
               (['implante', 'implantes'], 'Cromo de verdade ainda esta chegando. Por enquanto, so pocoes e aneis.'),
               (['job', 'trabalho'], 'Sou ripperdoc. Conserto o que a cidade quebra.')],
         voices=[('Cromo novo, preco justo! Passe na clinica.', 40, 30000)], delivery=True)
shop_npc('Dr. Waje', (133, 95, 114, 94, 114, 0),
         'Clinica clandestina. Sem nomes, sem perguntas. Vendo {runas} de combate gravadas em silicio. {trade}?',
         buy=[(['ultimate healing'], 2273, 175, 'ultimate healing rune'), (['sudden death'], 2268, 325, 'sudden death rune'),
              (['great fireball'], 2304, 180, 'great fireball rune'), (['explosion'], 2313, 190, 'explosion rune'),
              (['paralyze'], 2278, 700, 'paralyze rune'), (['magic wall'], 2293, 350, 'magic wall rune')],
         chat=[(['runas', 'runa'], 'Chips de combate de uso unico. Na rua chamam de runa. Eu chamo de lucro.')])
shop_npc('Ono-Sanda', (128, 0, 85, 87, 0, 0),
         'Ono-Sanda Decks! Consoles para entrar na matriz: {wands} e {rods} de primeira linha. Diga {trade}.',
         buy=[(['snakebite rod'], 2182, 500, 'snakebite rod'), (['moonlight rod'], 2186, 1000, 'moonlight rod'),
              (['necrotic rod'], 2185, 5000, 'necrotic rod'), (['terra rod'], 2181, 10000, 'terra rod'),
              (['wand of vortex'], 2190, 500, 'wand of vortex'), (['wand of dragonbreath'], 2191, 1000, 'wand of dragonbreath'),
              (['wand of decay'], 2188, 5000, 'wand of decay'), (['wand of cosmic energy'], 2189, 10000, 'wand of cosmic energy')],
         sell=[(['snakebite rod'], 2182, 100, 'snakebite rod'), (['moonlight rod'], 2186, 200, 'moonlight rod'),
               (['wand of vortex'], 2190, 100, 'wand of vortex'), (['wand of dragonbreath'], 2191, 200, 'wand of dragonbreath')],
         chat=[(['wands', 'rods', 'deck'], 'Wand pra quem queima, rod pra quem congela. Os dois rodam no mesmo firmware.')],
         delivery=True)
shop_npc('Mestre do Lamen', (146, 0, 0, 114, 114, 0),
         'Irasshaimase! Senta, |PLAYERNAME|. Lamen quente pra noite fria. Diga {trade} pro cardapio.',
         buy=[(['ham', 'presunto'], 2671, 8, 'ham'), (['meat', 'carne'], 2666, 5, 'meat'), (['fish', 'peixe'], 2667, 6, 'fish'),
              (['brown mushroom', 'cogumelo'], 2789, 10, 'brown mushroom'), (['bread', 'pao'], 2689, 3, 'bread'),
              (['cheese', 'queijo'], 2696, 6, 'cheese')],
         chat=[(['quatro', 'four'], 'Nao, dois ja basta! ...ok, ok, quatro. Mas o peixe e sintetico.'),
               (['chuva'], 'Aqui chove desde que eu me lembro. O lamen esquenta, a chuva lava.')],
         voices=[('Lamen! Lamen quentinho!', 30, 20000), ('Dois e o suficiente!', 60, 40000)], radius=0)
shop_npc('Ratzo', (134, 0, 79, 76, 94, 1),
         'Bar Chatsu. Cowboys do console bebem aqui. Quer {comida}, uma {historia}, ou so {trade}?',
         buy=[(['bread'], 2689, 4, 'bread'), (['ham'], 2671, 9, 'ham'), (['bar of chocolate', 'chocolate'], 6574, 20, 'bar of chocolate')],
         chat=[(['historia', 'rumor'], 'Dizem que debaixo do porto tem um esgoto que nao termina nunca. Coisas com olhos de LED vivem la. A Secao 6 isolou a entrada.'),
               (['braco', 'arm'], 'Meu braco? Soviet. Range quando chove. Ou seja, sempre.'),
               (['comida'], 'Pao, presunto e chocolate. Diga {trade}.')],
         delivery=True)
shop_npc('Wakaku', (146, 0, 132, 114, 94, 0),
         'Mercado Negro Kabuki. Eu compro o que voce arrancou dos monstros... sem perguntas. {trade}.',
         sell=[(['small diamond'], 2145, 300, 'small diamond'), (['small ruby'], 2147, 250, 'small ruby'),
               (['small sapphire'], 2146, 250, 'small sapphire'), (['small emerald'], 2149, 250, 'small emerald'),
               (['small amethyst'], 2150, 200, 'small amethyst'), (['gold ingot'], 9971, 5000, 'gold ingot'),
               (['soul orb'], 5944, 25, 'soul orb'), (['life crystal'], 2177, 50, 'life crystal'),
               (['demon helmet'], 2493, 40000, 'demon helmet'), (['magic plate armor'], 2472, 90000, 'magic plate armor'),
               (['boots of haste'], 2195, 30000, 'boots of haste'), (['winged helmet'], 2474, 80000, 'winged helmet')],
         chat=[(['kabuki'], 'Aqui voce acha de tudo. Ate o que voce nao quer achar.')],
         voices=[('Compro gema, ouro, cromo velho...', 45, 30000)], delivery=True)
shop_npc('Pan Nomade', (137, 0, 59, 76, 57, 1),
         'Garagem dos Nomades. Equipamento de estrada: {armas} e municao. {trade}.',
         buy=[(['bolt'], 2543, 4, 'bolt'), (['power bolt'], 2547, 7, 'power bolt'), (['crossbow'], 2455, 500, 'crossbow'),
              (['assassin star'], 7368, 100, 'assassin star'), (['spike sword'], 2383, 8000, 'spike sword'),
              (['fire sword'], 2392, 12000, 'fire sword')],
         sell=[(['crossbow'], 2455, 120, 'crossbow'), (['spike sword'], 2383, 1000, 'spike sword'), (['fire sword'], 2392, 4000, 'fire sword')],
         chat=[(['armas'], 'Tudo testado nas Badlands. Se emperrar, a culpa e sua.'),
               (['carro', 'carros'], 'Esses carros da garagem? Nao estao a venda. Ainda.')])
shop_npc('Kiosk-7', LOOK['drone_entrega'],
         'BIP. KIOSK-7 ONLINE. ITENS DE SOBREVIVENCIA URBANA DISPONIVEIS. DIGA {trade}.',
         buy=[(['rope', 'corda'], 2120, 50, 'rope'), (['shovel', 'pa'], 2554, 50, 'shovel'), (['backpack', 'mochila'], 1988, 20, 'backpack'),
              (['torch', 'tocha'], 2050, 2, 'torch'), (['bread'], 2689, 3, 'bread'), (['ham'], 2671, 8, 'ham'),
              (['health potion'], 7618, 45, 'health potion'), (['mana potion'], 7620, 50, 'mana potion')],
         chat=[(['job', 'nome'], 'MODELO KIOSK-7. VENDAS 24/7. SEM SINDICATO.'),
               (['pocao', 'pocoes'], 'POCOES BASICAS EM ESTOQUE. PARA AS FORTES, PROCURE O DOC VIK NO KABUKI.')],
         voices=[('BIP. PROMOCAO: CORDA + PA. APENAS HOJE. (TODO DIA E HOJE.)', 50, 40000)])
shop_npc('Hassan', (146, 0, 114, 94, 114, 1),
         'Rua dos Animoides! Animais artificiais, quase vivos. Hoje so tenho {bichos} de pelucia e doces. {trade}.',
         buy=[(['stuffed rat'], 7487, 150, 'stuffed rat'), (['candy', 'doce'], 6569, 5, 'candy'), (['chocolate'], 6574, 15, 'bar of chocolate')],
         sell=[(['big bone'], 2231, 20, 'big bone')],
         chat=[(['bichos', 'animal', 'animais'], 'Animal de verdade? Isso custa mais que um predio. Este rato aqui e quase igual.'),
               (['coruja'], 'A coruja da Piramide? Nao esta a venda. Nada daquela torre esta.')],
         voices=[('Animoides! Quase vivos, quase baratos!', 40, 25000)], delivery=True)

# ------------------------------------------------------------------ story / quest NPCs
pos, r = V.SPOTS['Madame Rouge']
w('data/npc/scripts/neon_madame_rouge.lua', LIB + HEAD + talk([
    (['job', 'fixer'], 'Sou fixer. Eu junto quem tem um problema com quem resolve. Quer um {contrato}?'),
    (['pos-vida', 'bar'], 'Aqui so bebe quem ja virou lenda. Ou quem vai morrer tentando.')]) + TRAVEL_HOOK % f'''	local st = getCreatureStorage(cid, NEON.ST.fixer)
	if msgcontains(msg, 'contrato') or msgcontains(msg, 'trabalho') or msgcontains(msg, 'mission') then
		if st == 1 then
			npcHandler:say('O chip ainda esta com voce. Leve para ' .. NEON.ENTREGAS[getCreatureStorage(cid, NEON.ST.alvo)] .. ' e diga {{chip}}.', cid)
		elseif st == 2 then
			local lvl = getPlayerLevel(cid)
			local ouro = 500 + lvl * 20
			doPlayerAddMoney(cid, ouro)
			doPlayerAddExperience(cid, lvl * 150)
			doCreatureSetStorage(cid, NEON.ST.fixer, 0)
			doCreatureSetStorage(cid, NEON.ST.prox, os.time() + 3600)
			doSendMagicEffect(getThingPosition(cid), CONST_ME_FIREWORK_RED)
			npcHandler:say('Servico limpo. Aqui estao ' .. ouro .. ' gold e minha gratidao, que vale mais. Volte em uma hora.', cid)
		elseif getCreatureStorage(cid, NEON.ST.prox) > os.time() then
			npcHandler:say('Calma, choom. A cidade precisa esquecer seu rosto. Volte mais tarde.', cid)
		else
			local alvo = math.random(1, #NEON.ENTREGAS)
			doPlayerAddItem(cid, NEON.CHIP, 1)
			doCreatureSetStorage(cid, NEON.ST.alvo, alvo)
			doCreatureSetStorage(cid, NEON.ST.fixer, 1)
			npcHandler:say('Um chip de dados. Leve para ' .. NEON.ENTREGAS[alvo] .. ' e diga {{chip}}. Nao abra, nao venda, nao morra.', cid)
		end
	end
'''.replace('{{', '{').replace('}}', '}'))
npc_xml('Madame Rouge', 'Madame Rouge', 'neon_madame_rouge.lua', (156, 0, 94, 94, 0, 2),
        'Sente-se, |PLAYERNAME|. Tenho um {contrato} pra quem nao faz perguntas.', radius=r)
SPAWNS.append(('Madame Rouge', pos, r))

pos, r = V.SPOTS['A Oraculo']
w('data/npc/scripts/neon_a_oraculo.lua', LIB + HEAD + talk([
    (['futuro'], 'O futuro? Voce ja fez a escolha. Agora precisa entender por que.')]) + TRAVEL_HOOK % '''	if msgcontains(msg, 'biscoito') or msgcontains(msg, 'cookie') or msgcontains(msg, 'sim') then
		local hoje = tonumber(os.date('%j'))
		if getCreatureStorage(cid, NEON.ST.oraculo) == hoje then
			npcHandler:say('Um por dia, querido. Ate profecia tem racionamento.', cid)
			return true
		end
		local frases = {
			'Voce vai encontrar o que procura no ultimo lugar que olhar. Obvio, depois voce para de olhar.',
			'Nao se preocupe com o vaso.',
			'Debaixo do porto, algo acordou. Leve muitas pocoes.',
			'A colher nao existe. Mas o lamen do Dragao Branco existe, e e otimo.',
			'Quem segue o coelho branco acha a toca. Quem segue o dinheiro acha a Madame Rouge.',
			'Hoje e um bom dia para comprar runas com o Dr. Waje.',
		}
		doCreatureSetStorage(cid, NEON.ST.oraculo, hoje)
		doPlayerAddItem(cid, 6569, 3)
		doSendMagicEffect(getThingPosition(cid), CONST_ME_HEARTS)
		npcHandler:say(frases[math.random(1, #frases)] .. ' Pegue um biscoito.', cid)
	end
''')
npc_xml('A Oraculo', 'A Oraculo', 'neon_a_oraculo.lua', (136, 0, 82, 0, 0, 0),
        'Entre, |PLAYERNAME|. Eu sei, eu sei... voce veio perguntar do {futuro}. Aceita um {biscoito}?', radius=r)
SPAWNS.append(('A Oraculo', pos, r))

hangar = V.spot('Convés do Nabucodonosor', 'any', z=8)
temple = G.TEMPLE_POS
pos, r = V.SPOTS['Morfeu']
w('data/npc/scripts/neon_morfeu.lua', LIB + HEAD + talk([
    (['matrix', 'construto'], 'Este e o Construto. Nosso programa de carregamento. Aqui podemos ser qualquer coisa.')]) + TRAVEL_HOOK % f'''	if msgcontains(msg, 'vermelha') or msgcontains(msg, 'red') then
		if getCreatureStorage(cid, NEON.ST.pilula) < 1 then
			doCreatureSetStorage(cid, NEON.ST.pilula, 1)
			doPlayerAddExperience(cid, getPlayerLevel(cid) * 100)
			doPlayerSendTextMessage(cid, MESSAGE_EVENT_ADVANCE, 'Voce tomou a pilula vermelha. Bem-vindo ao mundo real.')
		end
		doSendMagicEffect(getThingPosition(cid), CONST_ME_MAGIC_RED)
		return NEON.viajar(cid, npcHandler, {lpos(hangar)}, 0, 'Voce acorda no hangar do Nabucodonosor, cheio de cabos na nuca.')
	elseif msgcontains(msg, 'azul') or msgcontains(msg, 'blue') then
		doSendMagicEffect(getThingPosition(cid), CONST_ME_MAGIC_BLUE)
		return NEON.viajar(cid, npcHandler, {lpos(temple)}, 0, 'Voce acorda na praca e acredita no que quiser acreditar.')
	end
''')
npc_xml('Morfeu', 'Morfeu', 'neon_morfeu.lua', (128, 0, 114, 114, 114, 0),
        'Voce chegou, |PLAYERNAME|. Esta e sua ultima chance. Pilula {azul}: a historia acaba. Pilula {vermelha}: eu mostro quao fundo vai a toca do coelho.',
        radius=r)
SPAWNS.append(('Morfeu', pos, r))

pos, r = V.SPOTS['Detetive Gaff']
w('data/npc/scripts/neon_detetive_gaff.lua', LIB + HEAD + talk([
    (['replicante', 'replicantes'], 'Replicantes fugitivos se escondem nos esgotos do porto. Quando abrirmos a cacada, eu te chamo.'),
    (['unicornio', 'origami'], 'Pena que ela nao vai viver. Mas, tambem, quem vive?')]) + TRAVEL_HOOK % '''	talk = talk or {}
	if msgcontains(msg, 'teste') or msgcontains(msg, 'voight') then
		talk[cid] = 1
		npcHandler:say('Teste Voight-Kampff. Responda rapido. Voce ve uma tartaruga no deserto, de barriga pra cima. Voce {ajuda} ou {ignora}?', cid)
	elseif talk[cid] == 1 and (msgcontains(msg, 'ajuda') or msgcontains(msg, 'ignora')) then
		talk[cid] = 2
		npcHandler:say('Hm. Sua mae... me fale da sua mae. Ela era {boa} ou {ma}?', cid)
	elseif talk[cid] == 2 and (msgcontains(msg, 'boa') or msgcontains(msg, 'ma')) then
		talk[cid] = nil
		if math.random(1, 100) <= 75 then
			if getCreatureStorage(cid, NEON.ST.vk) < os.time() then
				doCreatureSetStorage(cid, NEON.ST.vk, os.time() + 86400)
				doPlayerAddMoney(cid, 1000)
				npcHandler:say('Pupila estavel. Voce e humano... eu acho. Tome 1000 gold pelo incomodo.', cid)
			else
				npcHandler:say('Humano. De novo. Sem pagamento hoje.', cid)
			end
		else
			doSendMagicEffect(getThingPosition(cid), CONST_ME_STUN)
			npcHandler:say('Sua pupila dilatou... Fique parado. ...Brincadeira. Ou nao. Saia da minha sala.', cid)
		end
	end
''')
npc_xml('Detetive Gaff', 'Detetive Gaff', 'neon_detetive_gaff.lua', (132, 0, 57, 57, 114, 1),
        'Delegacia dos Cacadores. Procurando {replicantes}? Ou quer fazer o {teste}?', radius=r)
SPAWNS.append(('Detetive Gaff', pos, r))


def simple_npc(name, look, greet, chat, voices=(), radius=None):
    pos, r = V.SPOTS[name]
    script = 'neon_' + name.lower().replace(' ', '_').replace('-', '_').replace('.', '') + '.lua'
    w('data/npc/scripts/' + script, LIB + HEAD + talk(chat) + 'npcHandler:addModule(FocusModule:new())\n')
    rr = r if radius is None else radius
    npc_xml(name, name, script, look, greet, radius=rr, voices=voices, walk=2500)
    SPAWNS.append((name, pos, rr))


simple_npc('Major K', (139, 0, 114, 0, 114, 0), 'Secao 6. Seja breve.', [
    (['esgoto', 'hunt'], 'O esgoto do porto foi isolado. Algo saiu de la com corpo sintetico e fome de verdade. Em breve, abriremos para cacadores.'),
    (['cyborg', 'corpo'], 'Meu corpo e da Secao. Minha mente, ainda e minha. Eu acho.')])
simple_npc('Recepcao Capsula', LOOK['drone_entrega'], 'BEM-VINDO AO HOTEL-CAPSULA CEU DE TV. DIARIA: UM SONHO RUIM.', [
    (['quarto', 'capsula'], 'CAPSULAS NO CORREDOR. SEM JANELAS. O CEU LA FORA E COR DE TV FORA DO AR.')], radius=0)
simple_npc('Coelho Branco', 74, '...', [(['coelho'], '...')],
           voices=[('*o coelho branco olha para voce e foge para a toca*', 25, 15000), ('Siga o coelho branco...', 40, 20000)])
simple_npc('Pregador do Fim', (153, 0, 0, 0, 0, 0), 'O fim esta proximo, |PLAYERNAME|! Voce esta pronto?', [
    (['fim', 'pronto'], 'Os teloes mentem! As corporacoes compram ate o ceu! Arrependa-se e compre runas!')],
    voices=[('ARREPENDAM-SE! A REDE VE TUDO!', 30, 20000), ('As corporacoes compraram o ceu!', 40, 25000)])
simple_npc('Punk de Cromo', (152, 0, 94, 114, 0, 2), 'Que foi, turista? Quer {briga}?', [
    (['briga'], 'Haha! Relaxa. Briga de verdade so na Arena Pacifica.'),
    (['chiba', 'nin-sei'], 'Nin-Sei a noite e outra cidade. Cuidado com a sua carteira e com seu figado.')],
    voices=[('Quem tem cromo nao tem medo!', 35, 20000), ('Ei, choom, me empresta um credito?', 50, 30000)])
simple_npc('Netrunner Perdido', (130, 0, 87, 0, 0, 0), 'Voce... voce e real? Desde que eu entrei na rede eu nao sei mais.', [
    (['rede', 'matriz'], 'O ciberespaco. Uma alucinacao consensual. Eu fiquei la tempo demais.'),
    (['terminal', 'hack'], 'Os terminais publicos da cidade da para invadir. Use um. As vezes cai credito... as vezes cai ICE.')],
    voices=[('Os dados... os dados estao vivos...', 40, 25000), ('Alguem viu meu deck?', 60, 40000)])
simple_npc('Vendedora de Origami', (136, 0, 0, 0, 0, 0), 'Origami? Unicornio, ovelha, galinha...', [
    (['unicornio'], 'Esse eu nao vendo. Ja tem dono.')], voices=[('Origami! Papel de verdade!', 40, 25000)])
simple_npc('Gangue Ferrugem', (143, 0, 78, 76, 0, 1), 'Territorio da Ferrugem. Paga pedagio ou da a volta.', [
    (['arena'], 'Na Arena Pacifica quem perde paga a rodada. Quem ganha paga o medico.')],
    voices=[('Ferrugem manda aqui!', 30, 20000)])
simple_npc('Velho do Ferro-Velho', (153, 0, 57, 57, 0, 0), 'Hm? Quer sucata? Tudo aqui ja foi carro, robo ou gente.', [
    (['sucata'], 'Volte quando eu tiver algo pra vender. Ou quando voce tiver algo pra me vender.')])
simple_npc('Estivador', (134, 0, 57, 76, 57, 0), 'Doca 7. Cuidado com as empilhadeiras.', [
    (['esgoto'], 'A entrada do esgoto fica no fim das docas. A Secao 6 isolou. Ninguem desce. Ninguem sobe.')],
    voices=[('Carga pesada! Sai da frente!', 45, 25000)])
simple_npc('Guarda do Esgoto', (131, 0, 57, 76, 114, 3), 'Area isolada pela Secao 6. Sem acesso.', [
    (['esgoto', 'passar'], 'Ordens da Major K. Ninguem desce ate a cacada ser liberada.')], radius=0)

# ------------------------------------------------------------------ travel NPCs
def dest(prefix, where='outside', z=None):
    return V.spot(prefix, where, z=z)


TAXI_DEST = [('praca', 'Praca dos Teloes', dest('Praca dos Teloes', 'any')), ('matrix', 'o Construto (Matrix)', dest('O Construto', 'outside')),
             ('chiba', 'a Rua Nin-Sei (Chiba)', dest('Rua Nin-Sei', 'outside')), ('blade', 'o Lamen do Dragao Branco', dest('Lamen do Dragao', 'outside')),
             ('kabuki', 'o Mercado Negro Kabuki', dest('Mercado Negro Kabuki', 'outside')), ('kowloon', 'a Cidade Murada', dest('Cidade Murada', 'outside')),
             ('docas', 'a Doca 7', dest('Doca 7', 'outside')), ('ferro', 'o Ferro-Velho', dest('Ferro-Velho', 'outside')),
             ('porto', 'o Cais do Barqueiro', dest('Cais do Barqueiro', 'outside')), ('parque', 'o Parque Sintetico', dest('Parque Sintetico', 'outside')),
             ('piramide', 'a Praca da Piramide', dest('Praca da Piramide', 'outside'))]
lines = []
for kw, label, p in TAXI_DEST:
    lines.append(f"	if msgcontains(msg, '{kw}') then return NEON.viajar(cid, npcHandler, {lpos(p)}, 60, 'O spinner pousa em {label}.') end")
lines.append("	if msgcontains(msg, 'styller') or msgcontains(msg, 'cidade antiga') then return NEON.viajar(cid, npcHandler, getTownTemplePosition(1), 200, 'O spinner te deixa no templo de Styller.') end")
pos, r = V.SPOTS['Piloto do Spinner']
w('data/npc/scripts/neon_piloto.lua', LIB + HEAD + TRAVEL_HOOK % '\n'.join(lines))
npc_xml('Piloto do Spinner', 'Piloto do Spinner', 'neon_piloto.lua', (128, 0, 114, 57, 114, 0),
        'Taxi voador! 60 gold por corrida: {praca}, {matrix}, {chiba}, {blade}, {piramide}, {kabuki}, {kowloon}, {docas}, {porto}, {parque}, {ferro}. Ou 200 pra {styller}.', radius=0)
SPAWNS.append(('Piloto do Spinner', pos, 0))

METRO = {'central': ('Estacao Central do Metro', 'Estacao Central', 'Operador Central'),
         'sprawl': ('Estacao Sprawl do Metro', 'Estacao Sprawl', 'Operadora Sprawl'),
         'kabuki': ('Estacao Kabuki do Metro', 'Estacao Kabuki', 'Operador Kabuki'),
         'chuva': ('Estacao Chuva do Metro', 'Estacao Chuva', 'Operadora Chuva')}
METRO_POS = {k: dest(v[0], 'any') for k, v in METRO.items()}
for here, (lmk, label_here, name) in METRO.items():
    pos, r = V.SPOTS[name]
    fname = 'neon_' + name.lower().replace(' ', '_') + '.lua'
    others = [k for k in METRO if k != here]
    body = '\n'.join(f"	if msgcontains(msg, '{k}') then return NEON.viajar(cid, npcHandler, {lpos(METRO_POS[k])}, 20, 'O metro chacoalha no escuro e para na {METRO[k][1]}.') end"
                     for k in others)
    body += f"\n	if msgcontains(msg, 'praca') then return NEON.viajar(cid, npcHandler, {lpos(temple)}, 20, 'O metro para debaixo da Praca dos Teloes.') end"
    w('data/npc/scripts/' + fname, LIB + HEAD + TRAVEL_HOOK % body)
    opts = ', '.join('{%s}' % k for k in others)
    npc_xml(name, name, fname, (136 if 'Operadora' in name else 128, 0, 87, 87, 114, 0),
            f'Metro do Sprawl, {label_here}. Bilhete: 20 gold. Destinos: {opts} ou {{praca}}. O tunel tambem da para ir a pe.', radius=r)
    SPAWNS.append((name, pos, r))

# ------------------------------------------------------------------ v7: servicos e pontos de interesse novos
pos, r = V.SPOTS['Banqueira Orbital']        # usa o bank.lua que ja existe no servidor (comandos em ingles)
npc_xml('Banqueira Orbital', 'Banqueira Orbital', 'bank.lua', (141, 0, 86, 86, 114, 2),
        'Banco Orbital, |PLAYERNAME|. Seus creditos ficam em orbita, longe da rua. Diga {balance}, {deposit}, {withdraw} ou {transfer} ({help} explica).',
        radius=r)
SPAWNS.append(('Banqueira Orbital', pos, r))
shop_npc('Sarja', (131, 0, 94, 94, 114, 2),
         'Couraca Neon. Blindagem que aguenta bala, laser e mordida de mutante. Diga {trade}.',
         buy=[(['leather helmet'], 2461, 12, 'leather helmet'), (['chain helmet'], 2458, 52, 'chain helmet'),
              (['brass helmet'], 2460, 120, 'brass helmet'), (['steel helmet'], 2457, 580, 'steel helmet'),
              (['chain armor'], 2464, 200, 'chain armor'), (['brass armor'], 2465, 450, 'brass armor'),
              (['plate armor'], 2463, 1200, 'plate armor'), (['chain legs'], 2648, 80, 'chain legs'),
              (['brass legs'], 2478, 195, 'brass legs'), (['plate legs'], 2647, 500, 'plate legs'),
              (['leather boots'], 2643, 10, 'leather boots'), (['wooden shield'], 2512, 15, 'wooden shield'),
              (['steel shield'], 2509, 240, 'steel shield'), (['dwarven shield'], 2525, 500, 'dwarven shield')],
         sell=[(['steel helmet'], 2457, 293, 'steel helmet'), (['warrior helmet'], 2475, 5000, 'warrior helmet'),
               (['crown helmet'], 2491, 2500, 'crown helmet'), (['plate armor'], 2463, 400, 'plate armor'),
               (['knight armor'], 2476, 5000, 'knight armor'), (['crown armor'], 2487, 12000, 'crown armor'),
               (['plate legs'], 2647, 115, 'plate legs'), (['knight legs'], 2477, 5000, 'knight legs'),
               (['crown legs'], 2488, 12000, 'crown legs'), (['dwarven shield'], 2525, 100, 'dwarven shield'),
               (['guardian shield'], 2515, 2000, 'guardian shield'), (['crown shield'], 2519, 8000, 'crown shield'),
               (['tower shield'], 2528, 8000, 'tower shield')],
         chat=[(['blindagem', 'armadura'], 'Placa, malha, kevlar de sucata. Tudo testado na Arena ali do lado.'),
               (['arena'], 'A Arena Pacifica e minha melhor cliente. E minha melhor propaganda.')],
         voices=[('Blindagem nova! Volte pra casa inteiro!', 45, 30000)])
shop_npc('Kaji', (134, 0, 94, 59, 76, 0),
         'Forja Kaji, |PLAYERNAME|. Aco dobrado mil vezes, preco dobrado so uma. {armas} e {protecao} para comecar bem. Diga {trade}.',
         buy=[(['sword', 'espada'], 2376, 85, 'sword'), (['axe', 'machado'], 2386, 20, 'axe'), (['mace', 'maca'], 2398, 90, 'mace'),
              (['spear', 'lanca'], 2389, 9, 'spear'), (['throwing knife'], 2410, 5, 'throwing knife'), (['bow', 'arco'], 2456, 400, 'bow'),
              (['arrow', 'flecha'], 2544, 3, 'arrow'), (['bolt'], 2543, 4, 'bolt'), (['wooden shield', 'escudo'], 2512, 15, 'wooden shield'),
              (['leather helmet'], 2461, 12, 'leather helmet'), (['leather armor'], 2467, 35, 'leather armor'),
              (['leather legs'], 2649, 10, 'leather legs'), (['leather boots'], 2643, 10, 'leather boots')],
         sell=[(['sword'], 2376, 25, 'sword'), (['axe'], 2386, 7, 'axe'), (['mace'], 2398, 30, 'mace'), (['bow'], 2456, 100, 'bow')],
         chat=[(['armas', 'arma'], 'O basico, bem afiado. Para bestas e laminas de fogo, procure o Pan na Oficina dos Nomades, no Kabuki.'),
               (['protecao', 'armadura'], 'Couro e madeira. Blindagem de verdade e com a Sarja, na Couraca Neon, ao lado da Arena.'),
               (['job', 'forja', 'katana'], 'As katanas atras de mim nao estao a venda. Elas escolhem o dono, nao o contrario.')],
         voices=[('Aco de verdade, nao impressao 3D!', 40, 30000)])
simple_npc('Sensei Kuro', (134, 0, 94, 0, 114, 0), 'Dojo Neon. Respire, |PLAYERNAME|. Quer saber do {treino}?', [
    (['treino', 'bonecos', 'treinar'], 'Os bonecos de combate ficam nas cabines do fundo: um de cada lado, voce no meio. Eles nao cansam, nao morrem e quase nao batem. Seus bracos e sua mente, sim.'),
    (['regra', 'regras'], 'Uma cabine por pessoa. Sem magia de area. Quem perturba o treino dos outros sai do dojo.'),
    (['job', 'sensei'], 'Treinei metade da Secao 6. A outra metade nao quis ouvir.')],
    voices=[('Disciplina e o melhor implante.', 50, 30000)])
TOWN1 = 'getTownTemplePosition(1)'
pos, r = V.SPOTS['Barqueiro']
w('data/npc/scripts/neon_barqueiro.lua', LIB + HEAD + talk([
    (['neblina', 'baia'], 'Na baia a neblina nunca levanta. O farol e o unico jeito de achar o caminho de volta.'),
    (['farol'], 'A Faroleira vive na ilha. A ponte sai daqui mesmo, e de graca.')]) + TRAVEL_HOOK %
  "	if msgcontains(msg, 'styller') or msgcontains(msg, 'viajar') or msgcontains(msg, 'barco') then return NEON.viajar(cid, npcHandler, getTownTemplePosition(1), 100, 'O barco atravessa a neblina e encosta no porto de Styller.') end")
npc_xml('Barqueiro', 'Barqueiro', 'neon_barqueiro.lua', (129, 0, 57, 57, 57, 0),
        'Ahoy, |PLAYERNAME|. Barco para {styller}: 100 gold. Pergunte da {neblina} ou do {farol}.', radius=r)
SPAWNS.append(('Barqueiro', pos, r))
simple_npc('Faroleira', (138, 0, 86, 86, 57, 0), 'Subiu ate aqui, |PLAYERNAME|? Pouca gente cruza a ponte. Quer ouvir sobre a {luz}?', [
    (['luz', 'farol'], 'Esta luz guia os barcos ha cem anos. Hoje guia mais drones que barcos.'),
    (['corvo', 'telhados', 'segredo'], 'La de cima eu vejo tudo. Tem alguem morando nos telhados da Cidade Murada. Um tal de Corvo. Sobe pela escada do beco ao sul.'),
    (['cidade', 'vista'], 'Daqui da pra ver a Piramide Tyrus, a Torre Tessier e o canal cortando a cidade em diagonal.')])
pos, r = V.SPOTS['Corvo']
w('data/npc/scripts/neon_corvo.lua', LIB + HEAD + talk([
    (['telhados', 'ninho'], 'Aqui em cima ninguem cobra aluguel. E ninguem sobe sem saber o caminho.')]) + TRAVEL_HOOK % f"""	if msgcontains(msg, 'segredo') or msgcontains(msg, 'recompensa') or msgcontains(msg, 'achei') then
		if getCreatureStorage(cid, NEON.ST.corvo) == 1 then
			npcHandler:say('Ja te dei o que tinha. O resto do segredo e voce mesmo descobrir.', cid)
		else
			doCreatureSetStorage(cid, NEON.ST.corvo, 1)
			doPlayerAddMoney(cid, 2000)
			doPlayerAddExperience(cid, getPlayerLevel(cid) * 200)
			doSendMagicEffect(getThingPosition(cid), CONST_ME_GIFT_WRAPS)
			npcHandler:say('Voce achou o Ninho do Corvo. Poucos acham. Tome 2000 gold e nao conte pra ninguem como subiu.', cid)
		end
	end
""")
npc_xml('Corvo', 'Corvo', 'neon_corvo.lua', (152, 0, 0, 0, 0, 0),
        'Psiu. Como voce subiu aqui, |PLAYERNAME|? Quer um {segredo}?', radius=r)
SPAWNS.append(('Corvo', pos, r))

# bonecos de treino do Dojo Neon (monstros "Trainer" que ja existem no servidor)
TRAINER_KINDS = ['Trainer Fire', 'Trainer Ice', 'Trainer Earth', 'Trainer Ghost', 'Trainer Desert', 'Trainer Slayer']
MONSTERS = [(TRAINER_KINDS[(i // 2) % len(TRAINER_KINDS)], p) for i, p in enumerate(V.TRAINERS)]

# ------------------------------------------------------------------ vehicles
import vehicles as VH, traffic_sim as TS
ROUTES_LUA = 'local ROUTES = {\n' + ''.join(
    f"\t{r} = {{{', '.join(lpos((G.X0 + x, G.Y0 + y, 7)) for x, y in pts)}}},\n" for r, pts in V.ROUTES.items()) + '}\n'
w('data/npc/scripts/neon_veiculo.lua', ROUTES_LUA + f"""-- Veiculos de Neon City. Cada carro tem o seu laco de passos (addEvent) e anda um quadro a cada {TS.STEP_MS} ms.
--
-- Ritmo: o servidor so envia os movimentos ao cliente em lotes de {TS.LOTE} ms (evento de 50 ms que o relogio do Windows, que
-- anda de 15,6 em 15,6 ms, arredonda). O passo dura exatamente 3 lotes e a curva 6, e a velocidade faz a animacao do cliente
-- durar o mesmo: o carro desliza sem parar entre um quadro e outro. Com outro tempo os passos chegam ora adiantados, ora
-- atrasados, e o carro treme. Os atrasos pedidos ao addEvent ficam no meio da batida do relogio ({TS.STEP_DELAY} vira {TS.STEP_MS}).
--
-- Desenho: cada carro tem 16 outfits seguidos, um para cada rumo de 22,5 em 22,5 graus (0 = leste, 4 = sul, 8 = oeste,
-- 12 = norte). O outfit tem a MESMA imagem nas 4 direcoes: o que aparece na tela depende so do rumo escolhido aqui, nunca
-- da direcao que o servidor ou o cliente derem a criatura.
-- Curva: um unico passo na diagonal, do quadro antes da esquina para o quadro depois dela, mais devagar ({TS.TURN_MS:.0f} ms),
-- trocando o rumo a cada terco do caminho (22,5, 45 e 67,5 graus).
-- Carroceria: ocupa o quadro da criatura e mais um (o da esquerda no eixo leste-oeste, o de cima no eixo norte-sul).
-- NEON_ROAD guarda quem cobre cada quadro; nenhum carro entra em quadro coberto e sempre sobra um livre entre eles.
NEON_CARS = NEON_CARS or {{}}
NEON_ROAD = NEON_ROAD or {{}}
local SPEED, TURN_SPEED = {TS.SPEED}, {TS.TURN_SPEED}
local STEP, ARC = {TS.STEP_DELAY}, {TS.ARC_DELAY}      -- atraso pedido para o passo reto e para cada terco da curva
local RETRY = {TS.RETRY_DELAY}            -- entre tentativas com a frente ocupada
local HONK_AFTER = 1200     -- ms parado por um jogador antes da primeira buzina
local HONK_EVERY = 6000
local JAM_AFTER = {TS.JAM_AFTER}      -- ms: cruzamento travado (um espera o outro) se desfaz
local JUMP_AFTER = {TS.JUMP_AFTER}    -- ms preso atras de algo que nao e jogador nem carro
local HORN = {{'BIIIIP! Sai da pista, choom!', 'Ei! Isso aqui e via expressa!', '*buzina em neon*', 'Quer virar enfeite de capo?', 'FOOOOM FOOOOM!'}}
local RUMO = {{[EAST] = 0, [SOUTH] = 4, [WEST] = 8, [NORTH] = 12}}
local DIAG = {{[EAST] = {{[SOUTH] = SOUTHEAST, [NORTH] = NORTHEAST}}, [WEST] = {{[SOUTH] = SOUTHWEST, [NORTH] = NORTHWEST}},
	[SOUTH] = {{[EAST] = SOUTHEAST, [WEST] = SOUTHWEST}}, [NORTH] = {{[EAST] = NORTHEAST, [WEST] = NORTHWEST}}}}

local function dirTo(p, t)
	if t.x > p.x then return EAST elseif t.x < p.x then return WEST elseif t.y > p.y then return SOUTH end
	return NORTH
end

local function nextPos(p, d)
	local n = {{x = p.x, y = p.y, z = p.z}}
	if d == EAST then n.x = n.x + 1 elseif d == WEST then n.x = n.x - 1 elseif d == SOUTH then n.y = n.y + 1 else n.y = n.y - 1 end
	return n
end

local function between(v, a, b)
	return v >= math.min(a, b) and v <= math.max(a, b)
end

-- os proximos n quadros ao longo da rota (dobra as esquinas), com o vertice-alvo de cada um
local function path(R, nxt, p, n)
	local out = {{}}
	local q = p
	for i = 1, n do
		local t = R[nxt]
		if q.x == t.x and q.y == t.y then
			nxt = nxt % #R + 1
			t = R[nxt]
		end
		local d = dirTo(q, t)
		q = nextPos(q, d)
		out[i] = {{pos = q, dir = d, nxt = nxt}}
	end
	return out
end

local function setLook(cid, st, rumo)
	if st.rumo ~= rumo then
		st.rumo = rumo
		doCreatureChangeOutfit(cid, {{lookType = st.base + rumo, lookHead = 0, lookBody = 0, lookLegs = 0, lookFeet = 0, lookAddons = 0}})
	end
end

-- (setCreatureSpeed derruba este servidor quando a criatura nao e jogador: usar sempre doChangeSpeed)
local function setSpeed(cid, st, v)
	if st.speed ~= v then
		st.speed = v
		local dif = v - getCreatureSpeed(cid)
		if dif ~= 0 then doChangeSpeed(cid, dif) end
	end
end

local function key(x, y)
	return x * 65536 + y
end

-- marca os dois quadros cobertos pela carroceria (p = quadro da criatura, d = direcao)
local function cover(cid, st, p, d)
	if st.k1 then
		if NEON_ROAD[st.k1] == cid then NEON_ROAD[st.k1] = nil end
		if NEON_ROAD[st.k2] == cid then NEON_ROAD[st.k2] = nil end
	end
	if p then
		st.k1 = key(p.x, p.y)
		st.k2 = (d == EAST or d == WEST) and key(p.x - 1, p.y) or key(p.x, p.y - 1)
		NEON_ROAD[st.k1] = cid
		NEON_ROAD[st.k2] = cid
	end
end

local function forget(cid)
	local st = NEON_CARS[cid]
	if st then
		cover(cid, st, nil)
		NEON_CARS[cid] = nil
	end
end

-- outro carro cobrindo este quadro
local function carAt(cid, pos)
	local k = key(pos.x, pos.y)
	local c = NEON_ROAD[k]
	if not c or c == cid then return nil end
	if NEON_CARS[c] and isCreature(c) then return c end
	forget(c)
	NEON_ROAD[k] = nil
	return nil
end

local function creatureAt(cid, pos)
	local c = getTopCreature(pos)
	c = (c and c.uid and c.uid > 0) and c.uid or 0
	return c ~= cid and c or 0
end

local function freeTile(cid, pos)
	return creatureAt(cid, pos) == 0 and doTileQueryAdd(cid, pos) == RETURNVALUE_NOERROR
end

-- a fila de espera volta para mim? (cada carro do circulo espera o seguinte)
local function gridlock(cid)
	local c = NEON_CARS[cid].block
	for i = 1, 40 do
		if c == cid then return true end
		if not c or not NEON_CARS[c] then return false end
		c = NEON_CARS[c].block
	end
	return false
end

local function initCar(cid, route)
	local R = ROUTES[route]
	if not R then return nil end
	local p = getThingPosition(cid)
	local nxt = 1
	for i = 1, #R do
		local a, b = R[i], R[i % #R + 1]
		if (a.x == b.x and p.x == a.x and between(p.y, a.y, b.y)) or (a.y == b.y and p.y == a.y and between(p.x, a.x, b.x)) then
			nxt = i % #R + 1
			break
		end
	end
	local st = {{route = route, nxt = nxt, wait = 0, honkAt = HONK_AFTER, gen = 0, last = os.time(), base = tonumber(getNpcParameter('look'))}}
	local d = path(R, nxt, p, 1)[1].dir
	setSpeed(cid, st, SPEED)
	setLook(cid, st, RUMO[d])
	cover(cid, st, p, d)
	return st
end

-- um passo; devolve o atraso ate o proximo (nil = o carro sumiu)
local function stepCar(cid, st)
	if not isCreature(cid) then
		forget(cid)
		return nil
	end
	if st.arc then                    -- no meio da curva: so avanca o desenho
		local a = st.arc
		a.i = a.i + 1
		setLook(cid, st, (a.from + a.sign * a.i) % 16)
		if a.i == 3 then st.arc = nil end
		return ARC
	end
	setSpeed(cid, st, SPEED)
	local R = ROUTES[st.route]
	local p = getThingPosition(cid)
	local P = path(R, st.nxt, p, 6)
	local d, d2 = P[1].dir, P[2].dir
	local n = d2 ~= d and 2 or 1                                -- quadros deste passo (2 = curva, na diagonal)
	local reach = n + ((d2 == WEST or d2 == NORTH) and 1 or 0)  -- ate onde vai a frente do carro depois do passo
	setLook(cid, st, RUMO[d])
	local car, who = nil, 0
	for k = 1, reach + 1 do
		car = carAt(cid, P[k].pos)
		if car then break end
	end
	for k = 1, reach do
		who = creatureAt(cid, P[k].pos)
		if who > 0 then break end
	end
	st.block = car
	if car and st.wait >= JAM_AFTER and gridlock(cid) then car = nil end
	if not car and who == 0 then
		if n == 1 then
			doMoveCreature(cid, d, 16)
		elseif freeTile(cid, P[2].pos) then
			local from, to = RUMO[d], RUMO[d2]
			local sign = (to - from) % 16 == 4 and 1 or -1
			setLook(cid, st, (from + sign) % 16)
			setSpeed(cid, st, TURN_SPEED)
			doMoveCreature(cid, DIAG[d][d2], 16)
			st.arc = {{i = 1, from = from, sign = sign}}
		end
		local np = getThingPosition(cid)
		if np.x ~= p.x or np.y ~= p.y then
			st.nxt = P[n].nxt
			st.wait = 0
			st.block = nil
			st.honkAt = HONK_AFTER
			cover(cid, st, np, d2)
			return st.arc and ARC or STEP
		end
		st.arc = nil
		setLook(cid, st, RUMO[d])
		setSpeed(cid, st, SPEED)
	end
	st.wait = st.wait + RETRY
	if who > 0 and isPlayer(who) then
		if st.wait >= st.honkAt then
			doCreatureSay(cid, HORN[math.random(1, #HORN)], TALKTYPE_MONSTER_YELL)
			st.honkAt = st.wait + HONK_EVERY
		end
	elseif not car and st.wait >= JUMP_AFTER then
		-- preso atras de algo que nao sai (NPC ou criatura parada na pista): segue na rota logo depois do obstaculo
		for k = 2, 5 do
			if freeTile(cid, P[k].pos) and not carAt(cid, P[k].pos) and not carAt(cid, P[k + 1].pos) and P[k].dir == P[k + 1].dir then
				doTeleportThing(cid, P[k].pos, true)
				setLook(cid, st, RUMO[P[k].dir])
				cover(cid, st, P[k].pos, P[k].dir)
				st.nxt = P[k].nxt
				st.wait = 0
				st.block = nil
				return STEP
			end
		end
	end
	return RETRY
end

local tick
tick = function(cid, gen)
	local st = NEON_CARS[cid]
	if not st or st.gen ~= gen then return end
	st.last = os.time()
	local ok, delay = pcall(stepCar, cid, st)
	if not ok then
		print('[neon_veiculo] ' .. tostring(delay))
		delay = 1000
	end
	if delay then addEvent(tick, delay, cid, gen) end
end

function onCreatureAppear(cid) end
function onCreatureDisappear(cid) end
function onCreatureSay(cid, type, msg) end

-- o onThink so liga o laco do carro e o religa se ele parar (erro, reload)
function onThink()
	local cid = getNpcId()
	local st = NEON_CARS[cid]
	if not st then
		st = initCar(cid, getNpcParameter('route') or 'anel_externo')
		if not st then return end
		NEON_CARS[cid] = st
		st.gen = 1
		addEvent(tick, math.random(100, 600), cid, st.gen)
	elseif os.time() - st.last > 3 then
		st.gen = st.gen + 1
		st.last = os.time()
		addEvent(tick, 100, cid, st.gen)
	end
end
""")
VEH_COUNT = {}
VEH_LIST = []
for kind, route, pos, rumo in V.VEHICLES:
    n = VEH_COUNT.get(kind, 0)
    VEH_COUNT[kind] = n + 1
    name = VH.TYPES[kind][0]
    fname = f'Neon {name} {n + 1:02d}'
    # walk: o servidor vira todo NPC parado para o sul a cada segundo quando walkinterval = 0 (Npc::onThink); com um intervalo
    # enorme isso nunca acontece, e o raio 0 do spawn impede o passeio aleatório
    npc_xml(fname, name, 'neon_veiculo.lua', LOOK[VH.look_key(kind, n, rumo)], '...', walk=2000000000,
            speed=TS.SPEED, extra_params=[('route', route), ('look', str(LOOK[VH.look_key(kind, n, 'e')]))])
    SPAWNS.append((fname, pos, 0))
    VEH_LIST.append((fname, kind, route))

# ------------------------------------------------------------------ drones
w('data/npc/scripts/neon_drone.lua', '''-- Drones de Neon City: vagam pelas calcadas e escaneiam quem passa.
NEON_DRONES = NEON_DRONES or {}
local FALAS = {
	vigia = {'SCAN: %s. NIVEL DE AMEACA: BAIXO.', 'SCAN: %s. CREDITO SOCIAL: INSUFICIENTE.', 'CIDADAO %s REGISTRADO. TENHA UMA NOITE PRODUTIVA.'},
	entrega = {'ENTREGA PARA %s? ...NEGATIVO. RECALCULANDO ROTA.', 'BIP BIP. ABRA CAMINHO, %s.'},
	policia = {'SECAO 6. %s, MANTENHA DISTANCIA.', 'PATRULHA ATIVA. %s IDENTIFICADO.'},
}
function onCreatureAppear(cid) end
function onCreatureDisappear(cid) end
function onCreatureSay(cid, type, msg) end
function onThink()
	local cid = getNpcId()
	local now = os.time()
	if (NEON_DRONES[cid] or 0) > now or math.random(1, 100) > 8 then return end
	local pos = getThingPosition(cid)
	local list = getSpectators(pos, 3, 3, false) or {}
	for _, pid in ipairs(list) do
		if isPlayer(pid) then
			local kind = getNpcParameter('kind') or 'vigia'
			local f = FALAS[kind] or FALAS.vigia
			doSendMagicEffect(getThingPosition(pid), kind == 'policia' and CONST_ME_MAGIC_RED or CONST_ME_ENERGYHIT)
			doCreatureSay(cid, string.format(f[math.random(1, #f)], string.upper(getCreatureName(pid))), TALKTYPE_MONSTER_SAY)
			NEON_DRONES[cid] = now + 25
			return
		end
	end
end
''')
DRONE = {'Drone Vigia': ('vigia', LOOK['drone_vigia']), 'Drone de Entrega': ('entrega', LOOK['drone_entrega']),
         'Drone Policial': ('policia', LOOK['drone_policia'])}
for name, (kind, look) in DRONE.items():
    npc_xml(name, name, 'neon_drone.lua', look, 'BIP.', radius=6, walk=900, speed=500, extra_params=[('kind', kind)])
for name, pos in V.DRONES:
    SPAWNS.append((name, pos, 6))

# ------------------------------------------------------------------ actions
phones = [k for k in V.EXPORT['phones'] if V.walkable(k[0] - G.X0, k[1] - G.Y0 + 1)]
w('data/actions/scripts/neon_objetos.lua', f'''-- Neon City: objetos interativos (maquinas, cabines, teloes, terminais)
local VENDING = {{[{IDS['vending_ciano']}] = true, [{IDS['vending_rosa']}] = true, [{IDS['vending_amarelo']}] = true}}
local PHONE = {IDS['phone']}
local TELAO = {{[{IDS['billboard']}] = true, [{IDS['hologram_rosa']}] = true, [{IDS['hologram_ciano']}] = true}}
local TERMINAL = {IDS['terminal']}
local HACK = {ST['hack']}
local CABINES = {{{', '.join(lpos((x, y + 1, z)) for x, y, z in phones)}}}
local LANCHES = {{{{2671, 'lamen instantaneo de presunto'}}, {{2689, 'pao sintetico'}}, {{2667, 'peixe enlatado'}}, {{6574, 'barra de chocolate'}}, {{2696, 'queijo de soja'}}}}
local ANUNCIOS = {{
	'KIRIN DADOS: seus segredos, nossos lucros.',
	'TESSIER-ASHPOOL: o futuro e da familia.',
	'Implantes Ono-Sanda: entre na matriz com estilo.',
	'Off-world colonies: uma nova vida te espera em outro mundo!',
	'LAMEN DO DRAGAO BRANCO: dois ja basta.',
	'Bar Pos-Vida: onde as lendas bebem.',
	'Arena Pacifica: lutas toda noite. Sem reembolso.',
	'AVISO DA SECAO 6: o esgoto do porto esta interditado.',
	'DOJO NEON: bonecos de combate 24h. Disciplina e o melhor implante.',
	'BANCO ORBITAL: seus creditos longe da rua.',
	'COURACA NEON: volte para casa inteiro.',
}}

function onUse(cid, item, fromPosition, itemEx, toPosition)
	local pos = getThingPosition(item.uid)
	if pos.x == 0 then pos = toPosition end
	if VENDING[item.itemid] then
		if not doPlayerRemoveMoney(cid, 15) then
			doPlayerSendCancel(cid, 'A maquina pisca: INSIRA 15 GOLD.')
			return true
		end
		local l = LANCHES[math.random(1, #LANCHES)]
		doPlayerAddItem(cid, l[1], 1)
		doSendMagicEffect(pos, CONST_ME_YELLOWENERGY)
		doPlayerSendTextMessage(cid, MESSAGE_INFO_DESCR, '*CLUNK* A maquina cospe: ' .. l[2] .. '.')
		return true
	elseif item.itemid == PHONE then
		if #CABINES < 2 then return true end
		local dest = CABINES[math.random(1, #CABINES)]
		if dest.x == pos.x and dest.y == pos.y + 1 then dest = CABINES[(math.random(1, #CABINES - 1))] end
		doSendMagicEffect(getThingPosition(cid), CONST_ME_ENERGYAREA)
		doTeleportThing(cid, dest)
		doSendMagicEffect(dest, CONST_ME_TELEPORT)
		doPlayerSendTextMessage(cid, MESSAGE_INFO_DESCR, 'O telefone toca... voce atende e sai por outra cabine. Operador: saida encontrada.')
		return true
	elseif TELAO[item.itemid] then
		doSendMagicEffect(pos, CONST_ME_PURPLEENERGY)
		doPlayerSendTextMessage(cid, MESSAGE_INFO_DESCR, ANUNCIOS[math.random(1, #ANUNCIOS)])
		return true
	elseif item.itemid == TERMINAL then
		if getCreatureStorage(cid, HACK) > os.time() then
			doPlayerSendCancel(cid, 'O terminal ainda esta rastreando sua ultima invasao. Espere.')
			return true
		end
		doCreatureSetStorage(cid, HACK, os.time() + 120)
		local r = math.random(1, 100)
		if r <= 55 then
			local v = math.random(50, 300)
			doPlayerAddMoney(cid, v)
			doSendMagicEffect(pos, CONST_ME_MAGIC_GREEN)
			doPlayerSendTextMessage(cid, MESSAGE_INFO_DESCR, 'ACESSO CONCEDIDO. Voce desvia ' .. v .. ' gold de uma conta corporativa.')
		elseif r <= 75 then
			doSendMagicEffect(pos, CONST_ME_POFF)
			doPlayerSendTextMessage(cid, MESSAGE_INFO_DESCR, 'Firewall. Nada aconteceu... por enquanto.')
		else
			doSendMagicEffect(pos, CONST_ME_ENERGYAREA)
			doTargetCombatHealth(0, cid, COMBAT_ENERGYDAMAGE, -30, -90, CONST_ME_ENERGYHIT)
			doPlayerSendTextMessage(cid, MESSAGE_INFO_DESCR, 'ICE DETECTADO! O terminal te da um choque.')
		end
		return true
	end
	return false
end
''')
ACTION_IDS = [IDS[k] for k in ('vending_ciano', 'vending_rosa', 'vending_amarelo', 'phone', 'billboard', 'hologram_rosa', 'hologram_ciano', 'terminal')]
ACTIONS_XML = ''.join(f'\t<action itemid="{i}" event="script" value="neon_objetos.lua"/>\n' for i in ACTION_IDS)

# ------------------------------------------------------------------ ambient
X0, Y0, N = G.X0, G.Y0, G.N
w('data/globalevents/scripts/neon_ambiente.lua', f'''-- Neon City: vida no ar (vapor, chuva no distrito Blade Runner, faiscas e hologramas)
local VENTS = {{{', '.join(lpos(p) for p in V.EXPORT['vents'])}}}
local TERMS = {{{', '.join(lpos(p) for p in V.EXPORT['terminals'])}}}
local KOI = {{{', '.join(lpos(p) for p in V.EXPORT['koi'])}}}
local CHUVA = {{x1 = {X0 + G.RAIN_BOX[0]}, y1 = {Y0 + G.RAIN_BOX[1]}, x2 = {X0 + G.RAIN_BOX[2]}, y2 = {Y0 + G.RAIN_BOX[3]}, z = 7}}

local function pick(t, n)
	for i = 1, math.min(n, #t) do
		doSendMagicEffect(t[math.random(1, #t)], CONST_ME_POFF)
	end
end

function onThink(interval)
	pick(VENTS, 10)
	for i = 1, 30 do
		doSendMagicEffect({{x = math.random(CHUVA.x1, CHUVA.x2), y = math.random(CHUVA.y1, CHUVA.y2), z = CHUVA.z}}, CONST_ME_WATERSPLASH)
	end
	if #TERMS > 0 then
		for i = 1, 3 do doSendMagicEffect(TERMS[math.random(1, #TERMS)], CONST_ME_ENERGYHIT) end
	end
	if #KOI > 0 and math.random(1, 3) == 1 then
		doSendMagicEffect(KOI[math.random(1, #KOI)], CONST_ME_MAGIC_BLUE)
	end
	return true
end
''')
GLOBAL_XML = '\t<globalevent name="neonAmbiente" interval="1500" event="script" value="neon_ambiente.lua"/>\n'

# ------------------------------------------------------------------ spawns
sp = ''
for fname, (x, y, z), r in SPAWNS:
    sp += f'\t<spawn centerx="{x}" centery="{y}" centerz="{z}" radius="{r}">\n\t\t<npc name="{xesc(fname)}" x="0" y="0" z="{z}" spawntime="60"/>\n\t</spawn>\n'
for mname, (x, y, z) in MONSTERS:
    sp += f'\t<spawn centerx="{x}" centery="{y}" centerz="{z}" radius="1">\n\t\t<monster name="{xesc(mname)}" x="0" y="0" z="{z}" spawntime="60"/>\n\t</spawn>\n'
open(os.path.join(OUT, 'neon_spawns.xml'), 'w', newline='\r\n').write(sp)
open(os.path.join(OUT, 'neon_actions.xml'), 'w', newline='\r\n').write(ACTIONS_XML)
open(os.path.join(OUT, 'neon_globalevents.xml'), 'w', newline='\r\n').write(GLOBAL_XML)
json.dump({'files': FILES, 'spawns': len(SPAWNS), 'trainers': len(MONSTERS), 'vehicles': len(V.VEHICLES), 'drones': len(V.DRONES), 'phones': len(phones)},
          open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)
print('files', len(FILES), 'spawns', len(SPAWNS), 'trainers', len(MONSTERS), 'vehicles', len(V.VEHICLES), 'drones', len(V.DRONES), 'phones', len(phones))
