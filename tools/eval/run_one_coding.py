"""Re-run chosen coding tasks of the hard suite: run_one_coding.py <port> <task> [task ...] (same env as run_eval_hard.py)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_eval_hard as E

E.H.CODING = [t for t in E.H.CODING if t[0] in sys.argv[2:]]
log = []
score, speeds = E.run_coding(int(sys.argv[1]), log)
for x in log:
    print(json.dumps({k: x[k] for k in ("task", "ok", "err", "tokens", "finish", "reasoning_chars")}))
print("score", score)
