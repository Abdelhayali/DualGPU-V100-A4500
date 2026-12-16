"""Q3_K_XXS on the lab V100 engine, 1M context: prompts 1K/16K/256K/1M, same sweep as the IQ3_XXS one in results/strata-lab8860-final-20261212/v100only-vis-sweep."""
import sys
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.MODEL, R.KERNEL, R.PRESET = "qwen4-35b-a3b", "strata-q4-0177", "strata-lab-dflash2-q3kxxs-v100only-1m"
label, rel = "v100only-lab8860-q3-k-xxs-sweep", "configs/strata/qwen4-v100only-lab8860-dflash2-q3-k-xxs-1m.json"
R.bench.ROOT = HERE / label
R.bench.ROOT.mkdir(parents=True, exist_ok=True)
ok, info = R.start(str(ROOT / rel).replace("\\", "/"))
R.bench.record(dict(engine=label, started=ok, info=info[-300:]))
print(label, "started" if ok else "FAILED", info[-300:], flush=True)
if ok:
    R.ALL_SIZES = [1, 16, 256, 1000]
    R.sweep(label, 1048576)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
