import json,time,urllib.request
U='http://127.0.0.1:8900/v1/chat/completions'
def ask(c,mx=None):
    b={"messages":[{"role":"user","content":c}]}
    if mx: b["max_tokens"]=mx
    t=time.time(); r=json.load(urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=3600)); return r,time.time()-t
out=[]
T=[("code","Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests."),
   ("prose","Write a detailed 600-word story about a lighthouse keeper who finds a message in a bottle.")]
for n,c in T:
    r,dt=ask(c); tm=r['timings']; m=r['choices'][0]['message']
    row={"test":n,"finish":r['choices'][0]['finish_reason'],"gen_n":tm['predicted_n'],"gen_tps":round(tm['predicted_per_second'],1),"wall":round(dt,1),"reasoning_chars":len(m.get('reasoning_content') or ''),"content_chars":len(m.get('content') or '')}
    open(f'long-{n}.txt','w',encoding='utf-8').write((m.get('reasoning_content') or '')+'\n=====\n'+(m.get('content') or ''))
    print(json.dumps(row)); out.append(row)
# long prompt: needle in 30K tokens
fill="The committee debates the annual budget for roads, schools and parks in great detail. "
doc=fill*800+"The secret code word is PELICAN-47. "+fill*800
r,dt=ask(doc+"\nWhat is the secret code word? Answer with the code word only.",3000); tm=r['timings']; m=r['choices'][0]['message']
row={"test":"needle-30k","prompt_n":tm['prompt_n'],"prompt_tps":round(tm['prompt_per_second'],1),"gen_tps":round(tm['predicted_per_second'],1),"answer":(m.get('content') or '')[-200:],"correct":"PELICAN-47" in (m.get('content') or '')}
print(json.dumps(row)); out.append(row)
json.dump(out,open('long.json','w'),indent=1)
