import sys, re, xml.etree.ElementTree as ET
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import tibia
from PIL import Image, ImageDraw
import otpaths as P
import os as _os
_A = _os.environ.get('NEON_ASSETS')
ver, s2c, grp, fl = tibia.read_otb((_A + '/items.otb') if _A else P.OTB)
dat = tibia.read_dat((_A + '/Tibia.dat') if _A else P.DAT)
spr = tibia.Spr((_A + '/Tibia.spr') if _A else P.SPR)
names = {}
for it in ET.parse(P.XML).getroot().iter('item'):
    n = it.get('name') or ''
    if it.get('id'): ids = [int(it.get('id'))]
    elif it.get('fromid'): ids = range(int(it.get('fromid')), int(it.get('toid')) + 1)
    else: ids = []
    for i in ids: names[i] = n
def img(sid, pattern=(0,0,0)):
    t = dat.get(s2c.get(sid))
    return tibia.thing_image(t, spr, pattern) if t else None
def sheet(ids, path, cols=12, cell=72):
    ids = list(ids); rows = (len(ids) + cols - 1) // cols
    sh = Image.new('RGBA', (cols * cell, rows * (cell + 12)), (30, 30, 34, 255)); d = ImageDraw.Draw(sh)
    for i, sid in enumerate(ids):
        im = img(sid); x, y = (i % cols) * cell, (i // cols) * (cell + 12)
        if im:
            im = im.copy(); im.thumbnail((cell - 8, cell - 8)); sh.alpha_composite(im, (x + 4 + (cell - 8 - im.width), y + 4 + (cell - 8 - im.height)))
        d.text((x + 2, y + cell - 2), str(sid), fill=(255, 255, 120))
    sh.save(path)
def find(pattern):
    r = re.compile(pattern, re.I); return sorted(i for i, n in names.items() if r.search(n) and i in s2c)
