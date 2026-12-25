"""Processo auxiliar do pack.py: renderiza as imagens de um item e já devolve os quadros 32x32 codificados no formato
do Tibia.spr. Fica separado para rodar em paralelo (ProcessPoolExecutor) sem recarregar o pack inteiro."""
import struct, importlib
import numpy as np


def encode(a):
    """quadro 32x32x4 (uint8) -> registro do .spr (None se vazio)."""
    op = a[..., 3].reshape(-1) != 0
    if not op.any():
        return None
    rgb = a[..., :3].reshape(-1, 3)
    d = np.flatnonzero(np.diff(np.concatenate(([False], op, [False])).astype(np.int8)))
    out = bytearray(); pos = 0
    for s, e in zip(d[::2], d[1::2]):
        out += struct.pack('<HH', int(s) - pos, int(e) - int(s)) + rgb[s:e].tobytes()
        pos = int(e)
    return b'\xff\x00\xff' + struct.pack('<H', len(out)) + bytes(out)


def fatias(im):
    """imagem -> (w, h, [registros]) na ordem do dat: altura, largura, quadro 0 = canto inferior direito."""
    a = np.asarray(im.convert('RGBA'))
    H, W = a.shape[0] // 32, a.shape[1] // 32
    return W, H, [encode(a[(H - ty - 1) * 32:(H - ty) * 32, (W - tx - 1) * 32:(W - tx) * 32]) for ty in range(H) for tx in range(W)]


def _um(spec):
    if isinstance(spec, tuple):                        # ('modulo', 'funcao', args, kw) -> imagem ou lista de imagens
        mod, fn, args, kw = spec
        r = getattr(importlib.import_module(mod), fn)(*args, **kw)
        return list(r) if isinstance(r, (list, tuple)) else [r]
    return [spec]


def job(spec):
    """spec = pedido ou lista de pedidos/imagens PIL; devolve as imagens já codificadas."""
    return [fatias(im) for q in (spec if isinstance(spec, list) else [spec]) for im in _um(q)]
