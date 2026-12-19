# start a Muse setup through the launcher (slot 0, port 8900) and wait until ready: launch-test.py <model gguf> <ctx> [ctk]
import json,sys,time,urllib.request
U='D:/DualGPU/models/muse-glimmer-1.5-unsloth/'
m,ctx=sys.argv[1],sys.argv[2]; ck=sys.argv[3] if len(sys.argv)>3 else None
P=[("-m",U+m),("-dev","CUDA0"),("-devd","CUDA0"),("-mmdev","CUDA1"),
 ("--model-draft",U+"dflash-Muse-Glimmer-1.5-30B-Q4_K_M.gguf"),("--spec-type","draft-dflash"),("--spec-draft-n-max","15"),
 ("-ngl","999"),("-ngld","999"),("-fa","on"),("-np","1"),("--jinja",""),("-c",ctx),
 ("--image-max-tokens","4096"),("--temp","1.0"),("--top-p","0.95"),("--top-k","64"),("--min-p","0")]
if ck: P+=[("-ctk",ck),("-ctv",ck)]
b=json.dumps({"id":"muse-glimmer-1.5","preset":"glimmer15-a4500-dflash-f16-192k","kernel":"dualgpu-glimmer","params":[{"flag":a,"value":v,"on":True} for a,v in P]}).encode()
print(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:7860/api/start',b,{'Content-Type':'application/json'})).read())
for i in range(80):
    time.sleep(5); h=json.load(urllib.request.urlopen('http://127.0.0.1:7860/api/status'))['health']
    if h in('ready','stopped'): break
print(h)
