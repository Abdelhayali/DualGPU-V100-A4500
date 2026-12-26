"""agree.py SMALL BIG: how often the small model's best word is the big model's best word, on the big model's own answers,
and how many words a draft of K words would get accepted per check (greedy, exact: the text stays the big model's own)."""
import json, struct, sys
import numpy as np
J = {j['id']: j for j in json.load(open('follow.json'))}
def load(d, k):
    b = open(f'{d}/{k}.bin', 'rb').read(); n = struct.unpack('i', b[:4])[0]; a = np.frombuffer(b[4:], dtype=np.dtype([('lse', 'f4'), ('id', 'i4', 64), ('v', 'f4', 64), ('at', 'f4', 64)])); assert len(a) == n; return a
allm = []; rows = {}
for k, j in J.items():
    s, b = load(sys.argv[1], k), load(sys.argv[2], k); p = j['n_prompt'] - 1; ids = np.array(j['ids'])
    nxt = ids[p + 1:]; m = s['id'][p:-1, 0] == nxt; own = b['id'][p:-1, 0] == nxt; rows[k] = m
    print(f"{k:8s} {len(nxt)} words: small picks the written word {100*m.mean():.1f}%, big itself {100*own.mean():.1f}%"); allm.append(m)
a = np.concatenate(allm); print(f'ALL {len(a)} words: {100*a.mean():.1f}%')
for K in (2, 4, 8, 12, 16, 24):
    words = rounds = 0
    for m in allm:
        i = 0
        while i < len(m):
            c = 0
            while c < K and i + c < len(m) and m[i + c]: c += 1
            i += c + 1; rounds += 1; words += c + 1
    print(f'draft {K:2d}: {words/rounds:.2f} words per check')
