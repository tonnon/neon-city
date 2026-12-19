"""Readers for Tibia 8.60 items.otb, Tibia.dat, Tibia.spr and a sprite renderer."""
import struct
from PIL import Image

# ---------- generic OT binary node tree ----------
NODE_START, NODE_END, ESC = 0xFE, 0xFF, 0xFD
class Node:
    __slots__ = ('type', 'data', 'children')
    def __init__(self, t): self.type = t; self.data = bytearray(); self.children = []

def parse_nodes(buf, start):
    """buf[start] must be NODE_START. Returns root node."""
    stack = []; root = None; i = start
    n = len(buf)
    while i < n:
        b = buf[i]
        if b == NODE_START:
            node = Node(buf[i + 1]); i += 2
            if stack: stack[-1].children.append(node)
            else: root = node
            stack.append(node)
        elif b == NODE_END:
            stack.pop(); i += 1
            if not stack: break
        elif b == ESC:
            stack[-1].data.append(buf[i + 1]); i += 2
        else:
            # fast path: copy run of plain bytes
            j = i
            while j < n and buf[j] not in (NODE_START, NODE_END, ESC): j += 1
            stack[-1].data += buf[i:j]; i = j
    return root

# ---------- items.otb ----------
def read_otb(path):
    buf = open(path, 'rb').read()
    root = parse_nodes(buf, 4)
    d = bytes(root.data)  # flags u32 then attrs
    p = 4; version = None
    while p < len(d):
        attr = d[p]; ln = struct.unpack_from('<H', d, p + 1)[0]; val = d[p + 3:p + 3 + ln]; p += 3 + ln
        if attr == 0x01: version = struct.unpack_from('<III', val)
    s2c = {}; groups = {}; oflags = {}
    for it in root.children:
        d = bytes(it.data); flags = struct.unpack_from('<I', d, 0)[0]; p = 4; sid = cid = None
        while p < len(d):
            attr = d[p]; ln = struct.unpack_from('<H', d, p + 1)[0]; val = d[p + 3:p + 3 + ln]; p += 3 + ln
            if attr == 0x10: sid = struct.unpack_from('<H', val)[0]
            elif attr == 0x11: cid = struct.unpack_from('<H', val)[0]
        if sid is not None:
            s2c[sid] = cid; groups[sid] = it.type; oflags[sid] = flags
    return version, s2c, groups, oflags

# ---------- Tibia.dat (8.60) ----------
class Thing:
    __slots__ = ('cid', 'flags', 'w', 'h', 'layers', 'px', 'py', 'pz', 'frames', 'sprites', 'offset', 'elev', 'speed', 'light', 'minimap')

def read_dat(path):
    buf = open(path, 'rb').read()
    sig, nitems, nout, neff, nmis = struct.unpack_from('<IHHHH', buf, 0)
    p = 12; items = {}
    for cid in range(100, nitems + 1):
        t = Thing(); t.cid = cid; t.flags = set(); t.offset = (0, 0); t.elev = 0; t.speed = 0; t.light = None; t.minimap = None
        while True:
            f = buf[p]; p += 1
            if f == 0xFF: break
            t.flags.add(f)
            if f == 0x00: t.speed = struct.unpack_from('<H', buf, p)[0]; p += 2
            elif f in (0x08, 0x09, 0x1D, 0x20): p += 2
            elif f == 0x1C: t.minimap = struct.unpack_from('<H', buf, p)[0]; p += 2
            elif f == 0x15: t.light = struct.unpack_from('<HH', buf, p); p += 4
            elif f == 0x18: t.offset = struct.unpack_from('<hh', buf, p); p += 4
            elif f == 0x19: t.elev = struct.unpack_from('<H', buf, p)[0]; p += 2
        t.w, t.h = buf[p], buf[p + 1]; p += 2
        if t.w > 1 or t.h > 1: p += 1
        t.layers, t.px, t.py, t.pz, t.frames = buf[p:p + 5]; p += 5
        n = t.w * t.h * t.layers * t.px * t.py * t.pz * t.frames
        t.sprites = struct.unpack_from('<%dI' % n, buf, p); p += 4 * n
        items[cid] = t
    return items

# ---------- Tibia.spr ----------
class Spr:
    def __init__(self, path):
        self.buf = open(path, 'rb').read()
        sig, self.count = struct.unpack_from('<II', self.buf, 0)
        self.cache = {}
    def get(self, sid):
        if sid == 0 or sid > self.count: return None
        if sid in self.cache: return self.cache[sid]
        off = struct.unpack_from('<I', self.buf, 8 + (sid - 1) * 4)[0]
        if off == 0: self.cache[sid] = None; return None
        size = struct.unpack_from('<H', self.buf, off + 3)[0]
        p = off + 5; end = p + size
        px = bytearray(32 * 32 * 4); i = 0
        while p < end and i < 1024:
            tr, col = struct.unpack_from('<HH', self.buf, p); p += 4
            i += tr
            for _ in range(col):
                o = i * 4; px[o:o + 3] = self.buf[p:p + 3]; px[o + 3] = 255; p += 3; i += 1
        im = Image.frombytes('RGBA', (32, 32), bytes(px)); self.cache[sid] = im
        return im

def thing_image(t, spr, pattern=(0, 0, 0), frame=0):
    """Return (image, anchor) where anchor is pixel of bottom-right 32x32 tile origin."""
    W, H = t.w * 32, t.h * 32
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x, y, z = pattern
    for layer in range(t.layers if t.layers <= 1 else 1):
        for ty in range(t.h):
            for tx in range(t.w):
                idx = (((((((frame % t.frames) * t.pz + z % t.pz) * t.py + y % t.py) * t.px + x % t.px) * t.layers + layer) * t.h + ty) * t.w + tx)
                s = spr.get(t.sprites[idx])
                if s: im.alpha_composite(s, (W - (tx + 1) * 32, H - (ty + 1) * 32))
    return im
