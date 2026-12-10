"""GSQ-RCO IQ3_XXS on the V100 alone at 512K, YaRN off: short-chat speed, prompt sweep 1K..500K, hard suite reasoning on (5x)."""
import sys
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
import hard as H
R.bench.ROOT = HERE
H.DEST = HERE / "hard"
H.DEST.mkdir(exist_ok=True)
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-gsq-iq3-xxs-v100only-1m", "strata-q4-0177"
ok, info = R.start("configs/strata/qwen4-v100only-gsq-rco-iq3-xxs-512k.json")
R.bench.record(dict(started=ok, info=info[-300:]))
if ok:
    R.bench.speed(R.bench.LIVE, "gsq-v100only-512k-noyarn")
    R.ALL_SIZES = [1, 4, 16, 32, 64, 128, 256, 500]
    R.sweep("gsq-v100only-512k-noyarn", 524288)
    H.hard("gsq-v100only-512k-noyarn", True)
R.bench.record(dict(done=True))
