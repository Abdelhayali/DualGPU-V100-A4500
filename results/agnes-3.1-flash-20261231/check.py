import json,base64,time,urllib.request as u
B='http://127.0.0.1:8920'
def post(p,b):return json.loads(u.urlopen(u.Request(B+p,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=300).read())
for i in range(50):
    try:
        if b'ok' in u.urlopen(B+'/health',timeout=3).read():break
    except Exception:pass
    time.sleep(2)
img='data:image/png;base64,'+base64.b64encode(open('D:/DualGPU/tools/test-image.png','rb').read()).decode()
for e in('xhigh',):
    b={'messages':[{'role':'user','content':'Hi'}],'reasoning_effort':e,'chat_template_kwargs':{}}
    print('PROMPT:',post('/apply-template',b)['prompt'][:700])
t=time.time();r=post('/v1/chat/completions',{'messages':[{'role':'user','content':[{'type':'image_url','image_url':{'url':img}},{'type':'text','text':'What shapes and colors are in this picture? One short sentence.'}]}],'max_tokens':1500,'temperature':0,'reasoning_effort':'xhigh'})
m=r['choices'][0]['message'];print('PICTURE %.1fs:'%(time.time()-t),m['content'],'| thinking chars',len(m.get('reasoning_content') or ''));print(r.get('timings'))
