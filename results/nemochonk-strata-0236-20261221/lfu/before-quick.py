"""Ultra 512K (chunks 2048) on the new build: LFU promotion cache vs the old LRU (same build, NCX_PEER_PROMOTE_LFU=0),
and temperature 0.7 with and without guessing ahead (NCX_SPEC_GREEDY_ONLY=1). Waits for the model to be idle. Ends with the LFU setup loaded (the hard suite runs on it next)."""
import json, sys, time, subprocess, urllib.request
sys.path.insert(0, "D:/Launcher/service/gui"); import speedtest
API = "http://127.0.0.1:7860"; D = "D:/DualGPU/results/nemochonk-strata-0236-20261221/lfu"; OUT = D + "/results.jsonl"
SPEED = "D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py"
def get(p): return json.load(urllib.request.urlopen(API + p, timeout=30))
def post(p, b): return json.load(urllib.request.urlopen(urllib.request.Request(API + p, data=json.dumps(b).encode(), headers={"Content-Type": "application/json"}, method="POST"), timeout=60))
def say(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
def idle():
    while get("/api/llm")["active"]: time.sleep(10)
def load(cfg, label):
    idle()
    params = [{"flag": "--strata-config", "value": cfg, "on": True}] if cfg else []
    if get("/api/status")["slots"][0]["health"] not in ("loading",):  # already loading this test setup: just wait
      post("/api/start", {"id": "nemochonk-nano-95b", "preset": "nemochonk-0236-ultra-512k", "kernel": "strata-nemochonk", "params": params, "slot": 0}); t0 = time.time(); last = 0
    while True:
        time.sleep(15); s = get("/api/status")["slots"][0]
        if s["health"] == "ready": say(f"{label} ready in {time.time()-t0:.0f}s"); return s["port"]
        if s["health"] == "stopped": raise SystemExit(f"{label} failed to load")
        if time.time() - last > 55: say(f"loading {label}: {s.get('load')}"); last = time.time()
def write(port, label, temp, reps):
    idle(); out = subprocess.run([sys.executable, "-I", SPEED, str(port), "400", str(temp), str(reps)], capture_output=True, text=True, timeout=3600).stdout
    open(f"{D}/write-{label}-temp{temp}.txt", "w").write(out)
    for l in out.strip().splitlines(): say(f"{label} temp {temp} write", l)
Q = [("What is 17 * 23? Answer with the number only.", "391"), ("What is the capital of Australia? One word.", "Canberra"),
     ("Write only a Python expression that reverses the string s.", "[::-1]")]
def quality(port, label):
    for q, want in Q:
        idle(); b = {"messages": [{"role": "user", "content": q}], "max_tokens": 1500, "temperature": 0.7, "top_p": 0.95}
        d = json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=600))
        a = d["choices"][0]["message"].get("content") or ""
        ok = want in a; open(OUT, "a").write(json.dumps({"setup": label, "q": q, "ok": ok, "answer": a[-200:]}) + "\n")
        say(f"{label} check: {'right' if ok else 'WRONG'}: {q[:40]} -> {a.strip()[-60:]!r}")
SETUPS = [(n, [(0.7, 1), (0, 1)]) for n in sys.argv[1:]]
for name, temps in SETUPS:
    port = load(f"configs/strata/test-ultra-512k-{name}.json", name)
    speedtest._warm(port, "x")
    idle(); r = speedtest._one(port, "x", 32768, 64, "code"); r.update(setup=name, at=time.strftime("%H:%M:%S"))
    open(OUT, "a").write(json.dumps(r) + "\n"); say(f"{name} read code {r.get('prompt_tokens')}: {r.get('read_tps'):.0f} tok/s")
    pass
    for t, n in temps: write(port, name, t, n)
post("/api/start", {"id": "nemochonk-nano-95b", "preset": "nemochonk-0236-ultra-512k", "kernel": "strata-nemochonk", "params": [], "slot": 0}); say("Ultra 512K (new engine) loading, done")
