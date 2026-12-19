"""v7: peças das pontes (rua sobre a água): guarda-corpo neon, poste de canto, lateral de concreto com pilares,
juntas de dilatação, poste de luz e pórtico das cabeceiras. Mesma projeção dos outros sprites: a altura sobe para
cima-esquerda (P(x, y, z) = (x - z, y - z)); o que fica abaixo do nível da rua (lateral do tabuleiro) é desenhado
no quadro de água logo ao sul/leste."""
from PIL import Image, ImageDraw
from sprites import canvas, box, outline, hexc, shade, NEON

CONC = (104, 110, 124)        # concreto do tabuleiro
CONC_HI = (150, 156, 170)
CONC_DK = (52, 56, 66)
STEEL = (88, 96, 112)
STEEL_HI = (170, 182, 200)
CYAN = NEON['ciano'][:3]
SHADOW = (10, 12, 18)


def _P(x, y, z):
    return (x - z, y - z)


def bridge_rail(kind='h'):
    """guarda-corpo sobre a mureta de concreto. kind: 'h' (corre leste-oeste), 'v' (norte-sul), 'post' (canto).
    Sem faces nas emendas: quadros vizinhos formam um guarda-corpo contínuo."""
    im = canvas(2, 2); d = ImageDraw.Draw(im)
    if kind == 'post':
        box(d, 42, 42, 53, 53, 18, hexc('686e7c'))
        d.rectangle([42 - 18, 42 - 18, 53 - 18, 44 - 18], fill=CYAN)            # tampa neon
        d.line([(53, 44), (53, 52)], fill=CONC_DK)
        return outline(im, skip=(CYAN,))
    if kind == 'h':
        x0, x1, ya, yb, H = 32, 64, 44, 50, 4
        d.polygon([_P(x0, yb, 0), _P(x1, yb, 0), _P(x1, yb, H), _P(x0, yb, H)], fill=CONC)     # face sul da mureta
        d.polygon([_P(x0, ya, H), _P(x1, ya, H), _P(x1, yb, H), _P(x0, yb, H)], fill=CONC_HI)   # topo
        d.line([_P(x0, yb, 0), _P(x1 - 1, yb, 0)], fill=CONC_DK)
        d.line([_P(x0, yb, H), _P(x1 - 1, yb, H)], fill=CYAN)                                   # filete neon
        ym = 47
        for px in (38, 54):                                                                     # montantes
            for z in range(H, 15):
                x, y = _P(px, ym, z)
                d.point((x, y), fill=STEEL); d.point((x + 1, y), fill=SHADOW)
        for z, c in ((14, STEEL_HI), (9, STEEL)):                                              # corrimão e travessa
            a, b = _P(x0, ym, z), _P(x1 - 1, ym, z)
            d.line([a, b], fill=c)
        a, b = _P(x0, ym, 13), _P(x1 - 1, ym, 13)
        d.line([a, b], fill=STEEL)
    else:   # 'v'
        y0, y1, xa, xb, H = 32, 64, 44, 50, 4
        d.polygon([_P(xb, y0, 0), _P(xb, y1, 0), _P(xb, y1, H), _P(xb, y0, H)], fill=shade(CONC + (255,), 0.75))  # face leste
        d.polygon([_P(xa, y0, H), _P(xb, y0, H), _P(xb, y1, H), _P(xa, y1, H)], fill=CONC_HI)
        d.line([_P(xb, y0, H), _P(xb, y1 - 1, H)], fill=CYAN)
        xm = 47
        for py in (38, 54):
            for z in range(H, 15):
                x, y = _P(xm, py, z)
                d.point((x, y), fill=STEEL); d.point((x, y + 1), fill=SHADOW)
        for z, c in ((14, STEEL_HI), (13, STEEL), (9, STEEL)):
            d.line([_P(xm, y0, z), _P(xm, y1 - 1, z)], fill=c)
    return outline(im, skip=(CYAN, STEEL_HI))


def bridge_side(face='s', pillar=False):
    """lateral do tabuleiro vista sobre a água (quadro logo ao sul ou a leste da ponte): concreto com borda clara,
    sombra pontilhada na água e, a cada dois quadros, um pilar descendo até a água."""
    im = Image.new('RGBA', (32, 32), (0, 0, 0, 0)); px = im.load()

    def put(x, y, c):
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = tuple(c) + (255,)
    D = 9
    for t in range(D):                         # t = distância a partir da borda do tabuleiro
        k = 1.0 - 0.45 * t / D
        c = CONC_HI if t == 0 else (CONC_DK if t == D - 1 else tuple(int(v * k) for v in CONC))
        for s in range(32):
            put(*((s, t) if face == 's' else (t, s)), c)
    for s in range(32):                        # luz neon embutida sob o tabuleiro (tracejada)
        if s % 8 < 5:
            put(*((s, 3) if face == 's' else (3, s)), CYAN)
    for t in range(D, D + 5):                  # sombra na água: pontilhado (sprites sem transparência parcial)
        for s in range(32):
            dense = (t - D) < 2
            if (s + t) % 2 == 0 and (dense or s % 4 == (t % 4)):
                put(*((s, t) if face == 's' else (t, s)), SHADOW)
    if pillar:
        a, b = 11, 20
        for t in range(D - 1, 32):
            for s in range(a, b + 1):
                c = CONC_HI if s == a else (CONC_DK if s >= b - 1 else CONC)
                if t > 27:
                    c = tuple(int(v * 0.6) for v in c)
                put(*((s, t) if face == 's' else (t, s)), c)
        for s in range(a - 3, b + 4):          # marola em volta da base
            if s % 2 == 0:
                put(*((s, 30) if face == 's' else (30, s)), (150, 200, 230))
    return im


def bridge_joint(side='w'):
    """junta de dilatação: chapa de aço com dentes, na emenda entre a ponte e a terra firme."""
    im = Image.new('RGBA', (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if side in 'we':
        x = 0 if side == 'w' else 27
        d.rectangle([x, 0, x + 4, 31], fill=STEEL)
        d.line([(x, 0), (x, 31)], fill=STEEL_HI)
        for y in range(1, 32, 4):
            d.line([(x + 1, y), (x + 3, y + 1)], fill=SHADOW)
    else:
        y = 0 if side == 'n' else 27
        d.rectangle([0, y, 31, y + 4], fill=STEEL)
        d.line([(0, y), (31, y)], fill=STEEL_HI)
        for x in range(1, 32, 4):
            d.line([(x, y + 1), (x + 1, y + 3)], fill=SHADOW)
    return im


def bridge_lamp():
    """poste de luz fino que sai do guarda-corpo, com faixa de LED ciano."""
    im = canvas(2, 2); d = ImageDraw.Draw(im)
    bx, by = 47, 47
    for z in range(4, 40):
        x, y = _P(bx, by, z)
        d.line([(x - 1, y), (x, y)], fill=(70, 76, 88)); d.point((x - 1, y), fill=(120, 128, 144))
    hx, hy = _P(bx, by, 40)
    d.polygon([(hx - 7, hy - 2), (hx + 7, hy - 2), (hx + 9, hy + 2), (hx - 5, hy + 2)], fill=(46, 50, 60))
    d.line([(hx - 5, hy + 2), (hx + 9, hy + 2)], fill=CYAN)
    d.line([(hx - 4, hy + 3), (hx + 8, hy + 3)], fill=(150, 236, 250))
    return outline(im, skip=(CYAN, (150, 236, 250)))


def bridge_pylon():
    """pórtico da cabeceira: pilar de concreto alto com faixa neon e luz de sinalização no topo."""
    im = canvas(2, 2); d = ImageDraw.Draw(im)
    H = 18
    box(d, 38, 40, 59, 61, H, hexc('5c6272'))
    for z in range(3, H - 2):                  # faixa neon vertical na face sul
        x, y = _P(46, 61, z)
        d.line([(x, y), (x + 4, y)], fill=CYAN)
    ax, ay = _P(38, 40, H)
    d.rectangle([ax + 3, ay + 3, ax + 18, ay + 18], fill=hexc('3a3f4c'))      # tampa rebaixada
    d.rectangle([ax + 8, ay + 8, ax + 13, ay + 13], fill=(255, 60, 70))       # luz de sinalização
    return outline(im, skip=(CYAN, (255, 60, 70)))


if __name__ == '__main__':
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    out = Image.new('RGBA', (64 * 8, 64 * 2), (40, 70, 110, 255))
    items = [bridge_rail('h'), bridge_rail('v'), bridge_rail('post'), bridge_lamp(), bridge_pylon()]
    for i, im in enumerate(items):
        out.alpha_composite(im, (i * 64, 0))
    small = [bridge_side('s'), bridge_side('s', True), bridge_side('e'), bridge_joint('w'), bridge_joint('e'),
             bridge_joint('n'), bridge_joint('s')]
    for i, im in enumerate(small):
        out.alpha_composite(im, (i * 64 + 32, 96))
    out.resize((out.width * 3, out.height * 3), Image.NEAREST).save(os.path.join(os.path.dirname(here), 'mapa_out', 'pontes_pecas.png'))
    print('ok')
