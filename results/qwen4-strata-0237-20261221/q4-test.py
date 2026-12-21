"""Qwen4-35B-A3B GSQ-RCO Q4_K_S + BF16 n-gram table, A4500, 1M: Strata 0.2.33 (engine 0.1.83) vs 0.2.37 (0.1.89).
Per setup: load, RAM, read 32K code, 3 checks, write at temp 0 x2 and 0.7 x1, RAM. RAM guard: free < 2.5 GB -> unload.
The last setup stays loaded (accuracy test next)."""
import json, sys, time, subprocess, urllib.request, ctypes
sys.path.insert(0, "D:/Launcher/service/gui"); import speedtest
API = "http://127.0.0.1:7860"; D = "D:/DualGPU/results/qwen4-strata-0237-20261221"
SPEED = "D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py"
CFG = {"old": "configs/strata/qwen4-a4500-0233-dflash2-q4-k-s-bf16-maxspeed-1m.json", "new": "configs/strata/test-qwen4-a4500-0237-q4ks.json", "newdef": "configs/strata/test-qwen4-a4500-0237-q4ks-default.json", "ud": "configs/strata/test-qwen4-a4500-0237-ud-q4kxl.json"}
def get(p): return json.load(urllib.request.urlopen(API + p, timeout=30))
def post(p, b): return json.load(urllib.request.urlopen(urllib.request.Request(API + p, data=json.dumps(b).encode(), headers={"Content-Type": "application/json"}, method="POST"), timeout=60))
def say(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
class MS(ctypes.Structure): _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("tot", ctypes.c_ulonglong), ("avail", ctypes.c_ulonglong)] + [(c, ctypes.c_ulonglong) for c in "abcde"]
def free_gb():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**30
def eng_gb():
    o = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-Process strata,strata-nemochonk -EA SilentlyContinue | Measure-Object WorkingSet64 -Sum).Sum/1GB"], capture_output=True, text=True).stdout.strip()
    try: return float(o)
    except: return 0.0
Q = [("What is 17 * 23? Answer with the number only.", "391"), ("What is the capital of Australia? One word.", "Canberra"),
     ("Write only a Python expression that reverses the string s.", "[::-1]")]
for name in sys.argv[1:]:
    post("/api/stop", {"slot": 0}); time.sleep(15)
    say(f"{name}: free RAM {free_gb():.1f} GB, loading")
    post("/api/start", {"id": "qwen4-a4500", "preset": "strata-0233-dflash2-q4ks-a4500-maxspeed-1m", "kernel": "strata-q4-0177", "params": [{"flag": "--strata-config", "value": CFG[name], "on": True}], "slot": 0})
    time.sleep(20); low = 99
    while True:
        f = free_gb(); low = min(low, f); s = get("/api/status")["slots"][0]
        if f < 2.5: post("/api/stop", {"slot": 0}); say(f"{name}: RAM GUARD {f:.1f} GB, unloaded"); s = None; break
        if s["health"] == "ready": break
        if s["health"] == "stopped": say(f"{name}: failed to load"); s = None; break
        time.sleep(5)
    if not s: continue
    port = s["port"]; say(f"{name} ready: engine {eng_gb():.1f} GB, free {free_gb():.1f} GB (lowest {low:.1f})")
    r = speedtest._one(port, "x", 32768, 64, "code"); r.update(setup=name, at=time.strftime("%H:%M:%S"))
    open(D + "/results.jsonl", "a").write(json.dumps(r) + "\n"); say(f"{name} read code {r.get('prompt_tokens')}: {r.get('read_tps'):.0f} tok/s")
    for q, want in Q:
        b = {"messages": [{"role": "user", "content": q}], "max_tokens": 3000, "temperature": 0.7, "top_p": 0.95}
        d = json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=900))
        a = d["choices"][0]["message"].get("content") or ""; ok = want in a
        open(D + "/results.jsonl", "a").write(json.dumps({"setup": name, "q": q, "ok": ok, "answer": a[-200:]}) + "\n")
        say(f"{name} check: {'right' if ok else 'WRONG'}: {q[:40]} -> {a.strip()[-50:]!r}")
    for t, n in ((0, 2), (0.7, 1)):
        out = subprocess.run([sys.executable, "-I", SPEED, str(port), "400", str(t), str(n)], capture_output=True, text=True, timeout=1800).stdout
        open(f"{D}/write-{name}-temp{t}.txt", "w").write(out)
        for l in out.strip().splitlines(): say(f"{name} temp {t} write", l)
    say(f"{name} after writing: engine {eng_gb():.1f} GB, free {free_gb():.1f} GB")
say("done")
