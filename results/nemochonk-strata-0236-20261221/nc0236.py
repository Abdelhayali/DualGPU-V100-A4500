import json, time, subprocess, sys, urllib.request
API="http://127.0.0.1:7860"; R="D:/DualGPU/results/nemochonk-speed-20261220"
def call(m,p,b=None):
    r=urllib.request.Request(API+p,data=json.dumps(b).encode() if b is not None else None,headers={"Content-Type":"application/json"},method=m)
    return json.load(urllib.request.urlopen(r,timeout=60))
for name in sys.argv[1:]:
    call("POST","/api/stop",{"slot":0}); time.sleep(8)
    call("POST","/api/start",{"id":"nemochonk-nano-95b","preset":"nemochonk-compact-hybrid-both-512k","kernel":"strata-nemochonk",
        "params":[{"flag":"--strata-config","value":f"configs/strata/test-0236-{name}.json","on":True}],"slot":0})
    t0=time.time(); h=""
    for _ in range(300):
        time.sleep(4); s=call("GET","/api/status")["slots"][0]; h=s["health"]
        if h in ("ready","stopped","error"): break
    print(f"== {name}: {h} after {time.time()-t0:.0f} s", flush=True)
    if h!="ready":
        print("\n".join(str(l) for l in (s.get("log") or [])[-12:]), flush=True); continue
    for cmd in (["nc_prefill.py","8900","1500","8000","30000"], ["nc_speed.py","8900","400","0","2"]):
        out=subprocess.run([sys.executable,"-I",f"{R}/{cmd[0]}"]+cmd[1:],capture_output=True,text=True,timeout=3600)
        print(out.stdout.strip()[-1500:], out.stderr.strip()[-300:], flush=True)
call("POST","/api/stop",{"slot":0})
