# loopcheck.py: the first suite question (calc) with the publisher's sampling settings, 3 seeds, at most 12,000 tokens each
import sys,json,re,urllib.request as u
sys.path.insert(0,'D:/DualGPU/tools/eval')
src=open('D:/DualGPU/tools/eval/tasks_hard.py',encoding='utf8').read()
import tasks_hard as T
q=None
for v in vars(T).values():
    if isinstance(v,(list,tuple)):
        for x in v:
            if isinstance(x,(list,tuple)) and x and x[0]=='calc':q=x[1]
live=open('D:/DualGPU/results/agnes-3.1-flash-20261231/loop-check/temp0-q1-loop.live.txt',encoding='utf8').read()
print('question chars',len(q))
for s in(1,2,3):
    b={'messages':[{'role':'user','content':q}],'max_tokens':12000,'temperature':1.0,'top_p':0.95,'top_k':20,'min_p':0,'seed':s,'reasoning_effort':'xhigh'}
    r=json.loads(u.urlopen(u.Request('http://127.0.0.1:8920/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=900).read())
    c=r['choices'][0];m=c['message'];code=m.get('content') or ''
    t=r['timings'];ok=''
    g=re.search(r'```(?:python)?\n(.*?)```',code,re.S)
    if g:
        ns={}
        try:
            exec(g.group(1),ns);f=ns['evaluate'];ok=[f('3+4*2')==11,f('(3+4)*2')==14,f('3/4/2')==0.375,f('10-4-3')==3]
        except Exception as e:ok=repr(e)
    print('seed',s,c['finish_reason'],t['predicted_n'],'tokens %.1f tok/s'%t['predicted_per_second'],'checks',ok,flush=True)
    open(f'D:/DualGPU/results/agnes-3.1-flash-20261231/loop-check/temp1-seed{s}.txt','w',encoding='utf8').write((m.get('reasoning_content') or '')+'\n=====\n'+code)
