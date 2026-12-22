# loop.py <label> <strata config json> <max_tokens> [question name]: ask one hard-suite coding question exactly as the suite does (thinking on,
# xhigh, temperature 0) with a token limit, save the whole answer (reasoning + reply) and show where the reasoning starts to repeat
import collections,json,re,subprocess,sys,time,urllib.request
sys.path.insert(0,'D:/DualGPU/tools/eval')
import tasks_hard as H
R='D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222/'
lab,cfg,mx=sys.argv[1],sys.argv[2],int(sys.argv[3]); name=sys.argv[4] if len(sys.argv)>4 else 'roman_parse'
prompt=[p for n,p,t in H.CODING if n==name][0]+" Reply with only the Python code in one ```python block (no tests, no explanation)."
c=json.load(open(cfg))
p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',cfg,'--port','8910','--no-api-key','--host','127.0.0.1'],cwd=c['cwd'],stdout=open(R+f'loop-{lab}.server.log','w'),stderr=subprocess.STDOUT)
try:
    for i in range(80):
        time.sleep(3)
        try:
            if b'muse' in urllib.request.urlopen('http://127.0.0.1:8910/v1/models',timeout=3).read(): break
        except Exception: pass
    b={"messages":[{"role":"user","content":prompt}],"max_tokens":mx,"temperature":0,"chat_template_kwargs":{},"reasoning_effort":"xhigh"}
    t=time.time(); d=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8910/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=7200)); dt=time.time()-t
    json.dump(d,open(R+f'loop-{lab}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    m=d['choices'][0]['message']; rs=m.get('reasoning_content') or ''; rp=m.get('content') or ''; tm=d.get('timings') or {}
    print(f"{lab}: finish {d['choices'][0].get('finish_reason')}, {tm.get('predicted_n')} tokens in {dt:.0f} s ({tm.get('predicted_per_second',0):.0f} tok/s), reasoning {len(rs)} chars, reply {len(rp)} chars, drafts accepted {tm.get('draft_n_accepted')}")
    lines=[l.strip() for l in rs.split('\n') if len(l.strip())>25]
    cnt=collections.Counter(lines).most_common(4)
    print('most repeated reasoning lines:'); [print(f'  x{n}: {l[:150]}') for l,n in cnt]
    # where does the text start to repeat itself? first position whose next 200 chars occurred before
    first=None
    for i in range(400,len(rs)-200,50):
        if rs.find(rs[i:i+200])<i: first=i; break
    print('first 200-char block that already occurred earlier starts at char', first, 'of', len(rs))
    print('--- start:', rs[:500].replace('\n',' | '))
    if first: print('--- around the first repeat:', rs[max(0,first-300):first+400].replace('\n',' | '))
    print('--- end:', rs[-500:].replace('\n',' | '))
    print('--- reply:', rp[:600])
finally:
    subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True); time.sleep(4)
