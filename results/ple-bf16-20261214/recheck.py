"""Coding re-check (reasoning on, 5x): BF16 n-gram table again, then the Q8_0 table on the same day, same config otherwise."""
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
for label, cfg in [("coding-plebf16-r2", "D:/DualGPU/configs/strata/qwen4-v100only-lab8860-dflash2-kvint8-1m-plebf16.json"),
                   ("coding-pleq8-r1", "D:/DualGPU/configs/strata/qwen4-v100only-lab8860-dflash2-kvint8-1m.json"),
                   ("coding-plebf16-r3", "D:/DualGPU/configs/strata/qwen4-v100only-lab8860-dflash2-kvint8-1m-plebf16.json"),
                   ("coding-pleq8-r2", "D:/DualGPU/configs/strata/qwen4-v100only-lab8860-dflash2-kvint8-1m.json")]:
    ok, info = R.start(cfg)
    if not ok:
        R.bench.record(dict(test=label, started=False, info=info[-300:])); continue
    subprocess.run([sys.executable, "-I", str(EVAL), "--port", "8899", "--label", label, "--out-dir", str(HERE / "hard"),
                    "--skip", *SKIP], env=env, timeout=3 * 3600)
    res = json.loads((HERE / "hard" / (label + ".json")).read_text(encoding="utf-8-sig"))
    R.bench.record(dict(test=label, scores=res["scores"], gen_tps=res["speed"]["gen_tps"],
                        failed=[x["task"] for x in res["log"] if not x.get("ok")]))
    print(label, res["scores"]["coding"], [x["task"] for x in res["log"] if not x.get("ok")], flush=True)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
