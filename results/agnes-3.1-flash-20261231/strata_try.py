# strata_try.py <name> [--split peer|layer] [--drafter none|mtp|dflash2] [--ctx N] [--ple-io direct|ram] [--spec N] [--add "..."] [ENV=val]: Agnes 3.1 Flash on the 48-layer Strata build,
# both cards; text sample + speed (code / prose / reasoning, then a 33K chat); RAM guard 4 GB; stops only its own server
import ctypes,json,os,subprocess,sys,threading,time,urllib.request as u
R='D:/DualGPU/results/agnes-3.1-flash-20261231/'; M='D:/DualGPU/models/agnes-3.1-flash/'; x=sys.argv[1:]; n=x.pop(0)
def take(k,d):
    if k in x: i=x.index(k); v=x[i+1]; del x[i:i+2]; return v
    return d
split=take('--split','peer'); dr=take('--drafter','none'); ctx=take('--ctx','262144'); pio=take('--ple-io','direct'); spec=take('--spec','2'); add=take('--add','').split()
c=json.load(open('D:/DualGPU/configs/strata/qwen4-both-ud-q4kxl-0237-exact-dflash2-lowram-1m.json')); a=c['args']
def put(k,v): a[a.index(k)+1]=v
def cut(k,n=2): i=a.index(k); del a[i:i+n]
put('--pack',M+'strata/pack-IQ4_XS'); put('--native',M+'strata/Agnes-IQ4_XS-trunk48.gguf'); put('--native-dense-gguf',M+'strata/Agnes-IQ4_XS-trunk48.gguf')
put('--ple-gguf',M+'Agnes-3.1-Flash-IQ4_XS.gguf'); put('--ple-io',pio); put('--max-context',ctx); put('--expert-profile',M+'strata/expert-profile-48x256-uniform.bin'); put('--conversation-cache-mib','2048')
cut('--vision',1); cut('--draft-conf'); cut('--spec')
if split=='layer': cut('--peer-device'); cut('--resident-experts',1); a+=['--layer-split','auto']
if dr!='dflash2': c.pop('dflash2'); c.pop('drafting')
if dr=='none': cut('--mtp-draft-vocab')
if dr=='mtp': a+=['--mtp',M+'strata/mtp-rt-blk48','--mtp-hnorm','stream','--spec',spec,'--spec-min-p','0.35']; c['drafting']='mtp'
if dr=='dflash2': a+=['--spec',spec,'--draft-conf','0.7']
c.pop('user_args',None); c.pop('vision',None); a+=add
c.update(exe='D:/DualGPU/kernel/build-strata-agnes48/strata.exe',tokenizer=M+'strata/pack-IQ4_XS/tokenizer',model_name='agnes-3.1-flash',log=R+n+'.engine.log',note='Agnes 3.1 Flash IQ4_XS, 48-layer Strata build, both cards')
c['env'].update({k:v for k,_,v in (s.partition('=') for s in x if '=' in s)})
if os.path.exists(c['log']): os.remove(c['log'])
f=R+n+'.config.json'; json.dump(c,open(f,'w'),indent=1)
class MS(ctypes.Structure): _fields_=[("l",ctypes.c_ulong),("load",ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in "tabcdef"]
def free():
    m=MS(); m.l=ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.a/2**30
low=[free()]; P=8931; done=False
p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',f,'--port',str(P),'--no-api-key','--host','127.0.0.1'],cwd=c['cwd'],stdout=open(R+n+'.server.log','w'),stderr=subprocess.STDOUT)
def kill(): subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True)
def guard():
    while not done:
        low[0]=min(low[0],free())
        if low[0]<4: print('RAM GUARD, stopped'); kill(); return
        time.sleep(1)
threading.Thread(target=guard,daemon=True).start()
def tail(p,k=2500):
    try: return open(p,errors='ignore').read()[-k:]
    except Exception: return ''
try:
    t=time.time(); ok=False
    while time.time()-t<300 and p.poll() is None:
        time.sleep(3)
        try: ok=b'agnes' in u.urlopen(f'http://127.0.0.1:{P}/v1/models',timeout=3).read()
        except Exception: pass
        if ok: break
    if not ok: print(n,'DID NOT START\n',tail(c['log']),'\n---server\n',tail(R+n+'.server.log',1500)); sys.exit(1)
    print(n,'ready in %.0f s;'%(time.time()-t),subprocess.run(['nvidia-smi','--query-gpu=index,memory.used,memory.free','--format=csv,noheader'],capture_output=True,text=True).stdout.replace('\n','; '),'free RAM %.1f GB'%free(),flush=True)
    b={'messages':[{'role':'user','content':'What is 17*23? Then name the capital of Australia. One short sentence.'}],'max_tokens':700,'temperature':0}
    r=json.loads(u.urlopen(u.Request(f'http://127.0.0.1:{P}/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=180).read())
    print('SAMPLE:',r['choices'][0]['message'].get('content'),'| thinking:',(r['choices'][0]['message'].get('reasoning_content') or '')[:250].replace('\n',' '),flush=True)
    print(subprocess.run([sys.executable,'-X','utf8','-I','D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py',str(P),'400','0','1'],capture_output=True,text=True,encoding='utf8').stdout,flush=True)
    code=f"import sys,json;sys.path.insert(0,'D:/Launcher/service/gui');import speedtest;r=speedtest._one({P},'x',32768,300,'code');r['setup']='{n}';open('{R}speed.jsonl','a').write(json.dumps(r)+chr(10));print('chat of',r.get('prompt_tokens'),'tokens: read %.0f tok/s, write %.1f tok/s'%(r.get('read_tps') or 0,r.get('gen_tps') or 0))"
    q=subprocess.run(['D:/Launcher/service/runtime/python/python.exe','-c',code],capture_output=True,text=True); print(q.stdout or q.stderr[-500:])
    print('lowest free RAM %.1f GB'%low[0])
finally: done=True; kill()
