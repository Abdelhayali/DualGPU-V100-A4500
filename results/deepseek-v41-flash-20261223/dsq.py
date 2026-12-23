# dsq.py <label> <config.json> [read]: start DeepSeek-V4.1-Flash through the Strata 0.2.39 server on port 8910, wait until it answers, then
# code 300 / reason 300 / prose 200 tokens at temperature 0, effort low; with "read": one fresh 8K-token prompt. Stops the server at the end.
# RAM guard: stops everything if less than 1.5 GB of RAM is available.
import json,os,subprocess,sys,threading,time,urllib.request
R='D:/DualGPU/results/deepseek-v41-flash-20261223/'; lab,cfgf=sys.argv[1],sys.argv[2]; c=json.load(open(cfgf))
if os.path.exists(c['log']): os.remove(c['log'])
env=dict(os.environ,CUDA_DEVICE_ORDER='PCI_BUS_ID',PYTHONIOENCODING='utf-8')
p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',cfgf,'--port','8910','--no-api-key','--host','127.0.0.1'],cwd=c['cwd'],env=env,stdout=open(R+f'{lab}.server.log','w'),stderr=subprocess.STDOUT)
def kill(): subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True)
def avail():
    o=subprocess.run(['powershell','-NoProfile','-Command','(Get-Counter "\\Memory\\Available MBytes").CounterSamples[0].CookedValue'],capture_output=True,text=True).stdout.strip()
    try: return float(o)/1024
    except Exception: return 99.0
stop=False; low=[99.0]
def guard():
    while not stop:
        a=avail(); low[0]=min(low[0],a)
        if a<1.5: print(f'RAM GUARD: {a:.1f} GB available, stopping',flush=True); kill(); os._exit(3)
        time.sleep(4)
threading.Thread(target=guard,daemon=True).start()
try:
    t0=time.time(); ok=False
    while time.time()-t0<2400:
        time.sleep(5)
        if p.poll() is not None: break
        try: ok=b'deepseek' in urllib.request.urlopen('http://127.0.0.1:8910/v1/models',timeout=3).read().lower()
        except Exception: pass
        if ok: break
    print(f'{lab}: ready={ok} after {time.time()-t0:.0f} s, RAM available {avail():.1f} GB',flush=True)
    if not ok: print(open(c['log'],errors='ignore').read()[-1500:] if os.path.exists(c['log']) else open(R+f'{lab}.server.log',errors='ignore').read()[-1500:]); sys.exit(1)
    print(subprocess.run('nvidia-smi --query-gpu=index,name,memory.used --format=csv,noheader',capture_output=True,text=True,shell=True).stdout.strip().replace('\n',' | '),flush=True)
    P=[("warm","Say hello in five words.",40),
       ("code","Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests.",300),
       ("reason","A list starts as [3, 8, 1, 9, 4, 7]. Apply 20 steps: on odd steps move the first element to the end, on even steps swap the first two elements. Show the list after every step, then give the final list.",300),
       ("prose","Write a detailed 600-word story about a lighthouse keeper who finds a message in a bottle.",200),
       ("code2","Write a Python class for an LRU cache with a time-to-live per entry, with tests.",300)]
    if 'read' in sys.argv[3:]:
        src=open('D:/DualGPU/tools/eval/run_eval.py',encoding='utf-8').read()[:26000]
        P.append(("read",f"Run {time.time()}\n"+src+"\n\nIn one sentence: what does this file do?",80))
    if 'x3' in sys.argv[3:]: P=P+[(k+'-2',q,mx) for k,q,mx in P[1:5]]+[(k+'-3',q,mx) for k,q,mx in P[1:5]]
    for k,q,mx in P:
        b={"model":c['model_name'],"messages":[{"role":"user","content":q}],"max_tokens":mx,"temperature":0,"reasoning_effort":"low"}
        t=time.time()
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8910/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=3600))
        except Exception as e: print(k,'FAILED',repr(e)[:200],flush=True); continue
        tm=r.get('timings') or {}; m=r['choices'][0]['message']; txt=(m.get('content') or '') or (m.get('reasoning_content') or '')
        print(f"{lab} {k}: {tm.get('predicted_n')} tokens {tm.get('predicted_per_second',0):.1f} tok/s | prompt {tm.get('prompt_n')} tokens {tm.get('prompt_per_second',0):.0f} tok/s | {time.time()-t:.0f} s | RAM avail {avail():.1f} GB | {txt[:70]!r}",flush=True)
    print(f'{lab}: lowest RAM available {low[0]:.1f} GB',flush=True)
finally:
    stop=True; kill(); time.sleep(5)
