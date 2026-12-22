# launch.py <catalog preset id> <gguf> <drafter> [flag=value ...]: load a Muse setup through the launcher with another model file
# (flag=- removes a flag); waits until ready and prints the health
import json,sys,time,urllib.request
A='http://127.0.0.1:7860/api/'
def post(p,b): return urllib.request.urlopen(urllib.request.Request(A+p,json.dumps(b).encode(),{'Content-Type':'application/json'})).read()
def slot(): return json.load(urllib.request.urlopen(A+'status'))['slots'][0]
cat=json.load(open('D:/DualGPU/catalog.json',encoding='utf-8-sig'))
m=next(x for x in cat['models'] if x['id']=='muse-glimmer-1.5'); p=next(x for x in m['presets'] if x['id']==sys.argv[1])
D='D:/DualGPU/models/muse-glimmer-1.5/'
P=[[a,b] for a,b,_ in p['params'] if a not in('-m','--model-draft')]+[['-m',D+sys.argv[2]],['--model-draft',D+sys.argv[3]]]
for kv in sys.argv[4:]:
    k,_,v=kv.partition('='); P=[x for x in P if x[0]!=k]
    if v!='-': P.append([k,v])
if slot().get('model'): post('stop',{'slot':0}); time.sleep(8)
post('start',{"id":m['id'],"preset":p['id'],"kernel":p['kernel'],"slot":0,"params":[{"flag":a,"value":v,"on":True} for a,v in P]})
for i in range(120):
    time.sleep(5); s=slot()
    if s['health'] in('ready','stopped'): break
print(s['health'],s['port'])
