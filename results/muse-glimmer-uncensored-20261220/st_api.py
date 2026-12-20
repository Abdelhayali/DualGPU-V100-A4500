# steptime.py prompts, mean accepted length from the launcher log: st_api.py <label> [temperature=0] [reps=1] -> appends the average to speed.jsonl
import json,sys,re,urllib.request
U='http://127.0.0.1:8899/v1/chat/completions'
P=[("code","Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests.","low",500),
   ("prose","Write a detailed 600-word story about a lighthouse keeper who finds a message in a bottle.","low",600),
   ("reason","A list starts as [3, 8, 1, 9, 4, 7]. Apply 20 steps: on odd steps move the first element to the end, on even steps swap the first two elements. Show the list after every step, then give the final list.","xhigh",1500),
   ("copy","Repeat this sentence exactly 25 times, one per line: The quick brown fox jumps over the lazy dog near the old stone bridge.","low",700)]
def mean_len():
    log=json.load(urllib.request.urlopen('http://127.0.0.1:7860/api/status'))['log']
    m=re.findall(r"mean acc len =\s*([\d.]+)","\n".join(log)); return float(m[-1]) if m else 1.0
T=float(sys.argv[2]) if len(sys.argv)>2 else 0.0; R=int(sys.argv[3]) if len(sys.argv)>3 else 1
out={"label":sys.argv[1],"temperature":T,"reps":R}
for n,c,e,mx in P:
    v=[]
    for i in range(R):
        b={"messages":[{"role":"user","content":c}],"max_tokens":mx,"temperature":T,"reasoning_effort":e}
        if T>0: b["top_p"]=0.95; b["top_k"]=64
        r=json.load(urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=1800))
        t=r['timings']; v.append(t['predicted_per_second'])
    tps=sum(v)/len(v); ml=mean_len()
    out[n]=round(tps,1); out[n+"_len"]=ml
    print(f"{sys.argv[1]} {n}: {tps:.1f} tok/s, mean len {ml:.2f}, {t['predicted_n']} tokens",flush=True)
open('speed.jsonl','a').write(json.dumps(out)+"\n")
