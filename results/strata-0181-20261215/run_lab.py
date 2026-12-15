"""Q3_K_XXS on our current V100 engine (Strata lab-8860 + DFlash2, KV int8): quick speed test, short chats + 16K prompt."""
import sys
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.MODEL, R.KERNEL, R.PRESET = "qwen4-35b-a3b", "strata-q4-0177", "strata-lab-dflash2-v100only-1m"
for label, cfg in [("v100only-lab8860-q3-k-xxs", "configs/strata/qwen4-v100only-lab8860-dflash2-q3-k-xxs-1m.json")]:
    R.bench.ROOT = HERE / label
    R.bench.ROOT.mkdir(parents=True, exist_ok=True)
    ok, info = R.start(str(ROOT / cfg).replace("\\", "/"))
    R.bench.record(dict(engine=label, started=ok, info=info[-400:]))
    print(label, "started" if ok else "FAILED", info[-300:], flush=True)
    if ok:
        R.bench.speed(R.bench.LIVE, label)
        R.ALL_SIZES = [16]
        R.sweep(label, 1048576)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
