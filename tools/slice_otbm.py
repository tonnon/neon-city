"""Split a generated otbm into the area chunk (all tile areas) and the town node(s) for merging."""
def slice_otbm(buf):
    p = 4
    assert buf[p] == 0xFE; p += 1
    stack = []; marks = []   # (depth, type, start, end)
    i = p - 1; depth = 0; starts = []
    while i < len(buf):
        b = buf[i]
        if b == 0xFD:
            i += 2; continue
        if b == 0xFE:
            starts.append((i, buf[i + 1])); i += 2; continue
        if b == 0xFF:
            s, t = starts.pop(); marks.append((len(starts), t, s, i + 1)); i += 1; continue
        i += 1
    areas = sorted([m for m in marks if m[0] == 2 and m[1] == 4], key=lambda m: m[2])
    towns = [m for m in marks if m[0] == 3 and m[1] == 13]
    area = buf[areas[0][2]:areas[-1][3]]
    assert all(areas[k][3] == areas[k + 1][2] for k in range(len(areas) - 1))
    town = b''.join(buf[m[2]:m[3]] for m in sorted(towns, key=lambda m: m[2]))
    return area, town

if __name__ == '__main__':
    import sys
    a, t = slice_otbm(open(sys.argv[1], 'rb').read())
    print(len(a), len(t))
    if len(sys.argv) > 2:
        print(a == open(sys.argv[2], 'rb').read(), t == open(sys.argv[3], 'rb').read())
