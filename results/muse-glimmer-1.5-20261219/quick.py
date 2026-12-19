# quick raw speed: quick.py <port> [max_tokens]  -> code and prose tok/s at temperature 0, reasoning low
import json,sys,urllib.request
U=f'http://127.0.0.1:{sys.argv[1]}/v1/chat/completions'; mx=int(sys.argv[2]) if len(sys.argv)>2 else 400
for n,c in (("code","Write a Python function that parses an ISO-8601 duration string like P3DT4H12M into seconds, with tests."),("prose","Write a detailed 600-word story about a lighthouse keeper who finds a message in a bottle.")):
    b={"messages":[{"role":"user","content":c}],"max_tokens":mx,"temperature":0,"reasoning_effort":"low"}
    r=json.load(urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=1800))
    print(n, round(r['timings']['predicted_per_second'],1), flush=True)
