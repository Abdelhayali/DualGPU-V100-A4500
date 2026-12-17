"""Load a launcher preset on slot 0, measure speed (3 prompts x2), long prompts and the full hard suite, then stop it.
Usage: python -I finalize.py preset [preset ...]"""
import json, os, subprocess, sys, time, urllib.request
from pathlib import Path
HERE = Path(__file__).parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "strata-0229")); import benchmark as b
L = "http://127.0.0.1:7860"
def post(path, body):
    return json.loads(urllib.request.urlopen(urllib.request.Request(L + path, json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=120).read())
for preset in sys.argv[1:]:
    post("/api/stop", {"slot": 0}); time.sleep(10)
    post("/api/start", {"id": "qwen4-35b-a3b", "preset": preset, "kernel": "strata-q4-0177", "slot": 0, "params": []})
    t = time.monotonic(); ok = False
    while time.monotonic() - t < 1500:
        time.sleep(10)
        try:
            st = json.loads(urllib.request.urlopen(L + "/api/status", timeout=15).read())
            if time.monotonic() - t > 40 and st.get("health") == "ready": ok = True; break
            if time.monotonic() - t > 60 and st.get("health") in ("stopped", "exited", "error"): break
        except Exception: pass
    print(preset, "ready" if ok else "FAILED", round(time.monotonic() - t), "s", flush=True)
    if not ok: continue
    res = []
    for rep in range(2):
        for n, p in b.PROMPTS.items():
            d = json.loads(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8900/v1/chat/completions", json.dumps(b.body(p, 512)).encode(), {"Content-Type": "application/json"}), timeout=900).read())
            r = dict(label=preset, test=n, rep=rep, tps=(d.get("timings") or {}).get("predicted_per_second")); res.append(r); print(json.dumps(r), flush=True)
    (HERE / f"final-{preset}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    subprocess.run([sys.executable, "-I", str(HERE / "longp.py"), "final-" + preset, "8900", "16", "64", "256"], cwd=HERE)
    e = os.environ.copy(); e.update(EVAL_THINKING="1", EVAL_TOKEN_SCALE="5")
    subprocess.run([sys.executable, "-I", str(ROOT / "tools/eval/run_eval_hard.py"), "--port", "8900", "--label", "hard-final-" + preset, "--out-dir", "../../results/v100-kernel-20261217/hard"], env=e)
post("/api/stop", {"slot": 0})
print("FINALEND", flush=True)
