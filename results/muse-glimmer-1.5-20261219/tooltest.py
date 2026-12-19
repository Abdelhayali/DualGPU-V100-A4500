# tool-call check: tooltest.py <port> <runs> -> counts answers, tool calls and server errors
import json,sys,urllib.request,urllib.error
U=f'http://127.0.0.1:{sys.argv[1]}/v1/chat/completions'
tools=[{"type":"function","function":{"name":"list_files","description":"List files in a folder","parameters":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}}},
       {"type":"function","function":{"name":"read_file","description":"Read a file","parameters":{"type":"object","properties":{"path":{"type":"string"},"name":{"type":"string"}},"required":["path"]}}},
       {"type":"function","function":{"name":"write_file","description":"Write a file","parameters":{"type":"object","properties":{"path":{"type":"string"},"content":{"type":"string"}},"required":["path","content"]}}}]
Q=["Explore the files in the folder /work and tell me what is there.","Read /work/notes.txt and summarize it.","Create a small HTML page in /work/index.html with a heading and a button.","Look at the attached files in /work/uploads, then build a simple endless runner game in one HTML file."]
ok=call=err=0
for k in range(int(sys.argv[2])):
    b={"messages":[{"role":"system","content":"You are a coding agent. Use the tools."},{"role":"user","content":Q[k%len(Q)]}],"tools":tools,"max_tokens":3000,"reasoning_effort":"xhigh"}
    try:
        r=json.load(urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=900))
        m=r['choices'][0]['message']; ok+=1; call+=bool(m.get('tool_calls'))
        print(k,'ok',r['choices'][0]['finish_reason'],[t['function']['name'] for t in m.get('tool_calls') or []],(m.get('content') or '')[:50].replace('\n',' '),flush=True)
    except urllib.error.HTTPError as e:
        err+=1; print(k,'ERROR',e.code,e.read()[:160],flush=True)
print('answers',ok,'tool calls',call,'errors',err)
