"""exact.py WIRE: takes the exact prompt and answer from a recorded server run, reads the answer back on both cards, prints words that were not the best one"""
import sys
wire=sys.argv[1]
__file__='D:/DualGPU/results/muse-ora-3.1bpw-20261227/tie/tie.py'; exec(open(__file__,encoding='utf-8').read().split('g={}\n')[0])
L=open(wire,encoding='utf-8').read().split('\n'); gl=next(l for l in L if l.startswith('> GEN')).split(); p=[int(x) for x in max(gl,key=lambda x:x.count(',')).split(',')]
ids=[int(x) for l in L if l.startswith('< T ') for x in l[4:].replace(',',' ').split()]
print('GEN line without ids:',[x[:60] for x in gl if x.count(',')<20]); print(repr(tok.decode(p,skip_special_tokens=False))[:700]); print(len(p),'prompt',len(ids),'answer')
job=[dict(id='w',prompt_ids=p,cont_ids=ids,gen=0,tf=len(ids))]
from concurrent.futures import ThreadPoolExecutor
def r2():
    d=H+'/read-a45'; os.makedirs(d,exist_ok=True); open(d+'/jobs.jsonl','w').write(json.dumps(job[0],separators=(',',':'))+'\n')
    e=dict(os.environ,CUDA_DEVICE_ORDER='PCI_BUS_ID',CUDA_VISIBLE_DEVICES='1')
    with open(d+'/engine.log','w') as l: subprocess.run(['D:/DualGPU/kernel/strata-glimmer-0241-iq2/strata-glimmer.exe',*a,'--jobs',d+'/jobs.jsonl','--jobs-out',d],env=e,stdout=l,stderr=l,cwd=d)
    return d
with ThreadPoolExecutor(2) as ex: D=list(ex.map(lambda f:f(),(lambda:run('read-v100',job),r2)))
T=[]
for d in D:
    B=open(d+'/w.tf.bin','rb').read(); P,K=np.frombuffer(B,'<i4',2); T.append((np.frombuffer(B,'<i4',P*K,8).reshape(P,K),np.frombuffer(B,'<f4',P*K,8+4*P*K).reshape(P,K),np.frombuffer(B,'<f4',P,8+8*P*K)))
print('both cards agree on the best word: %.1f%%'%(100*np.mean(T[0][0][:,0]==T[1][0][:,0])))
for (I,G,S),n in zip(T,('V100','A4500')):
    off=[]
    for k in range(len(I)):
        w=np.where(I[k]==ids[k])[0]; gap=float(G[k][0]-G[k][w[0]]) if len(w) else 99.
        if gap>0: off.append((round(gap,3),k,tok.decode([ids[k]]),tok.decode([int(I[k][0])])))
    off.sort(reverse=True); print(n,len(off),'of',len(ids),'not the best word; biggest (gap, position, written, best):',off[:12])
    k=next(k for k in range(len(ids)-150,len(ids)) if 'sorted' in tok.decode(ids[k:k+1]))
    for j in range(k-1,k+3): print('  ',j,repr(tok.decode([ids[j]])),[(tok.decode([int(I[j][m])]),round(float(np.exp(G[j][m]-S[j])*100),1)) for m in range(3)])
