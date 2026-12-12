"""Second pass: needle at about 480K tokens (the first try overshot 512K), then the full hard suite (reasoning on), V100 alone."""
import sys, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
import hard as H
spec = importlib.util.spec_from_file_location("lab1", HERE / "run_helpers.py"); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-gsq-iq3-xxs-v100only-1m", "strata-q4-0177"
label, rel = "lab-a4500", "configs/strata/qwen4-a4500-lab8860-dflash2-512k.json"
R.bench.ROOT = HERE / label
H.DEST = R.bench.ROOT / "hard"; H.DEST.mkdir(parents=True, exist_ok=True)
ok, info = R.start(rel)
R.bench.record(dict(engine=label, started=ok, info=info[-300:]))
if ok:
    R.bench.speed(R.bench.LIVE, label)
    R.ALL_SIZES = [1, 16, 256, 512]
    R.sweep(label, 524288)
    L.needle(R, label, 256)
    L.needle(R, label, 426)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
