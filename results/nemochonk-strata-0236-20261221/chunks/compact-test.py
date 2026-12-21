"""Compact 512K: prompt reading (words and code) and writing with prefill chunks of 512 / 2048 / 4096.
Waits for the app builds to end (they take the CPU), then for the model to be idle. Ends with Ultra 512K loaded."""
import json, os, sys, time, subprocess, urllib.request
sys.path.insert(0, "D:/Launcher/service/gui"); import speedtest
API = "http://127.0.0.1:7860"; D = "D:/DualGPU/results/nemochonk-strata-0236-20261221/chunks"; OUT = D + "/compact-results.jsonl"
BUILD = "C:/Users/Abdelhay_/AppData/Local/Temp/claude/s/045910719061/scratchpad/build-123.txt"
def get(p): return json.load(urllib.request.urlopen(API + p, timeout=30))
def post(p, b): return json.load(urllib.request.urlopen(urllib.request.Request(API + p, data=json.dumps(b).encode(), headers={"Content-Type": "application/json"}, method="POST"), timeout=60))
def say(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def idle():
    while get("/api/llm")["active"]: time.sleep(10)
def load(preset, cfg, label):
    s = get("/api/status")["slots"][0]
    if s.get("preset") == preset and s["health"] in ("loading", "ready"):   # already loading (started before the builds ended)
        while s["health"] != "ready":
            time.sleep(15); s = get("/api/status")["slots"][0]
            if s["health"] == "stopped": raise SystemExit(f"{label} failed to load")
        say(f"{label} ready"); return s["port"]
    idle()
    params = [{"flag": "--strata-config", "value": cfg, "on": True}] if cfg else []
    post("/api/start", {"id": "nemochonk-nano-95b", "preset": preset, "kernel": "strata-nemochonk", "params": params, "slot": 0}); t0 = time.time(); last = 0
    while True:
        time.sleep(15); s = get("/api/status")["slots"][0]
        if s["health"] == "ready": say(f"{label} ready in {time.time()-t0:.0f}s"); return s["port"]
        if s["health"] == "stopped": raise SystemExit(f"{label} failed to load")
        if time.time() - last > 55: say(f"loading {label}: {s.get('load')}"); last = time.time()
say("waiting for the app builds to finish (they use the CPU)")
while not (os.path.exists(BUILD) and "Android exit" in open(BUILD).read()): time.sleep(20)
say("builds done")
for t in ("2048",):
    port = load("nemochonk-0236-fast-512k", "configs/strata/nemochonk-hybrid-0236-fast-512k.json", f"Compact chunks {t}")
    speedtest._warm(port, "x")
    for kind, size in [("words", 32768), ("code", 8192), ("code", 32768), ("code", 100000)]:
        idle(); r = speedtest._one(port, "x", size, 64, kind); r.update(pack="compact", tmax=t, text=kind, asked=size, at=time.strftime("%H:%M:%S"))
        open(OUT, "a").write(json.dumps(r) + "\n"); say(f"Compact chunks {t} {kind} {r.get('prompt_tokens')}: reading {r.get('read_tps'):.0f} tok/s")
    idle(); out = subprocess.run([sys.executable, "-I", "D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py", str(port), "400", "0", "2"], capture_output=True, text=True, timeout=1800).stdout
    open(f"{D}/write-compact-t{t}.txt", "w").write(out)
    for l in out.strip().splitlines(): say(f"Compact chunks {t} write", l)
load("nemochonk-0236-ultra-512k", None, "Ultra 512K (chunks 2048)")
say("done")
