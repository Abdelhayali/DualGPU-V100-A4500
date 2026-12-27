"""wrong.py: reads the suite's wrong answer (question 'intervals') back word by word and shows where the choice was close"""
import re,sys
__file__='D:/DualGPU/results/muse-ora-3.1bpw-20261227/tie/tie.py'; exec(open(__file__,encoding='utf-8').read().split('g={}\n')[0])
r=json.load(open(H+'/gen-loop/loop.gen.json'))['gen_ids']; s=tok.decode(r,skip_special_tokens=False); print('format:',repr(s[:60]),'...',repr(s[s.find('```python')-140:][:170]),'...',repr(s[-30:]))
t=open(H+'/../first6-solo/hard-muse15-ora31-v100solo-exact-448k.live.txt',encoding='utf-8').read()
i=t.index("##### ",t.index("max_non_overlapping")-60) if False else t.rindex('\n##### ',0,t.index('max_non_overlapping'))
b=t[i:]; b=b[:b.index('===== end')]; th,an=b.split('===== answer =====\n'); th=th[th.index('We need to think'):]
head=s[:s.index('We need')] if 'We need' in s else ''; m=re.search(r'(<\|[^`]{0,120}?)```python',s[s.rfind('```python')-140:],re.S)
mid=s[:s.rfind('```python')]; mid=mid[mid.rfind('<|end|>') if '<|end|>' in mid else mid.rfind('<|'):]
print('middle:',repr(mid))
ids=tok.encode(head+th.rstrip('\n')+mid+an.rstrip('\n'),add_special_tokens=False).ids; print(len(ids),'words (suite counted 1413)')
d=run('wrong',[dict(id='wrong',prompt_ids=p,cont_ids=ids,gen=0,tf=len(ids))])
B=open(d+'/wrong.tf.bin','rb').read(); P,K=np.frombuffer(B,'<i4',2); I=np.frombuffer(B,'<i4',P*K,8).reshape(P,K); L=np.frombuffer(B,'<f4',P*K,8+4*P*K).reshape(P,K); S=np.frombuffer(B,'<f4',P,8+8*P*K)
off=[]
for k in range(P):
    w=np.where(I[k]==ids[k])[0]; gap=float(L[k][0]-L[k][w[0]]) if len(w) else 99.
    if gap>0: off.append((round(gap,3),k,tok.decode([ids[k]]),tok.decode([int(I[k][0])])))
off.sort(reverse=True); print(len(off),'not best; biggest:',off[:10])
a0=len(ids)-len(tok.encode(an.rstrip('\n'),add_special_tokens=False).ids)
for k in range(a0,P):
    if 'sorted' in tok.decode(ids[a0:k+1]) and 'last_end = None' not in tok.decode(ids[a0:k+1]) or L[k][0]-L[k][1]<1:
        print(k,repr(tok.decode([ids[k]])),[(tok.decode([int(I[k][j])]),round(float(np.exp(L[k][j]-S[k])*100),1)) for j in range(3)])
