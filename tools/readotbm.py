"""Minimal OTBM reader: returns {(x,y,z): [item ids bottom->top]} including ground."""
import re, struct, sys, pickle
SPECIAL = re.compile(rb'[\xfd\xfe\xff]')

def read(path, zs=None, box=None):
    buf = open(path, 'rb').read()
    tiles = {}
    stack = []          # [type, bytearray data, extra]
    pos = 4
    area = None
    n = len(buf)
    cur = None
    while pos < n:
        m = SPECIAL.search(buf, pos)
        if not m:
            break
        i = m.start()
        if cur is not None and i > pos:
            cur[1] += buf[pos:i]
        c = buf[i]
        if c == 0xFD:
            if cur is not None:
                cur[1].append(buf[i + 1])
            pos = i + 2; continue
        if c == 0xFE:
            if cur is not None:
                finish_header(cur, stack, tiles, zs, box)
            t = buf[i + 1]
            cur = [t, bytearray(), None, False]
            stack.append(cur)
            pos = i + 2; continue
        # 0xFF end
        node = stack[-1]
        if not node[3]:
            finish_header(node, stack, tiles, zs, box)
        stack.pop()
        cur = stack[-1] if stack else None
        if cur is not None:
            cur[1] = bytearray(); cur[3] = True   # parent's further data is irrelevant once a child started
        pos = i + 1
    return tiles

def finish_header(node, stack, tiles, zs, box):
    if node[3]:
        return
    node[3] = True
    t, d = node[0], node[1]
    if t == 4 and len(d) >= 5:
        node[2] = struct.unpack_from('<HHB', d)
    elif t in (5, 14) and len(d) >= 2:
        parent = next((s for s in reversed(stack[:-1]) if s[0] == 4), None)
        if parent is None or parent[2] is None:
            return
        ax, ay, az = parent[2]
        x, y = ax + d[0], ay + d[1]
        if (zs and az not in zs) or (box and not (box[0] <= x <= box[2] and box[1] <= y <= box[3])):
            node[2] = None; return
        items = []
        p = 2 + (4 if t == 14 else 0)
        while p < len(d):
            a = d[p]; p += 1
            if a == 3: p += 4
            elif a == 9:
                items.append(struct.unpack_from('<H', d, p)[0]); p += 2
            else:
                break
        node[2] = (x, y, az)
        tiles[(x, y, az)] = items
    elif t == 6 and len(d) >= 2:
        parent = next((s for s in reversed(stack[:-1]) if s[0] in (5, 14)), None)
        if parent is not None and parent[2] is not None and stack[-2] is parent:
            tiles[parent[2]].append(struct.unpack_from('<H', d)[0])

if __name__ == '__main__':
    t = read(sys.argv[1], zs={7})
    print(len(t))
    pickle.dump(t, open(sys.argv[2], 'wb'))
