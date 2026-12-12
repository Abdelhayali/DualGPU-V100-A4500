import json,sys,time,urllib.request
U="http://127.0.0.1:8901/v1/chat/completions"
P={"code":"Write a complete Python implementation of an LRU cache class with get/put, plus unit tests.",
   "prose":"Write a short story about a lighthouse keeper who finds a message in a bottle.",
   "tech":"Explain how TCP congestion control works: slow start, congestion avoidance, fast retransmit and fast recovery."}
for k,p in P.items():
  for i in range(2):
    b=json.dumps({"model":"q","messages":[{"role":"user","content":p}],"max_tokens":600,"temperature":0,"chat_template_kwargs":{"enable_thinking":False}}).encode()
    t=time.time(); r=json.load(urllib.request.urlopen(urllib.request.Request(U,b,{"Content-Type":"application/json"}),timeout=900))
    tm=r.get("timings",{}); print(sys.argv[1] if len(sys.argv)>1 else "",k,i,"gen",round(tm.get("predicted_per_second",0),1),"n",tm.get("predicted_n"),"pp",round(tm.get("prompt_per_second",0),1),"acc",tm.get("draft_n_accepted"),"/",tm.get("draft_n"),flush=True)
