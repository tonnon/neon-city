"""Objetos de cena da v12: mobília, tecnologia, comércio, rua, telhado e as peças grandes das homenagens.

Cada objeto é um desenho em voxel (vox9) feito de frente para o SUL; as outras direções saem girando o voxel. Registro:
  ob(chave, nome, desc, ...)(função)        um objeto de nx x ny quadros. dirs='snew' cria chave_s, chave_n, chave_e, chave_w;
                                            peça de mais de um quadro vira chave_0, chave_1... (linha a linha) e entra em GRUPO.
  linha(chave, nome, desc, ...)(função)     peça contínua: chave_h (padrão 4 quadros ao longo de x), chave_hf (ponta leste),
                                            chave_v e chave_vf (ao longo de y, de frente para LESTE; ponta sul).
  parede=True                               peça colada numa parede: chave_h (parede ao norte) e chave_v (parede a oeste).
kind: SOLID bloqueia; FLOAT não bloqueia (assentos, tapetes, marcas de chão); ARCH passa por cima das criaturas;
RAIL bloqueia o passo mas não o tiro; TRIM = colado na parede; CHAO = desenho rente ao piso (sob tudo); CAIXA = bloqueia sem
esconder os andares de cima (peças suspensas ou empilhadas).
O pack.py registra TODOS (via itens12) e chama desenha(chave) nos processos auxiliares."""
import os, hashlib
import numpy as np
from PIL import Image
from vox9 import Vox, render_grid, NEON, hexc, mixc, lum

TODOS, FEITO, GRUPO, MOD = [], {}, {}, {}
V13 = ('esc_caracol_sobe', 'esc_caracol_desce')      # peças novas da v13: o itens12 registra depois das outras, para os ids antigos não mudarem
# Câmera dos objetos soltos no chão: a altura sobe 1 px por px e inclina só 0,4 px para a esquerda (como nos veículos). Na câmera das
# paredes (1 e 1) estátua, planta e monitor pareciam caídos. Continuam a 45 graus, para casar com os prédios, as peças coladas em parede,
# as que empilham andares e as marcadas com arq=True (toldos, letreiros, escadas, cordões entre fachadas).
CAM = (.4, 1.)
CAM_LESTE = (.74, .86)     # peça alta de frente para LESTE (estante na parede oeste, fliperama de lado): precisa de mais lado para se ler


def camera(d, h, arq):
    return None if arq else CAM_LESTE if d == 'e' and h >= 30 else CAM
_MOD = ['']
LUZ = {'ciano': 35, 'rosa': 203, 'verde': 30, 'amarelo': 210, 'vermelho': 180, 'roxo': 154, 'laranja': 206, 'branco': 215, 'azul': 5, 'quente': 206}
# materiais
MAD, MADC, MADE = '#6b4326', '#9a6d3e', '#432a1a'
MET, ACO, CRO, PRE, GRA = '#59626f', '#8b95a4', '#c3ccd8', '#1d2029', '#3a3f4b'
BRA, CREME, CONC, FER, OURO = '#dfe3ea', '#d9c9a5', '#8a8d96', '#8c4f2c', '#d2a033'
VID, TELA, VERDE, FOLHA, TERRA = '#5d93a6', '#0f1b22', '#2f7a3c', '#3f9a45', '#4a3524'
COURO = {'verm': '#a3222a', 'preta': '#2b2d38', 'creme': '#c9b48d', 'verde': '#2c5a46', 'azul': '#2b4a7d', 'roxo': '#5b2f7d'}


def glifos(txt, px, fonte='msgothic.ttc', _c={}):
    """máscara booleana (linhas x colunas, recortada) de um texto em pixels duros."""
    k = (txt, px, fonte)
    if k not in _c:
        from PIL import ImageFont, ImageDraw
        f = ImageFont.truetype('C:/Windows/Fonts/' + fonte, px); im = Image.new('1', (px * len(txt) * 2 + 8, px * 2 + 8)); ImageDraw.Draw(im).text((2, 2), txt, 1, font=f)
        a = np.asarray(im); ys, xs = np.nonzero(a); _c[k] = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return _c[k]


class D:
    """atalhos de desenho sobre um Vox. dz desloca tudo em altura (telões de mais de um andar)."""
    def __init__(s, v, dz=0):
        s.v, s.dz, s.z = v, dz, v.z - dz
    def b(s, x0, x1, y0, y1, z0, z1, c, only=None): s.v.box(x0, x1, y0, y1, z0 + s.dz, z1 + s.dz, c, only)
    def c(s, x, y, r, z0, z1, c, ry=None): s.v.cyl(x, y, r, z0 + s.dz, z1 + s.dz, c, ry)
    def e(s, x, y, z, r, c, rz=None, ry=None): s.v.ball(x, y, z + s.dz, r, c, rz, ry)
    def r(s, x, y, r, w, z0, z1, c): s.v.ring(x, y, r, w, z0 + s.dz, z1 + s.dz, c)
    def t(s, p, q, r, c): s.v.tube((p[0], p[1], p[2] + s.dz), (q[0], q[1], q[2] + s.dz), r, c)
    def path(s, pts, r, c):
        for a, b in zip(pts, pts[1:]): s.t(a, b, r, c)
    def put(s, m, c): s.v.put(m, c)
    def figura(s, im, x0, y, z0, e=.8, cores=28):
        """cola uma imagem PIL (1 px = 1 px) na face sul do plano y, com o canto de baixo-esquerda em (x0, z0)."""
        a = np.asarray(im.convert('RGBA')); pal = np.asarray(im.convert('RGB').quantize(cores).convert('RGB')); v = s.v
        for cor in np.unique(pal[a[..., 3] > 127].reshape(-1, 3), axis=0):
            m = np.all(pal == cor, -1) & (a[..., 3] > 127); s._mascara(m, x0, y, z0, v.mat(tuple(int(q) for q in cor), e))
    def _mascara(s, m, x0, y, z0, mat):
        v = s.v; g = np.repeat(np.repeat(m[::-1].T, 2, 0), 2, 1); ix = int(round((x0 - v.b[0]) * 2)); iy = int(round((y - 1 - v.b[2]) * 2)); iz = int(round((z0 + s.dz - v.b[4]) * 2))
        a0, b0 = max(0, -ix), max(0, -iz); g = g[a0:v.m.shape[0] - ix, b0:v.m.shape[2] - iz]
        if g.size:
            for k in (0, 1): v.m[ix + a0:ix + a0 + g.shape[0], iy + k, iz + b0:iz + b0 + g.shape[1]][g] = mat
    def texto(s, txt, x0, y, z0, px, cor, e=1.0, fonte='msgothic.ttc', centro=None):
        """escreve txt (px de altura) na face sul do plano y; centro = x do meio. Devolve a largura."""
        m = glifos(txt, px, fonte); w = m.shape[1]
        s._mascara(m, x0 if centro is None else centro - w / 2, y, z0, s.v.mat(NEON.get(cor, cor), e)); return w
    def tela(s, x0, x1, y, z0, z1, cor, seed=0, dens=0.5, tipo='codigo'):
        """imagem na face sul de uma tela no plano y (px): linhas de código, gráfico, rosto ou barras."""
        v = s.v; rs = np.random.RandomState(seed); base = lum(NEON[cor], 0.22); vb = s.b
        vb(x0, x1, y - 1, y, z0, z1, v.mat(base, 0.55))
        c1, c2 = v.mat(NEON[cor], 1.0), v.mat(lum(NEON[cor], 0.6), 0.8)
        if tipo == 'codigo':
            for x in np.arange(x0 + 0.5, x1 - 0.5, 1.5):
                z = z1 - 1
                while z > z0 + 0.5:
                    l = rs.uniform(0.5, 3)
                    if rs.rand() < dens: vb(x, x + 1, y - 1, y, max(z0 + 0.5, z - l), z, c1 if rs.rand() < 0.4 else c2)
                    z -= l + rs.uniform(0.5, 1.5)
        elif tipo == 'texto':
            for z in np.arange(z0 + 1, z1 - 0.5, 2):
                vb(x0 + 1, x0 + 1 + rs.uniform(0.3, 0.95) * (x1 - x0 - 2), y - 1, y, z, z + 1, c1 if rs.rand() < 0.5 else c2)
        elif tipo == 'graf':
            h = 0.5
            for x in np.arange(x0 + 1, x1 - 1, 1):
                h = np.clip(h + rs.uniform(-0.28, 0.3), 0.1, 0.95); zz = z0 + 1 + h * (z1 - z0 - 2)
                vb(x, x + 1, y - 1, y, z0 + 0.5, zz, c2); vb(x, x + 1, y - 1, y, zz - 1, zz, c1)
        elif tipo == 'barras':
            for x in np.arange(x0 + 1, x1 - 1, 2):
                vb(x, x + 1.5, y - 1, y, z0 + 0.5, z0 + 1 + rs.uniform(0.15, 0.95) * (z1 - z0 - 2), c1)
        elif tipo == 'rosto':
            cx, cz, r = (x0 + x1) / 2, (z0 + z1) / 2 + 0.5, min(x1 - x0, z1 - z0) / 2 - 1
            m = (v.y >= y - 1) & (v.y < y)
            v.put(m & (((v.x - cx) / (r * 0.75)) ** 2 + ((s.z - cz) / r) ** 2 <= 1), c2)
            for dx in (-r * 0.32, r * 0.32): vb(cx + dx - 1, cx + dx + 1, y - 1, y, cz + r * 0.1, cz + r * 0.1 + 1.5, c1)
            vb(cx - r * 0.3, cx + r * 0.3, y - 1, y, cz - r * 0.5, cz - r * 0.5 + 1, c1)
        elif tipo == 'olho':
            cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; w, h = (x1 - x0) / 2 - 1, (z1 - z0) / 2 - 1
            m = (v.y >= y - 1) & (v.y < y); d = ((v.x - cx) / w) ** 2 + (np.abs(s.z - cz) / h)
            v.put(m & (d <= 1), v.mat(BRA, 0.8)); rr = min(w, h) * 0.75
            q = (v.x - cx) ** 2 + (s.z - cz) ** 2
            v.put(m & (q <= rr * rr), c1); v.put(m & (q <= rr * rr * 0.2), v.mat('#05060a', 0.5))
    def livros(s, x0, x1, y0, y1, z, h, seed=0, cores=('#7a2f2a', '#2f4f6b', '#3d6b3f', '#8a6a2f', '#52386b', '#b9a883')):
        rs = np.random.RandomState(seed); x = x0
        while x < x1 - 0.5:
            w = rs.choice((1, 1.5, 2)); s.b(x, min(x1, x + w), y0, y1 - rs.choice((0, 0.5)), z, z + h * rs.uniform(0.7, 1), cores[rs.randint(len(cores))]); x += w + (0.5 if rs.rand() < 0.15 else 0)
    def frascos(s, x0, x1, y, z, h, seed=0, cores=('ciano', 'verde', 'rosa', 'laranja', 'amarelo', 'azul'), passo=3.0, emit=0.6):
        rs = np.random.RandomState(seed)
        for x in np.arange(x0 + passo / 2, x1 - 0.5, passo):
            k = rs.rand(); hh = h * rs.uniform(0.6, 1)
            if k < 0.12: continue
            c = s.v.mat(lum(NEON[cores[rs.randint(len(cores))]], 0.6), emit) if k < 0.5 else s.v.mat(('#4a3320', '#2c4a38', '#3d4652', '#5e2a2a')[rs.randint(4)])
            s.c(x, y, passo * 0.36, z, z + hh * 0.7, c); s.c(x, y, passo * 0.16, z, z + hh, CRO)
    def glifo(s, x0, y, z0, t, cor, seed=0, e=1.0):
        """ideograma inventado (nada legível) de t x t px na face sul (plano y)."""
        rs = np.random.RandomState(seed); m = s.v.mat(NEON.get(cor, cor) if isinstance(cor, str) else cor, e); u = t / 6.0
        for _ in range(3): z = z0 + u * rs.randint(0, 6); a, b = sorted(rs.randint(0, 7, 2)); s.b(x0 + u * a, x0 + u * max(b, a + 2), y - 1, y, z, z + max(1, u * .8), m)
        for _ in range(2): x = x0 + u * rs.randint(0, 6); a, b = sorted(rs.randint(0, 7, 2)); s.b(x, x + max(1, u * .8), y - 1, y, z0 + u * a, z0 + u * max(b, a + 3), m)


def gira(v, d):
    """gira o voxel: 's' (como desenhado), 'e' (frente para leste), 'n', 'w'."""
    if d == 's':
        return v
    x0, x1, y0, y1, z0, z1 = v.b
    m = {'n': lambda a: a[::-1, ::-1], 'e': lambda a: a[::-1].transpose(1, 0, 2), 'w': lambda a: a.transpose(1, 0, 2)[::-1]}[d](v.m)
    # a caixa é simétrica em volta da peça (margem de 4 px), então basta trocar as dimensões
    q = Vox(x0, x1, y0, y1, z1, z0) if d == 'n' else Vox(y0, y1, x0, x1, z1, z0)
    q.m = m.copy(); q.cols, q.ems, q.idx, q.grain = v.cols, v.ems, v.idx, v.grain
    return q


def _corta(quadros):
    """recorta todas as imagens do item para o menor número de quadros comum (âncora no canto inferior direito)."""
    w = h = 1
    a = [np.asarray(im) if im is not None else np.zeros((32, 32, 4), np.uint8) for im in quadros]
    for q in a:
        ys, xs = np.nonzero(q[..., 3])
        if len(ys):
            w = max(w, int(np.ceil((q.shape[1] - xs.min()) / 32))); h = max(h, int(np.ceil((q.shape[0] - ys.min()) / 32)))
    out = []
    for q in a:
        z = np.zeros((h * 32, w * 32, 4), np.uint8); c = q[-h * 32:, -w * 32:]
        z[h * 32 - c.shape[0]:, w * 32 - c.shape[1]:] = c
        out.append(Image.fromarray(z, 'RGBA').copy())
    return out


# ---------------------------------------------------------------- registro e cache
# Cada UNIDADE (uma peça numa direção, com todos os quadros e fases) é desenhada uma vez e guardada em pack_out/cache com a
# assinatura do código que a desenha: mexer num objeto só redesenha aquele objeto.
UNID = {}                 # unidade -> (função que devolve [quadro][fase] -> imagem, assinatura)
CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'pack_out', 'cache')
_src = lambda f: open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), encoding='utf-8').read()
_SAL = _src('vox9.py') + _src('objetos.py').split('# ---------------------------------------------------------------- registro e cache')[0]


def _ass(fn, visto):
    """assinatura estável de uma função: bytecode, constantes, fechos e as funções/tabelas do módulo que ela usa."""
    if id(fn) in visto:
        return ''
    visto.add(id(fn)); out = [repr(fn.__defaults__), repr([c.cell_contents if not callable(c.cell_contents) else _ass(c.cell_contents, visto) for c in fn.__closure__ or ()])]
    def cod(c):
        out.append(c.co_code.hex()); out.append(repr(c.co_names) + repr(c.co_varnames))
        for k in c.co_consts:
            cod(k) if hasattr(k, 'co_code') else out.append(repr(k))
        for n in c.co_names:
            g = fn.__globals__.get(n)
            if callable(g) and hasattr(g, '__code__') and g.__module__.startswith('objetos'):
                out.append(_ass(g, visto))
            elif isinstance(g, (str, int, float, tuple, list, dict)):
                out.append(repr(g))
    cod(fn.__code__)
    return '|'.join(out)


def _unidade(u):
    fn, sig = UNID[u]
    arq = os.path.join(CACHE, '%s-%s.npz' % (u, sig))
    if not os.path.exists(arq):
        im = [[np.asarray(q) if q is not None else None for q in fases] for fases in fn()]
        forma = next((q.shape for f in im for q in f if q is not None), (32, 32, 4))
        a = np.stack([np.stack([q if q is not None else np.zeros(forma, np.uint8) for q in f]) for f in im])
        os.makedirs(CACHE, exist_ok=True); tmp = '%s.%d.tmp' % (arq, os.getpid())
        with open(tmp, 'wb') as f:
            np.savez_compressed(f, a=a)
        try:
            os.replace(tmp, arq)
        except PermissionError:               # outro processo gravou a mesma peça agora
            os.remove(tmp)
        for velho in os.listdir(CACHE):
            if velho.startswith(u + '-') and velho != os.path.basename(arq) and velho.endswith('.npz') and velho[len(u) + 1:-4].isalnum():
                try: os.remove(os.path.join(CACHE, velho))
                except OSError: pass
        return a
    return np.load(arq)['a']


def prepara(u):
    """desenha a unidade se ainda não estiver no cache (o pack.py chama uma vez por unidade, em paralelo)."""
    _unidade(u)


def _reg_unid(u, fn, *assina):
    UNID[u] = (fn, hashlib.md5((_SAL + repr(assina[1:]) + _ass(assina[0], set())).encode()).hexdigest()[:12])


def _add(key, name, desc, kind, light, mm, pat, unid, idx):
    assert key not in FEITO, key
    FEITO[key] = (unid, idx); MOD[key] = _MOD[0]
    TODOS.append(dict(key=key, name=name, desc=desc, kind=kind, light=(light[0], LUZ[light[1]]) if light else None, minimap=mm, pat=pat))


def desenha(key):
    u, idx = FEITO[key]; a = _unidade(u)
    return _corta([q for i in idx for q in a[i]])


def ob(key, name, desc, kind='SOLID', dirs='', n=(1, 1), h=36, light=None, mm=None, fases=1, parede=False, contorno=True, livre=(), ext=4, dz=0, suave=.35, arq=None):
    """livre = quadros (de uma peça grande) que não bloqueiam. ext = folga em px em volta da base (copas, toldos).
    arq = True: câmera de 45 graus das paredes; False: a dos objetos (CAM); None decide sozinho.
    suave = 0.35 marca as faces (caixas); perto de 1 sombreia pela curvatura (copas, cúpulas, cascos), sem anéis."""
    nx, ny = n; a45 = arq if arq is not None else bool(parede or dz or kind == 'CAIXA')
    def reg(fn):
        def unid(d):
            fs = []
            for f in range(fases):
                v = Vox(-ext, 32 * nx + ext, -ext, 32 * ny + ext, h)
                fn(D(v, dz), f) if fases > 1 else fn(D(v, dz))
                fs.append(render_grid(gira(v, d), *((nx, ny) if d in 'sn' else (ny, nx)), 4, 4, contorno, camera(d, h, a45), smooth=suave))
            return [[f[i] for f in fs] for i in range(nx * ny)]
        ds = ('se' if parede else dirs) or 's'
        for d in ds:
            suf = {'s': '_h', 'e': '_v'}[d] if parede else '_' + d if dirs else ''
            u = key + suf; _reg_unid(u, lambda d=d: unid(d), fn, n, h, fases, contorno, ext, dz, d, suave, camera(d, h, a45))
            if nx * ny > 1:
                GRUPO[u] = (nx, ny) if d in 'sn' else (ny, nx)
            for i in range(nx * ny):
                _add(u + ('_%d' % i if nx * ny > 1 else ''), name, desc, 'TRIM' if parede and kind == 'SOLID' else 'FLOAT' if i in livre else kind,
                     light if i == 0 else None, mm, (1, 1, 1), u, (i,))
        return fn
    return reg


TROCA = {}         # chave antiga do pack -> chave de desenho nova (mantém id, nome e comportamento do item)


def troca(key, h=48, fases=1, ext=4, suave=.35, arq=False):
    """arte nova para um item que já existe (registrado antes da v12)."""
    def reg(fn):
        def unid():
            out = []
            for f in range(fases):
                v = Vox(-ext, 32 + ext, -ext, 32 + ext, h)
                fn(D(v), f) if fases > 1 else fn(D(v))
                out.append(render_grid(v, 1, 1, 4, 4, True, camera('s', h, arq), smooth=suave)[0])
            return [out]
        _reg_unid('t_' + key, unid, fn, h, fases, ext, suave, arq); FEITO['t_' + key] = ('t_' + key, (0,)); MOD['t_' + key] = _MOD[0]; TROCA[key] = 't_' + key
        return fn
    return reg


def linha(key, name, desc, kind='SOLID', h=36, light=None, mm=None, eixos='hv', contorno=True, ext=4, arq=False):
    """fn(q, a, b, tiles): desenha a peça de x = a até x = b; tiles = [(x0 do quadro, índice 0..3)]."""
    def reg(fn):
        def faixa(d):
            v = Vox(-ext, 192 + ext, -ext, 32 + ext, h)
            fn(D(v), 0, 192, [(32 * i, (i + 3) % 4) for i in range(6)])
            r = render_grid(gira(v, d), *((6, 1) if d == 's' else (1, 6)), 4, 4, contorno, camera(d, h, arq))
            return [[q] for q in r[1:6]]
        for e, d, p in (('h', 's', (4, 1, 1)), ('v', 'e', (1, 4, 1))):
            if e in eixos:
                u = key + '_' + e; _reg_unid(u, lambda d=d: faixa(d), fn, h, contorno, d, ext, camera(d, h, arq))
                _add(u, name, desc, kind, light, mm, p, u, (0, 1, 2, 3)); _add(u + 'f', name, desc, kind, light, mm, (1, 1, 1), u, (4,))
        return fn
    return reg


_MOD[0] = 'casa'; import objetos_casa          # noqa: E402,E702,F401  (cada módulo registra os seus)
_MOD[0] = 'neon'; import objetos_neon          # noqa: E402,E702,F401
_MOD[0] = 'rua'; import objetos_rua            # noqa: E402,E702,F401
_MOD[0] = 'lugar'; import objetos_lugar        # noqa: E402,E702,F401  (peças de um lugar só)
