"""Where the V100's memory goes while the engine loads: start the server like prof.py, sample the card's used memory every 50 ms
(nvidia-smi --loop-ms) and stamp each new engine-log line with the memory in use when it appeared.
Usage: python -I vram_map.py label config.json [ENV=VALUE ...]   -> <label>.vram.txt"""
import json, os, subprocess, sys, threading, time, urllib.request
from pathlib import Path
HERE = Path(__file__).parent
PORT = 8960
label, cfgpath = sys.argv[1], Path(sys.argv[2])
cfg = json.loads(cfgpath.read_text(encoding="utf-8"))
elog = HERE / f"{label}.engine.log"
if elog.exists(): elog.unlink()
cfg["log"] = str(elog).replace("\\", "/")
run_cfg = HERE / "cfg" / f"{label}.json"; run_cfg.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
rows = [l.split(", ") for l in subprocess.check_output(["nvidia-smi", "--query-gpu=index,name,uuid", "--format=csv,noheader"], text=True).splitlines()]
idx, uuid = [(r[0], r[2]) for r in rows if "V100" in r[1]][0]
env = os.environ.copy()
env.update(CUDA_DEVICE_ORDER="PCI_BUS_ID", CUDA_VISIBLE_DEVICES=uuid, PYTHONIOENCODING="utf-8", PYTHONPATH=cfg["cwd"])
for kv in sys.argv[3:]:
    k, v = kv.split("=", 1); env[k] = v
mem = [0]
def sample():
    p = subprocess.Popen(["nvidia-smi", "-i", idx, "--query-gpu=memory.used", "--format=csv,noheader,nounits", "--loop-ms=50"], stdout=subprocess.PIPE, text=True)
    for line in p.stdout:
        try: mem[0] = int(line.strip())
        except ValueError: pass
threading.Thread(target=sample, daemon=True).start()
time.sleep(1.5)
out = open(HERE / f"{label}.server.log", "w", encoding="utf-8")
p = subprocess.Popen([sys.executable, "-m", "serve.server", "--engine", "strata", "--config", str(run_cfg), "--port", str(PORT),
                      "--no-api-key", "--host", "127.0.0.1"], cwd=cfg["cwd"], env=env, stdout=out, stderr=subprocess.STDOUT)
stamped, pos, t0, ready, last = [], 0, time.monotonic(), None, mem[0]
stamped.append((0.0, mem[0], "(before start)"))
while time.monotonic() - t0 < 900 and p.poll() is None:
    time.sleep(0.05)
    if elog.exists():
        with open(elog, "r", encoding="utf-8", errors="replace") as f:
            f.seek(pos); chunk = f.read(); pos = f.tell()
        for line in chunk.splitlines():
            if line.strip(): stamped.append((time.monotonic() - t0, mem[0], line[:150]))
    if ready is None and int(time.monotonic() - t0) % 3 == 0:
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORT}/v1/models", timeout=1).read(); ready = time.monotonic()
        except Exception: pass
    if ready and time.monotonic() - ready > 8: break
time.sleep(1); stamped.append((time.monotonic() - t0, mem[0], "(loaded, idle)"))
with open(HERE / f"{label}.vram.txt", "w", encoding="utf-8") as f:
    prev = stamped[0][1]
    for t, m, line in stamped:
        f.write(f"{t:7.1f}s {m:6d} MiB {m - prev:+6d}  {line}\n"); prev = m
p.terminate()
try: p.wait(30)
except Exception: p.kill()
subprocess.run(["taskkill", "/F", "/IM", "strata.exe"], capture_output=True)
print("DONE", flush=True)
