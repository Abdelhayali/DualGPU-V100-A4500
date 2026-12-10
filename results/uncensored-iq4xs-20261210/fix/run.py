"""GSQ IQ3_XXS V100 alone, 256K without YaRN: the coding category, reasoning on (5x tokens), twice."""
import json, os, subprocess, sys
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.bench.ROOT = HERE
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-gsq-iq3-xxs-v100only-1m", "strata-q4-0177"
ok, info = R.start("configs/strata/qwen4-v100only-gsq-rco-iq3-xxs-256k.json")
R.bench.record(dict(started=ok, info=info[-200:]))
if ok:
    for n in (1, 2):
        env = dict(os.environ, EVAL_THINKING="1", EVAL_TOKEN_SCALE="5")
        label = f"gsq-v100only-256k-noyarn-coding-{n}"
        subprocess.run([sys.executable, "-I", str(ROOT / "tools/eval/run_eval_hard.py"), "--port", "8899", "--label", label,
                        "--out-dir", str(HERE), "--skip", "reasoning", "ifeval", "search", "agent", "vision", "longctx"], env=env)
        r = json.loads((HERE / f"{label}.json").read_text(encoding="utf-8-sig"))
        R.bench.record(dict(coding=r["scores"]["coding"], fails=[x["task"] for x in r["log"] if x["cat"] == "coding" and not x["ok"]]))
R.bench.record(dict(done=True))
