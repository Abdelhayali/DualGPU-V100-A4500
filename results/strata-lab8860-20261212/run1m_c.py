"""A4500 alone at 1M: only the full hard suite (reasoning on), on a fresh server (the 1M prompt ran in run1m_b)."""
import sys
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
import hard as H
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-gsq-iq3-xxs-v100only-1m", "strata-q4-0177"
label, rel = "lab-a4500-1m", "configs/strata/qwen4-a4500-lab8860-dflash2-1m.json"
R.bench.ROOT = HERE / label
H.DEST = R.bench.ROOT / "hard"; H.DEST.mkdir(parents=True, exist_ok=True)
ok, info = R.start(rel)
R.bench.record(dict(engine=label, started=ok, info=info[-300:]))
if ok:
    H.hard(label, True)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
