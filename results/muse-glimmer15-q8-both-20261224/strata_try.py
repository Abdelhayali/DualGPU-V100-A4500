# strata_try.py <name> [--base RUN.json] [--exe PATH] [--port 8931] [--lens 1,16,64,128,190] [--smi 0,1] [--max 300] [--live SCRIPT.py] [--effort low]
#               [--arg FLAG VALUE]... [--drop FLAG]... [--no-measure] [ENV=val ...]
# Starts a Strata setup on a test port from one of the Launcher's run files with changed switches, measures it with
# ctxspeed_live.py (writing and reading speed by conversation length) and stops it. --arg replaces the value of a switch
# or adds it; --drop removes a switch and its value. The Launcher's own model must be unloaded first: one model at a time.
import json,os,subprocess,sys,time,urllib.request
R=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'
x=sys.argv[1:]; n=x.pop(0)
def take(k,d):
    if k in x: i=x.index(k); v=x[i+1]; del x[i:i+2]; return v
    return d
base=take('--base','D:/Launcher/run/muse15-int4-draftv100-0241-exact-1m.json'); exe=take('--exe','')
LIVE=take('--live','D:/DualGPU/results/a4500-long-conversation-20261224/ctxspeed_live.py')   # the measuring script (same options)
port=take('--port','8931'); lens=take('--lens','1,16,64,128,190'); smi=take('--smi','0,1'); mx=take('--max','300')
eff=take('--effort','')
measure='--no-measure' not in x
if not measure: x.remove('--no-measure')
c=json.load(open(base,encoding='utf-8')); a=list(c['args'])
while '--arg' in x:
    i=x.index('--arg'); f,v=x[i+1],x[i+2]; del x[i:i+3]
    if f in a: a[a.index(f)+1]=v
    else: a+=[f,v]
while '--drop' in x:
    i=x.index('--drop'); f=x[i+1]; del x[i:i+2]
    if f in a: j=a.index(f); del a[j:j+2]
env={k:v for k,_,v in (s.partition('=') for s in x if '=' in s)}
c['args']=a; c['log']=R+n+'.engine.log'; c['env']=dict(c.get('env') or {},**env)
if exe: c['exe']=exe
if os.path.exists(c['log']): os.remove(c['log'])
f=R+n+'.config.json'; json.dump(c,open(f,'w'),indent=1)
p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',f,'--port',port,'--no-api-key','--host','127.0.0.1'],
                   cwd=c['cwd'],stdout=open(R+n+'.server.log','w'),stderr=subprocess.STDOUT)
fam=str(c.get('model_name') or 'muse').split('-')[0].encode()   # the model family the server must list when it is ready
def q(s): return subprocess.run('nvidia-smi --query-gpu=%s --format=csv,noheader,nounits'%s,capture_output=True,text=True).stdout.strip().replace('\n',' ; ')
def engine_lines(words):
    if os.path.exists(c['log']):
        for l in open(c['log'],errors='ignore'):
            if any(w in l for w in words): print(n,'engine:',l.strip()[:420],flush=True)
try:
    ok=False; t0=time.time()
    for i in range(240):
        time.sleep(3)
        if p.poll() is not None: break
        try: ok=fam in urllib.request.urlopen('http://127.0.0.1:'+port+'/v1/models',timeout=3).read()
        except Exception: pass
        if ok: break
    if not ok:
        print(n,'FAILED to start',open(c['log'],errors='ignore').read()[-1500:] if os.path.exists(c['log']) else '',flush=True); sys.exit(1)
    print(f"{n}: loaded in {time.time()-t0:.0f} s | cards (index, MiB used): {q('index,memory.used')} | env {c['env']}",flush=True)
    engine_lines(['ready:','split','device 0','device 1','GPU0','GPU1','layers'])
    if measure:
        subprocess.run([sys.executable,LIVE,n,'--url','http://127.0.0.1:'+port,'--lens',lens,'--gpu',smi,'--max',mx,'--save',R.rstrip('/'),'--model',str(c.get('model_name') or 'muse-glimmer-1.5')]+(['--effort',eff] if eff else []))
        engine_lines(['adapt_k','cond_loop'])
        print(n,'cards after (index, MiB used):',q('index,memory.used'),flush=True)
    else:
        print(n,'READY on port',port,flush=True)
        while p.poll() is None and not os.path.exists(R+n+'.stop'): time.sleep(2)
finally:
    subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True); time.sleep(5)
    print(n,'stopped',flush=True)
