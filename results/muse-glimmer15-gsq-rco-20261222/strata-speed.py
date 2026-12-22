# strata-speed.py <port> <label>: the speed.py prompts through the Strata server; speeds from the server's timings, else timed from the stream
import json,sys,time,urllib.request,re
src=open(__file__.replace('strata-speed.py','speed.py'),encoding='utf-8').read()
g={}; exec(src[src.index('P=['):src.index('for rep in')],{'time':time,'open':open},g); P=g['P']
U=f'http://127.0.0.1:{sys.argv[1]}/v1/chat/completions'
for rep in (1,2):
    for n,c,e,mx in P:
        if n=="read" and rep==2: continue
        b={"model":"muse-glimmer-1.5","messages":[{"role":"user","content":c}],"max_tokens":mx,"temperature":0,"reasoning_effort":e,"stream":True,"stream_options":{"include_usage":True}}
        t0=time.time(); f=l=None; u={}; tm={}; txt=''
        for line in urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=1800):
            if not line.startswith(b'data: {'): continue
            d=json.loads(line[6:]); u=d.get('usage') or u; tm=d.get('timings') or tm
            for ch in d.get('choices',[]):
                x=ch['delta']; s=(x.get('content') or '')+(x.get('reasoning_content') or x.get('reasoning') or '')
                if s: l=time.time(); f=f or l; txt+=s
        k=u.get('completion_tokens',0); w=(k-1)/(l-f) if l and l>f else 0
        print(f"{sys.argv[2]} {n} {rep}: write {w:.1f} tok/s by clock ({k} tok), first text {f-t0:.2f}s for {u.get('prompt_tokens')} tok | server {json.dumps({a:round(b,1) if isinstance(b,float) else b for a,b in tm.items()})} | {txt[-70:]!r}",flush=True)
