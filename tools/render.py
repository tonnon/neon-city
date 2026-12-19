"""Render a dict of tiles to a PNG using the client sprites (top-down, Tibia style)."""
import sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from catalog import dat, s2c, spr
import tibia
from PIL import Image

_cache = {}


def item_img(sid, x, y):
    t = dat.get(s2c.get(sid))
    if not t:
        return None, None
    pat = (x % t.px, y % t.py, 0) if (t.px > 1 or t.py > 1) else (0, 0, 0)
    key = (sid, pat)
    if key not in _cache:
        _cache[key] = tibia.thing_image(t, spr, pat)
    return _cache[key], t


def render(tiles, x0, y0, x1, y1, z=7, path=None, night=False):
    W, H = (x1 - x0 + 1) * 32, (y1 - y0 + 1) * 32
    im = Image.new('RGBA', (W + 64, H + 64), (8, 8, 12, 255))
    for y in range(y0, y1 + 2):
        for x in range(x0, x1 + 2):
            t = tiles.get((x, y, z))
            if not t:
                continue
            px, py = (x - x0) * 32 + 64, (y - y0) * 32 + 64
            elev = 0
            stack = ([t['ground']] if t.get('ground') else []) + [(i[1] if i[0] == 'desc' else i[0]) if isinstance(i, tuple) else i for i in t.get('items', [])]
            for sid in stack:
                sp, th = item_img(sid, x, y)
                if sp is None:
                    continue
                ox, oy = th.offset
                im.alpha_composite(sp, (px + 32 - sp.width - ox - elev, py + 32 - sp.height - oy - elev))
                elev += th.elev
    im = im.crop((64, 64, 64 + W, 64 + H))
    if path:
        im.save(path)
    return im
