# NemoChonk speed over the OpenAI stream: nc_speed.py <port> [max_tokens] [temperature=0] [reps=2] -> tok/s per prompt (first token to last)
import json,sys,time,urllib.request
U=f'http://127.0.0.1:{sys.argv[1]}/v1/chat/completions'; mx=int(sys.argv[2]) if len(sys.argv)>2 else 400; TEMP=float(sys.argv[3]) if len(sys.argv)>3 else 0.0; REPS=int(sys.argv[4]) if len(sys.argv)>4 else 2
P=[("code","Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests."),
   ("prose","Write a detailed 600-word story about a lighthouse keeper who finds a message in a bottle."),
   ("reason","A list starts as [3, 8, 1, 9, 4, 7]. Apply 20 steps: on odd steps move the first element to the end, on even steps swap the first two elements. Show the list after every step, then give the final list."),
   ("short","In one word: what is the capital of France?")]
for rep in range(1,REPS+1):
    for n,c in P:
        b={"messages":[{"role":"user","content":c}],"max_tokens":mx,"temperature":TEMP,"top_p":0.95,"stream":True,"stream_options":{"include_usage":True}}
        r=urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=1800)
        t0=time.time(); t1=None; n_out=0; use=None
        for line in r:
            line=line.decode('utf-8','ignore').strip()
            if not line.startswith('data:') or line.endswith('[DONE]'): continue
            d=json.loads(line[5:])
            if d.get('usage'): use=d['usage']
            ch=(d.get('choices') or [{}])[0].get('delta') or {}
            if ch.get('content') or ch.get('reasoning_content') or ch.get('reasoning'):
                if t1 is None: t1=time.time()
                t2=time.time()
        tok=(use or {}).get('completion_tokens') or 0
        print(f"{n} {rep}: {tok/(t2-t1):.1f} tok/s ({tok} tokens, first token after {t1-t0:.1f}s)",flush=True)
