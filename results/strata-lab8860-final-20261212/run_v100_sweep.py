"""New Strata + DFlash2 + KV int8, V100 alone, pictures on V100, 1M: prompts 1K/16K/256K/1M (writing and reading speed)."""
import sys
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-gsq-iq3-xxs-v100only-1m", "strata-q4-0177"
label, rel = "v100only-vis-sweep", "configs/strata/qwen4-v100only-lab8860-dflash2-kvint8-1m.json"
R.bench.ROOT = HERE / label
R.bench.ROOT.mkdir(parents=True, exist_ok=True)
ok, info = R.start(rel)
R.bench.record(dict(engine=label, started=ok, info=info[-300:]))
if ok:
    R.ALL_SIZES = [1, 16, 256, 1000]
    R.sweep(label, 1048576)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
