"""When the stock two-GPU writing is done: stop finish-full.py (it would load the old engine), load the new engine, log its RAM."""
import json, time, subprocess, urllib.request, ctypes
D = "D:/DualGPU/results/nemochonk-strata-0236-20261221/lfu"; L = D + "/peerpool-quick.log"; API = "http://127.0.0.1:7860"
def get(p): return json.load(urllib.request.urlopen(API + p, timeout=30))
def post(p, b): return json.load(urllib.request.urlopen(urllib.request.Request(API + p, data=json.dumps(b).encode(), headers={"Content-Type": "application/json"}, method="POST"), timeout=60))
def say(*a): open(L, "a").write(time.strftime("%H:%M:%S ") + " ".join(map(str, a)) + "\n")
def ram():
    o = subprocess.run(["powershell", "-NoProfile", "-Command", "$p=Get-Process strata-nemochonk -EA SilentlyContinue; '{0:N1} {1:N1}' -f (($p | Measure-Object WorkingSet64 -Sum).Sum/1GB), ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB)"], capture_output=True, text=True).stdout.split()
    return o
while "stock-peerpool temp 0 write short 2" not in open(L).read(): time.sleep(2)
subprocess.run(["powershell", "-NoProfile", "-Command", "Get-CimInstance Win32_Process | ? { $_.CommandLine -like ('*finish-fu' + 'll.py*') } | % { Stop-Process -Id $_.ProcessId -Force }"])
e, f = ram(); say(f"RAM stock-peerpool at the end: engine {e} GB, free {f} GB")
post("/api/start", {"id": "nemochonk-nano-95b", "preset": "nemochonk-0236-ultra-512k", "kernel": "strata-nemochonk", "params": [], "slot": 0}); say("Ultra 512K (new engine) loading")
time.sleep(30)
while get("/api/status")["slots"][0]["health"] != "ready": time.sleep(10)
e, f = ram(); say(f"new engine ready: RAM engine {e} GB, free {f} GB")
port = get("/api/status")["slots"][0]["port"]
b = {"messages": [{"role": "user", "content": "Write a Python function that parses an ISO-8601 duration into seconds, with tests."}], "max_tokens": 400, "temperature": 0.7}
urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=600).read()
e, f = ram(); say(f"new engine after writing: RAM engine {e} GB, free {f} GB"); say("all done")
