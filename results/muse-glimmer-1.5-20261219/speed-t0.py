import json,time,urllib.request,sys
U='http://127.0.0.1:8910/v1/chat/completions'
def ask(c,mx):
    b={"messages":[{"role":"user","content":c}],"max_tokens":mx,"temperature":0}
    t=time.time(); r=json.load(urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=1800)); return r,time.time()-t
T=[("code","Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests.",1500),
   ("prose","Write a detailed 600-word story about a lighthouse keeper who finds a message in a bottle.",1500),
   ("read1.5k",("The committee debates the annual budget for roads, schools and parks in great detail. "*90)+"\nIn one word: what does the committee debate?",64)]
out=[]
for rep in (1,2):
    for n,c,mx in T:
        r,dt=ask(c,mx); tm=r.get('timings',{}); m=r['choices'][0]['message']
        row={"test":n,"rep":rep,"wall":round(dt,1),"prompt_n":tm.get('prompt_n'),"prompt_tps":round(tm.get('prompt_per_second',0),1),"gen_n":tm.get('predicted_n'),"gen_tps":round(tm.get('predicted_per_second',0),1),"answer":(m.get('content') or '')[:300],"reasoning_len":len(m.get('reasoning_content') or '')}
        print(json.dumps(row)); out.append(row)
json.dump(out,open(sys.argv[1],'w'),indent=1)
