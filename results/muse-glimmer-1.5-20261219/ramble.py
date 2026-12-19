# ramble rate of the strict poem task at temperature 1.0: ramble.py <port> <runs> -> tokens per run, runs over 6000 tokens count as rambles
import sys,json,urllib.request
sys.path.insert(0,'D:/DualGPU/tools/eval'); import run_eval_hard as E
p=[t for t in E.H.IFEVAL if 'haiku' in t[0].lower()][0][0]
T=[];S=[]
for k in range(int(sys.argv[2])):
    b={"messages":[{"role":"user","content":p}],"max_tokens":6000,"temperature":1.0,"top_p":0.95,"top_k":64,"reasoning_effort":"xhigh"}
    r=json.load(urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{sys.argv[1]}/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=900))
    T.append(r['usage']['completion_tokens']); S.append(r['timings']['predicted_per_second'])
print('tokens',T); print('rambles',sum(t>=6000 for t in T),'of',len(T),'| median tokens',sorted(T)[len(T)//2],'| avg tok/s',round(sum(S)/len(S),1))
