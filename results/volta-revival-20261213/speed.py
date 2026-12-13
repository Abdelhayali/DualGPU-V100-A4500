import json,sys,time,urllib.request
U="http://127.0.0.1:8080/v1/chat/completions"
P={"code":"Write a complete Python implementation of an LRU cache class with get/put, plus unit tests.",
   "prose":"Write a short story about a lighthouse keeper who finds a message in a bottle.",
   "tech":"Explain how TCP congestion control works: slow start, congestion avoidance, fast retransmit and fast recovery."}
for k,p in P.items():
  for i in range(2):
    b=json.dumps({"model":"qwen4-35b-a3b","messages":[{"role":"user","content":p}],"max_tokens":600,"temperature":0,"stream":True,"chat_template_kwargs":{"enable_thinking":False}}).encode()
    t=time.time(); first=None; n=0; last=None
    with urllib.request.urlopen(urllib.request.Request(U,b,{"Content-Type":"application/json"}),timeout=900) as r:
      for line in r:
        line=line.decode().strip()
        if not line.startswith("data:") or line.endswith("[DONE]"): continue
        d=json.loads(line[5:])
        if d.get("usage"): last=d["usage"]
        if d.get("choices") and d["choices"][0].get("delta",{}).get("content"):
          if first is None: first=time.time()
    end=time.time(); n=(last or {}).get("completion_tokens",0)
    print(sys.argv[1],k,i,"tokens",n,"ttft",round(first-t,2),"gen tok/s",round((n-1)/(end-first),1) if n>1 else None,flush=True)
