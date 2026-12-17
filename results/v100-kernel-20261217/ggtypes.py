"""Tensor types in a GGUF: python -I ggtypes.py file.gguf  (count and MiB per (kind, type))."""
import struct, sys, re
from collections import Counter
T = {0:"F32",1:"F16",2:"Q4_0",3:"Q4_1",6:"Q5_0",7:"Q5_1",8:"Q8_0",9:"Q8_1",10:"Q2_K",11:"Q3_K",12:"Q4_K",13:"Q5_K",14:"Q6_K",15:"Q8_K",16:"IQ2_XXS",17:"IQ2_XS",18:"IQ3_XXS",19:"IQ1_S",20:"IQ4_NL",21:"IQ3_S",22:"IQ2_S",23:"IQ4_XS",29:"IQ1_M",30:"BF16"}
f = open(sys.argv[1], "rb")
def rd(fmt): return struct.unpack("<" + fmt, f.read(struct.calcsize("<" + fmt)))
def s(): (n,) = rd("Q"); return f.read(n).decode("utf-8", "replace")
def val(t):
    if t in (0, 1, 7): return rd("B")[0]
    if t in (2, 3): return rd("H")[0]
    if t in (4, 5, 6): return rd("I")[0]
    if t in (10, 11, 12): return rd("Q")[0]
    if t == 8: return s()
    if t == 9:
        (et,) = rd("I"); (n,) = rd("Q"); return [val(et) for _ in range(n)][:0]
assert f.read(4) == b"GGUF"; (ver,) = rd("I"); nt, nk = rd("QQ")
for _ in range(nk):
    s(); (t,) = rd("I"); val(t)
infos = []
for _ in range(nt):
    name = s(); (nd,) = rd("I"); dims = rd("Q" * nd); (ty,) = rd("I"); (off,) = rd("Q"); infos.append((name, dims, ty, off))
infos.sort(key=lambda x: x[3]); c = Counter(); b = Counter()
for i, (name, dims, ty, off) in enumerate(infos):
    size = (infos[i + 1][3] - off) if i + 1 < len(infos) else 0
    kind = re.sub(r"blk\.\d+\.", "blk.N.", name)
    kind = "experts" if "exps" in kind or "expert" in kind and "shexp" not in kind and "shared" not in kind else kind
    c[(kind, T.get(ty, ty))] += 1; b[(kind, T.get(ty, ty))] += size
for k in sorted(c, key=lambda k: -b[k])[:int(sys.argv[2]) if len(sys.argv) > 2 else 40]:
    print(f"{b[k]/2**20:9.1f} MiB  {c[k]:4d}  {str(k[1]):8s} {k[0]}")
