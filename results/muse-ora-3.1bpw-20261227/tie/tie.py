"""tie.py: is the answer of the on-card round loop a legal exact answer? 1) writes the answer with and without the loop, 2) reads both answers
back word by word through the plain reading path and prints how far each written word is below the best word (logits, 0 = the best word)."""
import json,os,subprocess,sys
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.argv=['x','none']
src=open('D:/DualGPU/results/muse-kvqsa-20261226/make_jobs.py',encoding='utf-8').read().split("if sys.argv[1] == 'speed'")[0].replace('os.path.dirname(os.path.abspath(__file__))','H').replace('2026-12-26','2026-12-27')
exec(src)
sys.path.insert(0,'D:/DualGPU/tools/eval')
import run_eval_hard as E
q=next(t for t in E.H.CODING if t[0]=='intervals')[1]+' Reply with only the Python code in one ```python block (no tests, no explanation).'
p=ids_of(q,'xhigh')
c=json.load(open('D:/DualGPU/configs/strata/muse15-ora31-v100solo-exact-448k.json')); a=c['args'][:]
for k in ('--mmproj','--vision-mode'):
    if k in a: i=a.index(k); del a[i:i+2]
def run(name,jobs,**env):
    d=H+'/'+name; os.makedirs(d,exist_ok=True); open(d+'/jobs.jsonl','w').write('\n'.join(json.dumps(j,separators=(',',':')) for j in jobs)+'\n')
    e=dict(os.environ,CUDA_DEVICE_ORDER='PCI_BUS_ID',CUDA_VISIBLE_DEVICES='0',**env)
    with open(d+'/engine.log','w') as l: subprocess.run([c['exe'],*a,'--jobs',d+'/jobs.jsonl','--jobs-out',d],env=e,stdout=l,stderr=l,cwd=d)
    return d
g={}
for n,env in (('loop',{}),('host',{'GLIMMER_COND_LOOP':'0'})):
    d=run('gen-'+n,[dict(id=n,prompt_ids=p,gen=2500,tf=0)],**env); r=json.load(open(d+'/'+n+'.gen.json')); g[n]=r['gen_ids']; print(n,len(p),'prompt',len(g[n]),'words',round(r['decode_tok_s'],1),'tok/s',flush=True)
d=run('read',[dict(id=n,prompt_ids=p,cont_ids=g[n],gen=0,tf=len(g[n])) for n in g])
first=next((i for i,(x,y) in enumerate(zip(g['loop'],g['host'])) if x!=y),None); print('first difference at word',first)
for n in g:
    b=open(d+'/'+n+'.tf.bin','rb').read(); P,K=np.frombuffer(b,'<i4',2); I=np.frombuffer(b,'<i4',P*K,8).reshape(P,K); L=np.frombuffer(b,'<f4',P*K,8+4*P*K).reshape(P,K)
    off=[]
    for i in range(P):
        t=g[n][i]; w=np.where(I[i]==t)[0]; gap=float(L[i][0]-L[i][w[0]]) if len(w) else 99.
        if gap>0: off.append((round(gap,3),i,tok.decode([t]),tok.decode([int(I[i][0])])))
    off.sort(reverse=True); print(n,P,'words,',len(off),'not the best word when read back; biggest gaps (gap, position, written, best):',off[:8])
    if first is not None and first<P: print('   at the first difference: best',repr(tok.decode([int(I[first][0])])),'second',repr(tok.decode([int(I[first][1])])),'gap',round(float(L[first][0]-L[first][1]),4),'| wrote',repr(tok.decode([g[n][first]])))
