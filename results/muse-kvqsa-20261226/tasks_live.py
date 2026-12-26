# tasks_live.py <name> [--url http://127.0.0.1:8900] [--lens 1,64,240] [--gpu 1] [--max 500] [--model muse-glimmer-1.5] [--effort low] [--save DIR]
# Writing speed on eight different tasks after conversations of different lengths, for a model that is ALREADY RUNNING.
# One answer of 300 tokens is too short to compare two settings: the number of drafted tokens kept per round changes with the
# text, and the text changes with tiny rounding differences. Here every length gets eight answers (code, prose, reasoning, lists).
# The prompt is source code of the engine cut to the length (thousands of tokens at 3.3 characters per token; the real count is
# printed), then the tasks one after the other as turns of ONE chat (each answer is sent back and the next task follows), so the
# server only reads the new turn: a request whose prompt is shorter than where the last answer ended makes this engine read the
# whole conversation again. temperature 0. Per task: tokens, tok/s, ms per round, tokens per round, text hash. Per length: totals.
import hashlib,json,subprocess,sys,time,urllib.request
n=sys.argv[1]; x=sys.argv[2:]
def take(k,d):
    if k in x: i=x.index(k); v=x[i+1]; del x[i:i+2]; return v
    return d
url=take('--url','http://127.0.0.1:8900'); lens=[float(v) for v in take('--lens','1,64,240').split(',')]; mx=int(take('--max','500'))
gpu=take('--gpu','1'); model=take('--model','muse-glimmer-1.5'); effort=take('--effort','low'); save=take('--save','')
def smi(q): return subprocess.run('nvidia-smi -i %s --query-gpu=%s --format=csv,noheader,nounits'%(gpu,q),capture_output=True,text=True).stdout.strip().replace('\n',' / ')
S='D:/DualGPU/kernel/src-strata-0238/engine/src/glimmer/'
src=''.join(open(S+f,encoding='utf-8').read() for f in ('glimmer_kernels.cuh','glimmer_flash_attn_tc.cuh','glimmer_engine.cu','nc_kquant_kernels.cu'))
TASKS=[('code-py',"write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests."),
       ('code-c',"write a C function that reverses a singly linked list in place, and explain each line."),
       ('explain',"explain in plain words what a ring buffer is and when to use one, in about 300 words."),
       ('story',"write a short story of about 300 words about a lighthouse keeper who finds a message in a bottle."),
       ('reason',"a train leaves at 9:40 and travels 150 km at 60 km/h, waits 25 minutes, then travels 90 km at 45 km/h. When does it arrive? Think step by step."),
       ('sql',"write a SQL query that returns the top 3 customers by total order value per country, given tables customers(id, name, country) and orders(id, customer_id, value). Then explain it."),
       ('list',"list 12 practical tips for reviewing a pull request, one sentence each."),
       ('code-js',"write a JavaScript debounce function with a leading-edge option and show two usage examples.")]
print(f"{n}: running server {url}, model {model}, card {gpu} ({smi('name')}), up to {mx} tokens per answer, effort {effort}, {len(TASKS)} tasks per length",flush=True)
for L in lens:
    chars=int(L*1000*3.3)-200
    head=("Here is a source file.\n\n"+src[:max(chars,0)] if chars>0 else "")
    tot_n=tot_ms=tot_r=0; conv=0; read=None
    msgs=[]
    for tn,task in TASKS:
        msgs.append({"role":"user","content":(head+"\n\nThat was the file. Now a separate task: "+task) if not msgs else "Next task: "+task})
        b={"model":model,"messages":msgs,"max_tokens":mx,"temperature":0,"reasoning_effort":effort}
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(url+'/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=3600))
        except urllib.error.HTTPError as e:
            print(f"{n} | L={L:g}K {tn} FAILED: HTTP {e.code} {e.read()[:300]!r}",flush=True); break
        t=r['timings']; rounds=max(t['predicted_n']-(t.get('draft_n_accepted') or 0),1)
        conv=(r.get('usage') or {}).get('prompt_tokens') or conv
        if read is None: read=(t['prompt_n'],t.get('prompt_per_second',0))
        m=(r.get('choices') or [{}])[0].get('message') or {}; txt=(m.get('reasoning_content') or '')+'\n=====\n'+(m.get('content') or ''); h=hashlib.sha1(txt.encode()).hexdigest()[:8]
        if save: open(f'{save}/{n}-task-{L:g}K-{tn}.txt','w',encoding='utf-8').write(txt)
        msgs.append({"role":"assistant","content":m.get('content') or ''})
        tot_n+=t['predicted_n']; tot_ms+=t['predicted_ms']; tot_r+=rounds
        print(f"{n} | task {tn:8s} | conversation {conv:>7} tok | new {t['prompt_n']:>6} | write {t['predicted_per_second']:6.1f} tok/s | {t['predicted_ms']/rounds:6.1f} ms/round | {t['predicted_n']/rounds:4.1f} tok/round | {t['predicted_n']} tok | text {h}",flush=True)
    if tot_r:
        print(f"{n} | TOTAL at {conv:>7} tok | read {read[0]} tok at {read[1]:.0f} tok/s | write {tot_n/(tot_ms/1000):6.1f} tok/s over {tot_n} tok | {tot_ms/tot_r:6.1f} ms/round | {tot_n/tot_r:4.2f} tok/round | {smi('temperature.gpu')} C | {smi('clocks.gr')} MHz",flush=True)
print(n,'memory',smi('memory.used'),'MiB',flush=True)
