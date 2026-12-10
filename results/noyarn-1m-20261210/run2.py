"""After run.py (GSQ): UD-Q4_K_XL on Strata 0.1.77, YaRN off, 1M: (1) A4500 with pictures on the V100, (2) V100 alone.
Each: short-chat speed, prompt sweep 1K..1M, hard suite reasoning on (5x tokens)."""
import sys, time
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
prev = HERE / "gsq-a4500-visv100-1m-noyarn" / "metrics.jsonl"
while not (prev.exists() and any('"done"' in l for l in prev.read_text(encoding="utf-8").splitlines())):
    time.sleep(30)
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
import hard as H
SETUPS = [("q4kxl-a4500-visv100-1m-noyarn", "strata-gsq-iq3-xxs-a4500-1m", "configs/strata/qwen4-a4500-ud-q4kxl-0177-1m.json"),
          ("q4kxl-v100only-1m-noyarn", "strata-gsq-iq3-xxs-v100only-1m", "configs/strata/qwen4-v100only-ud-q4kxl-0177-1m.json")]
for label, preset, rel in SETUPS:
    R.bench.ROOT = HERE / label
    R.bench.ROOT.mkdir(exist_ok=True)
    H.DEST = R.bench.ROOT / "hard"
    H.DEST.mkdir(exist_ok=True)
    R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", preset, "strata-q4-0177"
    time.sleep(30)
    ok, info = R.start(rel)
    R.bench.record(dict(started=ok, info=info[-300:]))
    if ok:
        R.bench.speed(R.bench.LIVE, label)
        R.ALL_SIZES = [1, 4, 16, 32, 64, 128, 256, 512, 1000]
        R.sweep(label, 1048576)
        H.hard(label, True)
    R.bench.record(dict(done=True))
