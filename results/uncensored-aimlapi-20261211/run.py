"""aimlapi Qwen4-35B-A3B Uncensored 1.8 abliterated, GSQ-RCO IQ3_XXS (RCO layout), on Strata 0.1.77, V100 16 GB alone, 1M, YaRN off.
Short-chat speed, prompt sweep 1K..1M, hard suite reasoning on (5x tokens)."""
import sys, time
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
import hard as H
label, rel = "v100only-1m", "configs/strata/qwen4u-v100only-aimlapi-iq3-xxs-1m.json"
R.bench.ROOT = HERE / label
H.DEST = R.bench.ROOT / "hard"
H.DEST.mkdir(parents=True, exist_ok=True)
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-gsq-iq3-xxs-v100only-1m", "strata-q4-0177"
ok, info = R.start(rel)
R.bench.record(dict(started=ok, info=info[-300:]))
if ok:
    R.bench.speed(R.bench.LIVE, label)
    R.ALL_SIZES = [1, 4, 16, 32, 64, 128, 256, 512, 1000]
    R.sweep(label, 1048576)
    H.hard(label, True)
R.bench.record(dict(done=True))
