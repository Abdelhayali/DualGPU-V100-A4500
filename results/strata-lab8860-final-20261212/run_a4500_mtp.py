"""New Strata (lab/best-qwen4-8860) + MTP + KV int8 on the A4500, pictures on V100, 1M, YaRN off.
Short-chat speed, prompts 1K/16K/256K/1M, full hard suite (reasoning on). Compare with old Strata 0.1.77 (noyarn-1m-20261210/gsq-a4500-visv100-1m-noyarn)."""
import sys
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
import hard as H
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-gsq-iq3-xxs-v100only-1m", "strata-q4-0177"
label, rel = "a4500-mtp", "configs/strata/qwen4-a4500-lab8860-mtp-1m.json"
R.bench.ROOT = HERE / label
H.DEST = R.bench.ROOT / "hard"; H.DEST.mkdir(parents=True, exist_ok=True)
ok, info = R.start(rel)
R.bench.record(dict(engine=label, started=ok, info=info[-300:]))
if ok:
    R.bench.speed(R.bench.LIVE, label)
    R.ALL_SIZES = [1, 16, 256, 1000]
    R.sweep(label, 1048576)
    H.hard(label, True)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
