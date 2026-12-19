# start the launcher's first Muse preset with extra/changed flags: launch-preset.py [flag=value ...] (value empty for a switch; flag=- removes it)
import json,sys,time,urllib.request
cat=json.load(open('D:/DualGPU/catalog.json',encoding='utf-8'))
m=next(x for x in cat['models'] if x['id']=='muse-glimmer-1.5'); p=m['presets'][0]
P=[[a,b] for a,b,_ in p['params']]
for kv in sys.argv[1:]:
    k,_,v=kv.partition('=')
    P=[x for x in P if x[0]!=k]
    if v!='-': P.append([k,v])
b=json.dumps({"id":m['id'],"preset":p['id'],"kernel":p['kernel'],"params":[{"flag":a,"value":v,"on":True} for a,v in P]}).encode()
urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:7860/api/start',b,{'Content-Type':'application/json'}))
for i in range(80):
    time.sleep(5); h=json.load(urllib.request.urlopen('http://127.0.0.1:7860/api/status'))['health']
    if h in('ready','stopped'): break
print(h)
