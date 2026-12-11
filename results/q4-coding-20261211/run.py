"""Why UD-Q4_K_XL coding fell to 75.0 on Strata 0.1.77 (A4500 text, V100 pictures, 1M, YaRN off).
Coding category only, reasoning on (5x tokens), one change per run against the 0.1.77 config."""
import json, os, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.bench.ROOT = HERE
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-ud-q4kxl-a4500-1m", "strata-q4-0177"
EVAL = ROOT / "tools" / "eval" / "run_eval_hard.py"
SKIP = ["reasoning", "ifeval", "search", "agent", "vision", "longctx"]
TESTS = sys.argv[1:] or ["baseline", "q4mtp", "old0174", "nodense", "nospec"]
CFG = {"baseline": "configs/strata/qwen4-a4500-ud-q4kxl-0177-1m.json",
       "q4mtp": "configs/strata/qwen4-a4500-ud-q4kxl-0177-1m-q4mtp.json",
       "old0174": "configs/strata/qwen4-a4500-q4-1m.json",
       "nodense": "configs/strata/qwen4-a4500-ud-q4kxl-0177-1m-nodense.json",
       "nospec": "configs/strata/qwen4-a4500-ud-q4kxl-0177-1m-nospec.json"}
for t in TESTS:
    time.sleep(20)
    ok, info = R.start(CFG[t])
    R.bench.record(dict(test=t, config=CFG[t], started=ok, info=info[-300:]))
    if not ok:
        continue
    env = os.environ.copy()
    env.update(EVAL_THINKING="1", EVAL_TOKEN_SCALE="5")
    label = f"q4kxl-a4500-coding-{t}"
    subprocess.run([sys.executable, "-I", str(EVAL), "--port", "8899", "--label", label,
                    "--out-dir", str(HERE / "hard"), "--skip", *SKIP], env=env, timeout=3 * 3600)
    try:
        res = json.loads((HERE / "hard" / (label + ".json")).read_text(encoding="utf-8-sig"))
        fails = [x["task"] for x in res["log"] if x.get("cat") == "coding" and not x.get("ok")]
        R.bench.record(dict(test=t, coding=res["scores"]["coding"], failed=fails, gen_tps=res["speed"]["gen_tps"]))
    except Exception as e:
        R.bench.record(dict(test=t, error=str(e)[:300]))
R.bench.record(dict(done=True))
