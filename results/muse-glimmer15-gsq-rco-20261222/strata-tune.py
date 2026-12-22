# strata-tune.py: serve each variant of configs/strata/test-muse15-glimmer-<card>-128k.json on port 8910, run strata-speed.py, stop it (its own process tree only)
import json,subprocess,sys,time,urllib.request
R='D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222/'; C='D:/DualGPU/configs/strata/test-muse15-glimmer-%s-128k.json'
V={'a4500-suffix':('a4500',{'GLIMMER_SUFFIX':'1'},None),'a4500-fp16':('a4500',{},'fp16'),'a4500-tree-fp16':('a4500',{'GLIMMER_DFLASH_TREE':'1'},'fp16'),
   'v100':('v100',{},None),'v100-suffix':('v100',{'GLIMMER_SUFFIX':'1'},None)}
for v in sys.argv[1:]:
    card,env,kv=V[v]; c=json.load(open(C%card)); c['env']=env; c['log']=f'D:/DualGPU/results/logs/muse15-glimmer-{v}.log'
    if kv: c['args'][c['args'].index('--kv')+1]=kv
    f=R+f'strata-{v}.json'; json.dump(c,open(f,'w'),indent=1)
    p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',f,'--port','8910','--no-api-key','--host','127.0.0.1'],cwd=c['cwd'],stdout=open(R+f'strata-{v}.server.log','w'),stderr=subprocess.STDOUT)
    ok=False
    for i in range(80):
        time.sleep(3)
        if p.poll() is not None: break
        try: ok=b'muse' in urllib.request.urlopen('http://127.0.0.1:8910/v1/models',timeout=3).read()
        except Exception: pass
        if ok: break
    print('==',v,'ready' if ok else 'FAILED',flush=True)
    print(subprocess.run('nvidia-smi --query-gpu=name,memory.used --format=csv,noheader',capture_output=True,text=True).stdout,flush=True)
    if ok: subprocess.run([sys.executable,'-X','utf8',R+'strata-speed.py','8910',v])
    subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True); time.sleep(5)
