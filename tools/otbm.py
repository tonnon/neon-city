"""Minimal OTBM v2 writer (TFS 0.x / OTX, items.otb 3.19)."""
import struct

NODE_START, NODE_END, ESC = 0xFE, 0xFF, 0xFD
OTBM_MAP_DATA, OTBM_TILE_AREA, OTBM_TILE, OTBM_ITEM = 2, 4, 5, 6
OTBM_TOWNS, OTBM_TOWN = 12, 13
ATTR_DESCRIPTION, ATTR_TILE_FLAGS, ATTR_EXT_SPAWN_FILE, ATTR_EXT_HOUSE_FILE = 1, 3, 11, 13
ATTR_DEPOT_ID = 10
ATTR_DESC = 7
TILE_PZ = 0x01


def esc(b):
    out = bytearray()
    for x in b:
        if x in (NODE_START, NODE_END, ESC):
            out.append(ESC)
        out.append(x)
    return bytes(out)


class W:
    def __init__(self):
        self.out = bytearray(b'\x00\x00\x00\x00')

    def start(self, t, data=b''):
        self.out.append(NODE_START); self.out.append(t); self.out += esc(data)

    def end(self):
        self.out.append(NODE_END)


def s(text):
    b = text.encode('latin1')
    return struct.pack('<H', len(b)) + b


def write_map(path, tiles, towns, size=(65000, 65000), items_ver=(3, 19), desc='', spawn='', house=''):
    """tiles: {(x,y,z): {'ground': id, 'items': [id or (id, depot_id)], 'pz': bool}}"""
    w = W()
    w.start(0, struct.pack('<IHHII', 2, size[0], size[1], items_ver[0], items_ver[1]))
    md = bytes([ATTR_DESCRIPTION]) + s(desc) + bytes([ATTR_EXT_SPAWN_FILE]) + s(spawn) + bytes([ATTR_EXT_HOUSE_FILE]) + s(house)
    w.start(OTBM_MAP_DATA, md)
    areas = {}
    for (x, y, z), t in tiles.items():
        areas.setdefault((x & 0xFF00, y & 0xFF00, z), []).append(((x, y, z), t))
    for (ax, ay, az) in sorted(areas):
        w.start(OTBM_TILE_AREA, struct.pack('<HHB', ax, ay, az))
        for (x, y, z), t in sorted(areas[(ax, ay, az)], key=lambda e: (e[0][1], e[0][0])):
            data = bytes([x - ax, y - ay])
            if t.get('pz'):
                data += bytes([ATTR_TILE_FLAGS]) + struct.pack('<I', TILE_PZ)
            w.start(OTBM_TILE, data)
            stack = ([t['ground']] if t.get('ground') else []) + list(t.get('items', []))
            for it in stack:
                if isinstance(it, tuple) and it[0] == 'desc':
                    w.start(OTBM_ITEM, struct.pack('<H', it[1]) + bytes([ATTR_DESC]) + s(it[2]))
                elif isinstance(it, tuple):
                    iid, depot = it
                    w.start(OTBM_ITEM, struct.pack('<H', iid) + bytes([ATTR_DEPOT_ID]) + struct.pack('<H', depot))
                else:
                    w.start(OTBM_ITEM, struct.pack('<H', it))
                w.end()
            w.end()
        w.end()
    w.start(OTBM_TOWNS)
    for tid, name, (tx, ty, tz) in towns:
        w.start(OTBM_TOWN, struct.pack('<I', tid) + s(name) + struct.pack('<HHB', tx, ty, tz))
        w.end()
    w.end()
    w.end()  # map data
    w.end()  # root
    open(path, 'wb').write(w.out)
    return len(w.out)
