"""Ultra 512K reading speed on code-like text vs plain words, with prefill chunks (--tmax) of 512 / 1024 / 2048.
Waits until the model has been idle for 2 minutes. Then reloads the normal Ultra 512K setup."""
import json, sys, time, urllib.request
sys.path.insert(0, "D:/Launcher/service/gui")
import speedtest

API = "http://127.0.0.1:7860"
OUT = "D:/DualGPU/results/nemochonk-strata-0236-20261221/chunks/results.jsonl"
SETUPS = [("512", None), ("1024", "configs/strata/test-ultra-512k-t1024.json"), ("2048", "configs/strata/test-ultra-512k-t2048.json")]
TESTS = [("words", 32768), ("code", 8192), ("code", 32768), ("code", 100000)]

def get(p): return json.load(urllib.request.urlopen(API + p, timeout=30))
def post(p, b):
    r = urllib.request.Request(API + p, data=json.dumps(b).encode(), headers={"Content-Type": "application/json"}, method="POST")
    return json.load(urllib.request.urlopen(r, timeout=60))
def say(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)

def wait_idle(secs=120):
    quiet = 0
    while quiet < secs:
        busy = bool(get("/api/llm")["active"])
        quiet = 0 if busy else quiet + 10
        if busy: say("model busy, waiting")
        time.sleep(10)

def load(cfg, preset_label):
    params = [{"flag": "--strata-config", "value": cfg, "on": True}] if cfg else []
    post("/api/start", {"id": "nemochonk-nano-95b", "preset": "nemochonk-0236-ultra-512k", "kernel": "strata-nemochonk", "params": params, "slot": 0})
    t0 = time.time()
    while True:
        time.sleep(15)
        s = get("/api/status")["slots"][0]
        if s.get("health") == "ready": say(f"{preset_label} ready in {time.time()-t0:.0f}s"); return
        if s.get("health") == "stopped": raise SystemExit(f"{preset_label} failed to load: see its log")
        if int(time.time() - t0) % 60 < 15: say(f"loading {preset_label}: {s.get('load')}")

def run(label):
    port = get("/api/status")["slots"][0]["port"]
    speedtest._warm(port, "x")
    for kind, size in TESTS:
        wait_idle(10)
        r = speedtest._one(port, "x", size, 64, kind)
        r.update(tmax=label, text=kind, asked=size, at=time.strftime("%H:%M:%S"))
        open(OUT, "a").write(json.dumps(r) + "\n")
        say(f"tmax {label} {kind} {size}: " + ", ".join(f"{k} {v}" for k, v in r.items() if k not in ("tmax", "text", "asked", "at")))

say("starting now (user asked)"); wait_idle(10)
for label, cfg in SETUPS:
    if cfg:
        wait_idle(10); load(cfg, f"tmax {label}")
    run(label)
wait_idle(10); load(None, "normal Ultra 512K (tmax 512)")
say("done")
