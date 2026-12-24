# ctxspeed_live.py <name> [--url http://127.0.0.1:8900] [--lens 1,16,64,128,190,250] [--gpu 1] [--max 300] [--model muse-glimmer-1.5] [--save DIR]
# Writing speed of a model that is ALREADY RUNNING (the Launcher's, nothing is started or stopped here) after conversations of
# different lengths. Same text and task as ctxspeed.py in results/v100-attention-tc-20261224: source code of the engine cut to the
# length (thousands of tokens, estimated at 3.3 characters per token; the real count is printed), then a fixed code task.
# 300 tokens written, temperature 0, effort low. Each longer prompt extends the one before, so the server reads only the new part
# (timings.prompt_n); the conversation length is usage.prompt_tokens, or the running sum when the server does not report it.
# The last field is a short hash of the written text, so runs can be checked for writing the same text; --save DIR keeps the texts.
import hashlib,json,subprocess,sys,time,urllib.request
n=sys.argv[1]; x=sys.argv[2:]
def take(k,d):
    if k in x: i=x.index(k); v=x[i+1]; del x[i:i+2]; return v
    return d
url=take('--url','http://127.0.0.1:8900'); lens=[float(v) for v in take('--lens','1,16,64,128,190,250').split(',')]; mx=int(take('--max','300'))
gpu=take('--gpu','1'); model=take('--model','muse-glimmer-1.5'); effort=take('--effort','low'); save=take('--save','')
def smi(q): return subprocess.run('nvidia-smi -i %s --query-gpu=%s --format=csv,noheader,nounits'%(gpu,q),capture_output=True,text=True).stdout.strip().replace('\n',' / ')
S='D:/DualGPU/kernel/src-strata-0238/engine/src/glimmer/'
src=''.join(open(S+f,encoding='utf-8').read() for f in ('glimmer_kernels.cuh','glimmer_flash_attn_tc.cuh','glimmer_engine.cu','nc_kquant_kernels.cu'))
task="\n\nThat was the file. Now a separate task: write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests."
print(f"{n}: running server {url}, model {model}, card {gpu} ({smi('name')}), {mx} tokens written, effort {effort}",flush=True)
total=0
for L in lens:
    chars=int(L*1000*3.3)-200
    q=("Here is a source file.\n\n"+src[:max(chars,0)] if chars>0 else "")+task
    b={"model":model,"messages":[{"role":"user","content":q}],"max_tokens":mx,"temperature":0,"reasoning_effort":effort}
    t0=time.time()
    try:
        r=json.load(urllib.request.urlopen(urllib.request.Request(url+'/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=3600))
    except urllib.error.HTTPError as e:
        print(f"{n} | L={L:g}K FAILED: HTTP {e.code} {e.read()[:300]!r}",flush=True); break
    t=r['timings']; rounds=t['predicted_n']-(t.get('draft_n_accepted') or 0); total+=t['prompt_n']
    conv=(r.get('usage') or {}).get('prompt_tokens') or total
    m=(r.get('choices') or [{}])[0].get('message') or {}; txt=(m.get('reasoning_content') or '')+'\n=====\n'+(m.get('content') or ''); h=hashlib.sha1(txt.encode()).hexdigest()[:8]
    if save: open(f'{save}/{n}-text-{L:g}K.txt','w',encoding='utf-8').write(txt)
    print(f"{n} | conversation {conv:>7} tok | new {t['prompt_n']:>7} tok | read {t.get('prompt_per_second',0):7.0f} tok/s | write {t['predicted_per_second']:6.1f} tok/s | {t['predicted_ms']/max(rounds,1):6.1f} ms/round | {t['predicted_n']/max(rounds,1):4.1f} tok/round | {t['predicted_n']} tok | {smi('temperature.gpu')} C | {smi('clocks.gr')} MHz | {smi('power.draw')} W | {time.time()-t0:5.0f} s | text {h}",flush=True)
print(n,'memory',smi('memory.used'),'MiB',flush=True)
