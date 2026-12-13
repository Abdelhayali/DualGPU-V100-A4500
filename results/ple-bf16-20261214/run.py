"""N-gram table (PLE) BF16 instead of Q8_0: Strata lab-8860 + DFlash2 + KV int8, V100 alone, GSQ IQ3_XXS, 1M, pictures on.
1) speed: short chats + 16K / 256K prompts; 2) coding, reasoning on (5x); 3) the full hard suite if coding holds (>= 93.8).
Q8_0 numbers to compare: results/strata-lab8860-final-20261212 (96.1, coding 93.8, 163-194 tok/s code chat)."""
import json, os, subprocess, sys
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-lab-dflash2-v100only-1m", "strata-q4-0177"
R.bench.ROOT = HERE
CFG = "D:/DualGPU/configs/strata/qwen4-v100only-lab8860-dflash2-kvint8-1m-plebf16.json"
EVAL = ROOT / "tools" / "eval" / "run_eval_hard.py"
ok, info = R.start(CFG)
R.bench.record(dict(test="start", started=ok, info=info[-300:]))
print("started" if ok else "FAILED", info[-300:], flush=True)
if not ok:
    sys.exit(1)
R.bench.speed(R.bench.LIVE, "plebf16")
R.ALL_SIZES = [16, 256]
R.sweep("plebf16", 1048576)
env = os.environ.copy(); env.update(EVAL_THINKING="1", EVAL_TOKEN_SCALE="5")
def suite(label, skip):
    subprocess.run([sys.executable, "-I", str(EVAL), "--port", "8899", "--label", label, "--out-dir", str(HERE / "hard"),
                    "--skip", *skip], env=env, timeout=6 * 3600)
    res = json.loads((HERE / "hard" / (label + ".json")).read_text(encoding="utf-8-sig"))
    R.bench.record(dict(test=label, scores=res["scores"], gen_tps=res["speed"]["gen_tps"],
                        failed=[x["task"] for x in res["log"] if not x.get("ok")]))
    print(label, res["scores"], flush=True)
    return res["scores"]
s = suite("coding-plebf16", ["reasoning", "ifeval", "search", "agent", "vision", "longctx"])
if s.get("coding", 0) >= 93.8:
    suite("full-plebf16", [])
R.post("/api/stop", {})
print("ALL DONE", flush=True)
