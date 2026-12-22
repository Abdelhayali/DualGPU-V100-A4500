# speed.py <port> <label>: the four steptime.py prompts of results/muse-glimmer-1.5-20261219 (temperature 0) twice + one 16K-token code read
import json,sys,glob,time,urllib.request
U=f'http://127.0.0.1:{sys.argv[1]}/v1/chat/completions'
P=[("code","Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests.","low",500),
   ("prose","Write a detailed 600-word story about a lighthouse keeper who finds a message in a bottle.","low",600),
   ("reason","A list starts as [3, 8, 1, 9, 4, 7]. Apply 20 steps: on odd steps move the first element to the end, on even steps swap the first two elements. Show the list after every step, then give the final list.","xhigh",1500),
   ("copy","Repeat this sentence exactly 25 times, one per line: The quick brown fox jumps over the lazy dog near the old stone bridge.","low",700)]
src=open('D:/Launcher/service/gui/launcher.py',encoding='utf-8').read()[:60000]
P.append(("read","Run "+str(time.time())+"\n"+src+"\n\nIn one sentence: what does this file do?","low",200))
for rep in (1,2):
    for n,c,e,mx in P:
        if n=="read" and rep==2: continue
        b={"messages":[{"role":"user","content":c}],"max_tokens":mx,"temperature":0,"reasoning_effort":e}
        r=json.load(urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=1800)); t=r['timings']
        acc=f", drafted {t['draft_n']} accepted {t['draft_n_accepted']}" if t.get('draft_n') else ""
        print(f"{sys.argv[2]} {n} {rep}: write {t['predicted_per_second']:.1f} tok/s ({t['predicted_n']} tok), read {t['prompt_per_second']:.0f} tok/s ({t['prompt_n']} tok){acc}",flush=True)
