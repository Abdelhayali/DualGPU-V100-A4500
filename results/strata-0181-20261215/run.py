"""Strata 0.1.81 (v0.2.32) speed test: short chats + 16K prompt (quick), V100 alone then A4500; same GSQ IQ3 settings as 0.1.77."""
import sys
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.MODEL, R.KERNEL = "qwen4-35b-a3b", "strata-q4-0177"
for label, rel, preset in [("v100only-0181", "configs/strata/qwen4-v100only-0181-1m.json", "strata-gsq-iq3-xxs-v100only-1m"),
                           ("a4500-0181", "configs/strata/qwen4-a4500-0181-1m.json", "strata-gsq-iq3-xxs-a4500-1m")]:
    R.PRESET = preset
    R.bench.ROOT = HERE / label
    R.bench.ROOT.mkdir(parents=True, exist_ok=True)
    ok, info = R.start(str(ROOT / rel).replace("\\", "/"))
    R.bench.record(dict(engine=label, started=ok, info=info[-400:]))
    print(label, "started" if ok else "FAILED", info[-300:], flush=True)
    if ok:
        R.bench.speed(R.bench.LIVE, label)
        R.ALL_SIZES = [16]
        R.sweep(label, 1048576)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
