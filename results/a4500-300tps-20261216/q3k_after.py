"""After the IQ3 xhigh benchmark: Q3_K with the same A4500 setup (MTP draft 4 + 4-bit drafter, pictures on V100):
speed (chats x3 + 16K), then the full suite at xhigh; then load the IQ3 setup back."""
import json, os, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-lab-mtp-a4500-1m", "strata-q4-0177"
def xhigh_done():
    f = HERE / "full-xhigh.log"
    return (HERE / "hard" / "full-a4500-mtp4q4-xhigh.json").exists() or ("Traceback" in f.read_text(errors="replace") if f.exists() else False)
while not xhigh_done():
    time.sleep(30)
time.sleep(30)
label = "q3k-a4500-mtp4q4"
R.bench.ROOT = HERE / label
R.bench.ROOT.mkdir(parents=True, exist_ok=True)
ok, info = R.start("D:/DualGPU/configs/strata/qwen4-a4500-lab8860-mtp4q4-q3-k-1m.json")
R.bench.record(dict(engine=label, started=ok, info=info[-300:]))
print(label, "started" if ok else "FAILED " + info[-300:], flush=True)
if ok:
    print("RESULT", json.dumps(R.bench.speed(R.bench.LIVE, label)), flush=True)
    R.ALL_SIZES = [16]
    R.sweep(label, 1048576)
    print("16K", open(R.bench.ROOT / "metrics.jsonl").read().splitlines()[-1][:220], flush=True)
    env = os.environ.copy(); env.update(EVAL_THINKING="1", EVAL_TOKEN_SCALE="5", EVAL_EFFORT="xhigh")
    full = label + "-xhigh"
    subprocess.run([sys.executable, "-I", str(ROOT / "tools/eval/run_eval_hard.py"), "--port", "8899", "--label", full,
                    "--out-dir", str(HERE / "hard")], env=env, timeout=5 * 3600)
    res = json.loads((HERE / "hard" / (full + ".json")).read_text(encoding="utf-8-sig"))
    failed = [x["task"] for x in res["log"] if not x.get("ok")]
    R.bench.record(dict(test=full, scores=res["scores"], gen_tps=res["speed"]["gen_tps"], failed=failed))
    print("FULL", full, res["scores"], round(res["speed"]["gen_tps"], 1), failed, flush=True)
ok, info = R.start("D:/DualGPU/configs/strata/qwen4-a4500-lab8860-mtp4q4-1m.json")
print("restored IQ3 setup" if ok else "RESTORE FAILED " + info[-200:], flush=True)
print("ALL DONE", flush=True)
