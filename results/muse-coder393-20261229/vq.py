# vq.py (copy with --port and --ctl) <name> [--exe PATH] [--gguf FILE] [flag ...] [ENV=val ...]: quick V100 run (port 8910): code 300 / reason 300 / prose 200 / copy 432 tokens, temperature 0, effort low; prints tok/s, ms per draft round
import hashlib,json,os,subprocess,sys,time,urllib.request
K='D:/DualGPU/kernel/dl-strata-0238/'; G='D:/DualGPU/models/muse-glimmer-1.5/gsq-rco/'; R='D:/DualGPU/results/muse-coder393-20261229/'
n=sys.argv[1]; x=sys.argv[2:]
def take(k,d):
    if k in x: i=x.index(k); v=x[i+1]; del x[i:i+2]; return v
    return d
take2=take('--tok',G+'tokenizer'); port=take('--port','8910'); cards=take('--cards',''); ctl=take('--ctl',K+'control'); exe=take('--exe','D:/DualGPU/kernel/build-strata-0238-v100/strata-glimmer.exe'); gg=take('--gguf',G+'Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf'); gpu=int(take('--card','0')); ctx=take('--ctx','131072'); env={k:v for k,_,v in (a.partition('=') for a in x if '=' in a)}
a=['--model',gg,'--ctx',ctx,'--parallel','1']+['--draft',take('--draft',G+'dflash-Muse-Glimmer-1.5-30B-Q4_K.gguf')]+[b for b in x if '=' not in b]
if '--nodraft' in a: a.remove('--nodraft'); i=a.index('--draft'); del a[i:i+2]
if '--kv' not in a: a+=['--kv','auto']
log=f'D:/DualGPU/results/logs/vq-{n}.log'
if os.path.exists(log): os.remove(log)
c={'exe':exe,'args':a,'cwd':ctl,'tokenizer':take2,'model_name':'muse-glimmer-1.5','log':log,'gpu':([int(i) for i in cards.split(',')] if cards else [gpu]),'cuda':12,'arch':'muse-glimmer','answer_room':False,'env':env,'gpu_order':'as_given'}
f=R+f'vq-{n}.json'; json.dump(c,open(f,'w'),indent=1)
p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',f,'--port',port,'--no-api-key','--host','127.0.0.1'],cwd=c['cwd'],stdout=open(R+f'vq-{n}.server.log','w'),stderr=subprocess.STDOUT)
try:
    ok=False
    for i in range(60):
        time.sleep(3)
        if p.poll() is not None: break
        try: ok=b'muse' in urllib.request.urlopen('http://127.0.0.1:'+port+'/v1/models',timeout=3).read()
        except Exception: pass
        if ok: break
    if not ok: print(n,'FAILED',open(log,errors='ignore').read()[-800:] if os.path.exists(log) else ''); sys.exit(1)
    P=[("code","Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests.",500),
       ("reason","A list starts as [3, 8, 1, 9, 4, 7]. Apply 20 steps: on odd steps move the first element to the end, on even steps swap the first two elements. Show the list after every step, then give the final list.",300),
       ("prose","Write a detailed 600-word story about a lighthouse keeper who finds a message in a bottle.",400),
       ("copy","Repeat this sentence exactly 25 times, one per line: The quick brown fox jumps over the lazy dog near the old stone bridge.",500)]
    if os.environ.get('VQ_ONLY'): P=[p for p in P if p[0] in os.environ['VQ_ONLY'].split(',')]
    if os.environ.get('VQ_READ'):   # one 16K-token code read, never cached
        src=open('D:/DualGPU/kernel/src-strata-0238/engine/src/glimmer/glimmer_engine.cu',encoding='utf-8').read()[:int(os.environ.get('VQ_READ_CHARS','52000'))]
        P.append(("read",f"Run {time.time()}\n"+src+"\n\nIn one sentence: what does this file do?",120))
    o=[]
    for k,q,mx in P:
        b={"model":"muse-glimmer-1.5","messages":[{"role":"user","content":q}],"max_tokens":mx,"temperature":0,"reasoning_effort":"low"}
        r=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:'+port+'/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=900))
        t=r['timings']; m=r['choices'][0]['message']; txt=(m.get('reasoning_content') or '')+'|'+(m.get('content') or '')
        rounds=t['predicted_n']-(t.get('draft_n_accepted') or 0)
        if k=='read': o.append(f"read {t['prompt_per_second']:.0f} tok/s ({t['prompt_n']} tok) answer {(m.get('content') or '')[:160]!r}"); continue
        o.append(f"{k} {t['predicted_per_second']:.1f} tok/s ({t['predicted_ms']/max(rounds,1):.0f} ms/round, {t['predicted_n']/max(rounds,1):.1f} tok/round) #{hashlib.md5(txt.encode()).hexdigest()[:6]}")
    mem=subprocess.run('nvidia-smi -i %d --query-gpu=memory.used --format=csv,noheader'%gpu,capture_output=True,text=True).stdout.strip()
    print(n,'|',' | '.join(o),'|',mem,'|',subprocess.run('nvidia-smi -i %d --query-gpu=temperature.gpu --format=csv,noheader'%gpu,capture_output=True,text=True).stdout.strip()+' C',flush=True)
finally:
    subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True); time.sleep(4)
