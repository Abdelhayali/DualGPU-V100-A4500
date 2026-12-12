"""Strata lab/best-qwen4-8860, GSQ IQ3_XXS, V100 alone or A4500, 1M, YaRN off: coding only, reasoning on (5x), to find why coding fell to 68.8.
Usage: run.py TEST=CONFIG [TEST=CONFIG ...]  (CONFIG "live" = the server already running)."""
import json, os, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.bench.ROOT = HERE
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-gsq-iq3-xxs-v100only-1m", "strata-q4-0177"
EVAL = ROOT / "tools" / "eval" / "run_eval_hard.py"
SKIP = ["reasoning", "ifeval", "search", "agent", "vision", "longctx"]
for arg in sys.argv[1:]:
    t, cfg = arg.split("=", 1)
    if cfg != "live":
        time.sleep(15)
        ok, info = R.start(cfg)
        R.bench.record(dict(test=t, config=cfg, started=ok, info=info[-300:]))
        if not ok:
            continue
    env = os.environ.copy()
    env.update(EVAL_THINKING="1", EVAL_TOKEN_SCALE="5")
    label = f"coding-{t}"
    subprocess.run([sys.executable, "-I", str(EVAL), "--port", "8899", "--label", label,
                    "--out-dir", str(HERE / "hard"), "--skip", *SKIP], env=env, timeout=3 * 3600)
    try:
        res = json.loads((HERE / "hard" / (label + ".json")).read_text(encoding="utf-8-sig"))
        fails = [x["task"] for x in res["log"] if x.get("cat") == "coding" and not x.get("ok")]
        R.bench.record(dict(test=t, config=cfg, coding=res["scores"]["coding"], failed=fails, gen_tps=res["speed"]["gen_tps"]))
    except Exception as e:
        R.bench.record(dict(test=t, error=str(e)[:300]))
R.bench.record(dict(done=True))
