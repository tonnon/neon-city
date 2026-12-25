"""Prévia como o cliente mostra: compõe o andar do jogador e os de cima, cada um deslocado (-32, -32) px, com os padrões
de textura por posição. uso: python tools/foto.py saida.jpg escala x0,y0,x1,y1[,z[,zmin]] [mais recortes...]  (coords locais)
Com z = andar do jogador e zmin = andar mais alto desenhado (padrão 0; para ver um interior use zmin = z)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.environ.setdefault('NEON_ASSETS', PROJ + '/pack_out')
os.environ.setdefault('NEON_PACK_IDS', PROJ + '/pack_out/ids.json')
from PIL import Image, ImageDraw
from render import item_img, dat, s2c


def cena(V, x0, y0, x1, y1, z=7, zmin=0):
    G = V.G; X0, Y0 = G.X0, G.Y0
    W, H = (x1 - x0 + 1) * 32, (y1 - y0 + 1) * 32
    im = Image.new('RGBA', (W + 192, H + 192), (6, 6, 12, 255))
    altos = []                                          # peças "sempre no topo" (vãos, toldos) por andar
    for zz in range(min(z + 2, 8) if z == 8 else z if z == 7 else 7, zmin - 1, -1):
        off = (z - zz) * 32; topo = []
        for s in range(0, (x1 - x0 + 4 + max(0, z - zz)) + (y1 - y0 + 4 + max(0, z - zz)) + 1):     # diagonal, como o cliente
            for i in range(s + 1):
                x, y = x0 - 1 + s - i, y0 - 1 + i
                if x > x1 + 2 + max(0, z - zz) or y > y1 + 2 + max(0, z - zz):
                    continue
                t = G.tiles.get((x + X0, y + Y0, zz))
                if not t:
                    continue
                px, py = (x - x0) * 32 + 96 - off, (y - y0) * 32 + 96 - off
                elev = 0
                pilha = [V.iid(q) for q in t.get('items', [])]           # tapetes e marcas (borda de chão no .dat) vão por baixo de tudo, como no cliente
                pilha.sort(key=lambda s: 0 if (d := dat.get(s2c.get(s))) and 1 in d.flags else 1)
                for sid in ([t['ground']] if t.get('ground') else []) + pilha:
                    sp, th = item_img(sid, x + X0, y + Y0, zz)
                    if sp is None:
                        continue
                    ox, oy = th.offset
                    p = (px + 32 - sp.width - ox - elev, py + 32 - sp.height - oy - elev)
                    if p[0] < 0 or p[1] < 0 or p[0] + sp.width > im.width or p[1] + sp.height > im.height:
                        continue
                    if 3 in th.flags:
                        topo.append((sp, p))
                    else:
                        im.alpha_composite(sp, p)
                    elev += th.elev
        for sp, p in topo:
            im.alpha_composite(sp, p)
    return im.crop((96, 96, 96 + W, 96 + H)).convert('RGB')


def folha(ims, cols=2, borda=6):
    w = max(i.width for i in ims); h = max(i.height for i in ims); r = (len(ims) + cols - 1) // cols
    sh = Image.new('RGB', (cols * (w + borda), r * (h + borda)), (90, 90, 90))
    for i, im in enumerate(ims):
        sh.paste(im, ((i % cols) * (w + borda), (i // cols) * (h + borda)))
    return sh


if __name__ == '__main__':
    import neon5 as V
    out, esc = sys.argv[1], float(sys.argv[2])
    ims = [cena(V, *map(int, a.split(','))) for a in sys.argv[3:]]
    ims = [im.resize((int(im.width * esc), int(im.height * esc)), Image.LANCZOS) if esc != 1 else im for im in ims]
    sh = ims[0] if len(ims) == 1 else folha(ims, 2 if len(ims) < 5 else 3)
    sh.save(out, quality=88); print(out, sh.size)
