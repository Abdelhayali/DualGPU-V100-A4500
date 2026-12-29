# hy.py <name> <base config> [lens=K tokens of source code] [keep=1] [ctx=N] [gpu=1,0] [nopeer=1] [+--flag=value ...] [-flag ...] [ENV=val ...]
# starts Hy4.1 through the Strata server, asks two code questions and one long-prompt question; prints speeds, first answer check, lowest free VRAM and RAM
# (server killed if free RAM falls under 2.5 GB)
import json,subprocess,sys,time,threading,urllib.request,ctypes
R='D:/DualGPU/results/hy41-flash-20261229/'; n,base=sys.argv[1:3]; c=json.load(open(base)); a=c['args']; kv={}
for x in sys.argv[3:]:
    if x.startswith('+'):
        k,v=x[1:].split('=',1)
        if k in a: a[a.index(k)+1]=v
        else: a+=[k]+([v] if v else [])
    elif x.startswith('-'):
        i=a.index('-'+x); del a[i:i+2]
    else: k,v=x.split('=',1); kv[k]=v
lens=[int(v) for v in kv.pop('lens','').split(',') if v]; keep=kv.pop('keep','')
if 'ctx' in kv: a[a.index('--context')+1]=kv.pop('ctx')
if 'gpu' in kv: g=[int(v) for v in kv.pop('gpu').split(',')]; c['gpu']=g if len(g)>1 else g[0]
c['env'].update(kv); c['log']=f'D:/DualGPU/results/logs/hy41-{n}.log'; open(c['log'],'w').close(); f=R+f'run-{n}.json'; json.dump(c,open(f,'w'),indent=1)
class M(ctypes.Structure): _fields_=[('l',ctypes.c_ulong),('p',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in ('tot','av','a','b','c','d','e')]
def ram(): m=M(); m.l=ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.av/2**30
def vram(): return [int(v) for v in subprocess.run('nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits',capture_output=True,text=True).stdout.split()]
p=subprocess.Popen([c['cwd']+'/python/python.exe','-m','serve.server','--engine','strata','--config',f,'--port','8911','--no-api-key','--host','127.0.0.1'],cwd=c['cwd'],stdout=open(R+f'run-{n}.server.log','w'),stderr=subprocess.STDOUT)
kill=lambda: subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True)
k32=ctypes.windll.kernel32; k32.OpenProcess.restype=ctypes.c_void_p; k32.SetProcessWorkingSetSize.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_size_t]; k32.CloseHandle.argtypes=[ctypes.c_void_p]
def trim():  # hand the engine's file-backed pages back to Windows (its pinned memory stays); they are re-read from the file cache when needed
    for l in subprocess.run('tasklist /FI "IMAGENAME eq strata-hy4.exe" /FO CSV /NH',capture_output=True,text=True).stdout.splitlines():
        if l.startswith('"strata-hy4'):
            h=k32.OpenProcess(0x1F0FFF,False,int(l.split('","')[1]))
            if h: k32.SetProcessWorkingSetSize(h,ctypes.c_size_t(-1).value,ctypes.c_size_t(-1).value); k32.CloseHandle(h)
trims=[0]
low=[99,99999,99999]; run=[True]
def watch():
    while run[0]:
        r=ram(); v=vram(); low[0]=min(low[0],r); low[1]=min(low[1],v[0]); low[2]=min(low[2],v[1])
        if r<8 and time.time()-trims[0]>4: trims[0]=time.time(); trim(); r=ram(); print(f'  (trimmed engine file pages, {r:.1f} GB free now)',flush=True)
        if r<2.5: print('RAM GUARD: stopped at',round(r,1),'GB free',flush=True); kill(); return
        time.sleep(.3)
threading.Thread(target=watch,daemon=True).start()
def ahead():  # read the model file in order once the second card is filled, so the engine's scattered reads come from the file cache, not the hard disk
    while run[0] and 'HY4_FLASH_RESIDENT transport' not in open(c['log'],errors='ignore').read(): time.sleep(1)
    t=time.time()
    with open(a[a.index('--native')+1],'rb',buffering=0) as g:
        while run[0] and g.read(1<<24): pass
    print(f'  (read-ahead finished in {time.time()-t:.0f} s)',flush=True)
threading.Thread(target=ahead,daemon=True).start()
def ask(q,mx):
    b={"model":"hy4.1-flash","messages":[{"role":"user","content":q}],"max_tokens":mx,"temperature":0,"reasoning_effort":"low"}
    r=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8911/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=1500)); m=r['choices'][0]['message']; return r.get('timings') or r['usage'],(m.get('content') or '')
CODE="Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests."
try:
    ok=False; t0=time.time()
    while time.time()-t0<1500 and p.poll() is None and not ok:
        time.sleep(3)
        try: ok=b'hy4' in urllib.request.urlopen('http://127.0.0.1:8911/v1/models',timeout=3).read()
        except Exception: pass
    if not ok: print(n,'DID NOT LOAD\n',open(c['log'],errors='ignore').read()[-2500:],'\nSERVER:',open(R+f'run-{n}.server.log',errors='ignore').read()[-300:]); sys.exit(1)
    print(n,f'loaded in {time.time()-t0:.0f} s, free V100/A4500 {vram()} MiB, RAM {ram():.1f} GB',flush=True)
    t,x=ask("What is 17*23, and what is the capital of Australia? Answer in one line.",400); print('  check:',repr(x[:120]),flush=True)
    for nm,q,m in (('code',CODE,600),('code2',CODE+' Use a class.',600),('prose','Explain in about 300 words how a heat pump works.',500)):
        t,x=ask(q,m); print(f"  {nm}: {t.get('predicted_per_second',0):.1f} tok/s write, {t.get('predicted_n')} tokens",flush=True)
        if nm=='code': open(R+f'run-{n}.answer.txt','w',encoding='utf-8').write(x)
    src=open('D:/DualGPU/kernel/src-strata-0238/engine/src/glimmer/glimmer_kernels.cuh',encoding='utf-8').read()
    for i,l in enumerate(lens):
        s=(src*20)[i*7000:i*7000+l*3300]; t,x=ask(f"Source file {i}.\n\n"+s+"\n\nThat was the file. Now a separate task: "+CODE,300)
        print(f"  long: {t.get('prompt_n')} tokens read at {t.get('prompt_per_second',0):.0f} tok/s, write {t.get('predicted_per_second',0):.1f} tok/s",flush=True)
except Exception as e: print(n,'FAILED',repr(e),open(c['log'],errors='ignore').read()[-2500:])
finally:
    print(f'  lowest free: RAM {low[0]:.1f} GB, V100 {low[1]} MiB, A4500 {low[2]} MiB',flush=True)
    if not keep: run[0]=False; kill(); time.sleep(4)
