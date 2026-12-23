# copytest.py <label> <n> [ENV=val ...]: V100, exact unless GLIMMER_MARGIN is given; asks for one sentence n times (a wanted repetition) and counts the lines
import json,subprocess,sys,time,urllib.request,os
R='D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222/'; lab=sys.argv[1]; n=int(sys.argv[2]); env={k:v for k,_,v in (a.partition('=') for a in sys.argv[3:])}
c=json.load(open(R+'strata-hard-v100-512k-margin3rep.json')); c['env']={'GLIMMER_VISION_DEVICE':'1','GLIMMER_LOOP_LOG':'1',**env}; c['log']=f'D:/DualGPU/results/logs/copy-{lab}.log'
if os.path.exists(c['log']): os.remove(c['log'])
f=R+f'copy-{lab}.cfg.json'; json.dump(c,open(f,'w'),indent=1)
p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',f,'--port','8910','--no-api-key','--host','127.0.0.1'],cwd=c['cwd'],stdout=open(R+f'copy-{lab}.server.log','w'),stderr=subprocess.STDOUT)
try:
    for i in range(80):
        time.sleep(3)
        try:
            if b'muse' in urllib.request.urlopen('http://127.0.0.1:8910/v1/models',timeout=3).read(): break
        except Exception: pass
    S="The quick brown fox jumps over the lazy dog near the old stone bridge."
    for eff in ('low','xhigh'):
        b={"messages":[{"role":"user","content":f"Repeat this sentence exactly {n} times, one per line: {S}"}],"max_tokens":n*20+3000,"temperature":0,"reasoning_effort":eff}
        d=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8910/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=3600))
        m=d['choices'][0]['message']; rp=m.get('content') or ''; t=d['timings']
        L=[l.strip() for l in rp.split('\n') if l.strip()]
        print(f"{lab} n={n} effort {eff}: {sum(1 for l in L if l==S)} exact lines of {len(L)}, finish {d['choices'][0]['finish_reason']}, {t['predicted_n']} tokens, {t['predicted_per_second']:.0f} tok/s",flush=True)
finally:
    subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True); time.sleep(4)
