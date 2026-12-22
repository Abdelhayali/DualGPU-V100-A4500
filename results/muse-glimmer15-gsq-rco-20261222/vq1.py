# vq1.py <port> <kind>: ask one of the quick prompts on a running server and print the answer (sanity check of the text)
import json,sys,urllib.request
P={"code":("Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests.",500),
   "reason":("A list starts as [3, 8, 1, 9, 4, 7]. Apply 20 steps: on odd steps move the first element to the end, on even steps swap the first two elements. Show the list after every step, then give the final list.",300)}
q,mx=P[sys.argv[2]]
b={"model":"muse-glimmer-1.5","messages":[{"role":"user","content":q}],"max_tokens":mx,"temperature":0,"reasoning_effort":"low"}
r=json.load(urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{sys.argv[1]}/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=900))
m=r['choices'][0]['message']; t=r['timings']
print('--- reasoning:',(m.get('reasoning_content') or '')[:300].replace('\n',' | '))
print('--- answer:\n'+(m.get('content') or '')[:1800])
print('--- %.1f tok/s, %d tokens'%(t['predicted_per_second'],t['predicted_n']))
