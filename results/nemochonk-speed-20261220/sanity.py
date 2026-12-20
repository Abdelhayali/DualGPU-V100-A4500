# answers still right after an engine change: sanity.py <port> -> PASS/FAIL per check (temperature 0 and 0.7)
import json,sys,random,urllib.request
U=f'http://127.0.0.1:{sys.argv[1]}/v1/chat/completions'
def ask(msgs,mx=200,temp=0):
    b={"messages":msgs,"max_tokens":mx,"temperature":temp,"top_p":0.95}
    r=json.load(urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=3600))
    m=r['choices'][0]['message']; return (m.get('content') or '')
W=['road','school','park','budget','river','city','plan','tax','bridge','vote','market','winter','garden','engine','letter']
def needle(n,temp):
    random.seed(n*7+int(temp*10)); code=str(random.randint(100000,999999)); words=[random.choice(W) for _ in range(int(n*0.9))]
    k=len(words)//3; words.insert(k,f". The secret access code is {code}. ")
    a=ask([{"role":"user","content":"Read this text:\n"+' '.join(words)+"\n\nWhat is the secret access code? Reply with the number only."}],300,temp)
    return code in a, f"needle {n} tokens temp {temp}: wanted {code}, got {a.strip()[:40]!r}"
ok=True
for temp in (0,0.7):
    a=ask([{"role":"user","content":"In one word: what is the capital of France?"}],300,temp); p='paris' in a.lower(); ok&=p; print('PASS' if p else 'FAIL',f"capital temp {temp}: {a.strip()[:40]!r}",flush=True)
    a=ask([{"role":"user","content":"What is 17*23+5? Reply with the number only."}],300,temp); p='396' in a; ok&=p; print('PASS' if p else 'FAIL',f"arith temp {temp}: {a.strip()[:40]!r}",flush=True)
    a=ask([{"role":"user","content":"Write a Python function fib(n) that returns the n-th Fibonacci number (fib(10)=55). Code only."}],300,temp)
    try:
        src=a.split('```')[1] if '```' in a else a
        src=src[6:] if src.startswith('python') else src
        g={}; exec(src,g); p=g['fib'](10)==55
    except Exception as e: p=False
    ok&=p; print('PASS' if p else 'FAIL',f"code temp {temp}: fib(10)==55",flush=True)
    for n in (3000,12000):
        p,msg=needle(n,temp); ok&=p; print('PASS' if p else 'FAIL',msg,flush=True)
# a multi-turn chat (prompt cache + cached experts): the model must recall the first turn
msgs=[{"role":"user","content":"Remember this: my cat is called Zorbix and my bike is green. Say OK."}]
msgs.append({"role":"assistant","content":ask(msgs,300)}); msgs.append({"role":"user","content":"Write two sentences about the sea."})
msgs.append({"role":"assistant","content":ask(msgs,300,0.7)}); msgs.append({"role":"user","content":"What is my cat called and what colour is my bike?"})
a=ask(msgs,300); p='zorbix' in a.lower() and 'green' in a.lower(); ok&=p; print('PASS' if p else 'FAIL',f"chat recall: {a.strip()[:60]!r}",flush=True)
print('ALL PASS' if ok else 'SOME FAILED')
