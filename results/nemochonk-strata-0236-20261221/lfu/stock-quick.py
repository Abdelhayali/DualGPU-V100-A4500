"""Quick stock test (RAM nearly full): wait until the stock load is ready, read 32K code once, write 1 round at 0.7 and 0, then load Ultra 512K (our engine)."""
import json, sys, time, subprocess, urllib.request
sys.path.insert(0, "D:/Launcher/service/gui"); import speedtest
API = "http://127.0.0.1:7860"; D = "D:/DualGPU/results/nemochonk-strata-0236-20261221/lfu"
SPEED = "D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py"
def get(p): return json.load(urllib.request.urlopen(API + p, timeout=30))
def post(p, b): return json.load(urllib.request.urlopen(urllib.request.Request(API + p, data=json.dumps(b).encode(), headers={"Content-Type": "application/json"}, method="POST"), timeout=60))
def say(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
while True:
    s = get("/api/status")["slots"][0]
    if s["health"] == "ready": break
    if s["health"] == "stopped": say("stock failed to load"); break
    time.sleep(10)
if s["health"] == "ready":
    port = s["port"]; say("stock ready")
    r = speedtest._one(port, "x", 32768, 64, "code"); r.update(setup="stock", at=time.strftime("%H:%M:%S"))
    open(D + "/results.jsonl", "a").write(json.dumps(r) + "\n"); say(f"stock read code {r.get('prompt_tokens')}: {r.get('read_tps'):.0f} tok/s")
    for t in (0.7, 0):
        out = subprocess.run([sys.executable, "-I", SPEED, str(port), "400", str(t), "1"], capture_output=True, text=True, timeout=1800).stdout
        open(f"{D}/write-stock-temp{t}.txt", "w").write(out)
        for l in out.strip().splitlines(): say(f"stock temp {t} write", l)
post("/api/start", {"id": "nemochonk-nano-95b", "preset": "nemochonk-0236-ultra-512k", "kernel": "strata-nemochonk", "params": [], "slot": 0})
say("Ultra 512K (our engine) loading"); 
while get("/api/status")["slots"][0]["health"] != "ready": time.sleep(15)
say("Ultra ready, done")
