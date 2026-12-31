# test.py <name> <port>: start one setup on the V100, measure memory, writing, pictures and a 32K chat, stop it
import base64,json,subprocess,sys,time,urllib.request,os
# Muse (always thinks): 1,500 tokens per picture answer
name,port=sys.argv[1],int(sys.argv[2]); R=os.path.dirname(os.path.abspath(__file__)); IMG='D:/DualGPU/tools/eval/images/'
cfgp=f'D:/DualGPU/configs/strata/test-muse15-v100only-{name}.json'; cfg=json.load(open(cfgp)); U=f'http://127.0.0.1:{port}'
res={'name':name}
def say(*a): print(time.strftime('%T'),name,*[str(x).encode('ascii','replace').decode() for x in a],flush=True)
def mem(): return [int(x) for x in subprocess.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits'],text=True).split()]
P=[('code','Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests.'),
   ('prose','Write a detailed 600-word story about a lighthouse keeper who finds a message in a bottle.'),
   ('technical','Explain in detail how a B-tree index works in a database, including inserts, splits and range scans.')]
PIC=json.load(open(R+'/pics.json'))
def ask(content,mx=500,think=False):
    b={'messages':[{'role':'user','content':content}],'max_tokens':mx,'temperature':0,'stream':True,'stream_options':{'include_usage':True},'chat_template_kwargs':{'enable_thinking':think}}
    t0=time.time(); t1=t2=None; use={}; txt=''; tim=None
    r=urllib.request.urlopen(urllib.request.Request(U+'/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=900)
    for l in r:
        l=l.decode('utf-8','ignore').strip()
        if not l.startswith('data:') or l.endswith('[DONE]'): continue
        d=json.loads(l[5:]); use=d.get('usage') or use; tim=d.get('timings') or tim
        c=((d.get('choices') or [{}])[0].get('delta') or {}); s=c.get('content') or c.get('reasoning_content') or c.get('reasoning')
        if s: t1=t1 or time.time(); t2=time.time(); txt+=s
    n=use.get('completion_tokens',0); p=use.get('prompt_tokens',0)
    return dict(tokens=n,prompt=p,first=round((t1 or time.time())-t0,2),tps=round(n/max(1e-3,(t2 or 0)-(t1 or 0)),1) if t1 else 0,read=round(p/max(1e-3,(t1 or time.time())-t0)),text=txt)
env=dict(os.environ,PYTHONIOENCODING='utf-8',PYTHONPATH=cfg['cwd'])
m0=mem(); log=open(f'{R}/muse-{name}.server.log','w',encoding='utf-8',errors='replace')
srv=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',cfgp,'--port',str(port),'--no-api-key','--host','127.0.0.1'],cwd=cfg['cwd'],env=env,stdout=log,stderr=subprocess.STDOUT)
try:
    t=time.time()
    while True:
        if srv.poll() is not None: say('SERVER ENDED',srv.returncode); sys.exit(1)
        try:
            h=json.loads(urllib.request.urlopen(U+'/health',timeout=3).read())
            if h.get('status') in ('ok','ready'): break
        except Exception: pass
        if time.time()-t>400: say('NOT READY'); sys.exit(1)
        time.sleep(2)
    ask('Say hello.',20); res['load_s']=round(time.time()-t); res['mem_loaded']=mem(); say('ready after',res['load_s'],'s, card memory V100/A4500 MiB',res['mem_loaded'],'before',m0)
    def writing(tag):
        for k in (1,2):
            for n,c in P:
                r=ask(c); r.pop('text'); res.setdefault(tag,{}).setdefault(n,[]).append(r['tps'])
        say(tag,res[tag])
    writing('write_before')
    for n,q,ok in PIC:
        b64=base64.b64encode(open(IMG+n+'.png','rb').read()).decode()
        r=ask([{'type':'image_url','image_url':{'url':'data:image/png;base64,'+b64}},{'type':'text','text':q}],1500)
        good=all(any(o.lower() in r['text'].lower() for o in g) for g in ok); m=mem(); res['mem_pic_max']=max(res.get('mem_pic_max',[0,0]),m)
        res.setdefault('pics',{})[n]=dict(first=r['first'],right=good,answer=r['text'][-160:]); say('picture',n,'right' if good else 'WRONG','first word after',r['first'],'s:',r['text'][-80:].replace(chr(10),' '))
    writing('write_right_after_pics')
    time.sleep(28); res['mem_idle_after']=mem(); writing('write_later'); say('memory',res['mem_idle_after'])
    fill='The maintenance team logged routine checks of valves, pumps, filters and gauges; all readings were normal.\n'
    r=ask(f'[{name}] '+fill*1600+'\nWrite a Python function that merges overlapping intervals, with tests.',400); r.pop('text'); res['chat32k']=r; say('32K chat',r)
finally:
    subprocess.run(['taskkill','/PID',str(srv.pid),'/T','/F'],capture_output=True); log.close()
    json.dump(res,open(f'{R}/muse-{name}.json','w'),indent=1); time.sleep(4); say('stopped, card memory',mem())
