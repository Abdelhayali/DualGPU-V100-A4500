"""Second part (512K prompt skipped): V100 full hard suite, then A4500: 1M prompt, needle, speed, 1K-256K, hard suite.
Strata lab/best-qwen4-8860 at 1M context (YaRN off): first check a 1M prompt works, then needle at about 900K,
short chats, 256K/512K prompts and the full hard suite (reasoning on). V100 alone, then A4500 alone."""
import sys, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
import hard as H
spec = importlib.util.spec_from_file_location("lab1", HERE / "run_helpers.py"); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-gsq-iq3-xxs-v100only-1m", "strata-q4-0177"
for label, rel in [("lab-v100only-1m", "configs/strata/qwen4-v100only-lab8860-dflash2-1m.json"),
                   ("lab-a4500-1m", "configs/strata/qwen4-a4500-lab8860-dflash2-1m.json")]:
    R.bench.ROOT = HERE / label
    H.DEST = R.bench.ROOT / "hard"; H.DEST.mkdir(parents=True, exist_ok=True)
    ok, info = R.start(rel)
    R.bench.record(dict(engine=label, started=ok, info=info[-300:]))
    if not ok:
        continue
    if label.startswith("lab-a4500"):
        R.ALL_SIZES = [1000]
        R.sweep(label, 1048576)
        L.needle(R, label, 780)
        R.bench.speed(R.bench.LIVE, label)
        R.ALL_SIZES = [1, 16, 256]
        R.sweep(label, 1048576)
    H.hard(label, True)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
