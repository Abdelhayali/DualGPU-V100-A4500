# prefill speed: prompt of about N tokens (unique text so no cache hit), 16 tokens out, reasoning low. prefill.py <port> <out.json> N...
import json,sys,urllib.request,random
U=f'http://127.0.0.1:{sys.argv[1]}/v1/chat/completions'; out=[]
for n in map(int,sys.argv[3:]):
    random.seed(n+int(__import__("time").time())); words=[random.choice(['road','school','park','budget','river','city','plan','tax','bridge','vote']) for _ in range(int(n*0.95))]
    txt=f"Note {random.random()}: "+' '.join(words)+"\nIn one word: what is the most common word above?"
    b={"messages":[{"role":"user","content":txt}],"max_tokens":16,"reasoning_effort":"low"}
    r=json.load(urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=3600))
    t=r['timings']; out.append({"prompt_n":t['prompt_n'],"prompt_tps":round(t['prompt_per_second'],1),"prompt_s":round(t['prompt_ms']/1000,1)}); print(out[-1],flush=True)
json.dump(out,open(sys.argv[2],'w'),indent=1)
