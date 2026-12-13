"""Strata 0.1.79 (Niko1221/Strata v0.2.30) on both cards (GSQ-RCO IQ3_XXS layer split A4500 + V100, 1M int8 KV, MTP),
against the same config on the old 0.1.77 engine. Speed only: short chats + 16K / 256K prompts."""
import sys
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
R.MODEL, R.KERNEL = "qwen4-35b-a3b", "strata-q4-0177"
R.PRESET = "strata-lab-dflash2-v100only-1m"
for label, rel in [("both-gsq-0179", "D:/DualGPU/configs/strata/qwen4-both-gsq-0179-1m.json"), ("both-gsq-0177", "D:/DualGPU/configs/strata/qwen4-both-gsq-0177-1m.json")]:
    R.bench.ROOT = HERE / label
    R.bench.ROOT.mkdir(parents=True, exist_ok=True)
    ok, info = R.start(rel)
    R.bench.record(dict(engine=label, started=ok, info=info[-400:]))
    print(label, "started" if ok else "FAILED", info[-300:], flush=True)
    if ok:
        R.bench.speed(R.bench.LIVE, label)
        R.ALL_SIZES = [16, 256]
        R.sweep(label, 1048576)
R.post("/api/stop", {})
print("ALL DONE", flush=True)
