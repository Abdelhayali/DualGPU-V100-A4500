"""After run.py: GSQ-RCO IQ3_XXS on the V100 alone (strata-gsq-iq3-xxs-v100only-1m's config at 256K context):
short-chat speed, prompt sweep 1K..250K, hard suite reasoning on (5x tokens)."""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
while not any('"done"' in l for l in (HERE / "metrics.jsonl").read_text(encoding="utf-8").splitlines()):
    time.sleep(30)
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
import hard as H
R.bench.ROOT = HERE / "gsq-v100only-256k"
R.bench.ROOT.mkdir(exist_ok=True)
H.DEST = R.bench.ROOT / "hard"
H.DEST.mkdir(exist_ok=True)
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-gsq-iq3-xxs-v100only-1m", "strata-q4-0177"
ok, info = R.start("configs/strata/qwen4-v100only-gsq-rco-iq3-xxs-256k.json")
R.bench.record(dict(started=ok, info=info[-300:]))
if ok:
    R.bench.speed(R.bench.LIVE, "gsq-v100only-256k")
    R.ALL_SIZES = [1, 4, 16, 32, 64, 128, 250]
    R.sweep("gsq-v100only-256k", 262144)
    H.hard("gsq-v100only-256k", True)
R.bench.record(dict(done=True))
