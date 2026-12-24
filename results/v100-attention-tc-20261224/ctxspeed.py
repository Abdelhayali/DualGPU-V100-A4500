# ctxspeed.py <name> [--exe PATH] [--ctx N] [--lens 1,4,16,32,64,100] [--config strata-config.json] [ENV=val ...]
# Writing speed of the V100 engine after conversations of different lengths (thousands of tokens): the prompt is source code of the
# engine cut to the length, then a fixed code task. 300 tokens written, temperature 0, effort low, exact mode unless GLIMMER_MARGIN is given.
import json,os,subprocess,sys,time,urllib.request
K='D:/DualGPU/kernel/dl-strata-0238/'; G='D:/DualGPU/models/muse-glimmer-1.5/gsq-rco/'; R='D:/DualGPU/results/v100-attention-tc-20261224/'
n=sys.argv[1]; x=sys.argv[2:]
def take(k,d):
    if k in x: i=x.index(k); v=x[i+1]; del x[i:i+2]; return v
    return d
port=take('--port','8910'); exe=take('--exe','D:/DualGPU/kernel/build-strata-0238-v100/strata-glimmer.exe'); ctx=take('--ctx','524288')
lens=[float(v) for v in take('--lens','1,4,16,32,64,100').split(',')]; mx=int(take('--max','300'))
env={k:v for k,_,v in (a.partition('=') for a in x if '=' in a)}
a=['--model',G+'Muse-Glimmer-1.5-30B-GSQ-RCO-IQ3_XXS.gguf','--ctx',ctx,'--parallel','1','--draft',G+'dflash-Muse-Glimmer-1.5-30B-Q4_K.gguf','--kv','auto','--prefill-chunk','2048']
log=f'D:/DualGPU/results/logs/ctxspeed-{n}.log'
if os.path.exists(log): os.remove(log)
c={'exe':exe,'args':a,'cwd':K+'control','tokenizer':G+'tokenizer','model_name':'muse-glimmer-1.5','log':log,'gpu':[0],'cuda':12,'arch':'muse-glimmer','answer_room':False,'env':env}
base=take('--config','')   # an existing Strata config to test instead (its exe unless --exe is given, its env plus ENV=val)
if base:
    c=json.load(open(base)); c['log']=log; c['env']=dict(c.get('env') or {},**env)
    if '--exe' in sys.argv: c['exe']=exe
f=R+f'ctxspeed-{n}.json'; json.dump(c,open(f,'w'),indent=1)
p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',f,'--port',port,'--no-api-key','--host','127.0.0.1'],cwd=c['cwd'],stdout=open(R+f'ctxspeed-{n}.server.log','w'),stderr=subprocess.STDOUT)
def smi(q): return subprocess.run('nvidia-smi -i 0 --query-gpu=%s --format=csv,noheader,nounits'%q,capture_output=True,text=True).stdout.strip()
try:
    ok=False
    for i in range(80):
        time.sleep(3)
        if p.poll() is not None: break
        try: ok=b'muse' in urllib.request.urlopen('http://127.0.0.1:'+port+'/v1/models',timeout=3).read()
        except Exception: pass
        if ok: break
    if not ok: print(n,'FAILED',open(log,errors='ignore').read()[-800:] if os.path.exists(log) else ''); sys.exit(1)
    S='D:/DualGPU/kernel/src-strata-0238/engine/src/glimmer/'
    src=open(S+'glimmer_kernels.cuh',encoding='utf-8').read()+open(S+'glimmer_flash_attn_tc.cuh',encoding='utf-8').read()
    task="\n\nThat was the file. Now a separate task: write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests."
    print(f"{n}: ctx {ctx if not base else 'of '+base}, env {c['env']}, exe {c['exe']}",flush=True)
    for L in lens:
        chars=int(L*1000*3.3)-200
        q=("Here is a source file.\n\n"+src[:max(chars,0)] if chars>0 else "")+task
        b={"model":"muse-glimmer-1.5","messages":[{"role":"user","content":q}],"max_tokens":mx,"temperature":0,"reasoning_effort":"low"}
        t0=time.time()
        r=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:'+port+'/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=3600))
        t=r['timings']; rounds=t['predicted_n']-(t.get('draft_n_accepted') or 0)
        print(f"{n} | prompt {t['prompt_n']:>7} tok | read {t.get('prompt_per_second',0):7.0f} tok/s | write {t['predicted_per_second']:6.1f} tok/s | {t['predicted_ms']/max(rounds,1):6.1f} ms/round | {t['predicted_n']/max(rounds,1):4.1f} tok/round | {t['predicted_n']} tok | {smi('temperature.gpu')} C | {smi('clocks.gr')} MHz | {time.time()-t0:5.0f} s",flush=True)
    print(n,'memory',smi('memory.used'),'MiB',flush=True)
finally:
    subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True); time.sleep(4)
