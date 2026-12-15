"""Search category again 3x (reasoning on, 5x tokens), Q3_K_XXS on the lab V100 engine: the full run lost one search task."""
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
SKIP = ["coding", "reasoning", "ifeval", "agent", "vision", "longctx"]
ok, info = R.start("D:/DualGPU/configs/strata/qwen4-v100only-lab8860-dflash2-q3-k-xxs-1m.json")
print("started" if ok else "FAILED " + info[-300:], flush=True)
if ok:
    for i in (1, 2, 3):
        label = f"search-lab-q3kxxs-r{i}"
        subprocess.run([sys.executable, "-I", str(EVAL), "--port", "8899", "--label", label, "--out-dir", str(HERE / "hard"), "--skip", *SKIP], env=env, timeout=3600)
        res = json.loads((HERE / "hard" / (label + ".json")).read_text(encoding="utf-8-sig"))
        failed = [x["task"][:60] for x in res["log"] if not x.get("ok")]
        R.bench.record(dict(test=label, scores=res["scores"], failed=failed))
        print(label, res["scores"]["search"], failed, flush=True)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
