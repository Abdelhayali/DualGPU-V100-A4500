# strata-0238.py <variant> ...: official Strata 0.2.38 (strata-glimmer 0.1.90), port 8910: serve, strata-speed.py, stop (own process tree only)
import json,subprocess,sys,time,urllib.request
K='D:/DualGPU/kernel/dl-strata-0238/'; G='D:/DualGPU/models/muse-glimmer-1.5/gsq-rco/'; R='D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222/'
V={'a4500-128k':([1],131072,[]),'a4500-300k':([1],307200,[]),'a4500-1m':([1],1048576,[]),'a4500-128k-q8':([1],131072,['--kv','q8_0']),'a4500-128k-k8':([1],131072,['--draft-k','8']),
   'v100-128k':([0],131072,[]),'v100-128k-k8':([0],131072,['--draft-k','8']),'v100-128k-nodraft':([0],131072,['--nodraft']),'v100-128k-notc':([0],131072,['--no-tc16']),'both-1m':([1,0],1048576,['--gpus','2'])}
for v in sys.argv[1:]:
    gpu,ctx,x=V[v]; a=['--model',G+'Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf','--draft',G+'dflash-Muse-Glimmer-1.5-30B-Q4_K.gguf','--ctx',str(ctx),'--parallel','1']+([] if '--kv' in x else ['--kv','auto'])+x
    if '--nodraft' in a: a.remove('--nodraft'); i=a.index('--draft'); del a[i:i+2]
    c={'exe':K+'ex/strata-glimmer.exe','args':a,'cwd':K+'control','tokenizer':G+'tokenizer','model_name':'muse-glimmer-1.5','log':f'D:/DualGPU/results/logs/muse15-0238-{v}.log','gpu':gpu,'cuda':12,'arch':'muse-glimmer','answer_room':False}
    f=R+f'strata-0238-{v}.json'; json.dump(c,open(f,'w'),indent=1)
    p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',f,'--port','8910','--no-api-key','--host','127.0.0.1'],cwd=c['cwd'],stdout=open(R+f'strata-0238-{v}.server.log','w'),stderr=subprocess.STDOUT)
    ok=False
    for i in range(80):
        time.sleep(3)
        if p.poll() is not None: break
        try: ok=b'muse' in urllib.request.urlopen('http://127.0.0.1:8910/v1/models',timeout=3).read()
        except Exception: pass
        if ok: break
    print('==',v,'ready' if ok else 'FAILED',flush=True)
    if ok: subprocess.run([sys.executable,'-X','utf8',R+'strata-speed.py','8910',v])
    print(subprocess.run('nvidia-smi --query-gpu=name,memory.used --format=csv,noheader',capture_output=True,text=True).stdout,flush=True)
    subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True); time.sleep(5)
