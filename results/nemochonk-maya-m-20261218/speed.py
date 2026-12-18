import json,time,urllib.request,sys
U='http://127.0.0.1:8900/v1/chat/completions'
def ask(msgs,mx,effort='high'):
    b={"model":"x","messages":msgs,"max_tokens":mx,"stream":False,"reasoning_effort":effort}
    t=time.time(); r=json.load(urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=3600)); dt=time.time()-t
    return r,dt
tests=[("code","Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests."),
       ("prose","Write a detailed 600-word story about a lighthouse keeper who finds a message in a bottle.")]
out=[]
for rep in (1,2):
    for name,p in tests:
        r,dt=ask([{"role":"user","content":p}],2000)
        u=r.get('usage',{}); tm=r.get('timings',{})
        row={"test":name,"rep":rep,"wall_s":round(dt,1),"usage":u,"timings":tm}
        print(json.dumps(row)); out.append(row)
# 8K prompt reading
long=("The quick brown fox jumps over the lazy dog while the committee debates the annual budget in detail. "*420)
r,dt=ask([{"role":"user","content":long+"\nHow many times does the word fox appear, roughly? Answer in one line."}],64,'low')
row={"test":"read8k","wall_s":round(dt,1),"usage":r.get('usage'),"timings":r.get('timings')}
print(json.dumps(row)); out.append(row)
json.dump(out,open('speed.json','w'),indent=1)
