"""iq1s_to_iq1m.py FILE: the engine reads IQ1_M but not IQ1_S. Every IQ1_S block (256 weights) has an exactly equal IQ1_M block:
the same 2048-entry grid, sign shift and scale, stored per 16 weights instead of per 32. The converted tensors are appended to the
file and the header points at them; FILE.header.bak + the old size in it undo the change."""
import os, struct, sys
import numpy as np
from gguf_types import read
p = sys.argv[1]; T, start, al = read(p); size = os.path.getsize(p); todo = [t for t in T if t[2] == 19]
if not todo: sys.exit('nothing to convert')
with open(p, 'rb') as f: head = f.read(start)
if not os.path.exists(p + '.header.bak'): open(p + '.header.bak', 'wb').write(struct.pack('<Q', size) + head)
S = np.dtype([('d', '<u2'), ('qs', 'u1', 32), ('qh', '<u2', 8)]); M = np.dtype([('qs', 'u1', 32), ('qh', 'u1', 16), ('sc', '<u2', 4)])
def conv(s):
    m = np.zeros(len(s), M); m['qs'] = s['qs']; h = s['qh'].astype(np.uint32); neg = (h >> 15) & 1; sc = (h >> 12) & 7
    i = [(h >> 3 * l) & 7 for l in range(4)]
    m['qh'][:, 0::2] = i[0] | neg << 3 | i[1] << 4 | neg << 7; m['qh'][:, 1::2] = i[2] | neg << 3 | i[3] << 4 | neg << 7
    two = sc | sc << 3; w = two[:, 0::2] | two[:, 1::2] << 6; d = s['d'].astype(np.uint32)
    for k in range(4): w[:, k] |= ((d >> 4 * k) & 15) << 12
    m['sc'] = w; return m
def fields_s(s):
    h = s['qh'].astype(int); return s['d'], np.stack([s['qs'][:, l::4] | ((h >> 3 * l) & 7) << 8 for l in range(4)], 2), np.stack([h >> 15] * 4, 2), np.stack([(h >> 12) & 7] * 4, 2)
def fields_m(m):   # written from the format's own decoder, not from conv()
    c = m['sc'].astype(int); d = (c[:, 0] >> 12) | ((c[:, 1] >> 8) & 0xf0) | ((c[:, 2] >> 4) & 0xf00) | (c[:, 3] & 0xf000); q = m['qh'].astype(int)
    ix, dl, sc = [], [], []
    for l in range(4):
        b = q[:, l // 2::2]; ix.append(m['qs'][:, l::4] | ((b << 8) & 0x700 if l % 2 == 0 else (b << 4) & 0x700)); dl.append((b >> (3 if l % 2 == 0 else 7)) & 1)
        sc.append(np.stack([(c[:, ib // 2] >> (6 * (ib % 2) + 3 * (l // 2))) & 7 for ib in range(8)], 1))
    return d, np.stack(ix, 2), np.stack(dl, 2), np.stack(sc, 2)
r = np.random.default_rng(1)
with open(p, 'r+b') as f:
    end = size
    for n, dims, t, off, pos in todo:
        cnt = int(np.prod(dims)) // 256; f.seek(start + off); end = (end + al - 1) // al * al; at = end; bad = 0
        for o in range(0, cnt, 1 << 20):
            k = min(1 << 20, cnt - o); f.seek(start + off + o * 50); s = np.frombuffer(f.read(k * 50), S); m = conv(s)
            bad += sum(int((np.asarray(a) != np.asarray(b)).sum()) for a, b in zip(fields_s(s), fields_m(m))); f.seek(at + o * 56); f.write(m.tobytes())
        end = at + cnt * 56; assert bad == 0, n
        f.seek(pos); f.write(struct.pack('<IQ', 29, at - start)); print(n, dims, f'{cnt*50/1e6:.0f} -> {cnt*56/1e6:.0f} MB, all values equal', flush=True)
print('size', size, '->', os.path.getsize(p))
