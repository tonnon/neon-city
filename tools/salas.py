"""salas - o motor de interiores da v12.

Uma SALA é o interior de um andar (ou um cômodo dele, depois de divide()). Ela só aceita um objeto se o lugar existe, está
livre, não tapa porta nem escada e não ilha nenhum canto. Três jeitos de mobiliar, do mais livre ao mais automático:
  s.cena('...')     texto com peças e coordenadas relativas ao canto noroeste da sala (lugares com nome, feitos à mão):
                      poltrona_verm_e 4 6        peça ou grupo com o canto de cima-esquerda ali; número negativo conta do fim
                      racks-h 0 0 6 / racks-v    peça contínua de 6 quadros (ponta certa no fim)
                      ^quadro_a 3 / <quadro_b 4  pendura na parede norte (coluna 3) / oeste (linha 4)
                      @mesa4 3 3                 vinheta (conjunto pronto)
                      ... *3,2 4 3               repete em 3 colunas x 2 linhas, de 4 em 4 quadros na horizontal e 3 na vertical
  s.norte([...]), s.oeste([...]), s.leste([...]), s.sul([...])   compõem uma parede com vinhetas, na ordem dada
  s.centro(vinheta, ...), s.fileiras(...), s.balcao(...)          enchem o miolo em grade regular, com corredores
Nada é sorteado no espaço: cada vinheta é um conjunto com função (cama + criado + abajur, fogão + pia + geladeira) e a
posição sai da parede ou de uma grade. AVISOS junta o que não coube nas cenas feitas à mão."""
import random, re, zlib
import citykit as K
from citykit import PIDS as P, STYLES, key, tiles, keep_clear, doors, edge, estilo, T, piso, SOBE, DESCE, pontas

SOLTO = set(P['_solto'])
GRUPO = {k: tuple(v) for k, v in P['_grupo'].items()}
AVISOS = []
_ID_SOLTO = {P[k] for k in SOLTO}
_NOME = {v: k for k, v in P.items() if isinstance(v, int)}
ALTOS = ('estante', 'racks', 'armario', 'guarda_roupa', 'geladeira', 'arcade', 'jukebox', 'nichos', 'capsulas_hotel', 'gavetas', 'cofres', 'monitores',
         'armas_parede', 'cabide_andr', 'membros', 'aquario', 'gaiolas', 'vending', 'terminal', 'tanque', 'porta_palete', 'biombo', 'chuveiro', 'estante_som',
         'lareira', 'altar', 'katanas', 'planta', 'arquivo', 'caixa_eletronico', 'console', 'casulo', 'arsenal', 'santuario', 'exo', 'manequim', 'armadura')

_n = 0


def tam(k):
    return GRUPO.get(k, (1, 1))


def quadros(k, x, y):
    """[(chave do item, x, y)] de uma peça ou grupo."""
    nx, ny = tam(k)
    if (nx, ny) == (1, 1):
        return [(k, x, y)]
    return [('%s_%d' % (k, j * nx + i), x + i, y + j) for j in range(ny) for i in range(nx)]


def corrida(base, eixo, x, y, n):
    """[(chave, x, y)] de uma peça contínua de n quadros."""
    return [('%s_%s%s' % (base, eixo, 'f' if i == n - 1 else ''), x + (i if eixo == 'h' else 0), y + (i if eixo == 'v' else 0)) for i in range(n)]


# ---------------------------------------------------------------- vinhetas
VIN = {}


class Vinheta:
    """anc: N/W/E/S = encostada nessa parede; C = solta no meio. w x h inclui o espaço para usar a peça (fica livre)."""

    def __init__(s, nome, anc, w, h, txt):
        s.nome, s.anc, s.w, s.h, s.ops = nome, anc, w, h, [q.split() for q in txt.split(';') if q.strip()]


def V(nome, anc, w, h, txt):
    assert nome not in VIN, nome
    VIN[nome] = Vinheta(nome, anc, w, h, txt)


def _pecas(ops, var, ax, ay):
    """(peças no chão, penduradas ao norte, penduradas a oeste) de uma lista de operações."""
    chao, pn, pw = [], [], []
    for op in ops:
        k = op[0].format_map(var); a = [int(q) for q in op[1:]]
        if k[0] == '^':
            pn.append((k[1:], ax + a[0]))
        elif k[0] == '<':
            pw.append((k[1:], ay + a[0]))
        elif k[-2:] in ('-h', '-v'):
            chao += corrida(k[:-2], k[-1], ax + a[0], ay + a[1], a[2])
        else:
            chao += quadros(k, ax + a[0], ay + a[1])
    return chao, pn, pw


# ---------------------------------------------------------------- a sala
CORES = dict(sofa=('creme', 'azul', 'preta', 'verm'), polt=('creme', 'verde', 'preta', 'verm'), cama=('azul', 'cinza', 'verm'), banq=('ciano', 'rosa', 'verm'),
             planta=('planta_0', 'planta_1', 'planta_2'), quadro=('quadro_a', 'quadro_b'), cad=('cadeira', 'cadeira_mad'), arc=('arcade_0', 'arcade_1', 'arcade_2', 'arcade_3'))


def semente(*a):
    return zlib.crc32(repr(a).encode())


def variantes(sem):
    """o jogo de cores da casa: tudo num mesmo andar combina."""
    r = random.Random(sem)
    return {k: r.choice(v) for k, v in CORES.items()}


class Sala:
    def __init__(s, b, z, pts=None, var=None, r=None):
        s.b, s.z = b, z
        s.nome = (b.get('name') or b.get('kind') or '?').split(' - ')[0]
        s.pts = set(pts if pts is not None else b['levels'][z]['inner'])
        s.r = r or random.Random(semente(b['bbox'], z))
        s.var = var or variantes(semente(b['bbox'], z))
        s.ocup = {p for p in s.pts if not s._vago(p)}
        s.passa = {(x, y) for (x, y) in s.pts if (x, y, z) in keep_clear}
        for (x, y) in list(s.passa):                     # dois passos livres para dentro de cada porta
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                if key(x + dx, y + dy, z) in doors and (x - dx, y - dy) in s.pts:
                    s.passa.add((x - dx, y - dy))
        s._caixa()

    def _caixa(s):
        xs = [p[0] for p in s.pts]; ys = [p[1] for p in s.pts]
        s.x0, s.x1, s.y0, s.y1 = min(xs), max(xs), min(ys), max(ys)
        s.w, s.h = s.x1 - s.x0 + 1, s.y1 - s.y0 + 1

    def _vago(s, p):
        k = key(p[0], p[1], s.z); t = tiles.get(k)
        if t is None or t['ground'] is None or t['ground'] in DESCE or k in pontas or (k in K.edges and k not in doors):
            return False
        return all((i if isinstance(i, int) else i[1] if i[0] == 'desc' else i[0]) in _ID_SOLTO for i in t['items'])

    # ---- coordenadas
    def ax(s, x): return s.x0 + x if x >= 0 else s.x1 + 1 + x
    def ay(s, y): return s.y0 + y if y >= 0 else s.y1 + 1 + y

    def parede_n(s, x, y):
        """há parede cheia (não balaustrada) logo ao norte do tile (x, y)?"""
        q = estilo.get((key(x - 1, y - 1, s.z), 'N'))
        return q is not None and not STYLES[q].get('baixo') and key(x, y - 1, s.z) not in doors

    def parede_w(s, x, y):
        q = estilo.get((key(x - 1, y - 1, s.z), 'W'))
        return q is not None and not STYLES[q].get('baixo') and key(x - 1, y, s.z) not in doors

    # ---- colocar
    def _erro(s, chao, folga=False):
        """motivo para não colocar as peças (ou None). folga: ignora os corredores reservados."""
        for k, x, y in chao:
            if k not in P:
                return 'chave? ' + k
            p = (x, y)
            if p not in s.pts:
                return 'fora %s %d,%d' % (k, x - s.x0, y - s.y0)
            if tiles[key(x, y, s.z)]['ground'] in DESCE or any(i in SOBE for i in T(x, y, s.z)['items']):
                return 'escada %s' % k
            if k in SOLTO:
                continue
            if p in s.ocup:
                return 'ocupado %s %d,%d' % (k, x - s.x0, y - s.y0)
            if (x, y, s.z) in keep_clear or (p in s.passa and not folga):
                return 'passagem %s %d,%d' % (k, x - s.x0, y - s.y0)
        return None

    def _grava(s, chao):
        for k, x, y in chao:
            T(x, y, s.z)['items'].append(P[k])
            if k not in SOLTO:
                s.ocup.add((x, y))

    def inteira(s, extra=()):
        """todo tile livre da sala continua ligado aos outros?"""
        livre = s.pts - s.ocup - set(extra)
        return not livre or K._conexo(livre)

    def poe(s, k, x, y, n=0, folga=True):
        """uma peça/grupo ('k') ou corrida ('k-h', 'k-v' com n). Coordenadas da sala. Devolve True se coube."""
        k = k.format_map(s.var); x, y = s.ax(x), s.ay(y)
        chao = corrida(k[:-2], k[-1], x, y, n) if k[-2:] in ('-h', '-v') else quadros(k, x, y)
        e = s._erro(chao, folga)
        if e:
            AVISOS.append((s.nome, s.z, e)); return False
        s._grava(chao); return True

    def pend_n(s, k, x, avisa=True):
        """pendura na parede norte, na coluna x da sala."""
        k = k.format_map(s.var); k = k + '_h' if k + '_h' in P or k + '_h_0' in P else k; x = s.ax(x)
        ys = [p[1] for p in s.pts if p[0] == x]
        if not ys:
            return False
        y = min(ys); n = tam(k)[0]
        if not all(s.parede_n(x + i, y) for i in range(n)):
            if avisa: AVISOS.append((s.nome, s.z, 'sem parede norte p/ ' + k))
            return False
        for q, a, c in quadros(k, x, y - 1):
            T(a, c, s.z)['items'].append(P[q])
        return True

    def pend_w(s, k, y, avisa=True):
        k = k.format_map(s.var); k = k + '_v' if k + '_v' in P or k + '_v_0' in P else k; y = s.ay(y)
        xs = [p[0] for p in s.pts if p[1] == y]
        if not xs:
            return False
        x = min(xs); n = tam(k)[1]
        if not all(s.parede_w(x, y + i) for i in range(n)):
            if avisa: AVISOS.append((s.nome, s.z, 'sem parede oeste p/ ' + k))
            return False
        for q, a, c in quadros(k, x - 1, y):
            T(a, c, s.z)['items'].append(P[q])
        return True

    def cena(s, txt):
        """monta a sala a partir do texto (ver o cabeçalho do módulo)."""
        for q in re.split(r'[;\n]', txt):
            q = q.split('#')[0].split()
            if not q:
                continue
            rep = (1, 1, 0, 0)
            m = [i for i, w in enumerate(q) if w[0] == '*']
            if m:
                a, b_ = q[m[0]][1:].split(',') if ',' in q[m[0]] else (q[m[0]][1:], 1)
                rep = (int(a), int(b_), int(q[m[0] + 1]), int(q[m[0] + 2]) if len(q) > m[0] + 2 else 0); q = q[:m[0]]
            k = q[0]; a = [int(w) for w in q[1:]]
            for j in range(rep[1]):
                for i in range(rep[0]):
                    dx, dy = i * rep[2], j * rep[3]
                    if k[0] == '^':
                        s.pend_n(k[1:], a[0] + dx)
                    elif k[0] == '<':
                        s.pend_w(k[1:], a[0] + dy + (dx if not dy else 0))
                    elif k[0] == '@':
                        if not s.vinheta(k[1:], s.ax(a[0]) + dx, s.ay(a[1]) + dy, solta=True):
                            AVISOS.append((s.nome, s.z, 'vinheta ' + k + ' %d,%d' % (a[0] + dx, a[1] + dy)))
                    else:
                        s.poe(k, s.ax(a[0]) + dx - s.x0, s.ay(a[1]) + dy - s.y0, *a[2:])
        ilhas = s.ilhas()
        if ilhas:
            AVISOS.append((s.nome, s.z, 'SALA PARTIDA', ilhas))
        return s

    def ilhas(s):
        """cantos livres que ficaram sem caminho (coordenadas da sala), fora a parte principal."""
        livre, comps = s.pts - s.ocup, []
        while livre:
            f = [livre.pop()]; c = set(f)
            while f:
                x, y = f.pop()
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q in livre:
                        livre.discard(q); c.add(q); f.append(q)
            comps.append(c)
        comps.sort(key=len, reverse=True)
        return [sorted((x - s.x0, y - s.y0) for x, y in c)[:6] for c in comps[1:]]

    def vinheta(s, nome, ax, ay, solta=False, anel=None):
        """tenta colocar a vinheta com o canto em (ax, ay) absoluto-local. anel = exige um corredor em volta."""
        v = VIN[nome]; pts = s.pts
        area = [(ax + i, ay + j) for j in range(v.h) for i in range(v.w)]
        if any(p not in pts or p in s.ocup or p in s.reserva for p in area):
            return False
        chao, pn, pw = _pecas(v.ops, s.var, ax, ay)
        if s._erro(chao, folga=solta):
            return False
        duro = {(x, y) for k, x, y in chao if k not in SOLTO}
        if anel:
            for i in range(-1, v.w + 1):
                for j in range(-1, v.h + 1):
                    p = (ax + i, ay + j)
                    if 0 <= i < v.w and 0 <= j < v.h:
                        continue
                    if p in s.ocup or (anel == 2 and p not in pts):
                        return False
        if duro and not s.inteira(duro):
            return False
        s._grava(chao)
        s.reserva |= set(area) - duro
        for k, x in pn: s.pend_n(k, x - s.x0, False)
        for k, y in pw: s.pend_w(k, y - s.y0, False)
        return True

    reserva = property(lambda s: s.__dict__.setdefault('_res', set()), lambda s, v: s.__dict__.__setitem__('_res', v))

    # ---- paredes compostas
    def _trechos(s, lado):
        """trechos retos de parede livre: listas de (x, y) encostados na parede do lado pedido."""
        dx, dy = {'N': (0, -1), 'S': (0, 1), 'W': (-1, 0), 'E': (1, 0)}[lado]
        bom = {p for p in s.pts if (p[0] + dx, p[1] + dy) not in s.pts and p not in s.ocup and p not in s.passa and p not in s.reserva
               and (lado not in 'NW' or (s.parede_n if lado == 'N' else s.parede_w)(*p))}
        eix = 0 if lado in 'NS' else 1
        out = []
        for p in sorted(bom, key=lambda q: (q[1 - eix], q[eix])):
            u = out[-1][-1] if out else None
            if u and u[1 - eix] == p[1 - eix] and p[eix] == u[eix] + 1:
                out[-1].append(p)
            else:
                out.append([p])
        return sorted(out, key=lambda t: -len(t))

    def _parede(s, lado, lista, junto, um=False):
        lista = list(lista); postos = 0; eix = 0 if lado in 'NS' else 1
        for tr in s._trechos(lado):
            L, usa, resta = len(tr), [], list(lista)
            for it in resta:
                base, mn, mx = _flex(it)
                w = mn if base else (VIN[it].w if lado in 'NS' else VIN[it].h)
                if w <= L - sum(u[1] for u in usa):
                    usa.append([it, w, base, mx])
            if not usa:
                continue
            sobra = L - sum(u[1] for u in usa)
            for u in usa:                                   # peças contínuas esticam até encher a parede
                if u[2] and sobra:
                    d = min(sobra, u[3] - u[1]); u[1] += d; sobra -= d
            vao = 0 if junto or len(usa) < 2 else min(2, sobra // (len(usa) - 1))
            ini = (sobra - vao * (len(usa) - 1)) // 2 if not junto else 0
            pos = ini
            for it, w, base, _ in usa:
                for d in (0, 1, -1, 2):
                    i = pos + d
                    if not 0 <= i <= L - w:
                        continue
                    x, y = tr[i]
                    if base:
                        ch = corrida(base.format_map(s.var), 'h' if eix == 0 else 'v', x, y, w)
                        duro = {(a, c) for k, a, c in ch if k not in SOLTO}
                        ok = not s._erro(ch, folga=False) and not any((a, c) in s.reserva for _, a, c in ch) and s.inteira(duro)
                        if ok: s._grava(ch)
                    else:
                        v = VIN[it]
                        ok = s.vinheta(it, x if lado != 'E' else x - v.w + 1, y if lado != 'S' else y - v.h + 1)
                    if ok:
                        lista.remove(it); postos += 1
                        break
                pos += w + vao
            if um or not lista:
                break
        return postos

    def norte(s, lista, junto=False, um=False): return s._parede('N', lista, junto, um)
    def oeste(s, lista, junto=False, um=False): return s._parede('W', lista, junto, um)
    def leste(s, lista, junto=False, um=False): return s._parede('E', lista, junto, um)
    def sul(s, lista, junto=False, um=False): return s._parede('S', lista, junto, um)

    # ---- miolo
    def centro(s, nome, passo=None, maxn=99, anel=1):
        """repete a vinheta numa grade regular com corredor em volta; maxn=1 põe uma só, no meio do espaço livre."""
        v = VIN[nome]; px, py = passo or (v.w + 1, v.h + 1)
        livre = [p for p in s.pts if p not in s.ocup and p not in s.reserva]
        if not livre:
            return 0
        cx = sum(p[0] for p in livre) / len(livre) - (v.w - 1) / 2; cy = sum(p[1] for p in livre) / len(livre) - (v.h - 1) / 2
        sol = [(k, x, y) for k, x, y in _pecas(v.ops, s.var, 0, 0)[0]]

        def cabe(ax, ay):
            for j in range(-1, v.h + 1):
                for i in range(-1, v.w + 1):
                    p = (ax + i, ay + j); dentro = 0 <= i < v.w and 0 <= j < v.h
                    if dentro and (p not in s.pts or p in s.ocup or p in s.reserva):
                        return False
                    if not dentro and (p in s.ocup or (anel == 2 and p not in s.pts)):
                        return False
            return not s._erro([(k, x + ax, y + ay) for k, x, y in sol], folga=False)
        ok = {(x, y) for x in range(s.x0, s.x1 + 1) for y in range(s.y0, s.y1 + 1) if cabe(x, y)}
        if not ok:
            return 0
        if maxn == 1:
            grade = sorted(ok, key=lambda p: (abs(p[0] - cx) + abs(p[1] - cy), p))
        else:
            melhor = None
            for ox in range(px):
                for oy in range(py):
                    g = [p for p in ok if (p[0] - ox) % px == 0 and (p[1] - oy) % py == 0]
                    if g:
                        d = abs(sum(p[0] for p in g) / len(g) - cx) + abs(sum(p[1] for p in g) / len(g) - cy)
                        nota = (min(len(g), maxn), -d)
                        if melhor is None or nota > melhor[0]:
                            melhor = (nota, g)
            grade = sorted(melhor[1], key=lambda p: (abs(p[0] - cx) + abs(p[1] - cy), p))
        n = 0
        for (x, y) in grade:
            if n >= maxn:
                break
            n += s.vinheta(nome, x, y, anel=anel)
        return n

    def fileiras(s, base, passo=3, y0=1, margem=1, eixo='h', maxn=99, minimo=2, cadeira=None):
        """linhas paralelas de uma peça contínua (racks, bancos, prateleiras) com corredores entre elas."""
        base = base.format_map(s.var); n = 0
        faixa = range(s.y0 + y0, s.y1 + 1, passo) if eixo == 'h' else range(s.x0 + y0, s.x1 + 1, passo)
        for q in faixa:
            if n >= maxn:
                break
            lin = [p for p in ([(x, q) for x in range(s.x0 + margem, s.x1 + 1 - margem)] if eixo == 'h' else [(q, y) for y in range(s.y0 + margem, s.y1 + 1 - margem)])]
            seg, segs = [], []
            for p in lin + [None]:
                if p and p in s.pts and p not in s.ocup and p not in s.passa and p not in s.reserva:
                    seg.append(p)
                elif seg:
                    segs.append(seg); seg = []
            for sg in segs:
                while len(sg) >= minimo:
                    ch = corrida(base, eixo, sg[0][0], sg[0][1], len(sg))
                    duro = {(x, y) for k, x, y in ch if k not in SOLTO}
                    if not s._erro(ch) and s.inteira(duro):
                        s._grava(ch); n += 1
                        if cadeira:
                            for (x, y) in sg:
                                c = [(cadeira.format_map(s.var), x + (eixo == 'v'), y + (eixo == 'h'))]
                                if (c[0][1], c[0][2]) in s.pts and (c[0][1], c[0][2]) not in s.ocup and not s._erro(c): s._grava(c)
                        break
                    sg = sg[:-1]
        return n

    def balcao(s, fundo, frente, banco=None, n=None, lado=0):
        """balcão de atendimento na maior parede norte: fundo na parede, corredor do atendente, balcão com passagem numa ponta e
        (opcional) bancos. Devolve o lugar do atendente (ou None)."""
        for tr in s._trechos('N'):
            L = min(len(tr), n or 99)
            while L >= 3:
                x0 = tr[0][0] + ((len(tr) - L) // 2 if not lado else 0 if lado < 0 else len(tr) - L); y = tr[0][1]
                fila = [(x0 + i, y + j) for j in range(5 if banco else 4) for i in range(L)]
                ch = corrida(fundo, 'h', x0, y, L) if fundo else []
                dire = (x0 + L, y + 2) in s.pts and (x0 + L, y + 2) not in s.ocup
                bx = x0 if dire or L < 4 else x0 + 1
                fr = corrida(frente, 'h', bx, y + 2, L if dire and x0 + L <= s.x1 else L - 1)
                bc = [(banco.format_map(s.var), x, y + 3) for _, x, _y in fr] if banco else []
                duro = {(a, c) for k, a, c in ch + fr if k not in SOLTO}
                if all(p in s.pts and p not in s.ocup for p in fila) and not s._erro(ch + fr + bc) and s.inteira(duro):
                    s._grava(ch + fr + bc)
                    s.reserva |= {p for p in fila if p not in duro}
                    return (x0 + L // 2, y + 1)
                L -= 1
        if fundo:                                  # quiosque: sem espaço para balcão, a mercadoria vai na parede
            s.norte(['%s:2-9' % fundo])
        return None

    def densidade(s):
        return len({p for p in s.pts if p in s.ocup or T(p[0], p[1], s.z)['items']}) / max(1, len(s.pts))

    def completa(s, norte, oeste, centro, meta=0.24):
        """paredes e miolo que sobraram, até a sala parecer usada de verdade."""
        for ks, fn in ((norte, s.norte), (oeste, s.oeste)):
            if ks and s.densidade() < meta: fn(ks)
        for k in centro:
            if s.densidade() < meta: s.centro(k, maxn=1)

    # ---- acabamento
    def decora(s, lista, passo=3, oeste=None):
        """quadros e cartazes a intervalos regulares, só onde nenhum móvel alto esconde a parede."""
        def baixo(x, y):
            return not any(_NOME.get(i, '').startswith(ALTOS) for i in T(x, y, s.z)['items'] if isinstance(i, int))
        lst = [q.format_map(s.var) for q in lista]; i = 0
        for x in range(s.x0 + 1, s.x1 + 1, passo):
            y = min((p[1] for p in s.pts if p[0] == x), default=None)
            if y is not None and s.parede_n(x, y) and baixo(x, y) and not _pendurado(x, y - 1, s.z):
                s.pend_n(lst[i % len(lst)], x - s.x0, False); i += 1
        lst = [q.format_map(s.var) for q in (oeste if oeste is not None else lista)]
        for y in range(s.y0 + 2, s.y1 + 1, passo + 1):
            x = min((p[0] for p in s.pts if p[1] == y), default=None)
            if lst and x is not None and s.parede_w(x, y) and baixo(x, y) and not _pendurado(x - 1, y, s.z):
                s.pend_w(lst[i % len(lst)], y - s.y0, False); i += 1

    def cantos(s, *ks):
        """uma peça em cada canto livre (planta, abajur, caixa de som)."""
        n = 0
        for (x, y) in ((s.x0, s.y0), (s.x1, s.y0), (s.x0, s.y1), (s.x1, s.y1)):
            if n >= len(ks):
                break
            k = ks[n].format_map(s.var); p = (x, y)
            if p in s.pts and p not in s.ocup and p not in s.reserva and not T(x, y, s.z)['items'] and not s._erro([(k, x, y)], False) and s.inteira({p}):
                s._grava([(k, x, y)]); n += 1

    def piso(s, t):
        """troca o piso da sala (inclusive a faixa que aparece sob as paredes sul e leste)."""
        g = P['p_' + t]
        for (x, y) in s.pts:
            for p in ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)):
                q = tiles.get(key(p[0], p[1], s.z))
                if q and q['ground'] is not None and q['ground'] not in DESCE and (p in s.pts or p not in s.b['levels'][s.z]['inner']) and (p[0], p[1], s.z) in K.inside:
                    if p in s.pts or key(p[0], p[1], s.z) in K.edges or p in s.b['levels'][s.z]['walls']:
                        q['ground'] = g
        return s

    def reveste(s, st):
        """troca o revestimento das paredes internas da sala (nome de fachadas.INT)."""
        st = st if st in STYLES else 'i_' + st; velho = s.b['inner_st']
        for (x, y) in s.pts:
            for (a, c, side) in ((x - 1, y - 1, 'N'), (x, y - 1, 'N'), (x - 1, y - 1, 'W'), (x - 1, y, 'W')):
                if estilo.get((key(a, c, s.z), side)) == velho:
                    estilo[(key(a, c, s.z), side)] = st
        return s

    def divide(s, eixo, em, porta=None, st=None):
        """divisória com vão de porta. eixo 'v': parede na coluna em (lista = tenta na ordem); 'h': na linha em. Devolve as duas
        salas (oeste/leste ou norte/sul) ou None se nenhuma posição serve."""
        st = st or s.b['inner_st']; st = st if st in STYLES else 'i_' + st
        for e in (em if isinstance(em, (list, tuple, range)) else (em,)):
            c = s.ax(e) if eixo == 'v' else s.ay(e)
            lin = sorted((y if eixo == 'v' else x) for (x, y) in s.pts if (x if eixo == 'v' else y) == c)
            if len(lin) < 3 or lin[-1] - lin[0] != len(lin) - 1:
                continue
            P_ = (lambda i: (c, i)) if eixo == 'v' else (lambda i: (i, c))
            if any(P_(i) in s.ocup or P_(i) in s.reserva or P_(i) in s.passa for i in lin):
                continue
            fim = [key(*P_(i), s.z) for i in (lin[0] - 1, lin[-1] + 1)]
            if any(k in doors for k in fim) or not all(k in tiles for k in fim):
                continue
            a, b_ = {p for p in s.pts if (p[0] if eixo == 'v' else p[1]) < c}, {p for p in s.pts if (p[0] if eixo == 'v' else p[1]) > c}
            if not (a and b_ and K._conexo(a) and K._conexo(b_)):
                continue
            alvo = lin[len(lin) // 2] if porta is None else (s.ay(porta) if eixo == 'v' else s.ax(porta))
            d = (1, 0) if eixo == 'v' else (0, 1)

            def serve(i):
                p = P_(i); q = [(p[0] - d[0], p[1] - d[1]), (p[0] + d[0], p[1] + d[1])]
                return lin[0] < i < lin[-1] and all(w in s.pts and w not in s.ocup for w in q) or (i in (lin[0], lin[-1]) and all(w in s.pts and w not in s.ocup for w in q))
            vaos = sorted((i for i in lin if serve(i)), key=lambda i: abs(i - alvo))
            if not vaos:
                continue
            g = vaos[0]
            for i in range(lin[0] - 1, lin[-1] + 1):
                edge(*P_(i), s.z, 'W' if eixo == 'v' else 'N', st)
            p = P_(g)
            doors[key(*p, s.z)] = 'W' if eixo == 'v' else 'N'
            keep_clear.update({(p[0] - d[0], p[1] - d[1], s.z), (p[0] + d[0], p[1] + d[1], s.z)})
            r = []
            for q in (a, b_):
                n = Sala(s.b, s.z, q, s.var, s.r); n.reserva |= s.reserva & q; r.append(n)
            return r
        return None

    def quartos(s, larg=4, corredor=2, st=None, hall=2, porta=0):
        """fileira de quartos encostada na parede norte, com corredor ao sul e o hall da escada a leste. Devolve
        ([salas], corredor) ou None se o andar é pequeno demais. porta: coluna do vão dentro do quarto (0 = a oeste)."""
        st = st or s.b['inner_st']; st = st if st in STYLES else 'i_' + st
        c, xe = s.y1 - corredor, s.x1 - hall                  # linha da parede do corredor e coluna da parede do hall
        if c - s.y0 < 3 or xe - s.x0 < 3:
            return None
        larg_n = max(1, round((xe - s.x0 + 1) / (larg + 1))); xs = [s.x0 + round(i * (xe - s.x0 + 1) / larg_n) - 1 for i in range(1, larg_n)] + [xe]
        muro = {(x, c) for x in range(s.x0, xe + 1)} | {(x, y) for x in xs for y in range(s.y0, c + 1)}
        area = {(x, y) for x in range(s.x0, xe + 1) for y in range(s.y0, c + 1)}
        if not area <= s.pts or any(p in s.ocup or p in s.passa for p in muro) or any(key(x, s.y0 - 1, s.z) in doors for x in xs) or key(s.x0 - 1, c, s.z) in doors:
            return None
        for x in range(s.x0 - 1, xe):
            edge(x, c, s.z, 'N', st)
        for x in xs:
            for y in range(s.y0 - 1, c):
                edge(x, y, s.z, 'W', st)
        salas_, a = [], s.x0
        for x in xs:
            dx = a + porta if porta >= 0 else x + porta
            doors[key(dx, c, s.z)] = 'N'
            keep_clear.update({(dx, c - 1, s.z), (dx, c + 1, s.z)})
            salas_.append((a, x)); a = x + 1
        rs = [Sala(s.b, s.z, {(x, y) for x in range(a, b_) for y in range(s.y0, c)}, s.var, s.r) for a, b_ in salas_]
        return rs, Sala(s.b, s.z, s.pts - area, s.var, s.r)

    def parte(s, x0, y0, x1, y1):
        """um pedaço da sala como sala própria (coordenadas da sala, inclusive), para compor alas e cantos."""
        a, c, d, e = s.ax(x0), s.ay(y0), s.ax(x1), s.ay(y1)
        q = Sala(s.b, s.z, {(x, y) for (x, y) in s.pts if a <= x <= d and c <= y <= e}, s.var, s.r); q.reserva |= s.reserva & q.pts
        return q

    def comodo(s, x0, y0, x1, y1, lado='E', pos=None, st=None):
        """fecha um cômodo dentro de um andar aberto (interior x0..x1, y0..y1, coordenadas da sala). Só levanta parede onde não
        havia uma; a porta fica no lado pedido, na posição pos (padrão: meio). Devolve a sala nova ou None se não cabe."""
        st = st or s.b['inner_st']; st = st if st in STYLES else 'i_' + st
        a, c, d, e = s.ax(x0), s.ay(y0), s.ax(x1), s.ay(y1)
        dentro = {(x, y) for x in range(a, d + 1) for y in range(c, e + 1)}
        if not dentro <= s.pts or any(p in s.ocup for p in dentro):
            return None
        X0, Y0, X1, Y1 = a - 1, c - 1, d + 1, e + 1
        muro = ({(x, y) for x in range(X0, X1 + 1) for y in (Y0, Y1)} | {(x, y) for x in (X0, X1) for y in range(Y0, Y1 + 1)}) & s.pts
        if any(p in s.ocup or p in s.passa for p in muro):
            return None
        for x in range(X0, X1):
            for y in (Y0, Y1):
                if (key(x, y, s.z), 'N') not in estilo: edge(x, y, s.z, 'N', st)
        for y in range(Y0, Y1):
            for x in (X0, X1):
                if (key(x, y, s.z), 'W') not in estilo: edge(x, y, s.z, 'W', st)
        px, py = {'E': (X1, None), 'W': (X0, None), 'S': (None, Y1), 'N': (None, Y0)}[lado]
        px = px if px is not None else (s.ax(pos) if pos is not None else (a + d) // 2); py = py if py is not None else (s.ay(pos) if pos is not None else (c + e) // 2)
        doors[key(px, py, s.z)] = 'W' if lado in 'EW' else 'N'
        dx, dy = (1, 0) if lado in 'EW' else (0, 1)
        keep_clear.update({(px - dx, py - dy, s.z), (px + dx, py + dy, s.z)})
        s.ocup |= muro | dentro; s.pts -= dentro | muro
        return Sala(s.b, s.z, dentro, s.var, s.r)

    def npc(s, prefixo, x, y):
        """lugar do NPC (atrás do balcão, na poltrona dele...)."""
        NPC[prefixo] = (s.ax(x), s.ay(y), s.z)


NPC = {}


def _flex(it):
    """'estante_livros:2-6' -> (base, 2, 6); vinheta comum -> (None, 0, 0)."""
    m = re.match(r'(.+):(\d+)-(\d+)$', it)
    return (m.group(1), int(m.group(2)), int(m.group(3))) if m else (None, 0, 0)


def _pendurado(x, y, z):
    t = tiles.get(key(x, y, z))
    return bool(t and any(isinstance(i, int) and i in _NOME for i in t['items']))


def vazio(b, z, rect, st='balaustre'):
    """abre um vão no piso do andar z (átrio): de cima se vê o andar de baixo por trás do guarda-corpo. Antes das escadas."""
    rx0, ry0, rx1, ry1 = rect; st = st if st in STYLES else 'pa_' + st
    for y in range(ry0 + 1, ry1):
        for x in range(rx0 + 1, rx1):
            tiles.pop(key(x, y, z), None); b['levels'][z]['inner'].discard((x, y)); K.inside.discard((x, y, z))
    for x in range(rx0, rx1):
        edge(x, ry0, z, 'N', st); edge(x, ry1, z, 'N', st)
    for y in range(ry0, ry1):
        edge(rx0, y, z, 'W', st); edge(rx1, y, z, 'W', st)
