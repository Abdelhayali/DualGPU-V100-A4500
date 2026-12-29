# launcher_test.py <preset> <strata config>: loads the option through the Launcher (slot 0), asks one text and two picture questions, reports speed and lowest free RAM, unloads
import base64,json,subprocess,sys,time,threading,urllib.request,ctypes
L='http://127.0.0.1:7860/api/'; pre,cfg=sys.argv[1:3]
def call(u,b=None,t=60): return json.load(urllib.request.urlopen(urllib.request.Request(u,json.dumps(b).encode() if b is not None else None,{'Content-Type':'application/json'}),timeout=t))
class M(ctypes.Structure): _fields_=[('l',ctypes.c_ulong),('p',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in ('tot','av','a','b','c','d','e')]
def ram(): m=M(); m.l=ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.av/2**30
low=[99]; run=[True]
def watch():
    while run[0]:
        low[0]=min(low[0],ram())
        if ram()<2.5: print('RAM GUARD: stopping',flush=True); call(L+'stop',{'slot':0}); return
        time.sleep(.5)
s=call(L+'status'); h=[x.get('health') for x in s.get('slots',[])]; print('slots before',h)
if any(x!='stopped' for x in h): sys.exit('a model is loaded; not touching it')
threading.Thread(target=watch,daemon=True).start(); t0=time.time()
print(json.dumps(call(L+'start',{'id':'hy4.1-flash-iq2xxs','preset':pre,'kernel':'strata-hy4-0245','params':[{'flag':'--strata-config','value':cfg,'on':True,'note':''}],'slot':0}))[:200],flush=True)
while time.time()-t0<900:
    time.sleep(4); st=call(L+'status')['slots'][0]['health']
    if st in ('ok','ready','running','loaded'): break
    if st in ('stopped','error','failed','crashed'): print('state',st); break
print(f'state {st} after {time.time()-t0:.0f} s, RAM {ram():.1f} GB, lowest {low[0]:.1f}',flush=True)
def ask(c,mx=700):
    t=time.time(); r=call('http://127.0.0.1:8900/v1/chat/completions',{'model':'hy4.1-flash','messages':[{'role':'user','content':c}],'max_tokens':mx,'temperature':0,'reasoning_effort':'low'},900); tm=r.get('timings',{}); return r['choices'][0]['message'].get('content') or '',tm,time.time()-t
try:
    x,t,_=ask('Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests.',600); print(f"code {t['predicted_per_second']:.1f} tok/s",flush=True)
    for n,q in (('h_table_sum',"What is the total of the 'Q2' column in this table? Number only."),('h_chart_value',"Read this bar chart. What is the value of the 'Thu' bar? Number only.")):
        b=base64.b64encode(open(f'D:/DualGPU/tools/eval/images/{n}.png','rb').read()).decode()
        x,t,dt=ask([{'type':'image_url','image_url':{'url':'data:image/png;base64,'+b}},{'type':'text','text':q}]); print(f"picture {n}: {dt-t.get('predicted_ms',0)/1000:.1f} s to read -> {x.strip()[:60]!r}",flush=True)
except Exception as e: print('FAILED',repr(e), getattr(e,'read',lambda:b'')()[:300])
run[0]=False; print(f'lowest RAM {low[0]:.1f} GB'); call(L+'stop',{'slot':0}); time.sleep(8); print('slots after',[x.get('health') for x in call(L+'status')['slots']])
