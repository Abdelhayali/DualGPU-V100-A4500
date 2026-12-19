# prefill speed now: nc_prefill.py <port> N... -> prompt tokens / time to the first streamed token (fresh text each run, so no cache hit)
import json,sys,time,random,urllib.request
U=f'http://127.0.0.1:{sys.argv[1]}/v1/chat/completions'
W=['road','school','park','budget','river','city','plan','tax','bridge','vote','market','winter','garden','engine','letter']
for n in map(int,sys.argv[2:]):
    random.seed(time.time_ns())
    txt=f"Note {random.random()}: "+' '.join(random.choice(W) for _ in range(int(n*0.95)))+"\nIn one word: which word above is most common?"
    b={"messages":[{"role":"user","content":txt}],"max_tokens":8,"temperature":0,"stream":True,"stream_options":{"include_usage":True}}
    t0=time.time(); t1=None; use=None
    for line in urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=3600):
        line=line.decode('utf-8','ignore').strip()
        if not line.startswith('data:') or line.endswith('[DONE]'): continue
        d=json.loads(line[5:])
        if d.get('usage'): use=d['usage']
        ch=(d.get('choices') or [{}])[0].get('delta') or {}
        if t1 is None and (ch.get('content') or ch.get('reasoning_content') or ch.get('reasoning')): t1=time.time()
    pt=(use or {}).get('prompt_tokens') or 0
    print(f"{pt:>7} prompt tokens: first token after {t1-t0:6.1f} s -> {pt/(t1-t0):6.0f} tok/s",flush=True)
