"""Coding only (16 tasks, reasoning on, token scale 5), Q4_K_S + BF16 n-gram table on the V100 alone (lab-8860 + DFlash2, pictures off, learned expert profile, 1M), 1 run."""
import json, os, subprocess, sys
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-lab-dflash2-v100only-1m", "strata-q4-0177"
R.bench.ROOT = HERE
EVAL = ROOT / "tools" / "eval" / "run_eval_hard.py"
env = os.environ.copy(); env.update(EVAL_THINKING="1", EVAL_TOKEN_SCALE="5")
SKIP = ["reasoning", "ifeval", "search", "agent", "vision", "longctx"]
ok, info = R.start("D:/DualGPU/results/q4ks-v100-20261216/cfg/prof.json")
print("started" if ok else "FAILED " + info[-300:], flush=True)
if ok:
    for label in ["coding-q4ks-bf16-prof"]:
        subprocess.run([sys.executable, "-I", str(EVAL), "--port", "8899", "--label", label, "--out-dir", str(HERE / "hard"),
                        "--skip", *SKIP], env=env, timeout=3 * 3600)
        res = json.loads((HERE / "hard" / (label + ".json")).read_text(encoding="utf-8-sig"))
        failed = [x["task"] for x in res["log"] if not x.get("ok")]
        R.bench.record(dict(test=label, scores=res["scores"], gen_tps=res["speed"]["gen_tps"], failed=failed))
        print(label, res["scores"]["coding"], failed, flush=True)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
