"""Read creature outfits from a Tibia.dat/spr pair and colourise like the client."""
import struct
from PIL import Image
import tibia

HSI = None


def _hsi():
    """paleta de outfit igual à do OTClient (mesma fórmula de tools/vehicles.otc_color)."""
    from vehicles import otc_color
    return [otc_color(i) for i in range(133)]


class Outfits:
    def __init__(self, dat_path, spr_path):
        d = open(dat_path, 'rb').read()
        sig, ni, no, ne, nm = struct.unpack_from('<IHHHH', d, 0)
        p = 12; self.o = {}
        for cat, n, start in (('i', ni, 100), ('o', no, 1)):
            for k in range(start, n + 1):
                flags = set()
                while True:
                    f = d[p]; p += 1
                    if f == 0xFF: break
                    flags.add(f)
                    if f in (0, 8, 9, 0x19, 0x1C, 0x1D, 0x20): p += 2
                    elif f in (0x15, 0x18): p += 4
                w, h = d[p], d[p + 1]; p += 2
                if w > 1 or h > 1: p += 1
                l, a, b, c, fr = d[p:p + 5]; p += 5; n_ = w * h * l * a * b * c * fr
                spr = struct.unpack_from('<%dI' % n_, d, p); p += 4 * n_
                if cat == 'o':
                    self.o[k] = (w, h, l, a, b, c, fr, spr, 0x18 in flags)
        self.spr = tibia.Spr(spr_path)

    def image(self, look, direction=2, frame=0, colors=(0, 94, 79, 116)):
        w, h, l, a, b, c, fr, spr, off = self.o[look]
        global HSI
        if HSI is None: HSI = _hsi()
        frame = frame % fr

        def layer(L):
            im = Image.new('RGBA', (w * 32, h * 32))
            for ty in range(h):
                for tx in range(w):
                    idx = (((((frame * c + 0) * b + 0) * a + (direction % a)) * l + L) * h + ty) * w + tx
                    s = self.spr.get(spr[idx])
                    if s is not None:
                        im.alpha_composite(s, (w * 32 - 32 * (tx + 1), h * 32 - 32 * (ty + 1)))
            return im
        base = layer(0)
        if l > 1:
            mask = layer(1); bp = base.load(); mp = mask.load()
            parts = {(255, 255, 0): colors[0], (255, 0, 0): colors[1], (0, 255, 0): colors[2], (0, 0, 255): colors[3]}
            for y in range(base.height):
                for x in range(base.width):
                    m = mp[x, y]
                    if m[3] and m[:3] in parts and bp[x, y][3]:
                        cc = HSI[parts[m[:3]]]; o = bp[x, y]
                        bp[x, y] = (o[0] * cc[0] // 255, o[1] * cc[1] // 255, o[2] * cc[2] // 255, 255)
        return base, off
