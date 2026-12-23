# widecopy.py <label> [ENV=val ...]: V100 512K; asks the model to print a ~1,500-token source excerpt from the prompt unchanged (a file rewrite, the copy-style work of an edit)
import json,subprocess,sys,time,urllib.request,os
R='D:/DualGPU/results/muse-glimmer15-gsq-rco-20261222/'; lab=sys.argv[1]; env={k:v for k,_,v in (a.partition('=') for a in sys.argv[2:])}
c=json.load(open(R+'strata-hard-v100-512k-margin3rep.json')); c['env']={'GLIMMER_VISION_DEVICE':'1',**env}; c['log']=f'D:/DualGPU/results/logs/wide-{lab}.log'
if os.path.exists(c['log']): os.remove(c['log'])
f=R+f'wide-{lab}.cfg.json'; json.dump(c,open(f,'w'),indent=1)
p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',f,'--port','8910','--no-api-key','--host','127.0.0.1'],cwd=c['cwd'],stdout=open(R+f'wide-{lab}.server.log','w'),stderr=subprocess.STDOUT)
try:
    for i in range(80):
        time.sleep(3)
        try:
            if b'muse' in urllib.request.urlopen('http://127.0.0.1:8910/v1/models',timeout=3).read(): break
        except Exception: pass
    src=open('D:/DualGPU/tools/eval/run_eval.py',encoding='utf-8').read()[:5200]
    for q,name in ((f"Print this file again exactly, unchanged, in one code block and nothing else:\n\n```python\n{src}\n```","copy file"),
                   (f"In this file rename every use of the name `json` module alias... no: just change the first comment line to '# edited' and print the whole file again in one code block, nothing else:\n\n```python\n{src}\n```","edit file")):
        b={"messages":[{"role":"user","content":q}],"max_tokens":2600,"temperature":0,"reasoning_effort":"low"}
        d=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8910/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=3600))
        m=d['choices'][0]['message']; rp=m.get('content') or ''; t=d['timings']; rounds=t['predicted_n']-(t.get('draft_n_accepted') or 0)
        same=sum(1 for l in src.split('\n') if l in rp)
        print(f"{lab} {name}: {t['predicted_n']} tokens, {t['predicted_per_second']:.0f} tok/s, {t['predicted_ms']/max(rounds,1):.0f} ms/round, {t['predicted_n']/max(rounds,1):.1f} tok/round, {same}/{len(src.split(chr(10)))} source lines present, finish {d['choices'][0]['finish_reason']}",flush=True)
finally:
    subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True); time.sleep(4)
