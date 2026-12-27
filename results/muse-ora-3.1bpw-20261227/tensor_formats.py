import sys,collections,re,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','nemochonk-2bit-draft-20261226'))
import gguf_types as g
N=dict(g.NAMES); N.update({2:'Q4_0',3:'Q4_1',10:'Q2_K',11:'Q3_K',12:'Q4_K',13:'Q5_K',14:'Q6_K',20:'IQ4_NL',34:'TQ1_0',35:'TQ2_0',39:'MXFP4',40:'NVFP4',41:'Q1_0',42:'Q2_0'})
R=[g.read(p) for p in sys.argv[1:]]
for T,s,a in R:
    print(len(T),'tensors',dict(collections.Counter(N.get(t,t) for _,_,t,_,_ in T)))
rows={}
for i,(T,_,_) in enumerate(R):
    for n,d,t,o,_ in T: rows.setdefault(re.sub(r'blk\.\d+\.','',n),{}).setdefault(i,collections.Counter())[N.get(t,t)]+=1
for k,v in rows.items(): print(k,*[dict(v.get(i,{})) for i in range(len(R))],sep=' | ')
