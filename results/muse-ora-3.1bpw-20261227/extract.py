# extract.py <gguf> <outdir>: writes one raw tensor per (type, shape) of the listed types as <type>_<K>_<N>.bin for volta_tc_test
import sys,os
sys.path.insert(0,'D:/DualGPU/results/nemochonk-2bit-draft-20261226'); import gguf_types as g
B={12:144,13:176,14:210,18:98,21:110,23:136}; T,start,_=g.read(sys.argv[1]); os.makedirs(sys.argv[2],exist_ok=True); seen=set()
with open(sys.argv[1],'rb') as f:
    for n,d,t,o,_ in T:
        if t not in (13,14,12) or (t,)+tuple(d) in seen: continue
        seen.add((t,)+tuple(d)); f.seek(start+o); open(f'{sys.argv[2]}/{t}_{d[0]}_{d[1]}.bin','wb').write(f.read(d[0]*d[1]//256*B[t])); print(n,t,d)
