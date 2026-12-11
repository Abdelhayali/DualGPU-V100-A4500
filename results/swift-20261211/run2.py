"""Swift retry: server died silently during the 1M-token prompt in run.py. Restart, retry 1M once, then the hard suite."""
import sys
from pathlib import Path
HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results" / "sweep-20261209-v100"))
import run as R
import hard as H
label, rel = "v100only-1m", "configs/strata/qwen4-v100only-swift-iq3-xxs-1m.json"
R.bench.ROOT = HERE / label
H.DEST = R.bench.ROOT / "hard"
R.MODEL, R.PRESET, R.KERNEL = "qwen4-35b-a3b", "strata-gsq-iq3-xxs-v100only-1m", "strata-q4-0177"
def up():
    ok, info = R.start(rel)
    R.bench.record(dict(restarted=ok, info=info[-300:]))
    return ok
if up():
    R.ALL_SIZES = [1000]
    R.sweep(label, 1048576)
    if not R.bench.LIVE or True:
        up()
    H.hard(label, True)
R.bench.record(dict(done=True))
