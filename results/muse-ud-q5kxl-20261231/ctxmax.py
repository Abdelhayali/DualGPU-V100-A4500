# ctxmax.py <name> <base config> <ctx> [vis=0|1|none] [draft=path] [exe=path] [lens=K] [ENV=val]: loads the setup, asks a code question, reads three pictures
# (one of the largest size), asks again; prints speed, answers, free memory after loading and the lowest free memory seen on the V100
import base64,json,subprocess,sys,time,threading,urllib.request,io
from PIL import Image
R='D:/DualGPU/results/muse-ud-q5kxl-20261231/'; I='D:/DualGPU/tools/eval/images/'; n,base,ctx=sys.argv[1:4]; kv=dict(a.split('=',1) for a in sys.argv[4:])
c=json.load(open(base)); a=c['args']; a[a.index('--ctx')+1]=ctx; v=kv.pop('vis','1'); d=kv.pop('draft',''); c['exe']=kv.pop('exe',c['exe']); lens=float(kv.pop('lens','0'))
for k,f in (('split','--split-layer'),('kvm','--kv'),('chunk','--prefill-chunk')):
    if k in kv: a[a.index(f)+1]=kv.pop(k)
if d: a[a.index('--draft')+1]=d
if v=='0': c['gpu']=[0]; c['env'].update(GLIMMER_VISION_DEVICE='0',GLIMMER_VISION_GPU_RESIDENT='0')
c['env'].update(kv); c['log']=f'D:/DualGPU/results/logs/ctx-{n}.log'; open(c['log'],'w').close(); f=R+f'ctx-{n}.json'; json.dump(c,open(f,'w'),indent=1)
free=lambda: [int(x) for x in subprocess.run('nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits',capture_output=True,text=True).stdout.split()]
low=[[99999,99999]]; run=[True]
def watch():
    while run[0]: low[0]=[min(p,q) for p,q in zip(low[0],free())]; time.sleep(.15)
p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',f,'--port','8911','--no-api-key','--host','127.0.0.1'],cwd=c['cwd'],stdout=open(R+f'ctx-{n}.server.log','w'),stderr=subprocess.STDOUT)
def ask(content,mx=3000):
    b={"model":"muse-glimmer-1.5","messages":[{"role":"user","content":content}],"max_tokens":mx,"temperature":0,"reasoning_effort":"low"}; t=time.time()
    r=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8911/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=1500)); return r['timings'],r['choices'][0]['message'].get('content') or '',time.time()-t
def pic(name,q,big=0):
    im=Image.open(I+name+'.png').convert('RGB')
    if big: im=im.resize((big,big))
    s=io.BytesIO(); im.save(s,'PNG'); return [{"type":"image_url","image_url":{"url":'data:image/png;base64,'+base64.b64encode(s.getvalue()).decode()}},{"type":"text","text":q}]
CODE="Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests."
try:
    ok=False
    for i in range(120):
        time.sleep(3)
        if p.poll() is not None: break
        try: ok=b'muse' in urllib.request.urlopen('http://127.0.0.1:8911/v1/models',timeout=3).read()
        except Exception: pass
        if ok: break
    if not ok: print(n,'DID NOT LOAD',open(c['log'],errors='ignore').read()[-500:]); sys.exit(1)
    threading.Thread(target=watch,daemon=True).start(); f0=free(); o=[]
    t,_,_=ask(CODE,500); o.append(f"code {t['predicted_per_second']:.1f} tok/s")
    for nm,q,w,big in (('h_table_sum',"What is the total of the 'Q2' column in this table? Number only.",'?',0),('h_chart_value',"Read this bar chart. What is the value of the 'Thu' bar? Number only.",'?',0),('h_table_sum',"In this table, which product had the highest Q3 value? Answer with the product name only.",'?',896)):
        t,x,dt=ask(pic(nm,q,big)); o.append(f"picture{' (largest size)' if big else ''} {dt-t['predicted_ms']/1000:.1f} s -> {x.strip()[:40]!r}")
    if lens:
        src=open('D:/DualGPU/kernel/src-strata-0238/engine/src/glimmer/glimmer_kernels.cuh',encoding='utf-8').read(); s=(src*12)[:int(lens*3300)]
        t,x,_=ask("Here is a source file.\n\n"+s+"\n\nThat was the file. Now a separate task: "+CODE,300); o.append(f"long prompt {t['prompt_n']} read {t['prompt_per_second']:.0f} tok/s, write {t['predicted_per_second']:.1f} tok/s")
    t,_,_=ask(CODE+" Use a class.",400); o.append(f"code again {t['predicted_per_second']:.1f} tok/s")
    print(n,'| ctx',ctx,'|',' | '.join(o),f'| free after loading {f0} MiB, lowest {low[0]} MiB',flush=True)
except Exception as e: print(n,'ctx',ctx,'FAILED',e,'lowest free',low[0],open(c['log'],errors='ignore').read()[-500:])
finally: run[0]=False; subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True); time.sleep(4)
