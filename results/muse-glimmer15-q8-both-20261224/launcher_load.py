# launcher_load.py <model id> <preset id> <kernel>: loads a Launcher preset through the Launcher's own API (slot 0, the preset's
# own settings) and waits until it is ready. Prints the load time and both cards' memory.
import json,subprocess,sys,time,urllib.request
mid,preset,kernel=sys.argv[1:4]
def post(path,b): return urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:7860'+path,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=300).read()
t0=time.time()
if '--wait-only' not in sys.argv: print('start:',post('/api/start',{"id":mid,"preset":preset,"kernel":kernel,"params":None,"slot":0})[:200],flush=True)
h=None
for i in range(300):
    time.sleep(3)
    try: s=json.load(urllib.request.urlopen('http://127.0.0.1:7860/api/status',timeout=30)); h=s.get('health')
    except Exception: continue   # the Launcher answers slowly while a big file loads
    if h=='ready': break
    if h in ('stopped','failed','error') and i>5: break
m=subprocess.run('nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits',capture_output=True,text=True).stdout.strip().replace('\n',' ; ')
print(f"launcher: {preset} health {h} after {time.time()-t0:.0f} s | cards MiB: {m}",flush=True)
sys.exit(0 if h=='ready' else 1)
