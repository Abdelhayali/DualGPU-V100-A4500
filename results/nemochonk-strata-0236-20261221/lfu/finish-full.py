"""One round each: stock --peer-pool (already loading; RAM guard), then the engine before today, then the new engine back."""
import json, sys, time, subprocess, urllib.request, ctypes
sys.path.insert(0, "D:/Launcher/service/gui"); import speedtest
API = "http://127.0.0.1:7860"; D = "D:/DualGPU/results/nemochonk-strata-0236-20261221/lfu"
SPEED = "D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py"
def get(p): return json.load(urllib.request.urlopen(API + p, timeout=30))
def post(p, b): return json.load(urllib.request.urlopen(urllib.request.Request(API + p, data=json.dumps(b).encode(), headers={"Content-Type": "application/json"}, method="POST"), timeout=60))
def say(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
class MS(ctypes.Structure): _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("tot", ctypes.c_ulonglong), ("avail", ctypes.c_ulonglong)] + [(c, ctypes.c_ulonglong) for c in "abcde"]
def free_gb():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**30
def start(cfg):
    post("/api/start", {"id": "nemochonk-nano-95b", "preset": "nemochonk-0236-ultra-512k", "kernel": "strata-nemochonk", "params": [{"flag": "--strata-config", "value": cfg, "on": True}] if cfg else [], "slot": 0})
def wait_ready(label, guard):
    low = 99.0
    while True:
        time.sleep(5); f = free_gb(); low = min(low, f); s = get("/api/status")["slots"][0]
        if guard and f < 2.0: post("/api/stop", {"slot": 0}); say(f"{label}: RAM GUARD {f:.1f} GB free, unloaded (does not fit)"); return None
        if s["health"] == "ready": say(f"{label} ready, lowest free RAM {low:.1f} GB"); return s["port"]
        if s["health"] == "stopped": say(f"{label} failed to load"); return None
Q = [("What is 17 * 23? Answer with the number only.", "391"), ("What is the capital of Australia? One word.", "Canberra"),
     ("Write only a Python expression that reverses the string s.", "[::-1]")]
def quality(port, label):
    for q, want in Q:
        b = {"messages": [{"role": "user", "content": q}], "max_tokens": 1500, "temperature": 0.7, "top_p": 0.95}
        d = json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=600))
        a = d["choices"][0]["message"].get("content") or ""
        ok = want in a; open(D + "/results.jsonl", "a").write(json.dumps({"setup": label, "q": q, "ok": ok, "answer": a[-200:]}) + "\n")
        say(f"{label} check: {'right' if ok else 'WRONG'}: {q[:40]} -> {a.strip()[-60:]!r}")
def test(label, port, reps=((0.7, 1), (0, 1)), checks=False):
    if label == "stock-peerpool": say("stock-peerpool: reading already measured (1009 tok/s)")
    else:
      r = speedtest._one(port, "x", 32768, 64, "code"); r.update(setup=label, at=time.strftime("%H:%M:%S"))
      open(D + "/results.jsonl", "a").write(json.dumps(r) + "\n"); say(f"{label} read code {r.get('prompt_tokens')}: {r.get('read_tps'):.0f} tok/s, free RAM {free_gb():.1f} GB")
    if checks: quality(port, label)
    for t, n in reps:
        if free_gb() < 2.5: say(f"{label}: RAM GUARD before writing, stopping"); return
        out = subprocess.run([sys.executable, "-I", SPEED, str(port), "400", str(t), str(n)], capture_output=True, text=True, timeout=1800).stdout
        open(f"{D}/write-{label}-temp{t}.txt", "w").write(out)
        for l in out.strip().splitlines(): say(f"{label} temp {t} write", l)
port = wait_ready("stock-peerpool (two GPUs)", True)
if port: test("stock-peerpool", port, ((0.7, 3), (0, 2)), True)
start("configs/strata/test-ultra-512k-before.json"); time.sleep(10)
port = wait_ready("before (engine before today)", False)
if port: test("before", port)
start(None); say("Ultra 512K (new engine) loading")
wait_ready("Ultra 512K (new engine)", False); say("done")
