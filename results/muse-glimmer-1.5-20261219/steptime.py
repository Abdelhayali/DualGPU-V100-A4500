# step time of the drafter loop: steptime.py <port> <server log>  -> tok/s, mean accepted len, ms per step for 3 prompts (temperature 0)
import json,sys,re,urllib.request
U=f'http://127.0.0.1:{sys.argv[1]}/v1/chat/completions'
P=[("code","Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests.","low",500),
   ("prose","Write a detailed 600-word story about a lighthouse keeper who finds a message in a bottle.","low",600),
   ("reason","A list starts as [3, 8, 1, 9, 4, 7]. Apply 20 steps: on odd steps move the first element to the end, on even steps swap the first two elements. Show the list after every step, then give the final list.","xhigh",1500),
   ("copy","Repeat this sentence exactly 25 times, one per line: The quick brown fox jumps over the lazy dog near the old stone bridge.","low",700)]
for n,c,e,mx in P:
    b={"messages":[{"role":"user","content":c}],"max_tokens":mx,"temperature":0,"reasoning_effort":e}
    r=json.load(urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=1800))
    t=r['timings']; tps=t['predicted_per_second']
    m=re.findall(r"mean len =\s*([\d.]+)",open(sys.argv[2],errors='ignore').read()); ml=float(m[-1]) if m else 1.0
    print(f"{n}: {tps:.1f} tok/s, len {ml:.2f}, {1000*ml/tps:.1f} ms/step",flush=True)
