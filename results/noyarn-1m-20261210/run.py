"""After the 512K run: YaRN off at 1M (Qwen4 is native 1M). (1) GSQ-RCO IQ3_XXS V100 alone, (2) GSQ-RCO IQ3_XXS A4500 with
pictures on the V100. Each: short-chat speed, prompt sweep 1K..1M, hard suite reasoning on (5x tokens)."""
import sys, time
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
prev = ROOT / "results" / "gsq-v100only-512k-noyarn" / "metrics.jsonl"
while not any('"done"' in l for l in prev.read_text(encoding="utf-8").splitlines()):
    time.sleep(30)
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
import hard as H
SETUPS = [("gsq-v100only-1m-noyarn", "strata-gsq-iq3-xxs-v100only-1m", "configs/strata/qwen4-v100only-gsq-rco-iq3-xxs-1m.json"),
          ("gsq-a4500-visv100-1m-noyarn", "strata-gsq-iq3-xxs-a4500-1m", "configs/strata/qwen4-a4500-gsq-rco-iq3-xxs-1m.json")]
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
