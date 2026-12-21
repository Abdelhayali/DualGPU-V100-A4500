"""After the quick stock test's writing: stock + --peer-pool (two cards + RAM pool), quick test, with a RAM guard
(free RAM < 2.5 GB -> unload at once). Then Ultra 512K on our engine."""
import json, sys, time, subprocess, urllib.request, ctypes
sys.path.insert(0, "D:/Launcher/service/gui"); import speedtest
API = "http://127.0.0.1:7860"; D = "D:/DualGPU/results/nemochonk-strata-0236-20261221/lfu"
SPEED = "D:/DualGPU/results/nemochonk-speed-20261220/nc_speed.py"
def get(p): return json.load(urllib.request.urlopen(API + p, timeout=30))
def post(p, b): return json.load(urllib.request.urlopen(urllib.request.Request(API + p, data=json.dumps(b).encode(), headers={"Content-Type": "application/json"}, method="POST"), timeout=60))
def say(*a): print(time.strftime("%H:%M:%S"), *a, flush=True)
class MS(ctypes.Structure): _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("tot", ctypes.c_ulonglong), ("avail", ctypes.c_ulonglong), ("a", ctypes.c_ulonglong), ("b", ctypes.c_ulonglong), ("c", ctypes.c_ulonglong), ("d", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong)]
def free_gb():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**30
while get("/api/llm")["active"]: time.sleep(5)
port0 = get("/api/status")["slots"][0]["port"]
for t in (0.7, 0):  # stock (one card + RAM), one round each
    out = subprocess.run([sys.executable, "-I", SPEED, str(port0), "400", str(t), "1"], capture_output=True, text=True, timeout=1800).stdout
    open(f"{D}/write-stock-temp{t}.txt", "w").write(out)
    for l in out.strip().splitlines(): say(f"stock temp {t} write", l)
ok = False
say(f"free RAM before: {free_gb():.1f} GB; loading stock + --peer-pool")
post("/api/start", {"id": "nemochonk-nano-95b", "preset": "nemochonk-0236-ultra-512k", "kernel": "strata-nemochonk", "params": [{"flag": "--strata-config", "value": "configs/strata/test-ultra-512k-stock-peerpool.json", "on": True}], "slot": 0})
low = 99.0
while True:
    time.sleep(10); f = free_gb(); low = min(low, f); s = get("/api/status")["slots"][0]
    if f < 2.5: post("/api/stop", {"slot": 0}); say(f"RAM GUARD: {f:.1f} GB free, unloaded (stock + --peer-pool does not fit)"); break
    if s["health"] == "ready": ok = True; say(f"stock-peerpool ready, lowest free RAM {low:.1f} GB"); break
    if s["health"] == "stopped": say("stock-peerpool failed to load"); break
if ok:
    port = s["port"]
    r = speedtest._one(port, "x", 32768, 64, "code"); r.update(setup="stock-peerpool", at=time.strftime("%H:%M:%S"))
    open(D + "/results.jsonl", "a").write(json.dumps(r) + "\n"); say(f"stock-peerpool read code {r.get('prompt_tokens')}: {r.get('read_tps'):.0f} tok/s, free RAM {free_gb():.1f} GB")
    for t in (0.7, 0):
        if free_gb() < 2.5: say("RAM GUARD during test, stopping"); break
        out = subprocess.run([sys.executable, "-I", SPEED, str(port), "400", str(t), "1"], capture_output=True, text=True, timeout=1800).stdout
        open(f"{D}/write-stock-peerpool-temp{t}.txt", "w").write(out)
        for l in out.strip().splitlines(): say(f"stock-peerpool temp {t} write", l)
post("/api/start", {"id": "nemochonk-nano-95b", "preset": "nemochonk-0236-ultra-512k", "kernel": "strata-nemochonk", "params": [], "slot": 0})
say("Ultra 512K (our engine) loading")
while get("/api/status")["slots"][0]["health"] != "ready": time.sleep(15)
say("Ultra ready, done")
