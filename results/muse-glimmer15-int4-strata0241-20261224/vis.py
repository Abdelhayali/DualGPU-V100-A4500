# vis.py <config name> ...: time to the first answer token for two different pictures and one repeat, per picture-reader placement (port 8910)
import base64,json,subprocess,sys,time,urllib.request
R='D:/DualGPU/results/muse-glimmer15-int4-strata0241-20261224/'; I='D:/DualGPU/tools/eval/images/'
Q=[('h_table_sum',"What is the total of the 'Q2' column in this table? Number only."),('h_chart_value',"Read this bar chart. What is the value of the 'Thu' bar? Number only."),('h_table_sum',"In this table, which product had the highest Q3 value? Answer with the product name only.")]
for n in sys.argv[1:]:
    f=R+f'strata-{n}.json'; c=json.load(open(f))
    p=subprocess.Popen([sys.executable,'-m','serve.server','--engine','strata','--config',f,'--port','8910','--no-api-key','--host','127.0.0.1'],cwd=c['cwd'],stdout=open(R+f'vis-{n}.server.log','w'),stderr=subprocess.STDOUT)
    try:
        for i in range(80):
            time.sleep(3)
            try:
                if b'muse' in urllib.request.urlopen('http://127.0.0.1:8910/v1/models',timeout=3).read(): break
            except Exception: pass
        for img,q in Q:
            u='data:image/png;base64,'+base64.b64encode(open(I+img+'.png','rb').read()).decode()
            b={"model":"muse-glimmer-1.5","messages":[{"role":"user","content":[{"type":"image_url","image_url":{"url":u}},{"type":"text","text":q}]}],"max_tokens":3000,"temperature":0,"reasoning_effort":"low"}
            t=time.time(); r=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8910/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=900)); dt=time.time()-t; m=r['timings']
            print(f"{n} {img}: total {dt:.1f} s, writing {m['predicted_ms']/1000:.1f} s, so picture + prompt {dt-m['predicted_ms']/1000:.1f} s; {m['predicted_per_second']:.0f} tok/s; answer {r['choices'][0]['message']['content']!r}",flush=True)
        print(subprocess.run('nvidia-smi --query-gpu=name,memory.used --format=csv,noheader',capture_output=True,text=True).stdout.strip().replace('\n',' | '),flush=True)
    except Exception as e: print(n,'FAILED',e, open(c['log'],errors='ignore').read()[-600:])
    finally: subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True); time.sleep(5)
