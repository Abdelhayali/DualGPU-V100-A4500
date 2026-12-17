"""Profile the V100 engine: start the Strata server directly (not through the launcher) on the V100 alone with the engine's own
timers on, send the three speed prompts (512 tokens each, twice), keep the server log. Port 8960.
Usage: python -I prof.py label config.json [ENV=VALUE ...]"""
import json, os, subprocess, sys, time, urllib.request
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "strata-0229"))
import benchmark as bench
PORT = int(os.environ.get("PROF_PORT", "8960"))
label, cfgpath = sys.argv[1], Path(sys.argv[2])
cfg = json.loads(cfgpath.read_text(encoding="utf-8"))
cfg["log"] = str(HERE / f"{label}.engine.log").replace("\\", "/")
run_cfg = HERE / "cfg" / f"{label}.json"
run_cfg.parent.mkdir(exist_ok=True)
run_cfg.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
_rows = [l.split(", ") for l in subprocess.check_output(["nvidia-smi", "--query-gpu=index,name,uuid", "--format=csv,noheader"], text=True).splitlines()]
_card = [r for r in _rows if os.environ.get("PROF_GPU", "V100") in r[1]][0]
uuid = _card[2]
cfg["gpu"] = int(_card[0])   # the server picks the card by nvidia-smi's number
run_cfg.write_text(json.dumps(cfg, indent=1), encoding="utf-8")
env = os.environ.copy()
env.update(PYTHONIOENCODING="utf-8", PYTHONPATH=cfg["cwd"],
           STRATA_DECODE_TIMING="1", STRATA_VERIFY_PROFILE="1", STRATA_DRAFT_TIMING="1", STRATA_INK_DFLASH2_PROF="1")
for kv in sys.argv[3:]:
    if kv.startswith("-"):
        env.pop(kv[1:], None); continue
    k, v = kv.split("=", 1); env[k] = v
out = open(HERE / f"{label}.server.log", "w", encoding="utf-8")
p = subprocess.Popen([sys.executable, "-m", "serve.server", "--engine", "strata", "--config", str(run_cfg), "--port", str(PORT),
                      "--no-api-key", "--host", "127.0.0.1"], cwd=cfg["cwd"], env=env, stdout=out, stderr=subprocess.STDOUT)
URL = f"http://127.0.0.1:{PORT}"
t = time.monotonic()
ok = False
while time.monotonic() - t < 900 and p.poll() is None:
    time.sleep(5)
    try:
        urllib.request.urlopen(URL + "/v1/models", timeout=5).read(); ok = True; break
    except Exception:
        pass
if not ok:
    p.kill(); sys.exit(f"server not ready (exit {p.poll()})")
print("ready", round(time.monotonic() - t), "s", flush=True)
res = []
try:
    if os.environ.get('PROF_LEARN'):
        sys.path.insert(0, str(HERE)); import learn_prompts
        for q in learn_prompts.LEARN:
            urllib.request.urlopen(urllib.request.Request(URL + '/v1/chat/completions', json.dumps(bench.body(q, 400)).encode(), {'Content-Type': 'application/json'}), timeout=600).read()
        print('learned', len(learn_prompts.LEARN), flush=True)
    for rep in range(2):
        for name, prompt in bench.PROMPTS.items():
            b = bench.body(prompt, 512)
            t0 = time.monotonic()
            d = json.loads(urllib.request.urlopen(urllib.request.Request(URL + "/v1/chat/completions", json.dumps(b).encode(),
                           {"Content-Type": "application/json"}), timeout=600).read())
            wall = time.monotonic() - t0
            tm = d.get("timings") or {}
            n = (d.get("usage") or {}).get("completion_tokens")
            r = dict(label=label, test=name, rep=rep, tokens=n, wall=round(wall, 3), tps=tm.get("predicted_per_second"))
            res.append(r); print(json.dumps(r), flush=True)
    if os.environ.get('PROF_LONG'):
        subprocess.run([sys.executable, '-I', str(HERE / 'longp.py'), label, str(PORT), *os.environ['PROF_LONG'].split()], cwd=HERE)
    if os.environ.get('PROF_EVAL'):
        e = os.environ.copy(); e.update(EVAL_THINKING='1', EVAL_TOKEN_SCALE=os.environ.get('PROF_EVAL_SCALE', '5'))
        if os.environ.get('PROF_EVAL_EFFORT'):
            e['EVAL_EFFORT'] = os.environ['PROF_EVAL_EFFORT']
        subprocess.run([sys.executable, '-I', str(ROOT / 'tools/eval/run_eval_hard.py'), '--port', str(PORT), '--label', 'hard-' + label, '--out-dir', '../../results/v100-kernel-20261217/hard', *os.environ['PROF_EVAL'].split()], env=e)
    if os.environ.get('PROF_BENCH3'):
        subprocess.run([sys.executable, '-I', str(ROOT / 'tools/eval/bench3/run.py'), '--port', str(PORT), '--label', os.environ['PROF_BENCH3'], *os.environ.get('PROF_BENCH3_ARGS', '').split()])
finally:
    (HERE / f"{label}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)   # this run's server and engine only
    try:
        p.wait(30)
    except Exception:
        p.kill()
print("DONE", flush=True)
