import json, sys, time, subprocess, urllib.request
sys.path.insert(0, "D:/Launcher/service/gui"); import speedtest
API = "http://127.0.0.1:7860"; OUT = "D:/DualGPU/results/nemochonk-strata-0236-20261221/chunks/results.jsonl"
def get(p): return json.load(urllib.request.urlopen(API + p, timeout=30))
def say(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
while get("/api/llm")["active"]: say("model busy, waiting"); time.sleep(10)
r = urllib.request.Request(API + "/api/start", data=json.dumps({"id": "nemochonk-nano-95b", "preset": "nemochonk-0236-ultra-512k", "kernel": "strata-nemochonk",
    "params": [{"flag": "--strata-config", "value": "configs/strata/test-ultra-512k-t4096.json", "on": True}], "slot": 0}).encode(), headers={"Content-Type": "application/json"}, method="POST")
urllib.request.urlopen(r, timeout=60); t0 = time.time()
while True:
    time.sleep(15); s = get("/api/status")["slots"][0]
    if s["health"] == "ready": say(f"tmax 4096 ready in {time.time()-t0:.0f}s"); break
    if s["health"] == "stopped": raise SystemExit("tmax 4096 failed to load")
    if int(time.time() - t0) % 60 < 15: say(f"loading tmax 4096: {s.get('load')}")
port = s["port"]; speedtest._warm(port, "x")
for kind, size in [("words", 32768), ("code", 8192), ("code", 32768), ("code", 100000)]:
    while get("/api/llm")["active"]: time.sleep(10)
    res = speedtest._one(port, "x", size, 64, kind); res.update(tmax="4096", text=kind, asked=size, at=time.strftime("%H:%M:%S"))
    open(OUT, "a").write(json.dumps(res) + "\n"); say(f"tmax 4096 {kind} {size}: read_tps {res.get('read_tps')}, prompt_tokens {res.get('prompt_tokens')}")
out = subprocess.run([sys.executable, "-I", "D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py", str(port), "400", "0", "2"], capture_output=True, text=True, timeout=1800).stdout
open("D:/DualGPU/results/nemochonk-strata-0236-20261221/chunks/write-t4096.txt", "w").write(out)
for l in out.strip().splitlines(): say("write t4096", l)
say("done")
