"""Speed test of the loaded A4500 draft 4 + 4-bit drafter setup (pictures on V100), no reload: short chats x3 + 16K prompt."""
import sys, json
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "results" / "sweep-20261209-v100"))
import run as R
label = "loaded-a4500-mtp4q4-vis-v100"
R.bench.ROOT = HERE / label
R.bench.ROOT.mkdir(parents=True, exist_ok=True)
print("RESULT", json.dumps(R.bench.speed(R.bench.LIVE, label)), flush=True)
R.ALL_SIZES = [16]
R.sweep(label, 1048576)
print(open(R.bench.ROOT / 'metrics.jsonl').read().splitlines()[-1][:300], flush=True)
