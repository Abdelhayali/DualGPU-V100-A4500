# roundlen.py <K> [--port 8931] [--lens 1,16,64,128,190,240] [--name kK] [ENV=val ...]
# Round length test on the A4500: starts the Launcher's default Muse preset (same engine, files and switches, read from the
# Launcher's run file) with --draft-k K (proposals checked per round: 4, 7, 8 or 15; 15 is the default) on a test port,
# measures it with ctxspeed_live.py from results/a4500-long-conversation-20261224, and stops it.
# The Launcher's own model must be unloaded first: one model at a time.
import json,os,subprocess,sys,time,urllib.request
R='D:/DualGPU/results/a4500-round-length-20261224/'; BASE='D:/Launcher/run/muse15-int4-a4500-0241-exact-300k.json'
LIVE='D:/DualGPU/results/a4500-long-conversation-20261224/ctxspeed_live.py'
x=sys.argv[1:]; K=x.pop(0)
def take(k,d):
    if k in x: i=x.index(k); v=x[i+1]; del x[i:i+2]; return v
    return d
port=take('--port','8931'); lens=take('--lens','1,16,64,128,190,240'); n=take('--name','k'+K)
env={k:v for k,_,v in (a.partition('=') for a in x if '=' in a)}
c=json.load(open(BASE,encoding='utf-8'))
if K!='15': c['args']=c['args']+['--draft-k',K]
c['log']=R+n+'.engine.log'; c['env']=dict(c.get('env') or {},**env)
if os.path.exists(c['log']): os.remove(c['log'])
f=R+n+'.config.json'; json.dump(c,open(f,'w'),indent=1)
p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',f,'--port',port,'--no-api-key','--host','127.0.0.1'],
                   cwd=c['cwd'],stdout=open(R+n+'.server.log','w'),stderr=subprocess.STDOUT)
def engine_lines(words):
    if os.path.exists(c['log']):
        for l in open(c['log'],errors='ignore'):
            if any(w in l for w in words): print(n,'engine:',l.strip()[:300],flush=True)
try:
    ok=False; t0=time.time()
    for i in range(100):
        time.sleep(3)
        if p.poll() is not None: break
        try: ok=b'muse' in urllib.request.urlopen('http://127.0.0.1:'+port+'/v1/models',timeout=3).read()
        except Exception: pass
        if ok: break
    if not ok:
        print(n,'FAILED to start',open(c['log'],errors='ignore').read()[-800:] if os.path.exists(c['log']) else '',flush=True); sys.exit(1)
    print(f"{n}: loaded in {time.time()-t0:.0f} s, --draft-k {K}, env {c['env']}",flush=True)
    engine_lines(['ready:'])
    subprocess.run([sys.executable,LIVE,n,'--url','http://127.0.0.1:'+port,'--lens',lens,'--gpu','1','--save',R.rstrip('/')])
    engine_lines(['cond_loop'])
finally:
    subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True); time.sleep(5)
    print(n,'stopped',flush=True)
