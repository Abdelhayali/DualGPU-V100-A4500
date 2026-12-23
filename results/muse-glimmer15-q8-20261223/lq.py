# lq.py <label> [ENV=val ...] -- <llama-server args>: start llama-server (our llama.cpp build with DFlash) on port 8911 with Muse Q8_0, then
# code 300 / reason 300 / prose 200 / copy 432 tokens (temperature 0, effort low) and one fresh ~16K-token prompt. Prints tok/s and card memory.
import hashlib,json,os,subprocess,sys,time,urllib.request
R='D:/DualGPU/results/muse-glimmer15-q8-20261223/'; EXE='D:/Launcher/kernels/llama-master2/build/bin/llama-server.exe'
M='D:/Launcher/models/muse-glimmer-1.5-unsloth/'; MI='D:/Launcher/models/muse-glimmer-1.5/'
lab=sys.argv[1]; i=sys.argv.index('--'); env={k:v for k,_,v in (a.partition('=') for a in sys.argv[2:i])}; extra=sys.argv[i+1:]
args=[EXE,'-m',M+'Muse-Glimmer-1.5-30B-Q8_0.gguf','-ngl','999','-fa','on','-np','1','--jinja','--host','127.0.0.1','--port','8911']+[a.replace('{M}',M).replace('{MI}',MI) for a in extra]
log=open(R+f'{lab}.server.log','w')
p=subprocess.Popen(args,env=dict(os.environ,**env),stdout=log,stderr=subprocess.STDOUT)
def smi(): return subprocess.run('nvidia-smi --query-gpu=name,memory.used,temperature.gpu --format=csv,noheader',capture_output=True,text=True,shell=True).stdout.strip().replace('\n',' | ')
try:
    ok=False; t0=time.time()
    while time.time()-t0<900:
        time.sleep(4)
        if p.poll() is not None: break
        try: ok=json.load(urllib.request.urlopen('http://127.0.0.1:8911/health',timeout=3)).get('status')=='ok'
        except Exception: pass
        if ok: break
    if not ok:
        log.flush(); print(lab,'FAILED to start |',' / '.join(l.strip()[:160] for l in open(R+f'{lab}.server.log',errors='ignore').read().splitlines()[-6:])); sys.exit(1)
    print(f'{lab}: loaded in {time.time()-t0:.0f} s | {smi()}',flush=True)
    P=[("code","Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests.",500),
       ("reason","A list starts as [3, 8, 1, 9, 4, 7]. Apply 20 steps: on odd steps move the first element to the end, on even steps swap the first two elements. Show the list after every step, then give the final list.",300),
       ("prose","Write a detailed 600-word story about a lighthouse keeper who finds a message in a bottle.",400),
       ("copy","Repeat this sentence exactly 25 times, one per line: The quick brown fox jumps over the lazy dog near the old stone bridge.",500)]
    src=open('D:/DualGPU/kernel/src-strata-0238/engine/src/glimmer/glimmer_engine.cu',encoding='utf-8').read()[:52000]
    if os.environ.get('LQ_READ','1')!='0': P.append(("read",f"Run {time.time()}\n"+src+"\n\nIn one sentence: what does this file do?",120))
    o=[]
    for k,q,mx in P:
        b={"messages":[{"role":"user","content":q}],"max_tokens":mx,"temperature":0,"reasoning_effort":"low"}
        r=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8911/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=1800))
        t=r['timings']; m=r['choices'][0]['message']; txt=(m.get('reasoning_content') or '')+'|'+(m.get('content') or '')
        if k=='read': o.append(f"read {t['prompt_per_second']:.0f} tok/s ({t['prompt_n']} tok) {(m.get('content') or '')[:90]!r}")
        else: o.append(f"{k} {t['predicted_per_second']:.1f} tok/s ({t.get('draft_n_accepted',0)}/{t.get('draft_n',0)} drafts) #{hashlib.md5(txt.encode()).hexdigest()[:6]}")
    print(lab,'|',' | '.join(o),'|',smi(),flush=True)
finally:
    subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True); time.sleep(5)
