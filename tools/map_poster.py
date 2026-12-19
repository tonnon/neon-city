"""Mapa completo da Neon City (pôster + recortes por distrito + andares), com os sprites reais do jogo.

Uso:  python tools/map_poster.py            (precisa do pack: roda pack.py em pack_out se não existir)
      python tools/map_poster.py --cache  (reusa os renders de mapa_out/cache: só para ajustar o layout do pôster)
Saída em mapa_out/:
  neoncity_poster.png          pôster 16 px/tile com distritos, locais, NPCs e andares (--noite: iluminação neon)
  neoncity_z7_dia_32px.png     mapa térreo em resolução total (32 px/tile), sem iluminação
  distritos/<nome>.png         cada distrito em 32 px/tile com rótulos (para level design)
  andares/z<N>.png             cada andar (3..8) em 32 px/tile
"""
import os, sys, json, math, struct, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
OUT = os.path.join(PROJ, 'mapa_out')
PACK = os.environ.get('NEON_ASSETS') or os.path.join(PROJ, 'pack_out')
if not os.path.exists(os.path.join(PACK, 'Tibia.spr')):
    subprocess.check_call([sys.executable, os.path.join(HERE, 'pack.py'), PACK])
    import pack, otpaths as P
    pack.patch_spr(P.SPR, os.path.join(PACK, 'Tibia.spr'), open(os.path.join(PACK, 'novos_sprites.bin'), 'rb').read())
os.environ['NEON_ASSETS'] = os.path.abspath(PACK)
os.environ['NEON_PACK_IDS'] = os.path.abspath(os.path.join(PACK, 'ids.json'))

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import neon5 as V
from render import item_img
G = V.G
X0, Y0, N, M = G.X0, G.Y0, G.N, G.OUT
BX0, BY0, BX1, BY1 = G.BOUNDS
TW, TH = BX1 - BX0 + 1, BY1 - BY0 + 1
REND = os.path.join(OUT, 'cache')
for d in (OUT, REND, os.path.join(OUT, 'distritos'), os.path.join(OUT, 'andares')):
    os.makedirs(d, exist_ok=True)

# ------------------------------------------------------------------ identidade visual
NEON = {'verde': (57, 255, 140), 'ciano': (47, 243, 255), 'roxo': (180, 92, 255), 'rosa': (255, 47, 180),
        'amarelo': (255, 214, 64), 'vermelho': (255, 59, 77)}
BG = (7, 7, 14)
PANEL = (13, 12, 24)
INK = (226, 232, 255)
DIM = (128, 134, 170)
# distritos do gerador (forma real, não mais células iguais): chave -> (nome, subtítulo, cor, caixa local)
ZMAP = {k: dict(name=n, sub=sub, color=c, bbox=bb, i=i) for i, (k, n, sub, c, bb) in enumerate(G.ZONES)}
LABEL_AT = {'matrix': (8, 6), 'chiba': (106, 6), 'chuva': (214, 6), 'core': (98, 86), 'murada': (196, 115),
            'kabuki': (8, 96), 'mega': (8, 178), 'sprawl': (70, 251), 'porto': (142, 187)}   # sobre ruas/muros, sem tapar locais
FLOOR_NAMES = {8: 'Subsolo (z8) — metrô, hangar, esgoto', 7: 'Térreo (z7)', 6: 'z6 — 1º andar', 5: 'z5 — 2º andar',
               4: 'z4 — 3º andar', 3: 'z3 — heliponto / cobertura'}


def font(size, bold=False, mono=False):
    names = (['consolab.ttf', 'consola.ttf'] if mono else []) + (['bahnschrift.ttf'] if not mono else []) + \
            (['seguisb.ttf', 'segoeuib.ttf', 'arialbd.ttf'] if bold else ['segoeui.ttf', 'arial.ttf']) + ['DejaVuSans.ttf']
    for n in names:
        for d in ('C:/Windows/Fonts', '/usr/share/fonts/truetype/dejavu'):
            p = os.path.join(d, n)
            if os.path.exists(p):
                f = ImageFont.truetype(p, size)
                if n == 'bahnschrift.ttf':
                    try:
                        f.set_variation_by_name('Bold' if bold else 'SemiBold')
                    except Exception:
                        pass
                return f
    return ImageFont.load_default()


# ------------------------------------------------------------------ render por andar (cache)
def floor_tiles(z):
    return {k: t for k, t in G.tiles.items() if k[2] == z}


def render_floor(z, scale=32):
    """Térreo/andar inteiro em 32 px/tile + mapa de luz (lista de fontes)."""
    path = os.path.join(REND, f'z{z}.png'); lpath = os.path.join(REND, f'z{z}_lights.json')
    if os.path.exists(path) and '--cache' in sys.argv:
        return Image.open(path).convert('RGBA'), json.load(open(lpath))
    W, H = TW * 32, TH * 32
    im = Image.new('RGBA', (W + 64, H + 64), BG + (255,))
    lights = []
    tiles = floor_tiles(z)
    for y in range(BY0, BY1 + 2):
        for x in range(BX0, BX1 + 2):
            t = tiles.get((x, y, z))
            if not t:
                continue
            px, py = (x - BX0) * 32 + 64, (y - BY0) * 32 + 64
            elev = 0
            stack = ([t['ground']] if t.get('ground') else []) + [V.iid(i) for i in t.get('items', [])]
            for sid in stack:
                sp, th = item_img(sid, x, y)
                if sp is None:
                    continue
                ox, oy = th.offset
                im.alpha_composite(sp, (px + 32 - sp.width - ox - elev, py + 32 - sp.height - oy - elev))
                elev += th.elev
                if th.light and th.light[0] > 0:
                    lights.append((x - BX0, y - BY0, th.light[0], th.light[1]))
    im = im.crop((64, 64, 64 + W, 64 + H))
    im.save(path); json.dump(lights, open(lpath, 'w'))
    return im, lights


def tibia_color(c):
    return ((c // 36) % 6 * 51, (c // 6) % 6 * 51, c % 6 * 51)


def night(im, lights, ambient=0.42, ppt=32):
    """Iluminação noturna estilo Tibia: base * (ambiente + luz) + brilho aditivo das fontes neon."""
    W, H = im.size
    s = 8  # resolução do mapa de luz: 8 px por tile
    lw, lh = TW * 8, TH * 8
    L = np.zeros((lh, lw, 3), np.float32)
    kern = {}
    for x, y, lvl, col in lights:
        lvl = min(lvl, 9)
        if lvl not in kern:
            r = int(lvl * s * 0.9) + 2
            yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
            d = np.sqrt(xx ** 2 + yy ** 2) / r
            kern[lvl] = (r, np.clip(1 - d, 0, 1) ** 1.6)
        r, k = kern[lvl]
        cx, cy = int((x + 0.5) * s), int((y + 0.5) * s)
        x0, y0, x1, y1 = cx - r, cy - r, cx + r + 1, cy + r + 1
        kx0, ky0 = max(0, -x0), max(0, -y0)
        x0c, y0c, x1c, y1c = max(0, x0), max(0, y0), min(lw, x1), min(lh, y1)
        if x1c <= x0c or y1c <= y0c:
            continue
        rgb = np.array(tibia_color(col), np.float32) / 255.0
        rgb = 0.35 + 0.65 * rgb  # luz colorida mas não saturada demais
        L[y0c:y1c, x0c:x1c] += k[ky0:ky0 + (y1c - y0c), kx0:kx0 + (x1c - x0c), None] * rgb
    Limg = Image.fromarray(np.clip(L / 1.4 * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    base = np.asarray(im.convert('RGB'), np.float32) / 255.0
    lm = np.asarray(Limg, np.float32) / 255.0
    tint = np.array([0.55, 0.62, 1.0], np.float32)  # noite azulada
    out = base * (ambient * tint + lm * 1.05)
    bloom = np.asarray(Limg.filter(ImageFilter.GaussianBlur(ppt * 0.6)), np.float32) / 255.0
    out = out + bloom * 0.10
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).convert('RGBA')


# ------------------------------------------------------------------ dados para rótulos
def landmark_list():
    seen, out = set(), []
    for name, x, y, z, ref in G.landmarks:
        nm = name.split(' - ')[0].rstrip('.')
        if nm in seen:
            continue
        seen.add(nm); out.append(dict(name=nm, x=x, y=y, z=z, ref=ref))
    # ordem de leitura: por distrito (ordem do G.ZONES) e depois y/x
    def dist(l):
        return G.district_at(l['x'] - X0, l['y'] - Y0)
    out.sort(key=lambda l: (ZMAP[dist(l)]['i'], l['y'], l['x']))
    for i, l in enumerate(out, 1):
        l['n'] = i; l['d'] = dist(l)
    return out


LMS = landmark_list()
NPCS = [dict(name=k, x=p[0], y=p[1], z=p[2], n=i) for i, (k, (p, r)) in enumerate(V.SPOTS.items(), 1)]
DRONES = [dict(kind=k, x=p[0], y=p[1]) for k, p in V.DRONES]
VEHICLES = [dict(kind=k, route=r, x=p[0], y=p[1]) for k, r, p in V.VEHICLES]
json.dump(dict(landmarks=LMS, npcs=NPCS, drones=DRONES, vehicles=VEHICLES, routes=V.ROUTES,
               origin=[X0, Y0], bounds=list(G.BOUNDS)), open(os.path.join(OUT, 'locais.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)


def dcolor(d):
    return NEON[ZMAP[d]['color']] if d in ZMAP else INK


def glow_text(img, xy, text, f, col, anchor='la', glow=6, stroke=0):
    """Texto neon: halo desfocado da cor + núcleo claro."""
    d0 = ImageDraw.Draw(img)
    bb = d0.textbbox(xy, text, font=f, anchor=anchor, stroke_width=stroke)
    pad = glow * 3
    xy = (int(xy[0]), int(xy[1]))
    box = tuple(int(v) for v in (bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad))
    layer = Image.new('RGBA', (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    p = (xy[0] - box[0], xy[1] - box[1])
    dl.text(p, text, font=f, anchor=anchor, fill=col + (255,), stroke_width=stroke + 2, stroke_fill=col + (255,))
    halo = layer.filter(ImageFilter.GaussianBlur(glow))
    img.alpha_composite(halo, (box[0], box[1]))
    img.alpha_composite(halo, (box[0], box[1]))
    core = tuple(min(255, int(c * 0.35 + 255 * 0.65)) for c in col)
    ImageDraw.Draw(img).text(xy, text, font=f, anchor=anchor, fill=core + (255,), stroke_width=stroke,
                             stroke_fill=(10, 10, 20, 255))


def pin(d, cx, cy, n, col, r, f, shape='circle'):
    if shape == 'circle':
        d.ellipse((cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3), fill=(5, 5, 10, 230))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(12, 10, 22, 255), outline=col + (255,), width=max(2, r // 5))
    else:  # losango para NPC
        pts = [(cx, cy - r - 2), (cx + r + 2, cy), (cx, cy + r + 2), (cx - r - 2, cy)]
        d.polygon([(a + (a - cx) * 0.25, b + (b - cy) * 0.25) for a, b in pts], fill=(5, 5, 10, 230))
        d.polygon(pts, fill=(12, 10, 22, 255), outline=col + (255,), width=max(2, r // 5))
    d.text((cx, cy + 1), str(n), font=f, anchor='mm', fill=INK + (255,))


# ------------------------------------------------------------------ pôster
def poster(z7n, floors):
    S = 16  # px por tile no pôster
    mapw, maph = TW * S, TH * S
    side = 1500; pad = 70; head = 330
    fl_w = (mapw + side + pad - 4 * 40) // 5  # 5 andares lado a lado
    fl_h = int(fl_w * TH / TW)
    foot = fl_h + 190
    W, H = pad * 2 + mapw + pad + side, head + maph + pad + foot + 90
    img = Image.new('RGBA', (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    # fundo: grade sutil estilo HUD
    for gx in range(0, W, 48):
        d.line((gx, 0, gx, H), fill=(14, 14, 28, 255))
    for gy in range(0, H, 48):
        d.line((0, gy, W, gy), fill=(14, 14, 28, 255))

    # ---------- cabeçalho
    glow_text(img, (pad, 70), 'NEON CITY', font(150, bold=True), NEON['rosa'], glow=14)
    tw = d.textlength('NEON CITY', font=font(150, bold=True))
    glow_text(img, (pad + tw + 40, 112), '// OT GABBANA · MAPA GERAL', font(56, bold=True), NEON['ciano'], glow=8)
    d.text((pad + tw + 44, 190), f'Town {G.TOWN_ID} · {N}×{N} tiles · origem ({X0}, {Y0}, 7) · '
           f'{len(LMS)} locais · {len(NPCS)} NPCs · {len(DRONES)} drones · {len(VEHICLES)} veículos · estado atual do gerador',
           font=font(30), fill=DIM + (255,))
    d.line((pad, 270, W - pad, 270), fill=NEON['rosa'] + (255,), width=3)
    d.line((pad, 278, W // 2, 278), fill=NEON['ciano'] + (160,), width=1)

    # ---------- mapa
    mx, my = pad, head
    m = z7n.resize((mapw, maph), Image.LANCZOS)
    img.alpha_composite(m, (mx, my))
    tile = lambda x, y: (mx + (x - BX0) * S + S // 2, my + (y - BY0) * S + S // 2)
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    # contorno real de cada distrito: linha na borda entre zonas diferentes (dentro da muralha, fora d'água)
    zone = {}
    for y in range(N):
        for x in range(N):
            t = V.tile(x, y)
            if t is not None and t['ground'] is not None and t['ground'] not in G.WATER:
                zone[(x, y)] = G.district_at(x, y)
    for (x, y), k in zone.items():
        col = NEON[ZMAP[k]['color']]
        px, py = tile(X0 + x, Y0 + y)
        px -= S // 2; py -= S // 2
        for (a, b, seg) in ((1, 0, (px + S - 3, py, px + S - 1, py + S)), (-1, 0, (px, py, px + 2, py + S)),
                            (0, 1, (px, py + S - 3, px + S, py + S - 1)), (0, -1, (px, py, px + S, py + 2))):
            o = zone.get((x + a, y + b))
            if o is not None and o != k:
                do.rectangle(seg, fill=col + (200,))
    img.alpha_composite(ov)
    # rótulo do distrito numa faixa (posições escolhidas sobre ruas e muros)
    for k, z in ZMAP.items():
        ax, ay = LABEL_AT[k]
        x0, y0 = tile(X0 + ax, Y0 + ay)
        f1 = font(46, bold=True)
        tb = d.textbbox((0, 0), z['name'], font=f1)
        band = Image.new('RGBA', (tb[2] + 60, 74), (6, 6, 12, 200))
        img.alpha_composite(band, (x0 - 8, y0 - 8))
        glow_text(img, (x0 + 20, y0 + 29), z['name'], f1, NEON[z['color']], anchor='lm', glow=7)
    # régua de coordenadas absolutas (para /goto)
    ft = font(22, mono=True)
    for v in range((BX0 // 20 + 1) * 20, BX1 + 1, 20):
        px, _ = tile(v, BY0)
        d.line((px, my - 14, px, my - 2), fill=DIM + (255,), width=2)
        d.line((px, my + maph + 2, px, my + maph + 14), fill=DIM + (255,), width=2)
        d.text((px, my - 18), str(v), font=ft, anchor='md', fill=DIM + (255,))
    for v in range((BY0 // 20 + 1) * 20, BY1 + 1, 20):
        _, py = tile(BX0, v)
        d.line((mx + mapw + 2, py, mx + mapw + 14, py), fill=DIM + (255,), width=2)
        d.text((mx + mapw + 18, py), str(v), font=ft, anchor='lm', fill=DIM + (255,))
    d.rectangle((mx - 2, my - 2, mx + mapw + 1, my + maph + 1), outline=NEON['ciano'] + (200,), width=2)

    # rotas dos veículos (tracejado fino)
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    for r, pts in V.ROUTES.items():
        tl = V.route_tiles(pts)
        for i, (x, y) in enumerate(tl):
            if (i // 3) % 2 == 0:
                px, py = tile(X0 + x, Y0 + y)
                do.rectangle((px - 2, py - 2, px + 2, py + 2), fill=(255, 255, 255, 70))
    for v in DRONES:
        px, py = tile(v['x'], v['y'])
        do.ellipse((px - 4, py - 4, px + 4, py + 4), outline=NEON['ciano'] + (200,), width=2)
    for v in VEHICLES:
        px, py = tile(v['x'], v['y'])
        do.rectangle((px - 6, py - 6, px + 6, py + 6), fill=NEON['amarelo'] + (230,), outline=(0, 0, 0, 255))
    img.alpha_composite(ov)

    # pinos: locais (círculo) e NPCs (losango)
    d = ImageDraw.Draw(img)
    fp = font(24, bold=True)
    for l in LMS:
        if l['z'] != 7:
            continue
        px, py = tile(l['x'], l['y'])
        pin(d, px, py, l['n'], dcolor(l['d']), 19, fp)
    fn = font(19, bold=True)
    for n in NPCS:
        px, py = tile(n['x'], n['y'])
        pin(d, px, py, n['n'], (255, 255, 255), 14, fn, shape='diamond')

    # ---------- painel lateral
    sx, sy = mx + mapw + pad + 40, head
    d.rectangle((sx - 30, sy, W - pad, sy + maph), fill=PANEL + (255,), outline=(40, 38, 70, 255), width=2)
    sx += 10; y = sy + 34
    glow_text(img, (sx, y), 'LOCAIS', font(54, bold=True), NEON['ciano'], glow=7); y += 80
    fname, fref = font(25, bold=True), font(19)
    colw = (W - pad - sx - 20) // 2
    RH = 58

    def fit(txt, f, wmax):
        while d.textlength(txt, font=f) > wmax and len(txt) > 4:
            txt = txt[:-2].rstrip() + '…' if not txt.endswith('…') else txt[:-2].rstrip() + '…'
        return txt
    groups = []
    for l in LMS:
        if not groups or groups[-1][0] != l['d']:
            groups.append((l['d'], []))
        groups[-1][1].append(l)
    for dk, ls in groups:
        z = ZMAP[dk]
        y += 10
        d.rectangle((sx, y + 6, sx + 10, y + 34), fill=NEON[z['color']] + (255,))
        d.text((sx + 22, y + 20), z['name'], font=font(30, bold=True), anchor='lm', fill=NEON[z['color']] + (255,))
        y += 44
        rows = (len(ls) + 1) // 2
        for j, l in enumerate(ls):
            cxp, cyp = sx + (j // rows) * colw, y + (j % rows) * RH
            pin(d, cxp + 20, cyp + 18, l['n'], NEON[z['color']], 16, font(19, bold=True))
            zt = '' if l['z'] == 7 else f' [z{l["z"]}]'
            d.text((cxp + 48, cyp + 2), fit(l['name'], fname, colw - 70 - d.textlength(zt, font=fname)) + zt, font=fname, fill=INK + (255,))
            d.text((cxp + 48, cyp + 32), fit(f'{l["x"]},{l["y"]},{l["z"]} · {l["ref"]}', fref, colw - 60), font=fref, fill=DIM + (255,))
        y += rows * RH
    # NPCs em duas colunas
    y += 26
    glow_text(img, (sx, y), 'NPCs', font(54, bold=True), (255, 255, 255), glow=6); y += 78
    rows = (len(NPCS) + 1) // 2
    for i, n in enumerate(NPCS):
        cxp = sx + (i // rows) * colw; cyp = y + (i % rows) * 40
        pin(d, cxp + 16, cyp + 16, n['n'], (255, 255, 255), 13, font(17, bold=True), shape='diamond')
        d.text((cxp + 42, cyp + 2), n['name'], font=font(25, bold=True), fill=INK + (255,))
        tx = cxp + 42 + d.textlength(n['name'], font=font(25, bold=True)) + 10
        d.text((tx, cyp + 6), f'{n["x"]},{n["y"]}', font=font(20, mono=True), fill=DIM + (255,))
    y += rows * 40 + 30
    # legenda de símbolos
    glow_text(img, (sx, y), 'LEGENDA', font(40, bold=True), NEON['amarelo'], glow=6); y += 62
    items = [('circle', 'local (número da lista)'), ('diamond', 'NPC'), ('car', 'veículo NPC (posição inicial)'),
             ('drone', 'drone (posição inicial)'), ('route', 'rota dos veículos'), ('corner', 'limite do distrito')]
    for i, (k, txt) in enumerate(items):
        cxp = sx + (i % 2) * colw; cyp = y + (i // 2) * 44
        c = (cxp + 18, cyp + 18)
        if k == 'circle':
            pin(d, *c, '1', NEON['rosa'], 14, font(17, bold=True))
        elif k == 'diamond':
            pin(d, *c, '1', (255, 255, 255), 12, font(16, bold=True), shape='diamond')
        elif k == 'car':
            d.rectangle((c[0] - 8, c[1] - 8, c[0] + 8, c[1] + 8), fill=NEON['amarelo'] + (255,), outline=(0, 0, 0, 255))
        elif k == 'drone':
            d.ellipse((c[0] - 7, c[1] - 7, c[0] + 7, c[1] + 7), outline=NEON['ciano'] + (255,), width=3)
        elif k == 'route':
            for j in range(3):
                d.rectangle((c[0] - 16 + j * 12, c[1] - 3, c[0] - 10 + j * 12, c[1] + 3), fill=(200, 200, 210, 255))
        else:
            d.line((c[0] - 14, c[1] + 12, c[0] - 14, c[1] - 12), fill=NEON['verde'] + (255,), width=5)
            d.line((c[0] - 14, c[1] - 12, c[0] + 12, c[1] - 12), fill=NEON['verde'] + (255,), width=5)
        d.text((cxp + 46, cyp + 18), txt, font=font(24), anchor='lm', fill=INK + (255,))
    y += 3 * 44 + 10
    d.text((sx, y + 10), 'GOD: /goto 15509,15511,7 · regerar: python tools/map_poster.py', font=font(22, mono=True),
           fill=DIM + (255,))
    assert y < sy + maph, ('painel lateral transbordou', y, sy + maph)

    # ---------- andares
    fy = head + maph + pad + 20
    glow_text(img, (pad, fy + 20), 'ANDARES', font(54, bold=True), NEON['roxo'], glow=8)
    d.text((pad + 290, fy + 22), 'outros níveis sobre o térreo esmaecido · recortes em 32 px/tile em mapa_out/andares',
           font=font(28), anchor='lm', fill=DIM + (255,))
    fy += 80
    order = [8, 6, 5, 4, 3]
    ghost = z7n.resize((fl_w, fl_h), Image.LANCZOS)
    ghost = Image.blend(Image.new('RGBA', ghost.size, BG + (255,)), ghost, 0.22)
    for i, z in enumerate(order):
        fx = pad + i * (fl_w + 40)
        im, mask = floors[z]
        small = im.resize((fl_w, fl_h), Image.LANCZOS)
        msk = mask.resize((fl_w, fl_h), Image.BILINEAR)
        card = ghost.copy(); card.paste(small, (0, 0), msk)
        img.alpha_composite(card, (fx, fy + 50))
        col = NEON[['ciano', 'rosa', 'amarelo', 'verde', 'roxo'][i]]
        d.rectangle((fx - 2, fy + 48, fx + fl_w + 1, fy + 51 + fl_h), outline=col + (220,), width=2)
        d.text((fx, fy + 20), FLOOR_NAMES[z], font=font(30, bold=True), anchor='lm', fill=col + (255,))
        sc = fl_w / TW
        for l in LMS:
            if l['z'] == z or (z == 8 and l['name'].startswith('Estacao')):
                px = fx + (l['x'] - BX0 + 0.5) * sc; py = fy + 50 + (l['y'] - BY0 + 0.5) * sc
                pin(d, int(px), int(py), l['n'], dcolor(l['d']), 14, font(17, bold=True))
    d.text((W - pad, H - 40), f'Neon City v{G.VERSION} · gerado de tools/neon7.py (citykit) + neon5.py · sprites reais do cliente 8.60',
           font=font(22), anchor='rm', fill=(80, 84, 120, 255))
    return img


def district_sheets(z7n):
    fl = font(40, bold=True); fs = font(26)
    ddir = os.path.join(OUT, 'distritos')
    for f in os.listdir(ddir):              # recortes de versões antigas (outros nomes de distrito)
        if f.endswith('.png'):
            os.remove(os.path.join(ddir, f))
    for key_, z in ZMAP.items():
        name, sub, c = z['name'], z['sub'], z['color']
        ax0, ay0, ax1, ay1 = z['bbox']
        m = 4
        x0, y0 = max(BX0, X0 + ax0 - m), max(BY0, Y0 + ay0 - m)
        x1, y1 = min(BX1, X0 + ax1 + m), min(BY1, Y0 + ay1 + m)
        crop = z7n.crop(((x0 - BX0) * 32, (y0 - BY0) * 32, (x1 - BX0 + 1) * 32, (y1 - BY0 + 1) * 32))
        head = 140
        img = Image.new('RGBA', (crop.width, crop.height + head), BG + (255,))
        img.alpha_composite(crop, (0, head))
        glow_text(img, (40, 60), name, font(72, bold=True), NEON[c], anchor='lm', glow=10)
        ImageDraw.Draw(img).text((40, 115), f'{sub} · tiles {x0}..{x1} × {y0}..{y1}', font=fs, anchor='lm', fill=DIM + (255,))
        d = ImageDraw.Draw(img)
        for v in range((x0 // 10 + 1) * 10, x1 + 1, 10):
            px = (v - x0) * 32 + 16
            d.line((px, head, px, head + 18), fill=INK + (200,), width=2)
            d.text((px + 4, head + 4), str(v), font=font(20, mono=True), fill=INK + (220,))
        for v in range((y0 // 10 + 1) * 10, y1 + 1, 10):
            py = head + (v - y0) * 32 + 16
            d.line((0, py, 18, py), fill=INK + (200,), width=2)
            d.text((22, py), str(v), font=font(20, mono=True), anchor='lm', fill=INK + (220,))
        # pinos primeiro, depois rótulos sem sobreposição (desloca e liga com uma linha)
        labels = []
        fnpc = font(28, bold=True)
        for l in LMS:
            if l['z'] == 7 and x0 <= l['x'] <= x1 and y0 <= l['y'] <= y1:
                px, py = (l['x'] - x0) * 32 + 16, head + (l['y'] - y0) * 32 + 16
                pin(d, px, py, l['n'], NEON[c], 22, font(26, bold=True))
                labels.append((px, py, 32, l['name'], fl, INK))
        for n in NPCS:
            if n['z'] == 7 and x0 <= n['x'] <= x1 and y0 <= n['y'] <= y1:
                px, py = (n['x'] - x0) * 32 + 16, head + (n['y'] - y0) * 32 + 16
                pin(d, px, py, n['n'], (255, 255, 255), 16, font(20, bold=True), shape='diamond')
                labels.append((px, py, 24, n['name'], fnpc, (255, 255, 255)))
        boxes = []
        for px, py, off, txt, f, col in labels:
            for dy in (0, 48, -48, 96, -96, 144, -144, 192):
                bb = d.textbbox((px + off, py + dy), txt, font=f, anchor='lm', stroke_width=4)
                bb = (bb[0] - 6, bb[1] - 4, bb[2] + 6, bb[3] + 4)
                if not any(bb[0] < b[2] and b[0] < bb[2] and bb[1] < b[3] and b[1] < bb[3] for b in boxes):
                    break
            boxes.append(bb)
            if dy:
                d.line((px, py, px + off - 6, py + dy), fill=col + (200,), width=3)
            d.text((px + off, py + dy), txt, font=f, anchor='lm', fill=col + (255,), stroke_width=4, stroke_fill=(5, 5, 10, 255))
        fn = name.lower().replace(' / ', '_').replace(' · ', '_').replace(' ', '_').replace('ú', 'u').replace('-', '_')
        img.convert('RGB').save(os.path.join(OUT, 'distritos', f'{z["i"] + 1}_{fn}.png'), optimize=True)
        print('  distrito', name)


if __name__ == '__main__':
    print('renderizando térreo (z7)...')
    z7, l7 = render_floor(7)
    z7.convert('RGB').save(os.path.join(OUT, 'neoncity_z7_dia_32px.png'))
    NOITE = '--noite' in sys.argv  # padrão: cores do jogo (dia), legível; --noite aplica a iluminação neon
    z7n = night(z7, l7) if NOITE else z7
    floors = {}
    for z in (8, 6, 5, 4, 3):
        print('renderizando z%d...' % z)
        im, li = render_floor(z)
        imn = night(im, li, ambient=0.55) if NOITE else im
        mask = Image.new('L', (TW, TH), 0)
        for (x, y, zz) in floor_tiles(z):
            if BX0 <= x <= BX1 and BY0 <= y <= BY1:
                mask.putpixel((x - BX0, y - BY0), 255)
        mask = mask.resize(im.size, Image.NEAREST)
        floors[z] = (imn, mask)
        bb = mask.getbbox()
        if bb:
            imn.crop(bb).convert('RGB').save(os.path.join(OUT, 'andares', f'z{z}.png'), optimize=True)
    print('montando pôster...')
    p = poster(z7n, floors)
    p.convert('RGB').save(os.path.join(OUT, 'neoncity_poster.png'), optimize=True)
    p.convert('RGB').resize((p.width // 3, p.height // 3), Image.LANCZOS).save(os.path.join(OUT, 'neoncity_poster_preview.jpg'), quality=90)
    print('recortes por distrito...')
    district_sheets(z7n)
    print('pronto:', OUT)
