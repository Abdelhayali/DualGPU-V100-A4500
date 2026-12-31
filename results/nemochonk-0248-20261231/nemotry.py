# nemotry.py <name> [--exe PATH] [--ctl DIR] [--read 1500,8000,30000] [--write N] [--reps 2] [--arg FLAG [VALUE] ;]... [ENV=val ...]
# Starts the Launcher's Nemo setup (both cards, 512K) on port 8931 with a changed engine or flags, measures reading and writing, stops it.
# Memory guard: free RAM under 2.5 GB stops the server at once.
import ctypes,hashlib,json,os,subprocess,sys,threading,time,urllib.request
R='D:/DualGPU/results/nemochonk-0248-20261231/'; SP='D:/DualGPU/results/nemochonk-speed-20261220/'
x=sys.argv[1:]; n=x.pop(0)
def take(k,d):
    if k in x: i=x.index(k); v=x[i+1]; del x[i:i+2]; return v
    return d
exe=take('--exe',''); ctl=take('--ctl',''); read=take('--read','1500,8000,30000').split(','); mx=take('--write','400'); reps=take('--reps','2')
drop=[d for d in take('--drop','').split(',') if d]; add=take('--add','').split()   # --add "--peer-pool --tmax 512"
gpu=take('--gpu',''); ctx=take('--ctx','')
dropenv=take('--dropenv','').split(',')
c=json.load(open('D:/DualGPU/configs/strata/nemochonk-gsq-iq3xxs-0241-exact-512k.json')); a=c['args']
for d in drop: i=a.index(d); del a[i:i+2]
c['args']=a+add; c['env'].update({k:v for k,_,v in (s.partition('=') for s in x if '=' in s)})
for e in dropenv: c['env'].pop(e,None)
if gpu: c['gpu']=[int(i) for i in gpu.split(',')]
if ctx: a[a.index('--ctx')+1]=ctx; c['args']=a+add
if exe: c['exe']=exe
if ctl: c['cwd']=ctl
c['log']=R+n+'.engine.log'
if os.path.exists(c['log']): os.remove(c['log'])
f=R+n+'.config.json'; json.dump(c,open(f,'w'),indent=1)
class MS(ctypes.Structure): _fields_=[("l",ctypes.c_ulong),("load",ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in "tabcdef"]
def free():
    m=MS(); m.l=ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.a/2**30
low=[free()]; f0=low[0]; done=False
p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',f,'--port','8931','--no-api-key','--host','127.0.0.1'],cwd=c['cwd'],stdout=open(R+n+'.server.log','w'),stderr=subprocess.STDOUT)
def kill(): subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True)
def guard():
    while not done:
        v=free(); low[0]=min(low[0],v)
        if v<2.5: print(n,f'RAM GUARD: {v:.1f} GB free, stopped',flush=True); kill(); return
        time.sleep(1)
threading.Thread(target=guard,daemon=True).start()
def cards(): return subprocess.run('nvidia-smi --query-gpu=name,memory.used --format=csv,noheader',capture_output=True,text=True).stdout.strip().replace('\n',' ; ')
out=open(R+n+'.speed.txt','w')
def say(s): print(n,s,flush=True); out.write(s+'\n'); out.flush()
try:
    ok=False; t0=time.time()
    while time.time()-t0<900 and p.poll() is None:
        time.sleep(3)
        try: ok=b'nemochonk' in urllib.request.urlopen('http://127.0.0.1:8931/v1/models',timeout=3).read()
        except Exception: pass
        if ok: break
    if not ok: say('FAILED: '+(open(c['log'],errors='ignore').read()[-1500:] if os.path.exists(c['log']) else open(R+n+'.server.log',errors='ignore').read()[-1500:])); sys.exit(1)
    say(f'loaded in {time.time()-t0:.0f} s | {cards()} | RAM taken {f0-free():.1f} GB, lowest free {low[0]:.1f} GB')
    for l in open(c['log'],errors='ignore'):
        if 'experts:' in l or 'tp2' in l: say(l.strip()[:330])
    def run(cmd):
        for l in subprocess.run([sys.executable,'-I']+cmd,capture_output=True,text=True).stdout.splitlines(): say(l.strip())
    run([SP+'nc_prefill.py','8931','1500'])   # warm-up, not counted
    run([SP+'nc_prefill.py','8931']+read)
    if mx!='0': run([SP+'nc_speed.py','8931',mx,'0',reps])
    b={"messages":[{"role":"user","content":"Write a Python function that merges overlapping intervals, with three tests."}],"max_tokens":300,"temperature":0}
    r=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8931/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=600))
    m=r['choices'][0]['message']; t=(m.get('reasoning_content') or '')+'|'+(m.get('content') or ''); open(R+n+'.answer.txt','w',encoding='utf-8').write(t)
    say(f"answer hash {hashlib.md5(t.encode()).hexdigest()[:10]} | {cards()} | lowest free RAM {low[0]:.1f} GB")
finally:
    done=True; kill(); time.sleep(4); say('stopped')
